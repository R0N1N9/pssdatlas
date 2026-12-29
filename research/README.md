# Research proposal and genetics work

**Status: unverified draft.** Written from PubMed abstracts and model predictions. Citations have not been checked against full texts, and nothing here is a finding about any patient. It is not medical advice.

| File | Contents |
|---|---|
| `proposal.md` | Stratification-first research proposal with six hypotheses for persistent sexual and sensory dysfunction after psychotropic drugs, with emphasis on olanzapine, quetiapine and mirtazapine |
| `corpus.json`, `build_corpus.py` | 223 PubMed records behind the proposal, and the script that fetched them |
| `variants.csv` | 13 candidate DNA variants with GRCh38 coordinates (from dbSNP), evidence and PubMed IDs |
| `alphagenome_score.py` | Script that scores those variants with AlphaGenome (needs your own API key) |
| `alphagenome_results.md` | Results of the first scoring run and their limits |
| `alphagenome_followup.py` | Follow-up AlphaGenome script: Ensembl GRCh38 common-variant promoter negative controls (to calibrate `rs3813929`) and `SRD5A2` neural regulatory peak mapping (`DNASE`, `ATAC`, `CHIP_HISTONE`, `RNA_SEQ`) |
| `cellgemma_screen.py` | CellGemma (`google/cellgemma-e4b`) GPU virtual cross-class drug perturbation screen (SSRIs, mirtazapine, antipsychotics, 5-ARI/retinoid vs. active negative controls `lamotrigine`/`buspirone`) in DRG sensory and hypothalamus/NAc neuron contexts |
| `cross_class_analysis.py`, `cross_class_summary.md` | Cross-class FAERS disproportionality (olanzapine, quetiapine, mirtazapine vs. SSRIs & comparators), openFDA MedDRA PT check, and ChEMBL target overlap (`pKi >= 6.0`) |
| `faers_sensitivity.py`, `faers_sensitivity.csv`, `faers_sensitivity.json`, `faers_sensitivity.md` | FAERS co-prescription / masking sensitivity analysis removing all SSRI, SNRI, 5-ARI, and isotretinoin co-reports, plus case-level Primary Suspect & monotherapy audit for genital numbness |
| `faers_deep_dive.py`, `faers_deep_dive.json`, `faers_deep_dive.md` | Deep case-level FAERS audit (Primary Suspect, monotherapy, demographics, seriousness, year trends, co-reported symptom clusters) across mirtazapine, aripiprazole, quetiapine, and olanzapine |
| `faers_publication.py`, `faers_publication.csv`, `faers_publication.json`, `faers_publication.md`, `faers_forest_plot.svg` | Peer-review FAERS suite: active psychiatric comparators (`bupropion`, `lamotrigine`, `lithium`, `buspirone`), pre/post-June 2019 notoriety split, and SVG forest plot |
| `faers_stratified.py`, `faers_stratified.csv`, `faers_stratified.json`, `faers_stratified.md` | Primary-Suspect and Male/Female sex-stratified FAERS sensitivity analysis (`0/8` comparators signal in men vs. `4/4` focus drugs) |
| `faers_bayesian.py`, `faers_bayesian.csv`, `faers_bayesian.json`, `faers_bayesian.md` | Bayesian shrinkage (BCPNN information component, Norén 2013) on the same counts; olanzapine and quetiapine only marginal |
| `faers_ed_calibration.py`, `faers_ed_calibration.json`, `faers_ed_calibration.md` | Erectile dysfunction auto-screen signals compared with non-psychiatric comparator drugs; offline |
| `faers_libido_calibration.py`, `faers_libido_calibration.json`, `faers_libido_calibration.md` | Loss of libido auto-screen signals compared with non-psychiatric and psychiatric comparator drugs; offline |
| `preprint_checklist.md` | What is left before submitting `manuscript_faers.md` to medRxiv |
| `ehr_cohort_protocol.md` | Longitudinal SSRI-naive new-user EHR cohort protocol (RxNorm / ICD-10-CM) for NIH *All of Us*, TriNetX, or UK Biobank |
| `build_pssdsim_bundle.py`, `pssdsim_data_bundle.json` | Unified machine-readable JSON bundle consolidating ChEMBL `pKi`, GTEx neural TPMs, FAERS RORs, AlphaGenome priors, and CellGemma leads for downstream modeling (`pssdsim`) |
| `manuscript_faers.md` | Preprint-ready pharmacovigilance short report draft aligned with READUS-PV guidelines |
| `redcap_data_dictionary.csv`, `biomarker_schema.json` | IRB-ready REDCap data dictionary and JSON Schema for cross-class PSSD / non-SSRI stratification studies |
| `trial_candidates.py`, `trial_candidates.csv`, `trial_candidates.md` | Clinician-facing target-tractability & clinical-trial candidate matrix combining Open Targets, GTEx neural TPM, and ChEMBL cross-class binding |
| `outreach_brief.md` | 1-page Researcher Outreach Brief + tailored email templates for academic labs and advocacy cohorts |
| `open_trials.py`, `open_trials.csv`, `open_trials.md` | ClinicalTrials.gov v2 query for open recruiting trials (Peyronie's, penile tissue engineering, small-fibre neuropathy, post-drug sexual dysfunction) plus explicit lookup of `NCT03463239` |
| `verify_proposal.py`, `fulltext_verification.md`, `fulltext_verification.json` | Europe PMC / PubMed full-text availability and verification audit for all 15 PMIDs cited in `proposal.md` |
| `literature_update_2026-12.md` | 2025-2026 results (ICS 2026, Goldstein 2025, Cioffi 2026, Pirani 2025, World Congress 2026) and a tracker of studies in progress (DAWN, PSSD Network registry, Melcangi, Monks/Csoka, consensus statement) |
| `HANDOFF.md` | Next steps: FAERS disproportionality, open trials, transcriptome reanalysis, full-text verification, variant scoring |
