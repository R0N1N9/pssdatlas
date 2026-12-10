"""Check and verify citations in research/proposal.md against PubMed and Europe PMC full texts.

Extracts all PMIDs referenced in research/proposal.md, queries Europe PMC for
metadata, PMCID, open-access status, and full-text XML where available, and
writes a structured verification report to research/fulltext_verification.md.

Usage:
    python research/verify_proposal.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROPOSAL = ROOT / "proposal.md"
OUT_MD = ROOT / "fulltext_verification.md"
OUT_JSON = ROOT / "fulltext_verification.json"

EPMC_SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EPMC_FULLTEXT = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
PUBMED_EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}")


def extract_pmids(text: str) -> list[str]:
    seen: list[str] = []
    for m in re.findall(r"PMID\s+(\d{7,9})", text):
        if m not in seen:
            seen.append(m)
    return seen


def fetch_epmc_meta(pmid: str) -> dict | None:
    params = urllib.parse.urlencode({
        "query": f"EXT_ID:{pmid} AND SRC:MED",
        "format": "json",
        "resultType": "core",
    })
    data = json.loads(http_get(f"{EPMC_SEARCH}?{params}").decode("utf-8"))
    results = data.get("resultList", {}).get("result", [])
    return results[0] if results else None


def fetch_pubmed_abstract(pmid: str) -> dict:
    params = urllib.parse.urlencode({"db": "pubmed", "id": pmid, "retmode": "xml"})
    xml_bytes = http_get(f"{PUBMED_EFETCH}?{params}")
    root = ET.fromstring(xml_bytes)
    art = root.find(".//PubmedArticle")
    if art is None:
        return {}
    title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
    abstract = " ".join(" ".join(a.itertext()) for a in art.iter("AbstractText"))
    journal = art.findtext(".//Journal/ISOAbbreviation") or art.findtext(".//Journal/Title") or ""
    year = art.findtext(".//JournalIssue/PubDate/Year") or (art.findtext(".//JournalIssue/PubDate/MedlineDate") or "")[:4]
    doi = ""
    for aid in art.findall(".//ArticleId"):
        if aid.attrib.get("IdType") == "doi":
            doi = aid.text or ""
    return {"title": title, "abstract": abstract, "journal": journal, "year": year, "doi": doi}


def parse_fulltext_sections(xml_bytes: bytes) -> dict[str, str]:
    root = ET.fromstring(xml_bytes)
    sections: dict[str, list[str]] = {}
    for sec in root.findall(".//body//sec"):
        title_el = sec.find("title")
        heading = "".join(title_el.itertext()).strip() if title_el is not None else "Body"
        sec_type = sec.attrib.get("sec-type", "").lower()
        key = heading
        if any(k in (heading.lower() + " " + sec_type) for k in ("method", "material", "patient", "subject", "participant", "design")):
            key = f"[METHODS] {heading}"
        elif any(k in (heading.lower() + " " + sec_type) for k in ("result", "finding")):
            key = f"[RESULTS] {heading}"
        elif any(k in (heading.lower() + " " + sec_type) for k in ("discuss", "limit", "conclus")):
            key = f"[DISCUSSION] {heading}"
        else:
            continue
        paras = [" ".join("".join(p.itertext()).split()) for p in sec.findall("./p")]
        if paras:
            sections.setdefault(key, []).extend(paras)
    return {k: "\n\n".join(v) for k, v in sections.items()}


def main() -> None:
    text = PROPOSAL.read_text(encoding="utf-8")
    pmids = extract_pmids(text)
    records = []

    for pmid in pmids:
        print(f"Checking PMID {pmid}...")
        meta = fetch_epmc_meta(pmid)
        pm = fetch_pubmed_abstract(pmid)
        pmcid = (meta or {}).get("pmcid", "")
        is_oa = (meta or {}).get("isOpenAccess", "N")
        title = (meta or {}).get("title") or pm.get("title", "")
        journal = (meta or {}).get("journalInfo", {}).get("journal", {}).get("medlineAbbreviation") or pm.get("journal", "")
        year = str((meta or {}).get("pubYear") or pm.get("year", ""))
        doi = (meta or {}).get("doi") or pm.get("doi", "")
        abstract = (meta or {}).get("abstractText") or pm.get("abstract", "")
        abstract = re.sub(r"<[^>]+>", " ", abstract)
        abstract = " ".join(abstract.split())

        fulltext_status = "abstract_only"
        sections: dict[str, str] = {}
        if pmcid:
            try:
                ft_xml = http_get(EPMC_FULLTEXT.format(pmcid=pmcid))
                sections = parse_fulltext_sections(ft_xml)
                if sections:
                    fulltext_status = "fulltext_oa_verified_xml"
                else:
                    fulltext_status = "pmcid_xml_no_body_sections"
            except Exception as exc:
                fulltext_status = f"pmcid_present_fetch_error ({exc})"

        records.append({
            "pmid": pmid,
            "pmcid": pmcid,
            "is_open_access": is_oa,
            "fulltext_status": fulltext_status,
            "year": year,
            "journal": journal,
            "doi": doi,
            "title": title,
            "abstract": abstract,
            "sections": sections,
        })
        time.sleep(0.35)

    OUT_JSON.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    today = dt.date.today().isoformat()
    oa_count = sum(1 for r in records if r["fulltext_status"] == "fulltext_oa_verified_xml")
    lines = [
        "# Proposal full-text availability and citation audit",
        "",
        f"Generated on **{today}** via Europe PMC + PubMed E-utilities for all **{len(records)} PMIDs** cited in `research/proposal.md`.",
        f"- Open-access full-text XML retrieved & parsed: **{oa_count} / {len(records)}**",
        f"- Abstract-only (paywalled or no Europe PMC full-text XML): **{len(records) - oa_count} / {len(records)}**",
        "",
        "## Summary table",
        "",
        "| PMID | Year | Journal | PMCID | Open Access | Full-text status | Title |",
        "|---|---:|---|---|---|---|---|",
    ]
    for r in records:
        pmcid_link = f"[{r['pmcid']}](https://europepmc.org/article/PMC/{r['pmcid'].replace('PMC', '')})" if r["pmcid"] else "—"
        lines.append(
            f"| [{r['pmid']}](https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/) | {r['year']} | {r['journal']} | "
            f"{pmcid_link} | {r['is_open_access']} | `{r['fulltext_status']}` | {r['title'].replace('|', '/')} |"
        )

    lines.append("")
    lines.append("## Per-paper details (abstract + extracted full-text methods/results)")
    lines.append("")

    for r in records:
        lines.extend([
            f"### PMID {r['pmid']} ({r['year']}, {r['journal']})",
            f"- **Title:** {r['title']}",
            f"- **DOI:** {r['doi'] or '—'} | **PMCID:** {r['pmcid'] or '—'} | **Status:** `{r['fulltext_status']}`",
            "",
            f"**Abstract:** {r['abstract'] or 'No abstract returned.'}",
            "",
        ])
        if r["sections"]:
            for heading, body in r["sections"].items():
                snippet = body[:1800] + ("..." if len(body) > 1800 else "")
                lines.extend([f"#### {heading}", "", snippet, ""])

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} and {OUT_JSON} ({oa_count}/{len(records)} with OA full-text XML)")


if __name__ == "__main__":
    main()
