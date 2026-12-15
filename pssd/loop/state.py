"""A compact, comparable snapshot of the whole research state.

Everything the weekly report talks about is read here, from files already in the
repository, so the loop needs no network and every number in a report can be
traced to a committed file.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from pssd import analyses

REPO_ROOT = Path(__file__).resolve().parents[2]
STATE_PATH = REPO_ROOT / "data" / "loop" / "state.json"


def _json(root: Path, rel: str, default=None):
    p = root / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def _sim_page_data(root: Path) -> dict:
    p = root / "docs" / "sim" / "index.html"
    if not p.exists():
        return {}
    m = re.search(r'<script id="data" type="application/json">(.*?)</script>', p.read_text(encoding="utf-8"), re.S)
    return json.loads(m.group(1)) if m else {}


def collect(root: Path = REPO_ROOT, offline: bool = True) -> dict:
    papers = _json(root, "data/papers.json", [])
    trials = _json(root, "data/trials.json", [])
    faers = _json(root, "data/faers.json", {"rows": []})
    bayes = _json(root, "research/faers_bayesian.json", {"rows": []})
    graph = _json(root, "data/graph/graph.json", {})
    ledger = _json(root, "data/ledger/citations.json", {})
    meta = _json(root, "data/meta.json", {})
    sim = _sim_page_data(root)

    reg = analyses.load()
    manifest = analyses.load_manifest()
    stale = analyses.status(reg, manifest, analyses.source_versions(reg, offline=offline), root)

    auto = {}
    for a in reg.analyses:
        if not a.template:
            continue
        res = next((_json(root, o) for o in a.outputs if o.endswith(".json")), None) or {}
        auto[a.id] = {"title": a.title, "origin": a.origin, "added": a.added, "why": a.why,
                      "ran": res.get("date", ""), "signals": res.get("signals", []),
                      "report": next((o for o in a.outputs if o.endswith(".md")), "")}

    return {
        "auto": auto,
        "meta": {"atlas_generated": meta.get("generated", ""),
                 "sources": {k: v.get("updated", "") for k, v in meta.get("sources", {}).items()}},
        "papers": {
            p["id"]: {"title": p.get("title", ""), "scope": p.get("scope", ""), "design": p.get("study_type", ""),
                      "hypotheses": p.get("hypotheses", []), "drugs": p.get("drugs", []),
                      "interventions": p.get("interventions", []), "year": p.get("year"), "url": p.get("url", "")}
            for p in papers
        },
        "trials": {
            t["id"]: {"title": t.get("title", ""), "status": t.get("status", ""), "phases": t.get("phases", []),
                      "scope": t.get("scope", ""), "has_results": bool(t.get("has_results")), "url": t.get("url", "")}
            for t in trials
        },
        "faers": {
            r["drug"]: {"ror": r.get("ror"), "lo": r.get("ror_lo"), "hi": r.get("ror_hi"), "signal": bool(r.get("signal")),
                        "a": r.get("a"), "control": bool(r.get("control")), "class": r.get("drug_class", "")}
            for r in faers.get("rows", []) if r.get("composite")
        },
        "faers_ic": {
            f"{r['drug']}|{r['endpoint']}": {"ic025": r.get("ic025"), "ic": r.get("ic"), "a": r.get("a"),
                                             "signal": bool(r.get("ic_signal"))}
            for r in bayes.get("rows", [])
        },
        "statements": {
            s["id"]: {"paper": s["paper"], "subject": s["subject"], "relation": s["relation"], "object": s["object"],
                      "quote": s["quote"]}
            for s in graph.get("statements", [])
        },
        "ledger": {
            "papers": len(ledger),
            "verified": sum(1 for e in ledger.values() if e.get("status") == "verified"),
            "title_only": sum(1 for e in ledger.values() if e.get("status") == "title_only"),
            "failed": sorted(k for k, e in ledger.items() if e.get("status") not in ("verified", "title_only")),
        },
        "gaps": [f"{g['kind']}|{g['s']}|{g['o']}" for g in graph.get("gaps", [])],
        "sim": {
            "gain_median": (sim.get("population") or {}).get("gain_median"),
            "faers_rho": (sim.get("reality") or {}).get("spearman_rho"),
            "faers_n": (sim.get("reality") or {}).get("n_compared"),
            "best_by_size": {str(r["size"]): {"best": r["best"], "targets": r["best_targets"]}
                             for r in (sim.get("robustness") or {}).get("by_size", [])},
            "drugs": sorted(d.get("id", "") for d in sim.get("drugs", [])),
        },
        "analyses": {a.id: {"cadence": a.cadence, "stale": stale[a.id], "ran": manifest.get(a.id, {}).get("ran", "")}
                     for a in reg.order()},
    }


def load(path: Path = STATE_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(state: dict, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
