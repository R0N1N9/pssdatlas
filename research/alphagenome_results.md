# AlphaGenome scoring of candidate variants: first run

Run on 2026-12-05 in Google Colab with `alphagenome` 2.1.0 (v1 client, recommended scorers, 1 Mb interval), using `alphagenome_score.py` on the 12 single-letter variants in `variants.csv`. 366,683 score rows in total. The table below is transcribed from the printed summary of that run; the full score files are not in this repository.

**Measure used:** `GeneMaskLFCScorer(RNA_SEQ)` on the variant's own gene: predicted log fold change in expression, alternate versus reference allele. Median over 30 brain, spinal cord and nerve tracks (7 liver tracks for the CYP genes). "Consistency" is the share of tracks with the same sign as the median.

| Variant | Gene | Alt allele | Median LFC | Median quantile | Consistency | Reading |
|---|---|---|---|---|---|---|
| rs3813929 | HTR2C | T | +0.040 | 1.000 | 90% | Clear: higher expression, roughly 3-4% |
| rs6280 | DRD3 | T | -0.011 | -0.997 | 100% | Small, consistent decrease, about 1% |
| rs6313 | HTR2A | A | -0.010 | -0.996 | 97% | Small, consistent decrease, about 1% |
| rs762551 | CYP1A2 (liver) | A | +0.010 | 0.997 | 100% | Small increase, about 1% |
| rs1800544 | ADRA2A | C | +0.007 | 0.989 | 87% | Very small increase |
| rs6311 | HTR2A | T | +0.006 | 0.983 | 97% | Very small increase |
| rs6295 | HTR1A | G | -0.005 | -0.970 | 93% | Very small decrease |
| rs1800497 | DRD2 | A | -0.003 | -0.900 | 100% | Negligible |
| rs6318 | HTR2C | G | -0.003 | -0.927 | 100% | Negligible (coding variant) |
| rs523349 | SRD5A2 | C | -0.003 | -0.900 | 73% | Negligible, inconsistent (coding variant) |
| rs6265 | BDNF | T | -0.003 | -0.858 | 67% | Negligible, inconsistent (coding variant) |
| rs1800497 | ANKK1 | A | -0.002 | -0.702 | 57% | None |
| rs35599367 | CYP3A4 (liver) | A | -0.000 | -0.386 | 86% | None on expression; splice-junction score also unremarkable (median quantile 0.64) |

## Interpretation

- Only one variant stands out by effect size: **rs3813929 (HTR2C promoter, -759 C/T)**, with a predicted increase about four times larger than the next. HTR2C is on the X chromosome, so men carry one copy. It is blocked by olanzapine, quetiapine and mirtazapine.
- Quantile scores are near ±1 even for effects under 1%, because most variants have no predicted effect at all. Quantile does not discriminate here; effect size does.
- rs6311 and rs6313 are usually inherited together, and their predicted effects on HTR2A are opposite in sign and similar in size, so the combined predicted effect is close to zero.
- The model did not reproduce the known expression-lowering effect of CYP3A4*22 (rs35599367). Treat that as a caution about its sensitivity for intronic splicing variants.
- Coding variants (rs6318, rs6265, rs523349, rs6280) are outside what a regulatory model is built to assess.

## Limits

- These are model predictions on a reference genome, not measurements, and not data about any person.
- All are common variants carried by a large share of the population, so none can by itself explain a rare outcome.
- No negative-control variants were scored. A fair next step is to score a set of random common variants in the same promoters and compare effect sizes.
- The log base of the LFC score was not confirmed from the documentation; percentages are approximate either way.
- No patient genotype data exist to test any of this against.

---

## Second run (2026-12-10): promoter negative-control benchmark & `SRD5A2` neural regulatory map

Run in Google Colab using `research/alphagenome_followup.py` (`715,064` variant-score rows across `rs3813929` + `30` Ensembl GRCh38 biallelic dbSNP SNVs sampled across the `±2 kb` promoter windows of `HTR2C`, `HTR2A`, `HTR1A`, `DRD2`, `ADRA2A`, and `SRD5A2`, plus `predict_interval` over 1 Mb centered on `SRD5A2`).

