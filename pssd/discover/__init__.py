"""Self-extending research: turn what the weekly ingest finds into new analyses.

Each week, after the Atlas refresh, `python -m pssd.discover run` looks for leads
the registered analyses do not cover yet and declares a screening analysis for
each one, from a fixed template, in `pssd/analyses/generated.toml`. The analysis
runner then treats them like any other `auto` analysis, so they run the same week
and re-run whenever openFDA publishes a new quarter.

Rules (no AI involved, so this keeps working with no outside service but openFDA):

* New drug. A generic drug name that FAERS reports together with a core PSSD
  reaction at least `MIN_REPORTS` times, that is not already in the FAERS grid
  (`faers = true` in vocab.toml) or screened. Ranked by report count, with a boost
  when the drug is named in an ingested paper.
* New reaction term. A MedDRA term reported together with genital hypoaesthesia
  at least `MIN_REPORTS` times, that matches a sexual / genital / emotional word
  list and is not an endpoint already. Screened across the focus drug set.

At most `MAX_NEW` analyses are added per run, so the weekly job stays short.
Every generated analysis is labelled "auto-generated, unreviewed": a screen is a
reason to look closer, not a finding. A signal in one raises a review item on the
agenda (see pssd/loop/agenda.py).

An optional AI step (`python -m pssd.discover llm`, see llm.py) can propose one
more analysis per week, using the same templates; it is skipped when no API key
is set.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import shlex
import tomllib
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
GENERATED_PATH = REPO_ROOT / "pssd" / "analyses" / "generated.toml"
CANDIDATES_PATH = REPO_ROOT / "data" / "discover" / "candidates.json"
OPENFDA = "https://api.fda.gov/drug/event.json"

MIN_REPORTS = 5
MAX_NEW = 3

# Core PSSD reactions used to find drugs and terms (MedDRA preferred terms).
CORE_REACTIONS = ["GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA", "ANORGASMIA", "EMOTIONAL POVERTY",
                  "LOSS OF LIBIDO", "SEXUAL DYSFUNCTION"]
TERM_SEED = "GENITAL HYPOAESTHESIA"
TERM_WORDS = re.compile(r"genital|penile|penis|vagin|vulv|clitor|libido|orgasm|ejaculat|erecti|sexual|"
                        r"anhedonia|emotional|apathy|blunt|nipple|scrot|testic|semen|hypoaesthesia|paraesthesia", re.I)
KNOWN_ENDPOINTS = {"GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA", "EMOTIONAL POVERTY", "SEXUAL DYSFUNCTION"}
SALTS = re.compile(r"\b(hydrochloride|hcl|hydrobromide|sodium|potassium|calcium|magnesium|maleate|succinate|"
                   r"fumarate|oxalate|besylate|besilate|mesylate|tartrate|citrate|acetate|sulfate|sulphate|"
                   r"phosphate|bromide|lactate|monohydrate|dihydrate|extended[- ]release|er|xr|xl)\b", re.I)

# Templates: the only kinds of analysis this module (or the AI step) may declare.
TEMPLATES = {
    "faers_drug_screen": {
        "param": "drug",
        "title": "Auto-screen: {value} in FAERS against the PSSD endpoints (ROR and Bayesian IC)",
        "run": "python research/templates/faers_drug_screen.py --drug {value}",
        "out": "research/auto/faers_drug_{slug}",
    },
    "faers_term_screen": {
        "param": "term",
        "title": "Auto-screen: '{value}' reports across the focus drugs (ROR and Bayesian IC)",
        "run": "python research/templates/faers_term_screen.py --term {value}",
        "out": "research/auto/faers_term_{slug}",
    },
}

Fetch = Callable[[dict], dict | None]


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def normalise_drug(name: str) -> str | None:
    """'SERTRALINE HYDROCHLORIDE' -> 'sertraline'. Combination products return None."""
    n = name.lower().strip()
    if " and " in n or "," in n or "/" in n:
        return None
    n = re.sub(r"\s+", " ", SALTS.sub(" ", n)).strip()
    return n if re.fullmatch(r"[a-z][a-z -]{2,40}", n) else None


# ---------------------------------------------------------------- generated registry
def load_generated(path: Path = GENERATED_PATH) -> list[dict]:
    if not path.exists():
        return []
    return tomllib.loads(path.read_text(encoding="utf-8")).get("analysis", [])


def _toml_str(v: str) -> str:
    return json.dumps(v, ensure_ascii=False)


def save_generated(entries: list[dict], path: Path = GENERATED_PATH) -> None:
    lines = ["# Analyses declared by `python -m pssd.discover` from templates. Do not edit by hand;",
             "# remove an entry (and its research/auto/ outputs) to retire it.",
             "# Each one is auto-generated and unreviewed until someone reads its results.", ""]
    for e in entries:
        lines.append("[[analysis]]")
        for k in ("id", "title", "run", "cadence", "inputs", "sources", "outputs", "after", "needs",
                  "template", "param", "origin", "added", "why"):
            if k not in e or e[k] in (None, "", []):
                continue
            v = e[k]
            lines.append(f"{k} = [{', '.join(_toml_str(x) for x in v)}]" if isinstance(v, list) else f"{k} = {_toml_str(v)}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def make_entry(template: str, value: str, origin: str, why: str, today: str) -> dict:
    t = TEMPLATES[template]
    s = slug(value)
    out = t["out"].format(slug=s)
    return {"id": f"auto_{template.split('_')[1]}_{s}", "title": t["title"].format(value=value),
            "run": t["run"].format(value=shlex.quote(value)), "cadence": "auto", "sources": ["openfda"],
            "outputs": [f"{out}.json", f"{out}.md"], "template": template, "param": value,
            "origin": origin, "added": today, "why": why}


# ---------------------------------------------------------------- finding leads
def _counts(fetch: Fetch, search: str, field: str, limit: int = 100) -> list[tuple[str, int]]:
    data = fetch({"search": search, "count": field, "limit": limit}) or {}
    return [(r["term"], int(r["count"])) for r in data.get("results", [])]


def _covered(vocab_drugs: list[dict], generated: list[dict]) -> tuple[set[str], set[str]]:
    drugs = {d["id"] for d in vocab_drugs if d.get("faers") or d.get("control")}
    drugs |= {e["param"].lower() for e in generated if e.get("template") == "faers_drug_screen"}
    terms = set(KNOWN_ENDPOINTS) | {e["param"].upper() for e in generated if e.get("template") == "faers_term_screen"}
    return drugs, terms


def paper_mentions(papers: list[dict], names: list[str]) -> dict[str, int]:
    text = [(p.get("title", "") + " " + p.get("abstract", "")).lower() for p in papers]
    return {n: sum(1 for t in text if re.search(rf"\b{re.escape(n)}\b", t)) for n in names}


def find_candidates(fetch: Fetch, vocab_drugs: list[dict], generated: list[dict], papers: list[dict]) -> list[dict]:
    covered_drugs, covered_terms = _covered(vocab_drugs, generated)
    known_names = {d["id"] for d in vocab_drugs} | {a.lower() for d in vocab_drugs for a in d.get("aliases", [])}
    out: list[dict] = []

    rx = " OR ".join(f'patient.reaction.reactionmeddrapt.exact:"{r}"' for r in CORE_REACTIONS)
    drugs: dict[str, int] = {}
    for raw, n in _counts(fetch, f"({rx})", "patient.drug.openfda.generic_name.exact"):
        name = normalise_drug(raw)
        if name:
            drugs[name] = drugs.get(name, 0) + n
    fresh = {k: v for k, v in drugs.items() if v >= MIN_REPORTS and k not in covered_drugs}
    mentions = paper_mentions(papers, list(fresh))
    for name, n in fresh.items():
        score = n * (2 if mentions[name] else 1)
        why = (f"{n} FAERS reports name {name} with a core PSSD reaction"
               + (f"; named in {mentions[name]} ingested paper{'s' * (mentions[name] != 1)}" if mentions[name] else "")
               + ("; in the vocabulary but not yet in the FAERS grid" if name in known_names else ""))
        out.append({"template": "faers_drug_screen", "value": name, "reports": n, "papers": mentions[name],
                    "score": score, "why": why})

    for term, n in _counts(fetch, f'patient.reaction.reactionmeddrapt.exact:"{TERM_SEED}"',
                           "patient.reaction.reactionmeddrapt.exact"):
        t = term.upper()
        if n >= MIN_REPORTS and t not in covered_terms and t != TERM_SEED and TERM_WORDS.search(t):
            out.append({"template": "faers_term_screen", "value": t, "reports": n, "papers": 0, "score": n,
                        "why": f"Reported together with genital hypoaesthesia in {n} FAERS reports"})
    out.sort(key=lambda c: (-c["score"], c["template"], c["value"]))
    return out


def run(fetch: Fetch, vocab_drugs: list[dict], papers: list[dict], today: str | None = None,
        max_new: int = MAX_NEW, generated_path: Path = GENERATED_PATH,
        candidates_path: Path = CANDIDATES_PATH) -> dict:
    """Find leads, declare up to `max_new` new analyses, record every candidate. Returns a summary."""
    today = today or dt.date.today().isoformat()
    generated = load_generated(generated_path)
    cands = find_candidates(fetch, vocab_drugs, generated, papers)
    # Alternate drugs and terms so one kind cannot crowd out the other.
    by_kind = {k: [c for c in cands if c["template"] == k] for k in TEMPLATES}
    picked: list[dict] = []
    while len(picked) < max_new and any(by_kind.values()):
        for k in TEMPLATES:
            if by_kind[k] and len(picked) < max_new:
                picked.append(by_kind[k].pop(0))
    added = [make_entry(c["template"], c["value"], "rule", c["why"], today) for c in picked]
    if added:
        save_generated(generated + added, generated_path)
    candidates_path.parent.mkdir(parents=True, exist_ok=True)
    candidates_path.write_text(json.dumps({"date": today, "added": [e["id"] for e in added],
                                           "candidates": cands}, indent=1, ensure_ascii=False) + "\n",
                               encoding="utf-8")
    return {"added": added, "candidates": len(cands)}


def openfda_fetch(params: dict) -> dict | None:
    """Live openFDA query; None when there are no matches."""
    from pssd.core import Client
    data = json.loads(Client(retries=3).get(OPENFDA, params, ok_statuses=(404,)))
    return None if "error" in data else data
