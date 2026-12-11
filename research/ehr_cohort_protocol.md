# Longitudinal EHR Cohort Protocol: SSRI-Naive Non-SSRI Psychotropics and Persistent Sexual / Sensory Dysfunction

**Purpose:** Ready-to-run observational cohort specification for **NIH *All of Us* Researcher Workbench**, **TriNetX**, **UK Biobank**, or institutional OMOP CDM databases.  
**Why this study is decisive:** Spontaneous reporting (FAERS) cannot rule out *prior* SSRI/finasteride exposure discontinued before the reported event, nor can it confirm symptom persistence after stopping the drug. A new-user, active-comparator longitudinal EHR cohort with a strict washout/prior-SSRI exclusion solves both limitations.

---

## 1. Study Design
- **Design:** Retrospective new-user, active-comparator cohort study (OMOP CDM / ICD-10-CM / RxNorm).
- **Index Date (`t = 0`):** First outpatient prescription fill for an exposed or active-comparator psychotropic after `≥ 365` days of continuous prior EHR observation.
- **Strict Prior-Exposure Exclusion (Core Innovation):** Exclude any participant with **any** prescription record at any time prior to `t = 0` (or during follow-up) for:
  - Any **SSRI** (fluoxetine, sertraline, paroxetine, citalopram, escitalopram, fluvoxamine, vilazodone, vortioxetine)
  - Any **SNRI** (venlafaxine, desvenlafaxine, duloxetine, levomilnacipran)
  - Any **5-alpha-reductase inhibitor** (finasteride, dutasteride) or **isotretinoin**
  - Any baseline sexual dysfunction, pelvic/spinal neuropathy, or prostatectomy prior to `t = 0`.

## 2. Exposure Cohorts (RxNorm Ingredient Concept IDs / Names)
- **Primary Exposure Arms (SSRI-naive new users):**
  1. `mirtazapine` (RxNorm `15996`)
  2. `olanzapine` (RxNorm `61381`)
  3. `quetiapine` (RxNorm `51272`)
  4. `aripiprazole` (RxNorm `89013`)
- **Active Psychiatric Comparator Arms (SSRI-naive new users; controls for psychiatric indication):**
  1. `lamotrigine` (RxNorm `28439`) — `0` FAERS genital-numbness reports in `102,865` clean reports
  2. `buspirone` (RxNorm `1827`) — `0` FAERS genital-numbness reports in `5,889` clean reports
- **Positive Benchmark Arm:** SSRI new users (`sertraline`, `escitalopram`, `paroxetine`) with no prior 5-ARI/isotretinoin.

## 3. Outcomes (ICD-10-CM / SNOMED-CT)
- **Primary Post-Discontinuation Composite (`≥ 90` days after last day of medication supply, no active refill):**
  - `N52.9` / `N52.8` (Erectile dysfunction, unspecified / other)
  - `F52.0` (Hypoactive sexual desire disorder)
  - `F52.31` / `F52.32` (Female / Male orgasmic disorder)
  - `F52.8` / `F52.9` (Other / unspecified sexual dysfunction)
  - `R20.1` / `R20.0` (Hypoesthesia / anesthesia of skin — paired with urology/gynecology/pelvic encounter)
  - `G62.9` / `G60.8` (Small-fiber / peripheral neuropathy)
- **Secondary Central / Sleep Outcomes (H6 test):**
  - New-onset persistent `G47.00` / `G47.09` (Insomnia) + `R41.89` (Cognitive symptoms) + `F48.1` (Depersonalization-derealization) persisting `≥ 90` days post-discontinuation.
- **Proxies for Enduring Sexual Dysfunction (as in Ben-Sheetrit et al. 2023):**
  - New outpatient prescription of `sildenafil` / `tadalafil` (PDE5 inhibitors) initiated `≥ 90` days *after* discontinuing the index psychotropic in men aged `18–49` with no vascular/diabetes indication.

## 4. Propensity Score Matching & Statistical Plan
- **Matching:** 1:1 or 1:2 propensity-score matching on age, sex, race/ethnicity, BMI, baseline depression/bipolar/anxiety/psychosis ICD-10 diagnosis, baseline insomnia, smoking, diabetes, hypertension, and healthcare utilization in the prior 12 months.
- **Estimator:** Cox proportional hazards model (Hazard Ratio + 95% CI) and Kaplan–Meier cumulative incidence from `90` days post-discontinuation through `36` months (censoring at any subsequent SSRI/SNRI/5-ARI initiation).
- **Genomics Add-On (NIH *All of Us* / UK Biobank):** Test whether hemizygous male carriers of `HTR2C` `rs3813929` (`chrX:114584047 C>T`) have elevated post-discontinuation sexual/sleep dysfunction hazard within the olanzapine/quetiapine/mirtazapine arms.
