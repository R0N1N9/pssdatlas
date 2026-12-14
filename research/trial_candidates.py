"""Build a clinician-facing target-tractability & trial-candidate matrix from committed Atlas data.

Combines data/targets.json (Open Targets small-molecule tractability, marketed drugs,
GTEx hypothalamus / nucleus accumbens / spinal cord TPM expression, ChEMBL drug binding),
pssd/vocab/vocab.toml (target-to-hypothesis map), and data/papers.json & data/trials.json
to rank testable therapeutic targets and existing drug classes per hypothesis (H1-H6).

Strictly a research-trial prioritization matrix for clinicians/researchers, not medical advice.

Usage:
    python research/trial_candidates.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pssd import vocab  # noqa: E402
TARGETS_JSON = ROOT / "data" / "targets.json"
PAPERS_JSON = ROOT / "data" / "papers.json"
TRIALS_JSON = ROOT / "data" / "trials.json"
OUT_DIR = Path(__file__).resolve().parent

AP_MIRT = ["olanzapine", "quetiapine", "mirtazapine"]
SSRIS = ["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram"]


def main() -> None:
    targets_data = json.loads(TARGETS_JSON.read_text(encoding="utf-8"))
    papers = json.loads(PAPERS_JSON.read_text(encoding="utf-8"))
    trials = json.loads(TRIALS_JSON.read_text(encoding="utf-8"))
    targets = [t for t in vocab.default().targets if t.get("atlas", True)]

    dossiers = {d["symbol"]: d for d in targets_data.get("targets", [])}
    binding = targets_data.get("binding", {})

    # Count core/related papers per hypothesis
    hyp_papers: dict[str, dict[str, int]] = {}
    for p in papers:
        sc = p.get("scope", "")
        for h in p.get("hypotheses", []):
            hyp_papers.setdefault(h, {"core": 0, "related": 0, "adjacent": 0})
            if sc in hyp_papers[h]:
                hyp_papers[h][sc] += 1

    rows = []
    for t in targets:
        sym = t["symbol"]
        hyp = t["hypothesis"]
        dos = dossiers.get(sym, {})
        expr = dos.get("expression_tpm") or {}
        ap_hits = [
            f"{d} ({binding[d][sym]['pki']:.1f})"
            for d in AP_MIRT
            if d in binding and sym in binding[d] and binding[d][sym]["pki"] >= 6.0
        ]
        ssri_hits = [
            f"{d} ({binding[d][sym]['pki']:.1f})"
            for d in SSRIS
            if d in binding and sym in binding[d] and binding[d][sym]["pki"] >= 6.0
        ]
        marketed = dos.get("marketed_drugs") or []
        sm_tract = dos.get("small_molecule") or []
        hp = hyp_papers.get(hyp, {"core": 0, "related": 0, "adjacent": 0})

        rows.append({
            "symbol": sym,
            "hypothesis": hyp,
            "name": dos.get("name", ""),
            "rationale": t.get("rationale", ""),
            "bound_by_ap_mirt_pki6": "; ".join(ap_hits) or "—",
            "bound_by_ssri_pki6": "; ".join(ssri_hits) or "—",
            "n_ap_mirt_bound": len(ap_hits),
            "n_ssri_bound": len(ssri_hits),
            "hypothalamus_tpm": expr.get("hypothalamus"),
            "accumbens_tpm": expr.get("accumbens"),
            "spinal_cord_tpm": expr.get("spinal_cord"),
            "n_marketed_drugs": len(marketed),
            "sample_marketed_drugs": ", ".join(marketed[:8]) or "—",
            "sm_tractability": ", ".join(sm_tract[:3]) or "—",
            "core_papers_in_hyp": hp["core"],
            "related_papers_in_hyp": hp["related"],
        })

    # Sort by cross-class binding first, then marketed drug availability
    rows.sort(key=lambda r: (-(r["n_ap_mirt_bound"] + r["n_ssri_bound"]), -r["n_marketed_drugs"], r["hypothesis"], r["symbol"]))

    csv_path = OUT_DIR / "trial_candidates.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    today = dt.date.today().isoformat()
    fmt_tpm = lambda v: f"{v:.1f}" if isinstance(v, (int, float)) else "—"

    lines = [
        "# Target tractability & clinical-trial candidate matrix",
        "",
        f"Generated on **{today}** from committed `data/targets.json`, `pssd/vocab/vocab.toml`, and `data/papers.json`.",
        "",
        "> **Research use only:** This matrix maps molecular targets, neural expression (GTEx), cross-class drug binding (`pKi >= 6.0` in ChEMBL), and existing marketed drugs (Open Targets) to help clinicians and researchers prioritize **controlled trials and biomarker studies**. It is not medical advice or a self-treatment list.",
        "",
        "## 1. Cross-class bound & druggable targets (`n_ap_mirt_bound > 0` or `n_ssri_bound > 0`)",
        "",
        "| Target | Hypothesis | Bound by AP/mirtazapine (`pKi ≥ 6`) | Bound by SSRIs (`pKi ≥ 6`) | Hypothal / NAc / Spinal TPM | Marketed drugs (count & examples) |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        if r["n_ap_mirt_bound"] == 0 and r["n_ssri_bound"] == 0:
            continue
        tpm = f"{fmt_tpm(r['hypothalamus_tpm'])} / {fmt_tpm(r['accumbens_tpm'])} / {fmt_tpm(r['spinal_cord_tpm'])}"
        lines.append(
            f"| `{r['symbol']}` | {r['hypothesis']} | {r['bound_by_ap_mirt_pki6']} | {r['bound_by_ssri_pki6']} | "
            f"{tpm} | **{r['n_marketed_drugs']}** ({r['sample_marketed_drugs']}) |"
        )

    lines.extend([
        "",
        "## 2. Downstream / non-directly-bound targets (neurosteroid, sensory neuropathy, hormonal, vascular)",
        "",
        "| Target | Hypothesis | Rationale | Hypothal / NAc / Spinal TPM | Marketed drugs (count & examples) |",
        "|---|---|---|---|---|",
    ])
    for r in rows:
        if r["n_ap_mirt_bound"] > 0 or r["n_ssri_bound"] > 0:
            continue
        tpm = f"{fmt_tpm(r['hypothalamus_tpm'])} / {fmt_tpm(r['accumbens_tpm'])} / {fmt_tpm(r['spinal_cord_tpm'])}"
        lines.append(
            f"| `{r['symbol']}` | {r['hypothesis']} | {r['rationale']} | {tpm} | "
            f"**{r['n_marketed_drugs']}** ({r['sample_marketed_drugs']}) |"
        )

    lines.extend([
        "",
        "## 3. Notes on data coverage",
        "- GTEx in Open Targets lacks dorsal root ganglion (DRG) and genital peripheral-nerve samples, so sensory-channel targets (`SCN9A`, `SCN10A`, `PIEZO2`, `TRPV1`, `TRPM8`) appear low or absent in brain/spinal TPM despite high biological relevance to genital numbness.",
        f"- Total registered trials currently in `data/trials.json`: **{len(trials)}** (all `adjacent` on-treatment studies; **0** open interventional RCTs for persistent post-drug sexual dysfunction in `research/open_trials.md`).",
    ])

    md_path = OUT_DIR / "trial_candidates.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {md_path} and {csv_path} ({len(rows)} targets)")


if __name__ == "__main__":
    main()
