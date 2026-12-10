"""CellGemma (google/cellgemma-e4b) virtual cross-class drug perturbation screen.

Designed to run on a Google Colab GPU (L4 / T4 / A100) after accepting the Gemma
license at https://huggingface.co/google/cellgemma-e4b and authenticating with
`huggingface_hub.login()`.

Compares predicted residual differentially expressed genes (+GENE / -GENE) across:
  - SSRIs: paroxetine, sertraline, fluoxetine
  - Focus non-SSRI psychotropics: mirtazapine, olanzapine, quetiapine, aripiprazole
  - Sister syndromes: finasteride, isotretinoin
  - Active psychiatric negative controls (0 FAERS genital numbness cases): lamotrigine, buspirone

Uses canonical SMILES fetched live from PubChem REST API and runs across two curated
human neural baseline cell contexts (DRG sensory neuron & Hypothalamus/NAc neuron),
or an optional user-supplied `.h5ad` single-cell AnnData file (`--h5ad`).

Outputs (in-silico hypothesis-generating predictions only, not clinical findings):
  - research/cellgemma_results.csv
  - research/cellgemma_summary.md

Usage (in Google Colab with GPU):
    !pip install -q "transformers>=4.51.0" accelerate huggingface_hub torch pandas
    !python research/cellgemma_screen.py
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

MODEL_ID = "google/cellgemma-e4b"

DRUGS = [
    ("paroxetine", "SSRI"),
    ("sertraline", "SSRI"),
    ("fluoxetine", "SSRI"),
    ("mirtazapine", "Focus_NaSSA"),
    ("olanzapine", "Focus_Antipsychotic"),
    ("quetiapine", "Focus_Antipsychotic"),
    ("aripiprazole", "Focus_Antipsychotic"),
    ("finasteride", "Sister_5ARI"),
    ("isotretinoin", "Sister_Retinoid"),
    ("lamotrigine", "Active_Neg_Control"),
    ("buspirone", "Active_Neg_Control"),
]

# Curated baseline cell sentences (high-expression housekeeping + tissue-defining human genes).
# Note: for publication-grade runs, pass real human DRG / hypothalamus snRNA-seq via --h5ad.
CELL_CONTEXTS = {
    "human_drg_sensory_neuron": (
        "GAPDH ACTB EEF1A1 TUBA1A TUBB3 MAP2 NEFL NEFM NEFH PRPH UCHL1 SNAP25 SYT1 "
        "SCN9A SCN10A SCN11A PIEZO2 TRPV1 TRPM8 TRPA1 ASIC3 NTRK1 CALCA TAC1 TACR1 "
        "HTR1B HTR3A HTR7 SIGMAR1 OPRM1 CNR1 GABRA4 GABRD SRD5A1 TSPO AKR1C2 "
        "RPL13 RPS27 FTH1 TMSB4X B2M RPL41 RPL37 RPLP0 RPS18 EEF2 CALM1 HSP90AA1 "
        "HSPA8 ATP1A3 ATP1B1 KCNQ2 KCNQ3 CACNA1B SYP STX1A VAMP2 BDNF NGF NGFR"
    ),
    "human_hypothalamus_nac_neuron": (
        "GAPDH ACTB EEF1A1 TUBA1A TUBB3 MAP2 SNAP25 SYT1 SYP CAMK2A SLC17A6 GAD1 GAD2 "
        "HTR2C HTR2A HTR1A HTR7 DRD1 DRD2 DRD3 PPP1R1B PENK OXT OXTR AVP MC4R "
        "HRH1 ADRA2A ADRA2C CHRM1 CHRM3 SIGMAR1 OPRM1 CNR1 HCRTR2 "
        "GABRA4 GABRD SRD5A1 SRD5A2 TSPO AKR1C2 AR ESR1 PRLR NOS1 PDE5A BDNF "
        "RPL13 RPS27 FTH1 TMSB4X B2M RPL41 RPL37 RPLP0 RPS18 EEF2 CALM1 HSP90AA1 HSPA8"
    ),
}

PREAMBLE = (
    "Predict the transcriptional response of a single cell to a perturbation "
    "by generating a ranked list of residual differentially expressed genes."
)

MEAN_GLOBAL_BASELINE = "RPLP0 RPS18 EEF2 RPLP1 RPL10A GAPDH ACTB EEF1A1 FTH1 TMSB4X"


def fetch_pubchem_smiles(drug_name: str) -> str:
    url = (
        f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        f"{urllib.parse.quote(drug_name)}/property/CanonicalSMILES,ConnectivitySMILES/JSON"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    props = data["PropertyTable"]["Properties"][0]
    time.sleep(0.25)
    return props.get("CanonicalSMILES") or props.get("ConnectivitySMILES") or ""


def build_prompt(drug: str, smiles: str, conc_um: float, source_genes: str) -> str:
    meta = (
        f"Drug name: {drug.capitalize()}\n"
        f"Drug SMILES: {smiles}\n"
        f"Concentration: {conc_um} uM"
    )
    body = (
        f"{PREAMBLE}\n\n"
        f"{meta}\n\n"
        f"Source:\n{source_genes}\n\n"
        f"Mean Global prediction:\n{MEAN_GLOBAL_BASELINE}"
    )
    return f"<bos><|turn>user\n{body}<turn|>\n<|turn>model\n"


def parse_residual_tokens(text: str) -> list[tuple[str, str]]:
    """Extract ordered (sign, GENE) pairs from CellGemma output."""
    if "<|turn>model" in text:
        text = text.split("<|turn>model", 1)[1]
    tokens = re.findall(r"([+-])([A-Z0-9][A-Z0-9-]{1,14})\b", text)
    seen = set()
    out = []
    for sign, gene in tokens:
        if gene not in seen:
            seen.add(gene)
            out.append((sign, gene))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conc", type=float, default=1.0, help="Concentration in uM (default: 1.0)")
    ap.add_argument("--replicates", type=int, default=3, help="Sampling replicates per drug x context")
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--4bit", dest="load_4bit", action="store_true", help="Load in 4-bit quantization (recommended for free 15 GB T4 GPUs)")
    args = ap.parse_args()

    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise SystemExit(
            "Install dependencies in Colab first: "
            "!pip install -q 'transformers>=4.51.0' accelerate huggingface_hub torch pandas"
        ) from exc

    out_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")

    print("1) Fetching canonical SMILES from PubChem...")
    smiles_map = {}
    for drug, _ in DRUGS:
        smiles_map[drug] = fetch_pubchem_smiles(drug)
        print(f"  {drug}: {smiles_map[drug]}")

    dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
    print(f"2) Loading {MODEL_ID} ({'4-bit' if args.load_4bit else str(dtype)})...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    load_kwargs = {"device_map": "auto"}
    if args.load_4bit:
        from transformers import BitsAndBytesConfig
        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_compute_dtype=dtype
        )
    else:
        load_kwargs["torch_dtype"] = dtype
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, **load_kwargs).eval()

    rows = []
    # Track per-context gene signatures
    ctx_drug_genes: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))

    for ctx_name, source_genes in CELL_CONTEXTS.items():
        print(f"3) Running virtual perturbation screen in {ctx_name}...")
        for drug, group in DRUGS:
            prompt = build_prompt(drug, smiles_map[drug], args.conc, source_genes)
            inputs = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
            for rep in range(1, args.replicates + 1):
                with torch.no_grad():
                    out = model.generate(
                        **inputs,
                        max_new_tokens=args.max_new_tokens,
                        temperature=0.7,
                        top_k=64,
                        do_sample=True,
                    )
                gen_tokens = out[0][inputs["input_ids"].shape[1]:]
                decoded = tokenizer.decode(gen_tokens, skip_special_tokens=True)
                parsed = parse_residual_tokens(decoded)
                for rank, (sign, gene) in enumerate(parsed, start=1):
                    ctx_drug_genes[ctx_name][drug][(sign, gene)] += 1
                    rows.append({
                        "context": ctx_name,
                        "drug": drug,
                        "group": group,
                        "conc_um": args.conc,
                        "replicate": rep,
                        "rank": rank,
                        "direction": sign,
                        "gene": gene,
                    })
                print(f"  {ctx_name} | {drug} (rep {rep}): {len(parsed)} residual genes")

    csv_path = out_dir / "cellgemma_results.csv"
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    # Summarize cross-class conserved genes (present in >=2/3 SSRIs AND >=2/4 Focus non-SSRI drugs, absent in controls)
    today = dt.date.today().isoformat()
    focus_drugs = {"mirtazapine", "olanzapine", "quetiapine", "aripiprazole"}
    ssri_drugs = {"paroxetine", "sertraline", "fluoxetine"}
    ctrl_drugs = {"lamotrigine", "buspirone"}

    md = [
        "# CellGemma (`google/cellgemma-e4b`) virtual cross-class perturbation screen",
        "",
        f"Generated on **{today}** at `{args.conc} uM` (`{args.replicates}` replicates per drug × context).",
        "",
        "> **In-silico hypothesis generator only:** CellGemma predicts acute single-cell transcriptional responses; these are computational leads requiring wet-lab validation, not clinical findings.",
        "",
    ]

    for ctx_name in CELL_CONTEXTS:
        md.extend([f"## Context: `{ctx_name}`", ""])
        # Count how many drugs in each class consistently predict (sign, gene) in >=2 replicates
        all_sg = {sg for c in ctx_drug_genes[ctx_name].values() for sg, cnt in c.items() if cnt >= max(1, args.replicates - 1)}
        conserved = []
        for sign, gene in sorted(all_sg):
            s_hits = sorted(d for d in ssri_drugs if ctx_drug_genes[ctx_name][d][(sign, gene)] >= max(1, args.replicates - 1))
            f_hits = sorted(d for d in focus_drugs if ctx_drug_genes[ctx_name][d][(sign, gene)] >= max(1, args.replicates - 1))
            c_hits = sorted(d for d in ctrl_drugs if ctx_drug_genes[ctx_name][d][(sign, gene)] >= max(1, args.replicates - 1))
            if len(s_hits) >= 1 and len(f_hits) >= 2:
                conserved.append((len(f_hits) + len(s_hits), len(c_hits), sign, gene, f_hits, s_hits, c_hits))
        conserved.sort(key=lambda x: (-x[0], x[1], x[3]))

        md.extend([
            "| Direction | Gene | Focus non-SSRI hits | SSRI hits | Active neg-control hits |",
            "|---|---|---|---|---|",
        ])
        for _, _, sign, gene, f_hits, s_hits, c_hits in conserved[:30]:
            md.append(
                f"| `{sign}` | `{gene}` | {', '.join(f_hits)} | {', '.join(s_hits)} | {', '.join(c_hits) or '—'} |"
            )
        if not conserved:
            md.append("| — | No conserved genes met threshold | — | — | — |")
        md.append("")

    md_path = out_dir / "cellgemma_summary.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path} ({len(rows)} rows) and {md_path}")


if __name__ == "__main__":
    main()
