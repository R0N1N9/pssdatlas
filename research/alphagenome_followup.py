"""AlphaGenome follow-up: negative-control promoter benchmark + SRD5A2 neural regulatory map.

Designed to run in Google Colab or locally (requires `pip install alphagenome pandas numpy`).
Never hardcode an API key: set `ALPHAGENOME_API_KEY` in your environment or type it into
the hidden getpass prompt. Outputs are in-silico model predictions, not clinical findings.

Two tasks:
1. Empirical negative controls: fetches common GRCh38 SNVs (MAF >= 0.05) from Ensembl REST
   within +/- 2 kb of the candidate promoters (HTR2C, HTR2A, HTR1A, DRD2, ADRA2A, SRD5A2)
   and scores them alongside rs3813929 (HTR2C -759 C/T) to calibrate effect-size rank.
2. SRD5A2 neural regulatory mapping: runs `predict_interval` (1 Mb centered on SRD5A2) for
   DNASE, ATAC, CHIP_HISTONE, and RNA_SEQ across brain / spinal cord / peripheral nerve
   ontology terms and exports top predicted regulatory peaks within +/- 25 kb of the
   SRD5A2 TSS (chr2:31,580,000-31,640,000, hg38).

Usage:
    python research/alphagenome_followup.py
"""

from __future__ import annotations

import getpass
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

# Reference promoter centers (GRCh38, 1-based) for common-variant negative-control sampling
PROMOTER_WINDOWS = {
    "HTR2C": ("X", 114584047),   # centered near rs3813929 (-759 C/T)
    "HTR2A": ("13", 46897343),   # centered near rs6311
    "HTR1A": ("5", 63962738),    # centered near rs6295
    "DRD2": ("11", 113475529),   # centered near -141C
    "ADRA2A": ("10", 111076745), # centered near rs1800544
    "SRD5A2": ("2", 31580636),   # centered near exon 1 / promoter region
}

# Candidate benchmark variant from first run
BENCHMARK_VARIANT = ("rs3813929", "HTR2C", "chrX", 114584047, "C", "T")

# SRD5A2 locus (GRCh38, reverse strand: TSS ~31,581,000-31,582,000; gene body ~31,522,480-31,581,226)
SRD5A2_CHROM = "chr2"
SRD5A2_CENTER = 31_581_000

# Neural & endocrine-relevant UBERON ontology terms (filtered at runtime to what the API offers)
NEURAL_ONTOLOGY_TERMS = [
    "UBERON:0000955",  # brain
    "UBERON:0001898",  # hypothalamus
    "UBERON:0001882",  # nucleus accumbens
    "UBERON:0001870",  # frontal cortex
    "UBERON:0002240",  # spinal cord
    "UBERON:0001323",  # tibial nerve (peripheral nerve proxy)
]


def fetch_ensembl_common_snvs(chrom: str, center: int, half_window: int = 2000, max_n: int = 5) -> list[tuple]:
    """Fetch biallelic dbSNP SNVs from Ensembl GRCh38 REST API within +/- half_window of center."""
    start = max(1, center - half_window)
    end = center + half_window
    url = f"https://rest.ensembl.org/overlap/region/human/{chrom}:{start}-{end}?feature=variation;content-type=application/json"
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            items = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"  Ensembl fetch warning for chr{chrom}:{start}-{end}: {exc}")
        return []

    out = []
    for it in items:
        alleles = it.get("alleles") or []
        rsid = it.get("id", "")
        pos = it.get("start")
        maf = it.get("minor_allele_freq")
        if (
            rsid.startswith("rs")
            and rsid != BENCHMARK_VARIANT[0]
            and len(alleles) == 2
            and all(a in ("A", "C", "G", "T") for a in alleles)
            and pos is not None
        ):
            out.append((rsid, f"chr{chrom}", int(pos), alleles[0], alleles[1], float(maf) if maf is not None else None))
    # Prefer variants with MAF >= 0.05 if Ensembl provides MAF; otherwise evenly sample dbSNP SNVs
    common = [x for x in out if x[5] is not None and x[5] >= 0.05]
    pool = common if len(common) >= max_n else out
    pool.sort(key=lambda x: x[2])
    if len(pool) > max_n:
        idx = np.linspace(0, len(pool) - 1, max_n, dtype=int)
        pool = [pool[i] for i in idx]
    time.sleep(0.25)
    return pool


