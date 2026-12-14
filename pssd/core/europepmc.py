"""Preprints via Europe PMC (medRxiv, bioRxiv, Research Square, PsyArXiv, ...)."""

from __future__ import annotations

import re

from .http import Client

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


def _strip_tags(s: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", s or "").split())


def search_preprints(client: Client, term: str, max_records: int = 500) -> list[dict]:
    out, cursor = [], "*"
    while len(out) < max_records:
        data = client.get_json(BASE, {"query": f"({term}) AND SRC:PPR", "format": "json",
                                      "resultType": "core", "pageSize": 100, "cursorMark": cursor})
        results = data.get("resultList", {}).get("result", [])
        for r in results:
            date = r.get("firstPublicationDate") or str(r.get("pubYear") or "")
            out.append({
                "id": f"PPR:{r['id']}",
                "source": "preprint",
                "title": _strip_tags(r.get("title", "")),
                "abstract": _strip_tags(r.get("abstractText", "")),
                "date": date,
                "year": int(date[:4]) if date[:4].isdigit() else None,
                "journal": (r.get("bookOrReportDetails") or {}).get("publisher", "") or "Preprint",
                "authors": [a.strip() for a in (r.get("authorString") or "").rstrip(".").split(",") if a.strip()],
                "doi": r.get("doi", ""),
                "url": f"https://europepmc.org/article/PPR/{r['id']}",
                "pub_types": ["Preprint"],
                "mesh": [],
            })
        nxt = data.get("nextCursorMark")
        if not results or not nxt or nxt == cursor:
            break
        cursor = nxt
    return out


def by_pmids(client: Client, pmids: list[str], batch: int = 100) -> dict[str, dict]:
    """Europe PMC core records for PubMed IDs, keyed by PMID (raw Europe PMC fields)."""
    out: dict[str, dict] = {}
    for i in range(0, len(pmids), batch):
        chunk = pmids[i:i + batch]
        query = "(" + " OR ".join(f"EXT_ID:{p}" for p in chunk) + ") AND SRC:MED"
        data = client.get_json(BASE, {"query": query, "format": "json", "resultType": "core",
                                      "pageSize": len(chunk) + 5})
        for r in data.get("resultList", {}).get("result", []):
            pid = str(r.get("pmid") or r.get("id") or "")
            if pid:
                out[pid] = r
    return out


def preprint(client: Client, ppr_id: str) -> dict | None:
    """Title and abstract of one Europe PMC preprint (id like 'PPR123456'), or None."""
    data = client.get_json(BASE, {"query": f"EXT_ID:{ppr_id} AND SRC:PPR", "resultType": "core", "format": "json"})
    hits = data.get("resultList", {}).get("result", [])
    if not hits:
        return None
    return {"title": hits[0].get("title", ""), "abstract": _strip_tags(hits[0].get("abstractText", ""))}


def fulltext_xml(client: Client, pmcid: str) -> str:
    """Open-access full text (JATS XML) for a PMC id; empty string if Europe PMC has none."""
    return client.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", ok_statuses=(404,))
