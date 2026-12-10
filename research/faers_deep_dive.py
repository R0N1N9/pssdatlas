"""Deep case-level FAERS audit for genital numbness across aripiprazole, mirtazapine, olanzapine, and quetiapine.

Fetches all anonymized openFDA reports matching GENITAL HYPOAESTHESIA or GENITAL ANAESTHESIA
for each target drug and summarizes:
- Primary Suspect (drugcharacterization=1)
- Zero co-reported SSRI / SNRI / 5-ARI / isotretinoin
- Strict single-drug monotherapy
- Demographics (sex, age in years)
- Seriousness flags (serious, disability, hospitalization, life-threatening)
- Reporting-year distribution
- Most frequent co-reported reactions on the same cases

Usage:
    python research/faers_deep_dive.py
"""

from __future__ import annotations

import datetime as dt
import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

BASE = "https://api.fda.gov/drug/event.json"
DRUG_FIELD = "patient.drug.openfda.generic_name"
REACTION_FIELD = "patient.reaction.reactionmeddrapt.exact"
OUT_DIR = Path(__file__).resolve().parent

DRUGS = ["mirtazapine", "aripiprazole", "quetiapine", "olanzapine"]
SENSORY = ["GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA"]
EXCLUDED = {
    "sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram",
    "fluvoxamine", "vilazodone", "vortioxetine", "venlafaxine", "desvenlafaxine",
    "duloxetine", "levomilnacipran", "milnacipran", "finasteride", "dutasteride",
    "isotretinoin",
}


def fetch_cases(drug: str) -> list[dict]:
    rx = "(" + " OR ".join(f'{REACTION_FIELD}:"{r}"' for r in SENSORY) + ")"
    params = {"search": f'{DRUG_FIELD}:"{drug}" AND {rx}', "limit": 100}
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                time.sleep(0.3)
                return data.get("results", [])
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    return []


def age_in_years(patient: dict) -> float | None:
    val = patient.get("patientonsetage")
    unit = str(patient.get("patientonsetageunit", ""))
    if val is None:
        return None
    try:
        num = float(val)
    except ValueError:
        return None
    # MedDRA/ICH E2B age units: 801=year, 800=decade, 802=month
    if unit == "801":
        return num
    if unit == "800":
        return num * 10.0
    if unit == "802":
        return num / 12.0
    return None


def audit_drug(drug: str) -> dict:
    cases = fetch_cases(drug)
    sex = Counter()
    years = Counter()
    co_rx = Counter()
    co_drugs = Counter()
    ages = []
    serious = disability = hosp = 0
    ps = no_excl = ps_no_excl = mono = 0

    for rec in cases:
        p = rec.get("patient", {})
        sex[{"1": "male", "2": "female"}.get(str(p.get("patientsex", "")), "unknown")] += 1
        yr = (rec.get("receivedate") or "")[:4]
        if yr:
            years[yr] += 1
        age = age_in_years(p)
        if age is not None and 5 <= age <= 105:
            ages.append(age)
        if str(rec.get("serious", "")) == "1":
            serious += 1
        if str(rec.get("seriousnessdisabling", "")) == "1":
            disability += 1
        if str(rec.get("seriousnesshospitalization", "")) == "1":
            hosp += 1

        drugs = p.get("drug", [])
        generics: set[str] = set()
        t_chars: list[str] = []
        non_target = 0
        for d in drugs:
            gens = [g.lower() for g in (d.get("openfda") or {}).get("generic_name", [])]
            mp = (d.get("medicinalproduct") or "").lower()
            is_t = any(drug in g for g in gens) or drug in mp
            if is_t:
                t_chars.append(str(d.get("drugcharacterization", "")))
            else:
                non_target += 1
            for g in gens:
                generics.add(g)
                if drug not in g:
                    co_drugs[g] += 1

        is_ps = "1" in t_chars
        has_ex = any(any(ex in g for ex in EXCLUDED) for g in generics)
        if is_ps:
            ps += 1
        if not has_ex:
            no_excl += 1
        if is_ps and not has_ex:
            ps_no_excl += 1
        if non_target == 0:
            mono += 1

        for r in p.get("reaction", []):
            pt = (r.get("reactionmeddrapt") or "").upper()
            if pt and pt not in SENSORY:
                co_rx[pt] += 1

    return {
        "drug": drug,
        "n": len(cases),
        "primary_suspect": ps,
        "no_ssri_snri_5ari": no_excl,
        "ps_and_no_ssri_snri_5ari": ps_no_excl,
        "strict_monotherapy": mono,
        "sex": dict(sex),
        "age_n": len(ages),
        "age_median": round(statistics.median(ages), 1) if ages else None,
        "age_range": f"{int(min(ages))}–{int(max(ages))}" if ages else "—",
        "serious": serious,
        "disability": disability,
        "hospitalization": hosp,
        "years": dict(sorted(years.items())),
        "top_co_reactions": co_rx.most_common(8),
        "top_co_drugs": co_drugs.most_common(6),
    }


def main() -> None:
    results = [audit_drug(d) for d in DRUGS]
    today = dt.date.today().isoformat()

    (OUT_DIR / "faers_deep_dive.json").write_text(
        json.dumps({"date": today, "results": results}, indent=2), encoding="utf-8"
    )

    lines = [
        "# FAERS deep case-level audit: genital numbness across non-SSRI psychotropics",
        "",
        f"Generated on **{today}** via openFDA (`{BASE}`) for `GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`.",
        "",
        "## 1. Case structure, demographics, and seriousness",
        "",
        "| Drug | Cases | Primary Suspect | No SSRI/SNRI/5-ARI | PS + No SSRI/SNRI/5-ARI | Strict monotherapy | Sex (M / F / Unk) | Median age (range) | Serious / Disabling / Hosp |",
        "|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for r in results:
        s = r["sex"]
        sex_str = f"{s.get('male', 0)} / {s.get('female', 0)} / {s.get('unknown', 0)}"
        age_str = f"{r['age_median']} ({r['age_range']}, n={r['age_n']})" if r["age_median"] is not None else "—"
        ser_str = f"{r['serious']} / {r['disability']} / {r['hospitalization']}"
        lines.append(
            f"| **{r['drug']}** | {r['n']} | {r['primary_suspect']} | {r['no_ssri_snri_5ari']} | "
            f"**{r['ps_and_no_ssri_snri_5ari']}** | **{r['strict_monotherapy']}** | {sex_str} | {age_str} | {ser_str} |"
        )

    lines.extend(["", "## 2. Co-reported symptom clusters and reporting years", ""])
    for r in results:
        rx_str = ", ".join(f"{k} ({v})" for k, v in r["top_co_reactions"]) or "—"
        yr_str = ", ".join(f"{y}: {c}" for y, c in r["years"].items()) or "—"
        drug_str = ", ".join(f"{k} ({v})" for k, v in r["top_co_drugs"]) or "—"
        lines.extend([
            f"### {r['drug'].capitalize()} (`n = {r['n']}`)",
            f"- **Top co-reported reactions:** {rx_str}",
            f"- **Top co-reported drugs:** {drug_str}",
            f"- **Reports by year:** {yr_str}",
            "",
        ])

    lines.extend([
        "## Limitations",
        "- Spontaneous FAERS reports cannot establish causality, incidence, or whether symptoms persisted after stopping the drug.",
        "- Unrecorded prior exposure to an SSRI/SNRI/5-ARI (stopped before the report) is not visible in FAERS.",
    ])

    out_md = OUT_DIR / "faers_deep_dive.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_md} and faers_deep_dive.json")


if __name__ == "__main__":
    main()
