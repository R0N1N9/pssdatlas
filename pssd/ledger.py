"""The citation ledger: every paper re-checked against the registry it claims to come from.

For each paper in the Atlas snapshot this fetches the record straight from PubMed
(or Europe PMC for preprints) and compares title and abstract with
`pssd.core.text.judge`. Only papers whose abstract matches may contribute quotes,
anywhere in the project. The result is stored in `data/ledger/citations.json`,
keyed by a hash of the abstract, so an offline build can prove it is quoting
exactly the text that was audited.

This was GenesisLab's `verify.py`; it now uses the shared clients in `pssd.core`
and is the one ledger every module reads.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from .core import Client, europepmc, pubmed
from .core.text import abstract_key, judge

REPO_ROOT = Path(__file__).resolve().parents[1]
CITATIONS_PATH = REPO_ROOT / "data" / "ledger" / "citations.json"


def load_citations(path: Path = CITATIONS_PATH) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def audit(papers: list[dict], recheck: bool = False, client: Client | None = None,
          path: Path = CITATIONS_PATH) -> dict[str, int]:
    """Audit papers that are new or whose text changed since the last audit."""
    from .graph.atlas import write_json

    client = client or Client(min_interval=0.4)
    ledger = {} if recheck else load_citations(path)
    todo = [p for p in papers if ledger.get(p["id"], {}).get("key") != abstract_key(p.get("abstract"))]
    today = dt.date.today().isoformat()

    pmids = [p["id"].split(":", 1)[1] for p in todo if p["id"].startswith("PMID:")]
    records = pubmed.fetch_texts(client, pmids, batch=100) if pmids else {}
    for p in todo:
        kind, ident = p["id"].split(":", 1)
        record = records.get(ident) if kind == "PMID" else europepmc.preprint(client, ident)
        ledger[p["id"]] = {
            "status": judge(p, record),
            "key": abstract_key(p.get("abstract")),
            "registry": "PubMed" if kind == "PMID" else "Europe PMC",
            "checked": today,
        }
    live = {p["id"] for p in papers}
    ledger = {k: v for k, v in ledger.items() if k in live}
    write_json(path, ledger)

    counts: dict[str, int] = {"checked_now": len(todo)}
    for entry in ledger.values():
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
    return counts


def audited_ok(paper: dict, ledger: dict) -> bool:
    """True only if this exact abstract text was matched against the registry."""
    entry = ledger.get(paper["id"])
    return bool(entry) and entry["status"] == "verified" and entry["key"] == abstract_key(paper.get("abstract"))
