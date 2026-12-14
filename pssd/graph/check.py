"""Integrity checks that must hold for every published graph.

These are the guarantees the page states. They run in CI and before every
automatic commit, with no network access.
"""

from __future__ import annotations

from .extract import normalize
from .graph import load_graph
from pssd.ledger import audited_ok, load_citations as load_audit

from .atlas import load


def run() -> list[str]:
    problems: list[str] = []
    graph = load_graph()
    ledger = load_audit()
    papers = {p["id"]: p for p in load("papers")}
    nodes = {n["id"] for n in graph["nodes"]}

    for pid in papers:
        if pid not in ledger:
            problems.append(f"{pid} has never been audited against its registry")
        elif ledger[pid]["status"] not in ("verified", "title_only"):
            problems.append(f"{pid} failed its citation audit ({ledger[pid]['status']})")

    seen = set()
    for s in graph["statements"]:
        paper = papers.get(s["paper"])
        if s["id"] in seen:
            problems.append(f"{s['id']} appears twice")
        seen.add(s["id"])
        if paper is None:
            problems.append(f"{s['id']} cites {s['paper']}, which is not in the Atlas snapshot")
            continue
        if not audited_ok(paper, ledger):
            problems.append(f"{s['id']} quotes {s['paper']}, whose abstract was not matched to its registry")
        if s["quote"] not in normalize(paper.get("abstract") or ""):
            problems.append(f"{s['id']} quote is not an exact part of the abstract of {s['paper']}")
        if s["subject"] not in nodes or s["object"] not in nodes:
            problems.append(f"{s['id']} points at something that is not in the graph")
        for a, b in s["spans"]:
            if not (0 <= a < b <= len(s["quote"])):
                problems.append(f"{s['id']} has a highlight outside its quote")

    known = set(seen)
    for e in graph["edges"]:
        if e["s"] not in nodes or e["o"] not in nodes:
            problems.append(f"link {e['id']} has a missing end")
        if e["kind"] == "text" and not set(e["statements"]) <= known:
            problems.append(f"link {e['id']} lists a sentence that does not exist")
    return problems
