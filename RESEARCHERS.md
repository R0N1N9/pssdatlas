# PSSD Atlas: guide for researchers

*Technical index of everything in this repository: questions, data sources, methods, results, limitations and how to reproduce each analysis. For a plain-language overview, see [GUIDE.md](GUIDE.md).*

Status: desk research only. No patient data, no wet-lab work. Every result below is either a re-analysis of public data or a model prediction. Not medical advice.

## Scope and questions

Persistent sexual, sensory and emotional dysfunction after stopping psychotropic drugs: PSSD (SSRIs/SNRIs) and the related post-finasteride (PFS) and post-isotretinoin (PAS) syndromes, with **particular focus on non-SSRI exposures (mirtazapine, olanzapine, quetiapine, aripiprazole)**, which are usually excluded from PSSD definitions and searches.

1. Where is the evidence for each mechanistic hypothesis, and what kind of evidence is it?
2. Is there a pharmacovigilance signal for genital numbness after non-SSRI psychotropics once SSRI co-reporting is removed?
3. Do public transcriptome data show changes that persist after drug withdrawal?
4. Which candidate variants and targets are worth testing in patients?
5. What should the first patient study measure?

## Results at a glance

| Analysis | Main result | Confidence | Files |
|---|---|---|---|
| FAERS disproportionality, SSRI/SNRI/5-ARI/isotretinoin-excluded universe (N = 17,424,886) | Composite genital numbness: mirtazapine a = 23, ROR 25.7 (16.8–39.4), IC 4.00 (3.35–4.52); aripiprazole a = 14, ROR 9.8 (5.7–16.8); olanzapine a = 5, ROR 3.85 (1.59–9.31), IC025 0.07; quetiapine a = 7, ROR 3.37 (1.59–7.15), IC025 0.26; risperidone null; 0/4 non-psychiatric comparators; lamotrigine and buspirone a = 0; bupropion signals (switch confounding) | Mirtazapine, aripiprazole: robust to shrinkage. Olanzapine, quetiapine: marginal | `research/faers_publication.*`, `faers_bayesian.*`, `faers_stratified.*`, `faers_deep_dive.*`, `manuscript_faers.md` |
| Masking check | In the unexcluded universe, olanzapine genital hypoaesthesia was ROR 0.90 (0.38–2.18); the signal appears only after removing SSRI-dominated reports | Methodological | `research/cross_class_summary.md`, `faers_sensitivity.md` |
| Sex and Primary Suspect strata | Focus-drug signals persist in men and in the Primary Suspect stratum; 0/8 comparators signal in men | Moderate | `research/faers_stratified.md` |
| Notoriety split (before/after June 2019 EMA warning) | Most focus-drug reports are post-2019; mirtazapine and olanzapine point estimates already elevated pre-2019 (small a) | Weak | `research/faers_publication.md` |
| Rat paroxetine and finasteride withdrawal transcriptomes (Giatti et al. 2024, 2025 supplements; n = 4/group) | No gene at FDR < 0.10 with moderated/Welch t; NAc T0 genes keep direction at T1 in 81% (Spearman 0.54; relabelling p = 0.029 for top 500); no hypothalamic carry-over; *Gabra4* only candidate-panel gene nominal at both time points | Weak, underpowered | `analysis/REANALYSIS.md`, `analysis/results/` |
| GEO catalogue | No dataset with an adult washout arm for antipsychotics or mirtazapine; none profiling DRG, spinal cord or genital tissue after any target drug | Descriptive | `analysis/GEO_CATALOGUE.md` |
| AlphaGenome (v2.1.0) scoring of 13 candidate variants + 30 promoter controls | *HTR2C* rs3813929 (−759C/T) predicted +0.054 log-fold expression, rank 2 of 31 vs promoter controls; other variants negligible; *SRD5A2* regulatory map in neural tracks | Model prediction | `research/alphagenome_results.md`, `variants.csv` |
| CellGemma (`google/cellgemma-e4b`) virtual perturbation | Most predicted shared genes also hit by negative-control drugs; 10 control-free weak leads (e.g. *DPYSL2/CRMP2*, *ARID4B*) | Very weak; acute exposure only | `research/cellgemma_summary.md` |
| Target tractability | Receptors bound by both SSRIs and AP/mirtazapine at pKi ≥ 6 (e.g. *HTR2C*, *HTR2A*, *ADRA2A*, *CHRM1*), with GTEx neural TPM and marketed drugs | Descriptive | `research/trial_candidates.md` |
| ClinicalTrials.gov v2 scan (2026-12-10) | 0 open trials for post-drug sexual dysfunction; 68 open in Peyronie's, penile tissue engineering, small-fibre neuropathy | Descriptive | `research/open_trials.md` |
| Literature map | 522 records (63 core, 204 related, 255 adjacent), tagged by hypothesis and design | Descriptive; keyword tagging | `data/papers.*`, `docs/index.html` |

## Methods by analysis

**Literature map.** PubMed and Europe PMC queries in `pssd_atlas/config.toml`; ClinicalTrials.gov v2 API; tagging by keyword rules for scope, study design (PubMed publication types with text fallback; ~9% unclassified), hypothesis and candidate treatment (`pssd_atlas/classify.py`). Counts are a map of where to read, not a meta-analysis. Abstracts only.

