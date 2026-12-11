"""Build a unified, machine-readable JSON data bundle for pssdsim (and external simulators).

Consolidates all verified quantitative parameters from pssd-atlas into a single
versioned JSON file (research/pssdsim_data_bundle.json):
  1. Drug receptor binding affinities (ChEMBL median pKi) across SSRIs, non-SSRI focus drugs,
     and comparators from data/targets.json.
  2. Target neural expression (GTEx Hypothalamus / Nucleus Accumbens / Spinal Cord TPM) and
     Open Targets small-molecule tractability / marketed drugs.
  3. Clean-universe FAERS disproportionality (ROR + 95% CI) and case-level Primary Suspect /
     monotherapy counts from research/faers_publication.json, faers_deep_dive.json, and
     faers_stratified.json.
  4. AlphaGenome variant regulatory LFCs (including rs3813929 empirical percentile) and
     SRD5A2 H3K27me3 neural promoter coordinates.
  5. CellGemma negative-control-free candidate gene hits.

Usage:
    python research/build_pssdsim_bundle.py
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESEARCH = ROOT / "research"
OUT = RESEARCH / "pssdsim_data_bundle.json"


def load_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def main() -> None:
    targets_raw = load_json(DATA / "targets.json", {})
    faers_pub = load_json(RESEARCH / "faers_publication.json", {})
    faers_deep = load_json(RESEARCH / "faers_deep_dive.json", {})
    faers_strat = load_json(RESEARCH / "faers_stratified.json", {})

    # 1. Drug binding matrix (subset to key psychotropics + comparators)
    focus_drugs = [
        "olanzapine", "quetiapine", "mirtazapine", "aripiprazole", "risperidone",
        "paroxetine", "sertraline", "fluoxetine", "citalopram", "escitalopram",
        "venlafaxine", "bupropion", "finasteride", "isotretinoin",
    ]
    binding = targets_raw.get("binding", {})
    drug_binding = {d: binding[d] for d in focus_drugs if d in binding}

    # 2. Target dossiers (expression + marketed drugs)
    target_dossiers = {
        t["symbol"]: {
            "hypothesis": t.get("hypothesis", ""),
            "name": t.get("name", ""),
            "expression_tpm": t.get("expression_tpm", {}),
            "n_marketed_drugs": len(t.get("marketed_drugs", [])),
            "marketed_drugs": t.get("marketed_drugs", [])[:15],
        }
        for t in targets_raw.get("targets", [])
    }

    # 3. FAERS clean-universe composite genital numbness + temporal + stratified
    faers_clean_numbness = {
        r["drug"]: {
            "group": r["group"],
            "drug_total_clean": r["drug_total_clean"],
            "cases_a": r["a"],
            "ror": r["ror"],
            "ror_lo": r["ror_lo"],
            "ror_hi": r["ror_hi"],
            "signal": r["signal"],
        }
        for r in faers_pub.get("main_rows", [])
        if r.get("endpoint") == "GENITAL NUMBNESS (composite)"
    }

    # 4. AlphaGenome & CellGemma structured priors
    alphagenome_priors = {
        "rs3813929_htr2c": {
            "gene": "HTR2C",
            "hg38": "chrX:114584047 C>T",
            "median_lfc_neural": 0.0538,
            "empirical_rank": 2,
            "empirical_total_variants": 31,
            "empirical_percentile": 96.7,
            "median_control_abs_lfc": 0.0042,
        },
        "srd5a2_neural_chromatin": {
            "gene": "SRD5A2",
            "tss_hg38": "chr2:31581000",
            "dominant_mark": "H3K27me3",
            "brain_signal_peak": 1906.0,
            "spinal_cord_signal_peak": 1694.0,
            "tibial_nerve_distal_dnase_hg38": "chr2:31558500",
        },
    }

    cellgemma_control_free_leads = {
        "human_hypothalamus_nac_neuron": [
            {"gene": "DPYSL2", "direction": "+", "focus_hits": ["mirtazapine", "olanzapine"], "ssri_hits": ["fluoxetine", "sertraline"]},
            {"gene": "ARID4B", "direction": "-", "focus_hits": ["aripiprazole", "quetiapine"], "ssri_hits": ["fluoxetine", "sertraline"]},
            {"gene": "SLC2A1", "direction": "+", "focus_hits": ["mirtazapine", "quetiapine"], "ssri_hits": ["fluoxetine", "sertraline"]},
            {"gene": "MAP1A", "direction": "+", "focus_hits": ["aripiprazole", "olanzapine"], "ssri_hits": ["fluoxetine", "paroxetine"]},
        ],
        "human_drg_sensory_neuron": [
            {"gene": "WDR1", "direction": "-", "focus_hits": ["olanzapine", "quetiapine"], "ssri_hits": ["fluoxetine", "paroxetine", "sertraline"]},
            {"gene": "SF3B4", "direction": "-", "focus_hits": ["aripiprazole", "olanzapine", "quetiapine"], "ssri_hits": ["fluoxetine", "sertraline"]},
            {"gene": "SAPCD2", "direction": "+", "focus_hits": ["aripiprazole", "olanzapine", "quetiapine"], "ssri_hits": ["fluoxetine", "paroxetine", "sertraline"]},
            {"gene": "CGNL1", "direction": "+", "focus_hits": ["mirtazapine", "quetiapine"], "ssri_hits": ["fluoxetine", "paroxetine", "sertraline"]},
            {"gene": "PLEKHH2", "direction": "-", "focus_hits": ["aripiprazole", "mirtazapine", "olanzapine"], "ssri_hits": ["fluoxetine", "paroxetine"]},
            {"gene": "BMERB1", "direction": "-", "focus_hits": ["aripiprazole", "quetiapine"], "ssri_hits": ["fluoxetine", "paroxetine", "sertraline"]},
        ],
    }

    bundle = {
        "schema_version": "1.0.0",
        "generated": dt.date.today().isoformat(),
        "source_repo": "https://github.com/R0N1N9/pssdatlas",
        "note": "Empirical research priors for downstream modeling (e.g., pssdsim). Not medical advice.",
        "drug_binding_pki": drug_binding,
        "target_dossiers": target_dossiers,
        "faers_clean_genital_numbness": faers_clean_numbness,
        "faers_temporal_split": faers_pub.get("temporal_rows", []),
        "faers_case_audits": faers_deep.get("results", []),
        "faers_stratified": faers_strat.get("rows", []),
        "alphagenome_priors": alphagenome_priors,
        "cellgemma_control_free_leads": cellgemma_control_free_leads,
    }

    OUT.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(drug_binding)} drugs, {len(target_dossiers)} target dossiers)")


if __name__ == "__main__":
    main()
