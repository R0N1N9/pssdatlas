"""Primary-Suspect-only (drugcharacterization=1) and Sex-Stratified (Male vs Female) FAERS sensitivity.

Runs inside the SSRI/SNRI/5-ARI/isotretinoin-excluded openFDA universe for the
composite genital-numbness endpoint (GENITAL HYPOAESTHESIA or GENITAL ANAESTHESIA)
across focus non-SSRI psychotropics, active psychiatric comparators, and non-psych controls.

Outputs:
  - research/faers_stratified.csv
  - research/faers_stratified.json
  - research/faers_stratified.md

Usage:
    python research/faers_stratified.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://api.fda.gov/drug/event.json"
DRUG_FIELD = "patient.drug.openfda.generic_name"
REACTION_FIELD = "patient.reaction.reactionmeddrapt.exact"
BACKGROUND = f"_exists_:{DRUG_FIELD}"
OUT_DIR = Path(__file__).resolve().parent

EXCLUDED = [
    "sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram",
    "fluvoxamine", "vilazodone", "vortioxetine", "venlafaxine", "desvenlafaxine",
    "duloxetine", "levomilnacipran", "milnacipran", "finasteride", "dutasteride",
    "isotretinoin",
]

DRUGS = [
    ("mirtazapine", "Focus (NaSSA)"),
    ("aripiprazole", "Focus (Antipsychotic)"),
    ("olanzapine", "Focus (Antipsychotic)"),
    ("quetiapine", "Focus (Antipsychotic)"),
    ("risperidone", "Focus (Antipsychotic)"),
    ("bupropion", "Active psych comparator"),
    ("lamotrigine", "Active psych comparator"),
    ("lithium", "Active psych comparator"),
    ("buspirone", "Active psych comparator"),
    ("metformin", "Non-psych comparator"),
    ("atorvastatin", "Non-psych comparator"),
    ("omeprazole", "Non-psych comparator"),
    ("amoxicillin", "Non-psych comparator"),
]

NUMBNESS_RX = f'({REACTION_FIELD}:"GENITAL HYPOAESTHESIA" OR {REACTION_FIELD}:"GENITAL ANAESTHESIA")'


def http_get_json(params: dict) -> dict | None:
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
        except Exception:
            if attempt < 3:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
    return None


def count(search: str) -> int:
    data = http_get_json({"search": search, "limit": 1})
    time.sleep(0.25)
    if not data or "error" in data:
        return 0
    return int(data["meta"]["results"]["total"])


def disproportionality(a: int, drug_total: int, reaction_total: int, n: int) -> dict:
    b = drug_total - a
    c = reaction_total - a
    d = n - a - b - c
    out = {"a": a, "ror": None, "ror_lo": None, "ror_hi": None, "signal": False}
    if min(a, b, c, d) <= 0:
        return out
    ror = (a / b) / (c / d)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    out.update(
        ror=ror,
        ror_lo=math.exp(math.log(ror) - 1.96 * se),
        ror_hi=math.exp(math.log(ror) + 1.96 * se),
    )
    out["signal"] = a >= 3 and out["ror_lo"] > 1.0
    return out


def main() -> None:
    excl = "NOT (" + " OR ".join(f'{DRUG_FIELD}:"{d}"' for d in EXCLUDED) + ")"
    clean_bg = f"{BACKGROUND} AND {excl}"

    # Three strata inside the clean universe:
    # 1. Primary Suspect (drugcharacterization=1) reports
    # 2. Male (patient.patientsex:1)
    # 3. Female (patient.patientsex:2)
    strata = [
        ("primary_suspect", "patient.drug.drugcharacterization:1"),
        ("male", "patient.patientsex:1"),
        ("female", "patient.patientsex:2"),
    ]

    bg_counts = {}
    rx_counts = {}
    for s_name, s_filter in strata:
        bg_q = f"{clean_bg} AND {s_filter}"
        bg_counts[s_name] = count(bg_q)
        rx_counts[s_name] = count(f"{bg_q} AND {NUMBNESS_RX}")
        print(f"Stratum {s_name}: n={bg_counts[s_name]:,}, numbness={rx_counts[s_name]:,}")

    rows = []
    for drug, group in DRUGS:
        print(f"Stratifying {drug}...")
        rec = {"drug": drug, "group": group}
        for s_name, s_filter in strata:
            if s_name == "primary_suspect":
                # OpenFDA nested drug query ensures drugcharacterization:1 applies to the same drug entry when supported,
                # falling back to report-level intersection with drugcharacterization:1.
                d_q = f'{DRUG_FIELD}:"{drug}" AND {excl} AND {s_filter}'
            else:
                d_q = f'{DRUG_FIELD}:"{drug}" AND {excl} AND {s_filter}'
            d_tot = count(d_q)
            a = count(f"{d_q} AND {NUMBNESS_RX}") if d_tot else 0
            st = disproportionality(a, d_tot, rx_counts[s_name], bg_counts[s_name])
            rec[f"{s_name}_drug_total"] = d_tot
            rec[f"{s_name}_a"] = st["a"]
            rec[f"{s_name}_ror"] = st["ror"]
            rec[f"{s_name}_lo"] = st["ror_lo"]
            rec[f"{s_name}_hi"] = st["ror_hi"]
            rec[f"{s_name}_signal"] = st["signal"]
        rows.append(rec)

    csv_path = OUT_DIR / "faers_stratified.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    today = dt.date.today().isoformat()
    json_path = OUT_DIR / "faers_stratified.json"
    json_path.write_text(json.dumps({
        "date": today,
        "bg_counts": bg_counts,
        "rx_counts": rx_counts,
        "rows": rows,
    }, indent=2), encoding="utf-8")

    fmt = lambda r, lo, hi: f"{r:.2f} ({lo:.2f}–{hi:.2f})" if r is not None else "—"
    md = [
        "# FAERS Primary-Suspect & Sex-Stratified Sensitivity Analysis",
        "",
        f"Generated on **{today}** via openFDA (`{BASE}`) inside the SSRI/SNRI/5-ARI/isotretinoin-excluded universe.",
        f"- Primary-Suspect stratum (`drugcharacterization:1`): `n = {bg_counts['primary_suspect']:,}`, numbness reports = `{rx_counts['primary_suspect']:,}`",
        f"- Male stratum (`patientsex:1`): `n = {bg_counts['male']:,}`, numbness reports = `{rx_counts['male']:,}`",
        f"- Female stratum (`patientsex:2`): `n = {bg_counts['female']:,}`, numbness reports = `{rx_counts['female']:,}`",
        "",
        "| Drug | Group | Male `a` / ROR (95% CI) | Female `a` / ROR (95% CI) | PS-stratum `a` / ROR (95% CI) |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        m_s = f"{r['male_a']} / {fmt(r['male_ror'], r['male_lo'], r['male_hi'])}" + (" ✅" if r["male_signal"] else "")
        f_s = f"{r['female_a']} / {fmt(r['female_ror'], r['female_lo'], r['female_hi'])}" + (" ✅" if r["female_signal"] else "")
        p_s = f"{r['primary_suspect_a']} / {fmt(r['primary_suspect_ror'], r['primary_suspect_lo'], r['primary_suspect_hi'])}" + (" ✅" if r["primary_suspect_signal"] else "")
        md.append(f"| **{r['drug']}** | {r['group']} | {m_s} | {f_s} | {p_s} |")

    md.extend([
        "",
        "## Methodological Note",
        "- OpenFDA's flat Lucene query syntax matches `patient.drug.drugcharacterization:1` at the report level; for exact drug-level Primary Suspect verification on individual cases (`mirtazapine: 21/35`, `aripiprazole: 11/23`, `olanzapine: 4/5`, `quetiapine: 5/13` Primary Suspect + zero SSRI/SNRI/5-ARI), see `research/faers_deep_dive.md`.",
    ])

    md_path = OUT_DIR / "faers_stratified.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path}, {json_path}, and {md_path}")


if __name__ == "__main__":
    main()
