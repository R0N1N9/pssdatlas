"""Summarize cross-class FAERS signals and ChEMBL target overlap from existing data/.

Reads data/faers.csv and data/targets.json (no extra network calls required for the
committed snapshot) and optionally checks openFDA for any MedDRA terms matching
'POST-SSRI' or 'POST SSRI'. Writes research/cross_class_summary.md.

Usage:
    python research/cross_class_analysis.py
"""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAERS_CSV = ROOT / "data" / "faers.csv"
TARGETS_JSON = ROOT / "data" / "targets.json"
OUT_MD = ROOT / "research" / "cross_class_summary.md"

FOCUS_DRUGS = [
    "olanzapine", "quetiapine", "mirtazapine",
    "sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram", "venlafaxine",
    "finasteride", "isotretinoin",
    "metformin", "atorvastatin", "omeprazole", "amoxicillin",
]

FOCUS_REACTIONS = [
    "ANY SEXUAL DYSFUNCTION (composite)",
    "SEXUAL DYSFUNCTION",
    "GENITAL HYPOAESTHESIA",
    "GENITAL ANAESTHESIA",
    "ANORGASMIA",
    "LOSS OF LIBIDO",
    "ERECTILE DYSFUNCTION",
    "ANHEDONIA",
    "EMOTIONAL POVERTY",
    "DEPERSONALISATION/DEREALISATION DISORDER",
    "COGNITIVE DISORDER",
    "INSOMNIA",
]

AP_MIRT = ["olanzapine", "quetiapine", "mirtazapine"]
SSRIS = ["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram"]


def probe_openfda_post_ssri_terms() -> list[tuple[str, int]]:
    """Check whether MedDRA PT terms containing 'POST-SSRI' or 'POST SSRI' exist in openFDA."""
    url = (
        "https://api.fda.gov/drug/event.json?"
        + urllib.parse.urlencode({"count": "patient.reaction.reactionmeddrapt.exact", "limit": 1000})
    )
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        terms = [
            (row["term"], row["count"])
            for row in data.get("results", [])
            if any(k in row["term"].upper() for k in ("POST-SSRI", "POST SSRI", "PSSD", "PERSISTENT SEXUAL"))
        ]
        return terms
    except Exception:
        return []


def probe_specific_pt(term: str) -> int | None:
    url = (
        "https://api.fda.gov/drug/event.json?"
        + urllib.parse.urlencode({"search": f'patient.reaction.reactionmeddrapt.exact:"{term}"', "limit": 1})
    )
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["meta"]["results"]["total"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        return None
    except Exception:
        return None


def main() -> None:
    with FAERS_CSV.open("r", encoding="utf-8") as f:
        faers_rows = list(csv.DictReader(f))

    targets_data = json.loads(TARGETS_JSON.read_text(encoding="utf-8"))
    binding = targets_data.get("binding", {})

    # 1. Cross-class FAERS summary
    by_key = {(r["drug"], r["reaction"]): r for r in faers_rows}

    lines = [
        "# Cross-class FAERS & ChEMBL target synthesis (olanzapine, quetiapine, mirtazapine vs. SSRIs)",
        "",
        "Derived from `data/faers.csv` and `data/targets.json` (snapshot 2026-11-18), plus openFDA MedDRA term check.",
        "",
        "## 1. openFDA MedDRA term check for post-SSRI / persistent sexual terms",
        "",
    ]

    candidate_pts = [
        "POST-SSRI SEXUAL DYSFUNCTION",
        "POST SSRI SEXUAL DYSFUNCTION",
        "PERSISTENT SEXUAL DYSFUNCTION",
        "POST-FINASTERIDE SYNDROME",
        "GENITAL HYPOAESTHESIA",
        "GENITAL ANAESTHESIA",
    ]
    for pt in candidate_pts:
        cnt = probe_specific_pt(pt)
        lines.append(f"- `{pt}`: **{cnt if cnt is not None else 'query error'}** total FAERS reports")

    lines.extend([
        "",
        "## 2. FAERS disproportionality: olanzapine, quetiapine, mirtazapine vs. SSRIs & controls",
        "",
        "| Drug | Class | Reaction | Cases (`a`) | ROR (95% CI) | Signal? |",
        "|---|---|---|---:|---|---|",
    ])

    for drug in FOCUS_DRUGS:
        for rx in FOCUS_REACTIONS:
            r = by_key.get((drug, rx))
            if not r:
                continue
            if r["ror"]:
                ror_str = f"{float(r['ror']):.2f} ({float(r['ror_lo']):.2f}–{float(r['ror_hi']):.2f})"
            else:
                ror_str = "—"
            lines.append(f"| {drug} | {r['drug_class']} | {rx} | {r['a']} | {ror_str} | {r['signal']} |")

    # 3. ChEMBL target binding overlap
    lines.extend([
        "",
        "## 3. ChEMBL target overlap (`pKi >= 6.0`, i.e., Ki <= 1 µM)",
        "",
        "Proteins bound at `pKi >= 6.0` by **at least 2 of {olanzapine, quetiapine, mirtazapine}** AND **at least 1 SSRI**:",
        "",
        "| Gene | Olanzapine pKi | Quetiapine pKi | Mirtazapine pKi | SSRIs with pKi >= 6.0 (pKi) |",
        "|---|---:|---:|---:|---|",
    ])

    all_genes = sorted({g for d in (AP_MIRT + SSRIS) for g in binding.get(d, {})})
    shared_cross = []
    ap_mirt_only = []
    for g in all_genes:
        ap_hits = {d: binding.get(d, {}).get(g, {}).get("pki") for d in AP_MIRT}
        ssri_hits = {d: binding.get(d, {}).get(g, {}).get("pki") for d in SSRIS}
        ap_strong = [d for d, v in ap_hits.items() if v is not None and v >= 6.0]
        ssri_strong = [(d, v) for d, v in ssri_hits.items() if v is not None and v >= 6.0]
        if len(ap_strong) >= 2 and ssri_strong:
            shared_cross.append((g, ap_hits, ssri_strong))
        elif len(ap_strong) == 3:
            ap_mirt_only.append((g, ap_hits))

    for g, ap_hits, ssri_strong in shared_cross:
        ssri_txt = ", ".join(f"{d} ({v:.2f})" for d, v in ssri_strong)
        fmt = lambda v: f"{v:.2f}" if v is not None else "—"
        lines.append(
            f"| `{g}` | {fmt(ap_hits['olanzapine'])} | {fmt(ap_hits['quetiapine'])} | {fmt(ap_hits['mirtazapine'])} | {ssri_txt} |"
        )

    lines.extend([
        "",
        "Proteins bound at `pKi >= 6.0` by **all three of {olanzapine, quetiapine, mirtazapine}** (even if not SSRIs):",
        "",
        "| Gene | Olanzapine pKi | Quetiapine pKi | Mirtazapine pKi |",
        "|---|---:|---:|---:|",
    ])
    for g, ap_hits in ap_mirt_only:
        lines.append(
            f"| `{g}` | {ap_hits['olanzapine']:.2f} | {ap_hits['quetiapine']:.2f} | {ap_hits['mirtazapine']:.2f} |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} ({len(shared_cross)} cross-class targets, {len(ap_mirt_only)} AP+mirtazapine-shared targets)")


if __name__ == "__main__":
    main()