### 1. Empirical calibration of `rs3813929` (`HTR2C` -759 C/T)
Evaluated with `GeneMaskLFCScorer(RNA_SEQ)` on each variant's own `candidate_gene` across `15` neural tracks (`brain|cortex|hypothal|spinal|nerve|neuron|accumbens`):

| Rank (of 31) | Role | Gene | Variant | Median LFC | Median quantile |
|---:|---|---|---|---:|---:|
| 1 | control | `HTR2C` | `rs1602616607` | +0.1024 | +0.9999 |
| **2** | **benchmark** | **`HTR2C`** | **`rs3813929`** | **+0.0538** | **+0.9998** |
| 3 | control | `HTR2A` | `rs887017805` | -0.0348 | -0.9995 |
| 4 | control | `SRD5A2` | `rs1215174536` | -0.0314 | -0.9994 |
| 5 | control | `ADRA2A` | `rs893750247` | -0.0300 | -0.9994 |
| 6–31 | controls (26 variants) | all 6 genes | range `rs950766009`..`rs1927233627` | `|LFC|` 0.0003–0.0148 (median ~0.0042) | — |

- **Takeaway:** `rs3813929` ranks **#2 of 31 (96.7th percentile)** by `|median LFC|`, roughly **12–13× larger** than the median promoter control (`~0.0042`). Only one sampled dbSNP control (`rs1602616607`, also in the `HTR2C` promoter) exceeded it. This confirms `rs3813929`'s predicted regulatory signal is not typical promoter background noise. (As before, this is an in-silico reference-genome prediction and does not prove clinical association without patient genotypes.)

### 2. Predicted neural regulatory landscape around `SRD5A2` (`chr2:31,581,000`, hg38)
Top 500 bp binned peaks within `±25 kb` of the `SRD5A2` TSS across neural ontology terms (`UBERON:0000955` brain, `UBERON:0001870` frontal cortex, `UBERON:0002240` spinal cord, `UBERON:0001323` tibial nerve):

| Modality | Res (bp) | Tissue (`ontology`) | Mark | Window start (hg38) | Dist from TSS (bp) | Mean signal |
|---|---:|---|---|---:|---:|---:|
| `chip_histone` | 128 | Brain (`UBERON:0000955`) | `H3K27me3` | `31,580,489` | `-511` | `1906.0` |
| `chip_histone` | 128 | Brain (`UBERON:0000955`) | `H3K27me3` | `31,579,977` | `-1023` | `1840.0` |
| `chip_histone` | 128 | Brain (`UBERON:0000955`) | `H3K27me3` | `31,581,001` | `+1` | `1768.0` |
| `chip_histone` | 128 | Spinal cord (`UBERON:0002240`) | `H3K27me3` | `31,579,977` | `-1023` | `1694.0` |
| `dnase` | 1 | Brain (`UBERON:0000955`) | — | `31,580,500` | `-500` | `0.136` |
| `dnase` | 1 | Frontal cortex (`UBERON:0001870`) | — | `31,580,500` | `-500` | `0.117` |
| `dnase` | 1 | Tibial nerve (`UBERON:0001323`) | — | `31,558,500` | `-22,500` | `0.085` |
| `rna_seq` | 1 | Tibial nerve (`UBERON:0001323`) | — | `31,580,500` | `-500` | `0.025` |
| `rna_seq` | 1 | Spinal cord (`UBERON:0002240`) | — | `31,580,500` | `-500` | `0.006` |

- **Biological interpretation (hypothesis-generating):** AlphaGenome predicts the `SRD5A2` promoter (`chr2:31,580,000–31,581,500`) sits in a **strongly `H3K27me3`-enriched (Polycomb-repressed/poised)** chromatin state in baseline adult human brain and spinal cord, with low DNase accessibility and minimal baseline transcription. Polycomb-marked promoters are classically susceptible to de novo DNA methylation lock-in—a testable epigenetic link to the CSF-specific `SRD5A2` promoter methylation reported in PFS (PMID `31272082`). In peripheral nerve (`UBERON:0001323`), a distinct distal DNase peak appears at `-22.5 kb` (`chr2:31,558,500`), flagging a candidate peripheral regulatory element for future DRG/nerve profiling.
