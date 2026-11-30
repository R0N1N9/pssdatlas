"""Command-line interface: fetch sources, tag records, write data + report."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

from . import blogs, classify, community, forumpage, geo, targets, config, europepmc, faers, pubmed, reddit, report, server, trials
from .http import Client

SCOPE_RANK = {"core": 0, "related": 1, "adjacent": 2}
IMPORTABLE = {".html", ".htm", ".txt", ".md"}
SOURCES = ("pubmed", "preprints", "trials", "faers", "geo", "reddit", "blogs", "targets")


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _read(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def _merge(pool: dict, recs: list[dict], scope: str, query_id: str) -> None:
    for r in recs:
        cur = pool.get(r["id"])
        if cur is None:
            pool[r["id"]] = {**r, "scope": scope, "queries": [query_id]}
        else:
            if query_id not in cur["queries"]:
                cur["queries"].append(query_id)
            if SCOPE_RANK[scope] < SCOPE_RANK[cur["scope"]]:
                cur["scope"] = scope


def _norm_title(t: str) -> str:
    return "".join(ch for ch in t.lower() if ch.isalnum())


def cmd_update(args, log=_log) -> int:
    cfg = config.load(args.config)
    data = Path(args.data)
    today = dt.date.today().isoformat()
    client = Client(cache_dir=None if args.no_cache else Path(args.cache), cache_ttl=args.cache_days * 86400)
    skip = set(args.skip or [])
    meta = _read(data / "meta.json", {})
    status = meta.setdefault("sources", {})
    failures = []

    def run(name, fn):
        """Run one source; on failure keep the previous snapshot for that source."""
        if name in skip:
            log(f"- {name}: skipped")
            return None
        try:
            result = fn()
            status[name] = {"updated": today, "ok": True}
            return result
        except Exception as e:  # noqa: BLE001 - one flaky API must not lose the others
            log(f"! {name} failed, keeping previous data: {e}")
            status[name] = {**status.get(name, {}), "ok": False, "error": str(e)[:300], "failed": today}
            failures.append(name)
            return None

    old_papers = {p["id"]: p for p in _read(data / "papers.json", [])}

    def get_pubmed():
        pool: dict = {}
        for q in cfg.queries:
            if not q["pubmed"]:
                continue
            ids = pubmed.search(client, q["pubmed"])
            log(f"- pubmed [{q['id']}]: {len(ids)} records")
            _merge(pool, pubmed.fetch(client, ids), q["scope"], q["id"])
        return pool

    def get_preprints():
        pool: dict = {}
        for q in cfg.queries:
            if not q["europepmc"]:
                continue
            recs = europepmc.search_preprints(client, q["europepmc"])
            log(f"- preprints [{q['id']}]: {len(recs)} records")
            _merge(pool, recs, q["scope"], q["id"])
        return pool

    pm = run("pubmed", get_pubmed)
    pp = run("preprints", get_preprints)
    if pm is None:
        pm = {k: v for k, v in old_papers.items() if v["source"] == "pubmed"}
    if pp is None:
        pp = {k: v for k, v in old_papers.items() if v["source"] == "preprint"}
    # Drop preprints that have since been published and indexed in PubMed.
    seen_dois = {p["doi"].lower() for p in pm.values() if p.get("doi")}
    seen_titles = {_norm_title(p["title"]) for p in pm.values()}
    pp = {k: v for k, v in pp.items()
          if v.get("doi", "").lower() not in seen_dois and _norm_title(v["title"]) not in seen_titles}

    papers = []
    for rec in {**pm, **pp}.values():
        rec["first_seen"] = old_papers.get(rec["id"], {}).get("first_seen", today)
        papers.append(classify.classify_paper(rec, cfg))
    papers.sort(key=lambda r: (r.get("date") or "", r["id"]), reverse=True)  # newest first

    old_trials = {t["id"]: t for t in _read(data / "trials.json", [])}

    def get_trials():
        pool: dict = {}
        for term in cfg.trial_terms:
            found = trials.search(client, term)
            kept = 0
            for t in found:
                scope = classify.trial_scope(t, cfg)
                if scope and t["id"] not in pool:
                    pool[t["id"]] = {**t, "scope": scope}
                    kept += 1
            log(f"- trials [{term}]: {len(found)} hits, {kept} new relevant")
        return pool

    tr = run("trials", get_trials)
    if tr is None:
        tr = old_trials
    trial_list = []
    for t in tr.values():
        t["first_seen"] = old_trials.get(t["id"], {}).get("first_seen", today)
        trial_list.append(classify.classify_trial(t, cfg))
    trial_list.sort(key=lambda t: (SCOPE_RANK[t["scope"]], t["id"]))

    def get_faers():
        log("- openFDA adverse-event grid (a few minutes on first run)")
        return faers.analyse(client, cfg.faers_drugs, cfg.faers_reactions, cfg.faers_composite, progress=_log)

    fa = run("faers", get_faers)
    if fa is None:
        fa = _read(data / "faers.json", {"rows": [], "reactions": [], "n_reports": 0, "composite_terms": []})

    def get_geo():
        log("- openFDA reports by country, per drug group")
        every = [d["name"] for d in cfg.faers_drugs if not d.get("control")]
        groups = {p.id: sorted(p.drugs) if not p.everything else every for p in cfg.partitions} or {"all": every}
        return geo.reports_by_country(client, groups, cfg.faers_composite)

    fg = run("geo", get_geo)
    if fg is None:
        fg = _read(data / "faers_geo.json", {})
    _write(data / "faers_geo.json", fg)

    def get_targets():
        log("- target dossiers and drug-binding data (a few minutes on first run)")
        slow = Client(cache_dir=None if args.no_cache else Path(args.cache), cache_ttl=30 * 86400, min_interval=0.25)
        return targets.analyse(slow, cfg.targets, cfg.faers_drugs, log=log)

    tg = run("targets", get_targets)
    if tg is None:
        tg = _read(data / "targets.json", {"targets": [], "binding": {}})
    _write(data / "targets.json", tg)

    # Patient reports. Raw post text is kept in a local, git-ignored store so that posts
    # accumulate across runs (Reddit only serves recent ones) and tags can be re-derived
    # when the config changes; only text-free tags are published.
    raw_path = Path(args.raw) / "posts.json"
    raw_posts = {p["id"]: p for p in _read(raw_path, [])}

    configured = True

    def get_reddit():
        nonlocal configured
        if not cfg.reddit.get("enabled"):
            log("- reddit: off (needs Reddit's approval first; see README)")
            configured = False
            return []
        try:
            return reddit.collect(Client(min_interval=1.1), cfg.reddit, log=log)
        except reddit.MissingCredentials as e:
            log(f"- reddit: skipped, {e}")
            configured = False
            return []

    fetched = run("reddit", get_reddit) or []
    if "reddit" in status:
        status["reddit"]["configured"] = configured
    fetched += run("blogs", lambda: blogs.collect(cfg.blogs, log=log)) or []
    raw_posts.update((p["id"], p) for p in fetched)
    posts = rebuild_community(cfg, data, raw_path, raw_posts)

    new_papers = [p for p in papers if p["id"] not in old_papers]
    new_trials = [t for t in trial_list if t["id"] not in old_trials]
    meta.update(generated=today, version=1)
    _write(data / "papers.json", papers)
    _write(data / "trials.json", trial_list)
    _write(data / "faers.json", fa)
    _write(data / "meta.json", meta)
    write_csv(data, papers, trial_list, fa)
    report.build(cfg, data, Path(args.report))

    log(f"\n{len(papers)} papers, {len(trial_list)} trials, {len(fa['rows'])} drug-reaction pairs, {len(posts)} patient posts")
    if old_papers or old_trials:
        log(f"New since last update: {len(new_papers)} papers, {len(new_trials)} trials")
        for p in new_papers[:30]:
            log(f"  + [{p.get('date') or '?'}] {p['title'][:110]}  {p['url']}")
        for t in new_trials[:30]:
            log(f"  + [trial] {t['brief_title'][:110]}  {t['url']}")
    log(f"Report: {args.report}")
    return 1 if failures else 0


def rebuild_community(cfg, data: Path, raw_path: Path, raw_posts: dict) -> list[dict]:
    """Re-derive the published, text-free tags from the local post store."""
    if raw_posts:
        _write(raw_path, list(raw_posts.values()))
        posts = sorted((community.extract(p, cfg) for p in raw_posts.values()),
                       key=lambda r: (r["date"], r["id"]), reverse=True)
    else:
        posts = _read(data / "community.json", [])   # no local text store: keep the published tags
    _write(data / "community.json", posts)
    return posts


def cmd_import(args) -> int:
    """Add pages or notes you saved yourself (.html, .txt, .md) as patient reports."""
    cfg, data = config.load(args.config), Path(args.data)
    raw_path = Path(args.raw) / "posts.json"
    raw_posts = {p["id"]: p for p in _read(raw_path, [])}
    files = []
    for name in args.files:
        f = Path(name)
        files += sorted(x for x in f.rglob("*") if x.suffix.lower() in IMPORTABLE) if f.is_dir() else [f]
    added = 0
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() in (".html", ".htm"):
            page = forumpage.parse(text)
        else:
            page = {"url": "", "title": "", "posts": [{"date": "", "text": text}], "split": False}
        # In a split thread the title belongs to the opening post only.
        for i, post in enumerate(page["posts"]):
            key = hashlib.sha256(post["text"].encode()).hexdigest()[:12]
            if f"import:{key}" not in raw_posts:
                added += 1
            raw_posts[f"import:{key}"] = {
                "id": f"import:{key}", "source": "import", "community": args.source,
                "url": args.url or page["url"], "date": args.date or post["date"],
                "title": page["title"] if i == 0 else "", "text": post["text"], "replies": 0}
        _log(f"- {f.name}: {len(page['posts'])} post(s)" + ("" if page["split"] or f.suffix.lower() not in (".html", ".htm")
                                                             else " (forum layout not recognised; read as one page)"))
    posts = rebuild_community(cfg, data, raw_path, raw_posts)
    report.build(cfg, data, Path(args.report))
    mine = [p for p in posts if p["source"] == "import"]
    _log(f"\n{len(files)} file(s), {added} new post(s). Imported posts in total: {len(mine)}")
    for part in cfg.partitions:
        _log(f"  {part.label}: {sum(part.id in p['partitions'] for p in mine)}")
    return 0


def write_csv(data: Path, papers, trial_list, fa) -> None:
    def dump(name, rows, cols):
        with (data / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rows:
                w.writerow(["; ".join(map(str, v)) if isinstance(v, list) else ("" if v is None else v)
                            for v in (r.get(c) for c in cols)])

    dump("papers.csv", papers, ["id", "source", "scope", "date", "year", "study_type", "title", "journal", "authors", "countries",
                                "doi", "url", "hypotheses", "interventions", "drugs", "first_seen"])
    dump("trials.csv", trial_list, ["id", "scope", "status", "phases", "study_type", "enrollment", "start",
                                    "completion", "brief_title", "conditions", "interventions",
                                    "intervention_tags", "sponsor", "countries", "has_results", "url", "first_seen"])
    dump("faers.csv", fa["rows"], ["drug", "drug_class", "control", "reaction", "a", "b", "c", "d", "drug_total",
                                   "reaction_total", "ror", "ror_lo", "ror_hi", "prr", "prr_lo", "prr_hi", "signal"])


def cmd_report(args) -> int:
    report.build(config.load(args.config), Path(args.data), Path(args.report))
    _log(f"Report: {args.report}")
    return 0


def cmd_new(args) -> int:
    data = Path(args.data)
    since = args.since
    papers = [p for p in _read(data / "papers.json", []) if p["first_seen"] >= since]
    tl = [t for t in _read(data / "trials.json", []) if t["first_seen"] >= since]
    print(f"First seen on or after {since}: {len(papers)} papers, {len(tl)} trials\n")
    for p in papers:
        print(f"[{p['scope']}/{p['study_type']}] {p.get('date') or '?'} {p['title']}\n    {p['url']}")
    for t in tl:
        print(f"[{t['scope']}/trial/{t['status']}] {t['brief_title']}\n    {t['url']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pssd-atlas", description=__doc__)
    ap.add_argument("--config", type=Path, default=None, help="alternative config.toml")
    ap.add_argument("--data", default="data", help="data directory (default: data)")
    ap.add_argument("--report", default="docs/index.html", help="report path (default: docs/index.html)")
    ap.add_argument("--raw", default="data_raw", help="local, uncommitted store for patient post text")
    sub = ap.add_subparsers(dest="cmd", required=True)

    up = sub.add_parser("update", help="fetch all sources, re-tag, rebuild the report")
    up.add_argument("--skip", nargs="*", choices=SOURCES, help="sources to leave untouched")
    up.add_argument("--cache", default=".cache", help="HTTP cache directory")
    up.add_argument("--cache-days", type=float, default=1.0, help="reuse cached responses younger than this")
    up.add_argument("--no-cache", action="store_true")
    up.set_defaults(fn=cmd_update)

    rp = sub.add_parser("report", help="rebuild the HTML report from existing data")
    rp.set_defaults(fn=cmd_report)

    nw = sub.add_parser("new", help="list records first seen since a date")
    nw.add_argument("--since", required=True, metavar="YYYY-MM-DD")
    nw.set_defaults(fn=cmd_new)

    sv = sub.add_parser("serve", help="serve the report locally with a working 'Update data' button")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--cache", default=".cache", help="HTTP cache directory")
    sv.set_defaults(fn=lambda a: server.serve(a, cmd_update))

    im = sub.add_parser("import", help="add pages you saved from a forum (html/txt/md) as patient reports")
    im.add_argument("files", nargs="+", help="files, or folders of saved pages")
    im.add_argument("--source", default="Imported", help="where they came from, e.g. 'PSSD Forum'")
    im.add_argument("--url", help="link to the original page (default: read from the saved page)")
    im.add_argument("--date", metavar="YYYY-MM-DD", help="default: read from each post")
    im.set_defaults(fn=cmd_import)

    args = ap.parse_args(argv)
    return args.fn(args)
