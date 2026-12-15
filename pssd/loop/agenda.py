"""The research agenda: a ranked list of next questions that persists between runs.

Rules turn changes and standing conditions into items. Items raised by an event
(a new human study, a trial posting results, a FAERS signal crossing zero) stay
open until someone closes them with `python -m pssd.loop done ID`. Items raised by
a condition (a stale manual analysis, a failed citation, the simulator failing its
FAERS check) close themselves when the condition clears.
"""

from __future__ import annotations

import json
from pathlib import Path

from .state import REPO_ROOT

AGENDA_PATH = REPO_ROOT / "data" / "loop" / "agenda.json"
PRIORITY = {"high": 0, "medium": 1, "low": 2}
HUMAN = {"rct", "observational", "case_report"}


def load(path: Path = AGENDA_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(agenda: dict, path: Path = AGENDA_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(agenda, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _drug(key: str) -> str:
    return key.split("|", 1)[0]


def raise_items(state: dict, d: dict, today: str) -> list[dict]:
    """Items implied by this run: (id, title, why, priority, kind) where kind is event or condition."""
    items: list[dict] = []

    def add(iid, title, why, priority, kind="event"):
        items.append({"id": iid, "title": title, "why": why, "priority": priority, "kind": kind})

    papers, trials = state.get("papers", {}), state.get("trials", {})
    for pid in d.get("papers_added", []):
        p = papers[pid]
        if p["scope"] == "core" and p["design"] in HUMAN:
            add(f"read:{pid}", f"Read new human {p['design'].replace('_', ' ')}: {p['title']}",
                f"New core paper ({', '.join(p['hypotheses']) or 'no hypothesis tagged'}). {p['url']}", "high")
    for tid in d.get("trials_results", []):
        add(f"results:{tid}", f"Extract posted results of {tid}: {trials[tid]['title']}",
            f"Results were posted this week. {trials[tid]['url']}", "high")
    for tid, before, after in d.get("trials_status", []):
        if after.upper() in ("RECRUITING", "COMPLETED", "TERMINATED", "WITHDRAWN"):
            add(f"trial:{tid}:{after}", f"Trial {tid} is now {after.lower().replace('_', ' ')}",
                f"Was {before.lower().replace('_', ' ')}. {trials[tid]['title']}", "medium")
    sim_drugs = set(state.get("sim", {}).get("drugs", []))
    for key, before, after, ic025 in d.get("ic_flips", []):
        drug, endpoint = key.split("|", 1)
        verb = "now" if after else "no longer"
        add(f"ic:{key}:{after}", f"{drug.capitalize()} is {verb} a Bayesian signal for {endpoint.lower()}",
            f"Lower credibility bound IC025 = {ic025}. Check the case audit before citing it.", "high")
        if after and drug not in sim_drugs:
            add(f"sim-drug:{drug}", f"Add {drug} to the simulator's drug set",
                "It now has a FAERS signal but no ChEMBL binding in the simulator.", "medium")
    for key, before, after in d.get("faers_flips", []):
        add(f"ror:{key}:{after}", f"{key.capitalize()} {'gained' if after else 'lost'} its FAERS ROR signal",
            "Composite sexual-dysfunction endpoint, weekly Atlas grid.", "medium")

    auto = state.get("auto", {})
    for aid, sig in d.get("auto_signals", []):
        drug, endpoint = sig.split("|", 1)
        a = auto[aid]
        add(f"review:{aid}:{sig}", f"Review auto-screen signal: {drug} / {endpoint.lower()}",
            f"Bayesian IC025 > 0 in an auto-generated, unreviewed screen ({a['origin']}). Read {a['report']}, "
            f"check the case reports, and either promote it to a hand-written analysis or close it.", "high")

    # Conditions: open while true, close themselves when false.
    for pid in state.get("ledger", {}).get("failed", []):
        add(f"citation:{pid}", f"Fix citation {pid}: it failed its check against the registry",
            "Its sentences are kept out of the evidence graph until it passes.", "high", "condition")
    sim = state.get("sim", {})
    rho, n = sim.get("faers_rho"), sim.get("faers_n")
    if rho is not None and rho < 0.3:
        add("sim-faers-check", f"Simulator fails its FAERS check (rank correlation {rho:+.2f} over {n} drugs)",
            "Calibrate the model or revise the hypothesis; more drugs with binding data would also sharpen the test.",
            "medium", "condition")
    for aid, a in state.get("analyses", {}).items():
        if a["cadence"] == "manual" and a["stale"]:
            add(f"rerun:{aid}", f"Re-run the {aid} analysis by hand", "; ".join(a["stale"]), "low", "condition")
    return items


def update(agenda: dict, items: list[dict], today: str) -> dict[str, list[str]]:
    """Merge this run's items into the agenda. Returns ids opened and closed this run."""
    opened, closed = [], []
    live = {i["id"] for i in items}
    for i in items:
        cur = agenda.get(i["id"])
        if cur is None or cur["status"] == "closed" and i["kind"] == "condition":
            agenda[i["id"]] = {**i, "status": "open", "opened": today, "closed": ""}
            opened.append(i["id"])
        elif cur["status"] == "open":
            cur.update({k: i[k] for k in ("title", "why", "priority")})
    for iid, cur in agenda.items():
        if cur["status"] == "open" and cur["kind"] == "condition" and iid not in live:
            cur.update(status="closed", closed=today, closed_by="condition cleared")
            closed.append(iid)
    return {"opened": opened, "closed": closed}


def close(agenda: dict, iid: str, today: str, note: str = "") -> None:
    if iid not in agenda:
        raise KeyError(f"no agenda item '{iid}'")
    agenda[iid].update(status="closed", closed=today, closed_by=note or "closed by hand")


def ranked(agenda: dict) -> list[dict]:
    return sorted((dict(i, id=k) for k, i in agenda.items() if i["status"] == "open"),
                  key=lambda i: (PRIORITY[i["priority"]], i["opened"], i["id"]))
