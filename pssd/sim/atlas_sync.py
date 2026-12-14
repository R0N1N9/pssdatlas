"""Build and load the simulator's snapshot of Atlas data.

The simulator used to fetch these files from the R0N1N9/pssdatlas repo on GitHub.
It now lives in that repository, so it reads them from disk:
  - data/targets.json (ChEMBL pKi receptor binding + Open Targets druggability & GTEx TPM)
  - research/faers_sensitivity.json (co-prescription-cleaned FDA FAERS RORs)
  - research/cellgemma_summary.md (CellGemma cross-class virtual perturbation hits)
  - analysis/results/persistence_genes.csv (Melcangi/Giatti rat washout persistence genes)
  - research/pssdsim_data_bundle.json (FAERS stratified / temporal split / case audits)

The result is stored at data/sim/atlas_snapshot.json so a build is reproducible, and
is rebuilt with `python -m pssd.sim sync-atlas` (the weekly workflow does this).
"""

from __future__ import annotations

import csv
import io
import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_PATH = REPO_ROOT / "data" / "sim" / "atlas_snapshot.json"
DEFAULT_ATLAS_REPO = "R0N1N9/pssdatlas"


def _read(root: Path, path: str) -> str:
    return (root / path).read_text(encoding="utf-8")


def _head_sha(root: Path) -> str:
    sha = os.environ.get("GITHUB_SHA", "")
    if sha:
        return sha
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "local"


def _parse_cellgemma_neg_control_free(md_text: str) -> List[Dict[str, Any]]:
    """Extract negative-control-free cross-class perturbation hits from cellgemma_summary.md."""
    hits: List[Dict[str, Any]] = []
    current_context = ""
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("### Context:"):
            current_context = s.split("`")[1] if "`" in s else s
            continue
        if not s.startswith("|") or s.startswith("| Direction") or s.startswith("|---"):
            continue
        parts = [p.strip() for p in s.strip("|").split("|")]
        if len(parts) < 5:
            continue
        direction, gene_col, focus_col, ssri_col, neg_col = parts[:5]
        # Negative-control-free rows have em-dash "—" or "-"
        if neg_col not in ("—", "-", ""):
            continue
        gene = gene_col.strip("`")
        dir_clean = direction.strip("`")
        focus_drugs = [d.strip() for d in focus_col.split(",") if d.strip() and d.strip() != "—"]
        ssri_drugs = [d.strip() for d in ssri_col.split(",") if d.strip() and d.strip() != "—"]
        hits.append({
            "context": current_context,
            "direction": dir_clean,
            "gene": gene,
            "focus_non_ssri_drugs": focus_drugs,
            "ssri_drugs": ssri_drugs,
            "all_drugs": sorted(set(focus_drugs + ssri_drugs)),
            "n_drugs": len(set(focus_drugs + ssri_drugs)),
        })
    return hits


