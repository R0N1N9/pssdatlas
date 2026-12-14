"""Read the Atlas snapshot in place.

GenesisLab used to copy a trimmed snapshot from GitHub into its own repo. Now it
lives beside the Atlas, so it reads `data/*.json` directly and trims in memory to
the fields it uses (the trimmed form is what the graph and its tests were built on).
"""

from __future__ import annotations

import json
from pathlib import Path

from . import ATLAS_DIR

FILES = ("papers", "targets", "faers", "trials", "meta")
PAPER_FIELDS = (
    "id", "title", "abstract", "authors", "journal", "year", "date", "doi", "url",
    "scope", "study_type", "hypotheses", "drugs", "interventions", "source",
)
TRIAL_FIELDS = ("id", "title", "status", "phases", "interventions", "scope", "url", "has_results")


def write_json(path: Path, data: object) -> bool:
    """Write stable JSON; return True only if the file content changed."""
    text = json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def trim(name: str, data):
    if name == "papers":
        return sorted(({k: p.get(k) for k in PAPER_FIELDS} for p in data), key=lambda p: p["id"])
    if name == "trials":
        return sorted(({k: t.get(k) for k in TRIAL_FIELDS} for t in data), key=lambda t: t["id"])
    if name == "faers":
        rows = [
            {k: r[k] for k in ("drug", "drug_class", "control", "a", "drug_total", "ror", "ror_lo", "ror_hi", "signal")}
            for r in data["rows"] if r.get("composite")
        ]
        return {"n_reports": data["n_reports"], "composite_terms": data["composite_terms"],
                "rows": sorted(rows, key=lambda r: r["drug"])}
    if name == "targets":
        targets = [
            {k: t.get(k) for k in ("symbol", "name", "hypothesis", "rationale", "url")}
            for t in data["targets"]
        ]
        profiles = {d: {k: v.get(k) for k in ("chembl", "url", "approved")} for d, v in data["profiles"].items()}
        return {"targets": targets, "binding": data["binding"], "profiles": profiles}
    return data


def load(name: str):
    path = ATLAS_DIR / f"{name}.json"
    if not path.exists():
        raise SystemExit(f"No Atlas data at {path}. Run `python -m pssd_atlas update` first.")
    return trim(name, json.loads(path.read_text(encoding="utf-8")))
