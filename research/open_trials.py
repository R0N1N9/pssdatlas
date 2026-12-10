"""Query ClinicalTrials.gov v2 API for open trials relevant to PSSD Atlas research.

Covers recruiting / not-yet-recruiting studies on:
- Peyronie's disease
- Penile tissue engineering / regeneration
- Small-fibre neuropathy
- Post-drug / post-SSRI / post-finasteride sexual dysfunction
Plus an explicit lookup of NCT03463239 regardless of status.

Usage:
    python research/open_trials.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://clinicaltrials.gov/api/v2/studies"
OUT_DIR = Path(__file__).resolve().parent
OPEN_STATUSES = "RECRUITING,NOT_YET_RECRUITING,ENROLLING_BY_INVITATION"

QUERIES = [
    ("post_drug_sd", '"post-SSRI" OR "post-finasteride" OR "persistent sexual dysfunction" OR "antidepressant-induced sexual dysfunction"'),
    ("peyronie", '"Peyronie\'s disease" OR "Peyronie disease"'),
    ("penile_tissue", '"penile" AND ("tissue engineering" OR "regenerative" OR "stem cell" OR "scaffold" OR "corpus cavernosum" OR "tunica albuginea")'),
    ("small_fiber_neuropathy", '"small fiber neuropathy" OR "small-fiber neuropathy" OR "small fibre neuropathy"'),
]

EXPLICIT_NCTS = ["NCT03463239"]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_open_trials(term: str, max_records: int = 200) -> list[dict]:
    out: list[dict] = []
    token: str | None = None
    while len(out) < max_records:
        params = {
            "query.term": term,
            "filter.overallStatus": OPEN_STATUSES,
            "pageSize": 100,
        }
        if token:
            params["pageToken"] = token
        data = fetch_json(f"{BASE}?{urllib.parse.urlencode(params)}")
        out.extend(data.get("studies", []))
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(0.25)
    return out[:max_records]


def parse_study(study: dict, category: str) -> dict:
    p = study.get("protocolSection", {})
    ident = p.get("identificationModule", {})
    status = p.get("statusModule", {})
    design = p.get("designModule", {})
    elig = p.get("eligibilityModule", {})
    contacts_mod = p.get("contactsLocationsModule", {})
    sponsor_mod = p.get("sponsorCollaboratorsModule", {})
    cond_mod = p.get("conditionsModule", {})
    arms_mod = p.get("armsInterventionsModule", {})
    desc_mod = p.get("descriptionModule", {})

    nct = ident.get("nctId", "")
    central = contacts_mod.get("centralContacts", [])
    overall_officials = contacts_mod.get("overallOfficials", [])
    locations = contacts_mod.get("locations", [])

    contact_parts = []
    for c in central[:2]:
        bits = [c.get("name", ""), c.get("role", ""), c.get("email", ""), c.get("phone", "")]
        contact_parts.append(" / ".join(b for b in bits if b))
    if not contact_parts and overall_officials:
        for o in overall_officials[:2]:
            bits = [o.get("name", ""), o.get("affiliation", ""), o.get("role", "")]
            contact_parts.append(" / ".join(b for b in bits if b))

    countries = sorted({loc.get("country", "") for loc in locations if loc.get("country")})
    interventions = [
        f"{i.get('type', '')}: {i.get('name', '')}".strip(": ")
        for i in arms_mod.get("interventions", [])
    ]

    return {
        "nct_id": nct,
        "categories": [category],
        "status": status.get("overallStatus", ""),
        "title": ident.get("briefTitle") or ident.get("officialTitle", ""),
        "official_title": ident.get("officialTitle", ""),
        "study_type": design.get("studyType", ""),
        "phases": ", ".join(design.get("phases", [])),
        "enrollment": (design.get("enrollmentInfo") or {}).get("count", ""),
        "start_date": (status.get("startDateStruct") or {}).get("date", ""),
        "primary_completion": (status.get("primaryCompletionDateStruct") or {}).get("date", ""),
        "completion_date": (status.get("completionDateStruct") or {}).get("date", ""),
        "last_update_posted": (status.get("lastUpdatePostDateStruct") or {}).get("date", ""),
        "conditions": "; ".join(cond_mod.get("conditions", [])),
        "interventions": "; ".join(interventions),
        "sponsor": (sponsor_mod.get("leadSponsor") or {}).get("name", ""),
        "sex": elig.get("sex", ""),
        "min_age": elig.get("minimumAge", ""),
        "max_age": elig.get("maximumAge", ""),
        "eligibility_criteria": (elig.get("eligibilityCriteria") or "").strip(),
        "contacts": " | ".join(contact_parts),
        "countries": ", ".join(countries),
        "brief_summary": (desc_mod.get("briefSummary") or "").strip(),
        "url": f"https://clinicaltrials.gov/study/{nct}",
    }


def main() -> None:
    pool: dict[str, dict] = {}
    counts: dict[str, int] = {}

    for cat, query in QUERIES:
        studies = search_open_trials(query)
        counts[cat] = len(studies)
        for s in studies:
            parsed = parse_study(s, cat)
            nct = parsed["nct_id"]
            if nct in pool:
                if cat not in pool[nct]["categories"]:
                    pool[nct]["categories"].append(cat)
            else:
                pool[nct] = parsed

    for nct in EXPLICIT_NCTS:
        study = fetch_json(f"{BASE}/{nct}")
        parsed = parse_study(study, "explicit_lookup")
        if nct in pool:
            if "explicit_lookup" not in pool[nct]["categories"]:
                pool[nct]["categories"].append("explicit_lookup")
        else:
            pool[nct] = parsed

    rows = sorted(pool.values(), key=lambda r: (",".join(r["categories"]), r["status"], r["nct_id"]))
    for r in rows:
        r["categories"] = "; ".join(r["categories"])

    csv_path = OUT_DIR / "open_trials.csv"
    fieldnames = [
        "nct_id", "categories", "status", "title", "study_type", "phases",
        "enrollment", "start_date", "primary_completion", "completion_date",
        "last_update_posted", "conditions", "interventions", "sponsor",
        "sex", "min_age", "max_age", "countries", "contacts", "url",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fieldnames})

    today = dt.date.today().isoformat()
    md_lines = [
        "# Open clinical trials across target areas",
        "",
        f"Queried ClinicalTrials.gov v2 API (`{BASE}`) on **{today}**.",
        f"Open statuses included: `{OPEN_STATUSES}` (plus explicit lookup for `NCT03463239`).",
        "",
        "## Query hit counts",
        "",
        "| Category | Open trials returned |",
        "|---|---:|",
    ]
    for cat, n in counts.items():
        md_lines.append(f"| `{cat}` | {n} |")
    md_lines.extend([
        f"| **Unique trials total (incl. explicit lookup)** | **{len(rows)}** |",
        "",
        "## Explicit lookup: NCT03463239",
        "",
    ])

    for r in rows:
        if r["nct_id"] == "NCT03463239":
            md_lines.extend([
                f"- **Title:** {r['title']}",
                f"- **Status:** {r['status']} (last updated {r['last_update_posted']})",
                f"- **Sponsor:** {r['sponsor']}",
                f"- **Study type / phases / enrollment:** {r['study_type']} / {r['phases'] or 'NA'} / {r['enrollment']}",
                f"- **Dates:** Start `{r['start_date']}` | Primary completion `{r['primary_completion']}` | Completion `{r['completion_date']}`",
                f"- **Conditions:** {r['conditions']}",
                f"- **Interventions:** {r['interventions']}",
                f"- **Countries:** {r['countries'] or 'Not listed'}",
                f"- **Contacts:** {r['contacts'] or 'None listed in API record'}",
                f"- **Eligibility (Sex / Age):** {r['sex']} / {r['min_age']} to {r['max_age']}",
                f"- **URL:** {r['url']}",
                "",
                "**Eligibility criteria:**",
                "",
                "```text",
                r["eligibility_criteria"][:3000],
                "```",
                "",
            ])

    md_lines.extend([
        "## Open trials summary table",
        "",
        "| NCT ID | Category | Status | Title | Sponsor | Start / Completion | Interventions | Countries |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for r in rows:
        title_clean = r["title"].replace("|", "/")
        interv_clean = r["interventions"][:120].replace("|", "/")
        md_lines.append(
            f"| [{r['nct_id']}]({r['url']}) | {r['categories']} | {r['status']} | "
            f"{title_clean} | {r['sponsor'].replace('|', '/')} | "
            f"{r['start_date']} -> {r['completion_date']} | {interv_clean} | {r['countries']} |"
        )

    md_path = OUT_DIR / "open_trials.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} trials to {csv_path} and {md_path}")


if __name__ == "__main__":
    main()