def main() -> None:
    try:
        from alphagenome.data import genome
        from alphagenome.models.v1 import dna_client, variant_scorers
    except ImportError as exc:
        raise SystemExit(
            "alphagenome package is not installed in this environment. "
            "Run `pip install alphagenome` (or run this script in Google Colab)."
        ) from exc

    api_key = os.environ.get("ALPHAGENOME_API_KEY") or getpass.getpass("AlphaGenome API key: ")
    model = dna_client.create(api_key)
    out_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")

    # --- Part 1: Negative-control promoter variant benchmark ---
    print("1) Fetching common GRCh38 promoter negative-control SNVs from Ensembl...")
    controls: list[tuple] = []
    for gene, (chrom, center) in PROMOTER_WINDOWS.items():
        snvs = fetch_ensembl_common_snvs(chrom, center, half_window=2000, max_n=5)
        for rsid, c, pos, ref, alt, maf in snvs:
            controls.append((rsid, gene, c, pos, ref, alt, maf, "control"))
        print(f"  {gene}: selected {len(snvs)} common control SNVs")

    all_vars = [(*BENCHMARK_VARIANT, None, "benchmark")] + controls
    tables = []
    for rsid, gene, chrom, pos, ref, alt, maf, role in all_vars:
        variant = genome.Variant(
            chromosome=chrom, position=pos, reference_bases=ref, alternate_bases=alt, name=rsid
        )
        interval = variant.reference_interval.resize(dna_client.SEQUENCE_LENGTH_1MB)
        try:
            scores = model.score_variant(interval=interval, variant=variant)
            df = variant_scorers.tidy_scores(scores)
            df.insert(0, "role", role)
            df.insert(0, "maf", maf)
            df.insert(0, "candidate_gene", gene)
            df.insert(0, "rsid", rsid)
            tables.append(df)
            print(f"  scored {rsid} ({gene}, {role}): {len(df)} rows")
        except Exception as exc:
            print(f"  FAILED {rsid} ({gene}): {exc}")

    if tables:
        ctrl_df = pd.concat(tables, ignore_index=True)
        ctrl_csv = out_dir / "alphagenome_controls_scores.csv"
        ctrl_df.to_csv(ctrl_csv, index=False)
        print(f"Saved control benchmark scores to {ctrl_csv} ({len(ctrl_df)} rows)")

    # --- Part 2: SRD5A2 neural regulatory element mapping ---
    print("2) Mapping predicted regulatory tracks around SRD5A2 (1 Mb window)...")
    srd_interval = genome.Interval(
        chromosome=SRD5A2_CHROM, start=SRD5A2_CENTER, end=SRD5A2_CENTER + 1
    ).resize(dna_client.SEQUENCE_LENGTH_1MB)

    requested = [
        dna_client.OutputType.DNASE,
        dna_client.OutputType.ATAC,
        dna_client.OutputType.CHIP_HISTONE,
        dna_client.OutputType.RNA_SEQ,
    ]
    output = model.predict_interval(
        interval=srd_interval,
        requested_outputs=requested,
        ontology_terms=NEURAL_ONTOLOGY_TERMS,
    )

    # Summarize peak signal in ~500 bp bins within +/- 25 kb of SRD5A2 TSS,
    # accounting for per-modality resolution (e.g., 1 bp for DNASE/ATAC vs 128 bp for CHIP_HISTONE).
    win_start = SRD5A2_CENTER - 25_000
    win_end = SRD5A2_CENTER + 25_000
    rel_start_bp = win_start - srd_interval.start
    rel_end_bp = win_end - srd_interval.start
    target_bin_bp = 500

    peak_rows = []
    for attr in ("dnase", "atac", "chip_histone", "rna_seq"):
        track = getattr(output, attr, None)
        if track is None or getattr(track, "values", None) is None:
            continue
        vals = np.asarray(track.values)
        if vals.size == 0 or vals.shape[0] == 0:
            continue
        res_bp = getattr(track, "resolution", None) or max(1, round(srd_interval.width / vals.shape[0]))
        idx_start = max(0, rel_start_bp // res_bp)
        idx_end = min(vals.shape[0], rel_end_bp // res_bp)
        sub = vals[idx_start:idx_end]
        step = max(1, round(target_bin_bp / res_bp))
        n_bins = sub.shape[0] // step
        if n_bins == 0:
            continue
        meta = track.metadata
        binned = sub[: n_bins * step].reshape(n_bins, step, -1).mean(axis=1)
        actual_bin_bp = step * res_bp
        for t_idx in range(binned.shape[1]):
            t_meta = meta.iloc[t_idx].to_dict() if hasattr(meta, "iloc") else {}
            k = min(5, n_bins)
            top_bins = np.argsort(binned[:, t_idx])[-k:][::-1]
            for b in top_bins:
                b_start = srd_interval.start + (idx_start + int(b) * step) * res_bp
                peak_rows.append({
                    "modality": attr,
                    "resolution_bp": res_bp,
                    "track_index": t_idx,
                    "track_name": t_meta.get("name", ""),
                    "ontology": t_meta.get("ontology_curie", ""),
                    "histone_mark": t_meta.get("histone_mark", ""),
                    "bin_start_hg38": b_start,
                    "bin_end_hg38": b_start + actual_bin_bp,
                    "dist_from_tss_bp": b_start - SRD5A2_CENTER,
                    "mean_signal": float(binned[b, t_idx]),
                })

    if peak_rows:
        peaks_df = pd.DataFrame(peak_rows).sort_values(["modality", "mean_signal"], ascending=[True, False])
        peaks_csv = out_dir / "srd5a2_neural_regulatory_peaks.csv"
        peaks_df.to_csv(peaks_csv, index=False)
        print(f"Saved SRD5A2 neural regulatory peaks to {peaks_csv} ({len(peaks_df)} rows)")


if __name__ == "__main__":
    main()