**FAERS.** openFDA drug/event API, background restricted to reports with a mapped generic name (N = 18,410,528). Primary endpoint: MedDRA PTs `GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA` (no PSSD-specific PT exists). Exclusion universe: every report naming any of 8 SSRIs, 5 SNRIs, finasteride, dutasteride or isotretinoin removed from numerator and denominator. ROR with Woolf 95% CI, signal if a ≥ 3 and lower CI > 1; BCPNN IC with Norén (2013) shrinkage, signal if IC025 > 0. Comparators: bupropion, lamotrigine, lithium, buspirone (active psychiatric); metformin, atorvastatin, omeprazole, amoxicillin (non-psychiatric). Case-level audit of Primary Suspect role, monotherapy, age, sex, seriousness. Era split at 2019-06-01. Follows READUS-PV principles (Fusaroli et al. 2024); full checklist still to do (`research/preprint_checklist.md`).

**Transcriptome reanalysis.** DESeq2-normalised counts from the supplementary tables of PMID 39495228 (paroxetine; hypothalamus and NAc) and PMID 38493246 (finasteride; hypothalamus and hippocampus). Moderated t and Welch t with Benjamini-Hochberg; T0→T1 concordance with exact relabelling tests; power estimates. Tissue and sample labels in the paroxetine tables were inferred and re-checked at run time (see `analysis/REANALYSIS.md`).

**AlphaGenome.** `GeneMaskLFCScorer(RNA_SEQ)` on each variant's own gene, median over 30 brain, spinal cord and nerve tracks (liver for CYPs), 1 Mb interval; 30 common dbSNP promoter SNVs as negative controls. Reference-genome predictions only.

**CellGemma.** 4-bit `cellgemma-e4b` on curated ~60-gene cell sentences (DRG sensory neuron; hypothalamus/NAc neuron), 1 µM, 2 replicates per drug × context, active negative controls lamotrigine and buspirone.

## Limitations that apply throughout

- FAERS cannot measure persistence after stopping, incidence or causality; earlier SSRI use that was stopped before the report is invisible; augmentation (aripiprazole, quetiapine) and switching (mirtazapine, bupropion) confound; reporting rose after 2019 publicity; five endpoints across 13 drugs were screened without multiplicity correction.
- Population data point the other way for antipsychotics alone: persistent numbness in 1.0% of sedative/antipsychotic-only users vs 13.2% of antidepressant users (Pirani et al. 2025, survey).
- Animal data: n = 4 per group, two tissues, male rats, one group's data.
- Model outputs (AlphaGenome, CellGemma) are hypotheses with no patient data to test them against.
- 10 of 15 citations in `research/proposal.md` are verified at abstract level only.

## The proposed patient study

`research/proposal.md` sets out six hypotheses (H1 neurosteroids, H2 small-fibre/pudendal neuropathy, H3 reward circuit, H4 end-organ smooth-muscle loss, H5 gut-brain, H6/H6a hypothalamic set-point and 5-HT2C rebound), the current central-versus-peripheral evidence (section 2a), and a Stage B case-control design (20–30 patients including non-SSRI cases, matched controls) measuring QST, pudendal SEPs, skin biopsy, corneal confocal microscopy, penile Doppler, nocturnal erection monitoring, polysomnography with HRV, LC-MS/MS neurosteroids, stool microbiome and DNA. Ready-to-use instruments:

- `research/redcap_data_dictionary.csv`: REDCap data dictionary
- `research/biomarker_schema.json`: JSON Schema for the same variables
- `research/ehr_cohort_protocol.md`: SSRI-naive new-user EHR cohort (All of Us, TriNetX, UK Biobank, OMOP), the design that can test persistence after non-SSRI drugs

## Reproducing

```bash
python -m pssd_atlas update            # literature, trials, FAERS grid, targets (Python 3.11+, no dependencies)
python -m unittest                     # tests
python research/faers_publication.py   # main FAERS suite (openFDA, rate-limited; ~minutes)
python research/faers_stratified.py    # sex and Primary Suspect strata
python research/faers_bayesian.py      # IC from saved counts, no network
python research/open_trials.py         # ClinicalTrials.gov scan
python analysis/reanalysis.py --download DIR   # needs numpy, pandas, scipy, openpyxl
```

AlphaGenome scripts need your own non-commercial API key (`pip install alphagenome`); CellGemma needs a GPU (free Colab T4 works with `--4bit`). Query dates are recorded in each output file; openFDA counts change as reports are added.

`research/pssdsim_data_bundle.json` exports binding, expression, FAERS and model-prior data for the companion simulator [pssdsim](https://github.com/R0N1N9/pssdsim).

## Studies in progress and collaboration

`research/literature_update_2026-12.md` tracks the DAWN case-control study (Florey Institute), the PSSD Network registry, Melcangi lab rat work (female model, plasma miRNA), Monks/Csoka genital-stimulation and methylation work, and the expected 2026 consensus statement. `research/outreach_brief.md` is a one-page summary for research groups.

Code is MIT-licensed (see `LICENSE`). Issues and pull requests are welcome, especially full-text checks of the citations marked `[abstract-only]` and replication of the FAERS analysis in other databases.
