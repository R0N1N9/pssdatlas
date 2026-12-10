"""FAERS co-prescription & monotherapy sensitivity analysis for olanzapine, quetiapine, and mirtazapine.

Tests whether sexual, sensory (genital hypoaesthesia / anaesthesia), emotional, and
cognitive adverse-event signals for olanzapine, quetiapine, and mirtazapine persist
after removing all FAERS reports that co-list any SSRI, SNRI, 5-alpha-reductase
inhibitor (finasteride, dutasteride), or isotretinoin.

Also fetches anonymized case-level metadata for every olanzapine, quetiapine, and
mirtazapine report coded with GENITAL HYPOAESTHESIA or GENITAL ANAESTHESIA to break
down Primary Suspect (drugcharacterization=1), non-SSRI/SNRI/5ARI, and strict
single-drug monotherapy counts.

Usage:
    python research/faers_sensitivity.py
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
from collections import Counter
from pathlib import Path

BASE = "https://api.fda.gov/drug/event.json"
DRUG_FIELD = "patient.drug.openfda.generic_name"
REACTION_FIELD = "patient.reaction.reactionmeddrapt.exact"
BACKGROUND = f"_exists_:{DRUG_FIELD}"

OUT_DIR = Path(__file__).resolve().parent

EXCLUDED_CLASS_DRUGS = [
    # SSRIs
    "sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram", "fluvoxamine", "vilazodone", "vortioxetine",
    # SNRIs
    "venlafaxine", "desvenlafaxine", "duloxetine", "levomilnacipran", "milnacipran",
    # 5-ARIs & retinoid
    "finasteride", "dutasteride", "isotretinoin",
]

TARGET_DRUGS = [
    ("mirtazapine", "Other antidepressant", False),
    ("olanzapine", "Antipsychotic", False),
    ("quetiapine", "Antipsychotic", False),
    ("risperidone", "Antipsychotic", False),
    ("aripiprazole", "Antipsychotic", False),
    ("metformin", "Comparator", True),
    ("atorvastatin", "Comparator", True),
    ("omeprazole", "Comparator", True),
    ("amoxicillin", "Comparator", True),
]

REACTIONS = [
    "SEXUAL DYSFUNCTION",
    "GENITAL HYPOAESTHESIA",
    "GENITAL ANAESTHESIA",
    "ANORGASMIA",
    "LOSS OF LIBIDO",
    "ERECTILE DYSFUNCTION",
    "EMOTIONAL POVERTY",
    "ANHEDONIA",
    "DEPERSONALISATION/DEREALISATION DISORDER",
    "COGNITIVE DISORDER",
    "INSOMNIA",
]

SENSORY_REACTIONS = ["GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA"]
CASE_AUDIT_DRUGS = ["mirtazapine", "olanzapine", "quetiapine"]


def http_get_json(params: dict, allow_404: bool = False) -> dict | None:
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404 and allow_404:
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
    data = http_get_json({"search": search, "limit": 1}, allow_404=True)
    time.sleep(0.28)
    if not data or "error" in data:
        return 0
    return int(data["meta"]["results"]["total"])


def fetch_cases(search: str, limit: int = 100) -> list[dict]:
    data = http_get_json({"search": search, "limit": limit}, allow_404=True)
    time.sleep(0.28)
    if not data or "results" not in data:
        return []
    return data["results"]


def disproportionality(a: int, drug_total: int, reaction_total: int, n: int) -> dict:
    b = drug_total - a
    c = reaction_total - a
    d = n - a - b - c
    out = {
        "a": a, "b": b, "c": c, "d": d,
        "ror": None, "ror_lo": None, "ror_hi": None, "signal": False,
    }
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


def exclude_clause() -> str:
    inner = " OR ".join(f'{DRUG_FIELD}:"{d}"' for d in EXCLUDED_CLASS_DRUGS)
    return f"NOT ({inner})"


def audit_sensory_cases(drug: str) -> dict:
    rx_clause = "(" + " OR ".join(f'{REACTION_FIELD}:"{r}"' for r in SENSORY_REACTIONS) + ")"
    search = f'{DRUG_FIELD}:"{drug}" AND {rx_clause}'
    total = count(search)
    cases = fetch_cases(search, limit=100)

    excl_set = set(EXCLUDED_CLASS_DRUGS)
    primary_suspect = 0
    no_excl_class = 0
    primary_and_no_excl = 0
    strict_monotherapy = 0
    co_drugs: Counter[str] = Counter()
    sex_counts: Counter[str] = Counter()
    years: Counter[str] = Counter()
    case_summaries = []

    for rec in cases:
        patient = rec.get("patient", {})
        sex_code = str(patient.get("patientsex", ""))
        sex_label = {"1": "male", "2": "female"}.get(sex_code, "unknown")
        sex_counts[sex_label] += 1
        rdate = (rec.get("receivedate") or "")[:4]
        if rdate:
            years[rdate] += 1

        drugs = patient.get("drug", [])
        mapped_generics: set[str] = set()
        target_char: list[str] = []
        for d in drugs:
            gens = [g.lower() for g in (d.get("openfda") or {}).get("generic_name", [])]
            mp = (d.get("medicinalproduct") or "").lower()
            is_target = any(drug in g for g in gens) or drug in mp
            if is_target:
                target_char.append(str(d.get("drugcharacterization", "")))
            for g in gens:
                mapped_generics.add(g)

        is_ps = "1" in target_char
        has_excl = any(any(ex in g for ex in excl_set) for g in mapped_generics)
        # Strict monotherapy: only 1 drug entry on the report (or all entries map to target drug)
        non_target_drugs = [
            d for d in drugs
            if not (any(drug in g.lower() for g in (d.get("openfda") or {}).get("generic_name", []))
                    or drug in (d.get("medicinalproduct") or "").lower())
        ]
        is_mono = len(non_target_drugs) == 0

        if is_ps:
            primary_suspect += 1
        if not has_excl:
            no_excl_class += 1
        if is_ps and not has_excl:
            primary_and_no_excl += 1
        if is_mono:
            strict_monotherapy += 1

        for g in mapped_generics:
            if drug not in g:
                co_drugs[g] += 1

        rx_list = [r.get("reactionmeddrapt", "") for r in patient.get("reaction", [])]
        sensory_hits = [r for r in rx_list if r.upper() in SENSORY_REACTIONS]
        case_summaries.append({
            "safetyreportid": rec.get("safetyreportid", ""),
            "year": rdate,
            "sex": sex_label,
            "target_primary_suspect": is_ps,
            "has_ssri_snri_5ari": has_excl,
            "strict_monotherapy": is_mono,
            "n_drug_entries": len(drugs),
            "sensory_reactions": sensory_hits,
        })

    return {
        "drug": drug,
        "total_matching_reports": total,
        "fetched_reports": len(cases),
        "primary_suspect": primary_suspect,
        "no_ssri_snri_5ari": no_excl_class,
        "primary_suspect_and_no_ssri_snri_5ari": primary_and_no_excl,
        "strict_monotherapy": strict_monotherapy,
        "sex_counts": dict(sex_counts),
        "year_counts": dict(sorted(years.items())),
        "top_co_reported_generics": co_drugs.most_common(10),
        "cases": case_summaries,
    }


def main() -> None:
    excl = exclude_clause()
    clean_bg = f"{BACKGROUND} AND {excl}"

    print("Counting full vs. no-SSRI/SNRI/5ARI background universes...")
    n_full = count(BACKGROUND)
    n_clean = count(clean_bg)
    print(f"  Full FAERS mapped reports: {n_full:,}")
    print(f"  Clean (no SSRI/SNRI/5ARI/isotretinoin) reports: {n_clean:,}")

    rx_totals_full: dict[str, int] = {}
    rx_totals_clean: dict[str, int] = {}
    for rx in REACTIONS:
        rx_clause = f'{REACTION_FIELD}:"{rx}"'
        rx_totals_full[rx] = count(f"{BACKGROUND} AND {rx_clause}")
        rx_totals_clean[rx] = count(f"{clean_bg} AND {rx_clause}")

    rows = []
    for drug, dclass, is_ctrl in TARGET_DRUGS:
        print(f"Analysing {drug}...")
        d_full = count(f'{DRUG_FIELD}:"{drug}"')
        d_clean = count(f'{DRUG_FIELD}:"{drug}" AND {excl}')
        for rx in REACTIONS:
            rx_clause = f'{REACTION_FIELD}:"{rx}"'
            a_full = count(f'{DRUG_FIELD}:"{drug}" AND {rx_clause}')
            a_clean = count(f'{DRUG_FIELD}:"{drug}" AND {rx_clause} AND {excl}')
            s_full = disproportionality(a_full, d_full, rx_totals_full[rx], n_full)
            s_clean = disproportionality(a_clean, d_clean, rx_totals_clean[rx], n_clean)
            rows.append({
                "drug": drug,
                "drug_class": dclass,
                "control": is_ctrl,
                "reaction": rx,
                "full_drug_total": d_full,
                "full_a": s_full["a"],
                "full_ror": s_full["ror"],
                "full_ror_lo": s_full["ror_lo"],
                "full_ror_hi": s_full["ror_hi"],
                "full_signal": s_full["signal"],
                "clean_drug_total": d_clean,
                "clean_a": s_clean["a"],
                "clean_ror": s_clean["ror"],
                "clean_ror_lo": s_clean["ror_lo"],
                "clean_ror_hi": s_clean["ror_hi"],
                "clean_signal": s_clean["signal"],
            })

    print("Auditing individual genital numbness cases for mirtazapine, olanzapine, quetiapine...")
    audits = [audit_sensory_cases(d) for d in CASE_AUDIT_DRUGS]

    # Save CSV
    csv_path = OUT_DIR / "faers_sensitivity.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Save JSON
    json_path = OUT_DIR / "faers_sensitivity.json"
    json_path.write_text(
        json.dumps({
            "date": dt.date.today().isoformat(),
            "n_full": n_full,
            "n_clean": n_clean,
            "excluded_drugs": EXCLUDED_CLASS_DRUGS,
            "rows": rows,
            "sensory_case_audits": audits,
        }, indent=2),
        encoding="utf-8",
    )

    # Save Markdown report
    fmt_ror = lambda r, lo, hi: f"{r:.2f} ({lo:.2f}–{hi:.2f})" if r is not None else "—"
    today = dt.date.today().isoformat()
    md = [
        "# FAERS co-prescription & monotherapy sensitivity analysis",
        "",
        f"Generated on **{today}** via openFDA (`{BASE}`).",
        "",
        "## Design",
        f"- **Full FAERS mapped universe (`n_full`):** `{n_full:,}` reports (`_exists_:patient.drug.openfda.generic_name`).",
        f"- **Confounder-excluded universe (`n_clean`):** `{n_clean:,}` reports after removing every report that co-lists any SSRI, SNRI, 5-alpha-reductase inhibitor, or isotretinoin (`{', '.join(EXCLUDED_CLASS_DRUGS)}`).",
        "- Removing co-reported SSRIs/SNRIs/5-ARIs from **both** the drug numerator and the background denominator tests whether non-SSRI signals are merely inherited from co-prescribed PSSD/PFS drugs.",
        "- **Limitations:** FAERS is spontaneous-reporting data. It does not record whether symptoms persisted after drug discontinuation, cannot measure incidence, and remains subject to indication confounding, notoriety bias, and unrecorded prior (non-co-prescribed) SSRI exposure.",
        "",
        "## 1. Case-level audit: `GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`",
        "",
        "| Drug | Total matching reports | Fetched | Primary Suspect (`char=1`) | No SSRI/SNRI/5ARI on report | Primary Suspect + No SSRI/SNRI/5ARI | Strict single-drug monotherapy | Top co-reported drugs |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]

    for a in audits:
        top_co = ", ".join(f"{k} ({v})" for k, v in a["top_co_reported_generics"][:5]) or "—"
        md.append(
            f"| {a['drug']} | {a['total_matching_reports']} | {a['fetched_reports']} | "
            f"{a['primary_suspect']} | {a['no_ssri_snri_5ari']} | "
            f"{a['primary_suspect_and_no_ssri_snri_5ari']} | {a['strict_monotherapy']} | {top_co} |"
        )

    md.extend([
        "",
        "## 2. Disproportionality before vs. after removing SSRI/SNRI/5-ARI/isotretinoin co-reports",
        "",
        "| Drug | Class | Reaction | Full `a` | Full ROR (95% CI) | Full sig | Clean `a` | Clean ROR (95% CI) | Clean sig |",
        "|---|---|---|---:|---|---|---:|---|---|",
    ])

    for r in rows:
        md.append(
            f"| {r['drug']} | {r['drug_class']} | {r['reaction']} | "
            f"{r['full_a']} | {fmt_ror(r['full_ror'], r['full_ror_lo'], r['full_ror_hi'])} | {r['full_signal']} | "
            f"{r['clean_a']} | {fmt_ror(r['clean_ror'], r['clean_ror_lo'], r['clean_ror_hi'])} | {r['clean_signal']} |"
        )

    md_path = OUT_DIR / "faers_sensitivity.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path}, {json_path}, and {md_path}")


if __name__ == "__main__":
    main()
