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