def build_snapshot(root: Path = REPO_ROOT, out_path: Optional[Path] = SNAPSHOT_PATH,
                   repo: str = DEFAULT_ATLAS_REPO) -> Dict[str, Any]:
    """Build the simulator's data snapshot from the Atlas files in this repository."""
    head_sha = _head_sha(root)

    targets_raw = json.loads(_read(root, "data/targets.json"))
    faers_sens_raw = json.loads(_read(root, "research/faers_sensitivity.json"))
    cellgemma_md = _read(root, "research/cellgemma_summary.md")
    persistence_csv = _read(root, "analysis/results/persistence_genes.csv")

    # Optional unified pssdsim bundle (added in R0N1N9/pssdatlas commit 39038f4+)
    bundle_raw: Dict[str, Any] = {}
    try:
        bundle_raw = json.loads(_read(root, "research/pssdsim_data_bundle.json"))
    except FileNotFoundError:
        bundle_raw = {}

    # 1. ChEMBL binding affinities (dict of drug -> {gene: pKi})
    chembl_binding: Dict[str, Dict[str, float]] = {}
    raw_binding = targets_raw.get("binding", {})
    binding_items = raw_binding.items() if isinstance(raw_binding, dict) else raw_binding
    for entry in binding_items:
        if isinstance(entry, (list, tuple)) and len(entry) == 2:
            drug_name, gene_map = entry
            if isinstance(gene_map, dict):
                chembl_binding[drug_name] = {
                    g: round(float(info["pki"]), 2)
                    for g, info in gene_map.items()
                    if isinstance(info, dict) and "pki" in info
                }

    # 2. Open Targets druggability summary (compact)
    open_targets: Dict[str, Dict[str, Any]] = {}
    for t in targets_raw.get("targets", []):
        sym = t.get("symbol") or t.get("gene")
        if not sym:
            continue
        marketed = t.get("marketed_drugs") or []
        open_targets[sym] = {
            "hypothesis": t.get("hypothesis", ""),
            "clinical_candidates": int(t.get("clinical_candidates", 0)),
            "n_marketed": len(marketed),
            "sample_marketed_drugs": marketed[:6],
            "expression_tpm": t.get("expression_tpm", {}),
        }

    # 3. Clean FAERS RORs per drug & reaction
    faers_clean: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for row in faers_sens_raw.get("rows", []):
        drug = row["drug"]
        rxn = row["reaction"]
        faers_clean.setdefault(drug, {})[rxn] = {
            "drug_class": row.get("drug_class", ""),
            "clean_a": row.get("clean_a", 0),
            "clean_ror": round(float(row["clean_ror"]), 2) if row.get("clean_ror") is not None else None,
            "clean_signal": bool(row.get("clean_signal", False)),
            "full_ror": round(float(row["full_ror"]), 2) if row.get("full_ror") is not None else None,
        }

    # 4. CellGemma negative-control-free cross-class perturbation hits
    cellgemma_hits = _parse_cellgemma_neg_control_free(cellgemma_md)

    # 5. Persistence genes (nominally persistent in rat washout)
    persistence_genes: List[Dict[str, Any]] = []
    reader = csv.DictReader(io.StringIO(persistence_csv))
    for r in reader:
        if "persists" in (r.get("category") or "").lower():
            persistence_genes.append({
                "contrast_set": r.get("contrast_set", ""),
                "gene": r.get("gene", ""),
                "log2FC_T0": round(float(r["log2FC_T0"]), 3),
                "log2FC_T1": round(float(r["log2FC_T1"]), 3),
                "mod_p_T1": round(float(r["mod_p_T1"]), 5),
            })

    # 6. AlphaGenome curated benchmark priors (from research/alphagenome_results.md)
    alphagenome = {
        "htr2c_rs3813929": {
            "gene": "HTR2C",
            "variant": "rs3813929",
            "alt_allele": "T",
            "median_lfc": 0.0538,
            "rank_of_31": 2,
            "percentile": 96.7,
            "fold_over_median_control": 12.8,
        },
        "srd5a2_polycomb": {
            "gene": "SRD5A2",
            "locus_hg38": "chr2:31,580,000-31,581,500",
            "mark": "H3K27me3",
            "brain_mean_signal": 1906.0,
            "spinal_cord_mean_signal": 1694.0,
            "tibial_nerve_distal_dnase_bp": -22500,
        },
    }

    snapshot: Dict[str, Any] = {
        "source_repo": repo,
        "source_commit_sha": head_sha,
        "bundle_schema_version": bundle_raw.get("schema_version", ""),
        "bundle_generated": bundle_raw.get("generated", ""),
        "faers_date": faers_sens_raw.get("date", ""),
        "faers_n_clean_reports": faers_sens_raw.get("n_clean", 0),
        "chembl_binding": chembl_binding,
        "open_targets": open_targets,
        "faers_clean": faers_clean,
        "faers_stratified": bundle_raw.get("faers_stratified", []),
        "faers_temporal_split": bundle_raw.get("faers_temporal_split", []),
        "faers_case_audits": bundle_raw.get("faers_case_audits", []),
        "cellgemma_neg_control_free_hits": cellgemma_hits,
        "persistence_genes": persistence_genes,
        "alphagenome": alphagenome,
    }

    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    return snapshot


_CACHED_SNAPSHOT: Optional[Dict[str, Any]] = None


def load_atlas_snapshot(path: Path = SNAPSHOT_PATH) -> Dict[str, Any]:
    """Load the locally bundled empirical atlas snapshot (cached in memory)."""
    global _CACHED_SNAPSHOT
    if _CACHED_SNAPSHOT is not None and path == SNAPSHOT_PATH:
        return _CACHED_SNAPSHOT
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if path == SNAPSHOT_PATH:
        _CACHED_SNAPSHOT = data
    return data
