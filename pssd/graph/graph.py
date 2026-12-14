"""Assemble the evidence graph from audited papers, read statements and Atlas tables."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict

from . import DATA_DIR, REPO_ROOT
from .extract import read_paper
from pssd.ledger import audited_ok, load_citations as load_audit

from .atlas import load, write_json
from .vocab import Vocabulary

GRAPH_PATH = DATA_DIR / "graph.json"
CSV_PATH = DATA_DIR / "statements.csv"
GOLD_PATH = REPO_ROOT / "evals" / "graph_gold.json"

MIN_PKI = 6.0  # weaker binding than this is unlikely to matter at normal doses
TIER_RANK = {"rct": 0, "trial": 1, "observational": 2, "case": 3, "animal": 4, "review": 5, "opinion": 6, "other": 7}
HUMAN_ORIGINAL = {"rct", "trial", "observational", "case"}
OPPOSED = [({"improves"}, {"worsens", "no_effect"}), ({"increases"}, {"decreases", "no_effect"})]
REPORTS_NODE = "signal:faers"


def read_gold() -> dict[str, bool]:
    return json.loads(GOLD_PATH.read_text(encoding="utf-8"))["labels"] if GOLD_PATH.exists() else {}


def build() -> dict:
    vocab = Vocabulary()
    ledger = load_audit()
    papers = load("papers")
    targets = load("targets")
    faers = load("faers")
    meta = load("meta")

    audited = [p for p in papers if audited_ok(p, ledger)]
    statements = [c for p in audited for c in read_paper(p, vocab)]
    statements.sort(key=lambda c: c["id"])
    # A statement whose label was judged wrong on the hand check is not published.
    gold = read_gold()
    read_total = len(statements)
    scored = [gold[c["id"]] for c in statements if c["id"] in gold]
    statements = [c for c in statements if gold.get(c["id"], True)]
    by_paper = {p["id"]: p for p in papers}

    edges: dict[tuple[str, str, str], dict] = {}
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for c in statements:
        grouped[(c["subject"], c["object"])].append(c)
    for (s, o), group in sorted(grouped.items()):
        firm = [c for c in group if not c["hedged"]] or group
        relations = Counter(c["relation"] for c in firm)
        edges[(s, o, "text")] = {
            "id": f"{s}>{o}", "s": s, "o": o, "kind": "text",
            "relation": sorted(relations, key=lambda r: (-relations[r], r))[0],
            "mixed": any({c["relation"] for c in group} & a and {c["relation"] for c in group} & b for a, b in OPPOSED),
            "tier": min((c["tier"] for c in group), key=TIER_RANK.get),
            "statements": [c["id"] for c in group],
            "papers": len({c["paper"] for c in group}),
        }

    known_targets = {t["symbol"] for t in targets["targets"]}
    for drug, hits in sorted(targets["binding"].items()):
        for symbol, b in sorted(hits.items()):
            if symbol in known_targets and b["pki"] >= MIN_PKI:
                s, o = f"drug:{drug}", f"target:{symbol}"
                edges[(s, o, "binding")] = {
                    "id": f"{s}>{o}:binding", "s": s, "o": o, "kind": "binding", "relation": "binds",
                    "pki": round(b["pki"], 2), "n": b["n"],
                    "url": targets["profiles"].get(drug, {}).get("url") or "",
                }
    for r in faers["rows"]:
        s = f"drug:{r['drug']}"
        edges[(s, REPORTS_NODE, "reports")] = {
            "id": f"{s}>{REPORTS_NODE}", "s": s, "o": REPORTS_NODE, "kind": "reports", "relation": "reports",
            "ror": round(r["ror"], 2), "lo": round(r["ror_lo"], 2), "hi": round(r["ror_hi"], 2),
            "count": r["a"], "total": r["drug_total"], "signal": bool(r["signal"]), "control": bool(r["control"]),
        }

    tagged = Counter(d for p in papers for d in (p.get("drugs") or []))
    used = {e["s"] for e in edges.values()} | {e["o"] for e in edges.values()}
    nodes = []
    for ent in vocab.entities.values():
        if ent.id not in used:
            continue
        nodes.append({
            "id": ent.id, "type": ent.type, "label": ent.label, "plain": ent.plain,
            "group": ent.group, "url": ent.url, "name": ent.name,
            "atlas_papers": tagged.get(ent.id.split(":", 1)[1], 0) if ent.type == "drug" else 0,
        })
    nodes.append({
        "id": REPORTS_NODE, "type": "signal", "label": "Sexual side-effect reports (FDA)",
        "plain": "How often sexual problems are reported to the FDA for a drug, compared with all other drugs. "
                 "A reporting odds ratio well above 1 is a warning sign, not proof.",
        "group": "", "url": "", "name": "", "atlas_papers": 0,
    })
    nodes.sort(key=lambda n: n["id"])

    conflicts = []
    for (s, o), group in sorted(grouped.items()):
        for side_a, side_b in OPPOSED:
            a = [c for c in group if c["relation"] in side_a]
            b = [c for c in group if c["relation"] in side_b and not (c["relation"] == "no_effect" and c["hedged"])]
            if a and b and {c["paper"] for c in a} != {c["paper"] for c in b}:
                pick = lambda side: min(side, key=lambda c: (c["hedged"], TIER_RANK[c["tier"]], c["id"]))["id"]
                conflicts.append({"s": s, "o": o, "a": pick(a), "b": pick(b),
                                  "count_a": len(a), "count_b": len(b)})

    gaps = []
    for (s, o), group in sorted(grouped.items()):
        if not o.startswith("out:"):
            continue
        helps = [c for c in group if c["relation"] == "improves"]
        if helps and all(c["context"] == "on_treatment" for c in group):
            gaps.append({"kind": "never_after_stopping", "s": s, "o": o, "statements": [c["id"] for c in helps]})
    for (s, o), group in sorted(grouped.items()):
        if o.startswith("out:"):
            continue  # the reader misses too many trial sentences to call an outcome link unproven
        if not any(c["tier"] in HUMAN_ORIGINAL and not c["hedged"] for c in group):
            gaps.append({"kind": "not_shown_in_people", "s": s, "o": o, "statements": [c["id"] for c in group]})

    cited = sorted({c["paper"] for c in statements})
    status = Counter(v["status"] for v in ledger.values())
    graph = {
        "generated": meta.get("generated"),
        "relations": vocab.relations,
        "nodes": nodes,
        "edges": sorted(edges.values(), key=lambda e: e["id"]),
        "statements": statements,
        "papers": [
            {k: by_paper[i].get(k) for k in ("id", "title", "journal", "year", "url", "study_type", "scope")}
            | {"authors": (by_paper[i].get("authors") or [])[:3]}
            for i in cited
        ],
        "conflicts": conflicts,
        "gaps": gaps,
        "ledger": {
            "papers": len(papers),
            "verified": status.get("verified", 0),
            "title_only": status.get("title_only", 0),
            "rejected": len(papers) - status.get("verified", 0) - status.get("title_only", 0),
            "last_checked": max((v["checked"] for v in ledger.values()), default=None),
            "statements": len(statements),
            "statements_read": read_total,
            "papers_quoted": len(cited),
            "trials": len(load("trials")),
            "fda_reports": faers["n_reports"],
            "gold_checked": len(scored),
            "gold_correct": sum(scored),
        },
    }
    write_json(GRAPH_PATH, graph)
    _write_csv(graph)
    return graph


def _write_csv(graph: dict) -> None:
    label = {n["id"]: n["label"] for n in graph["nodes"]}
    paper = {p["id"]: p for p in graph["papers"]}
    rows = [["id", "subject", "relation", "object", "hedged", "study_design", "context", "paper", "year", "url", "quote"]]
    for c in graph["statements"]:
        p = paper[c["paper"]]
        rows.append([c["id"], label[c["subject"]], c["relation"], label[c["object"]], int(c["hedged"]),
                     c["tier"], c["context"], c["paper"], p["year"], p["url"], c["quote"]])
    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)


def load_graph() -> dict:
    if not GRAPH_PATH.exists():
        raise SystemExit("No graph yet. Run `python -m pssd.graph update --offline` first.")
    return json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
