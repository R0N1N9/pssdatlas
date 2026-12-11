# Unmasking Genital Numbness Signals for Non-SSRI Psychotropics in FAERS: A Co-Prescription, Active-Comparator, and Temporal Sensitivity Study

**Status:** Draft (`2026-12-11`), not yet submitted. Bayesian shrinkage, expanded limitations and references added; see `preprint_checklist.md` for what is still needed before a medRxiv submission.  
**Code & Data Repository:** https://github.com/R0N1N9/pssdatlas (`research/faers_sensitivity.py`, `research/faers_deep_dive.py`, `research/faers_publication.py`, `research/faers_bayesian.py`)

---

## Abstract

**Background:** Enduring genital numbness (hypoaesthesia/anaesthesia) is the hallmark clinical feature of post-SSRI sexual dysfunction (PSSD) and is also reported in post-finasteride syndrome (PFS). Patients increasingly report the same sensory and sexual phenotype after non-SSRI psychotropics—including mirtazapine and atypical antipsychotics—that do not strongly inhibit the serotonin transporter (`SERT`). Standard spontaneous-reporting analyses may miss these signals due to competition/masking bias from SSRIs and finasteride.

**Methods:** Using the openFDA Adverse Event Reporting System (FAERS; `18,410,528` mapped reports through December 2026), we performed a disproportionality analysis (Reporting Odds Ratio, ROR, with 95% CI; signal threshold `a ≥ 3` and lower CI `> 1.0`) for a composite genital-numbness endpoint (`GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`) and secondary sexual/emotional endpoints. To eliminate co-prescription inheritance and competition masking, we removed every report listing any SSRI, SNRI, 5-alpha-reductase inhibitor (finasteride, dutasteride), or isotretinoin from both drug counts and the background population (`n_clean = 17,424,886`). We evaluated five focus non-SSRI psychotropics (`mirtazapine`, `aripiprazole`, `olanzapine`, `quetiapine`, `risperidone`) against four active psychiatric comparators (`bupropion`, `lamotrigine`, `lithium`, `buspirone`) and four non-psychiatric comparators (`metformin`, `atorvastatin`, `omeprazole`, `amoxicillin`), conducted a case-level Primary Suspect and monotherapy audit, and stratified reports before vs. after the June 2019 European Medicines Agency (EMA) PSSD label warning (`n_pre = 8,591,357`; `n_post = 8,833,227`).

**Results:** No MedDRA Preferred Term for `"POST-SSRI SEXUAL DYSFUNCTION"` exists in FAERS (`0` reports). In the SSRI/SNRI/5-ARI-excluded universe, statistically significant genital-numbness signals were unmasked for **mirtazapine** (`a = 23`, ROR `25.70`, 95% CI `16.76–39.39`; `12` strict single-drug monotherapy cases), **aripiprazole** (`a = 14`, ROR `9.82`, CI `5.73–16.81`; `3` strict monotherapy), **olanzapine** (`a = 5`, ROR `3.85`, CI `1.59–9.31`; `5/5` non-SSRI, `4` Primary Suspect, `1` strict monotherapy), and **quetiapine** (`a = 7`, ROR `3.37`, CI `1.59–7.15`; `5` Primary Suspect), whereas **risperidone** (`a = 2`, ROR `1.15`) did not signal. Among active psychiatric comparators, **lamotrigine** (`102,865` clean reports) and **buspirone** (`5,889`) had **0** genital-numbness cases, **lithium** (`a = 2`) did not meet signal criteria, and **bupropion** signaled (`a = 10`, ROR `6.16`, CI `3.27–11.58`), consistent with known SSRI-to-bupropion switch/protopathic confounding. **0/4** non-psychiatric comparators signaled (ROR `0.59–1.60`). Temporal stratification showed sharp post-2019 reporting increases across antidepressants and antipsychotics—indicating substantial awareness/notoriety effects—although mirtazapine (`ROR 5.77`) and olanzapine (`ROR 3.93`) already showed elevated point estimates before June 2019.

**Conclusions:** Genital-numbness reports linked to mirtazapine and atypical antipsychotics are not solely artefacts of concurrent SSRI/finasteride co-prescription or general psychiatric morbidity, though post-2019 awareness and unrecorded prior SSRI switches likely contribute. Prospective PSSD biomarker studies and registries should explicitly record and include non-SSRI psychotropic exposures rather than restricting eligibility to SSRIs/SNRIs.

---

## 1. Introduction

Post-SSRI sexual dysfunction (PSSD) is characterized by enduring sexual and somatic sensory impairment—most distinctively genital hypoaesthesia or anaesthesia—persisting `≥ 3` months after discontinuing serotonin reuptake inhibitors (Healy et al., 2022). Mechanistic hypotheses have historically centered on `SERT` blockade and `5-HT1A` receptor desensitization. However, patients and clinicians occasionally describe an indistinguishable phenotype (genital numbness, anorgasmia, loss of libido, emotional blunting, cognitive impairment, and sleep disruption) after **mirtazapine** (a noradrenergic and specific serotonergic antidepressant that antagonizes `α2`, `5-HT2A/2C`, `5-HT3`, and `H1`) and **atypical antipsychotics** (`olanzapine`, `quetiapine`, `aripiprazole`).

Because spontaneous adverse-event databases are heavily dominated by SSRI and finasteride reports for genital numbness, standard disproportionality analyses suffer from **competition (masking) bias**: huge case counts in one drug class inflate the background rate and suppress signals in smaller classes. Conversely, unadjusted analyses of non-SSRI psychotropics suffer from **co-prescription confounding**, since patients frequently co-use SSRIs alongside mirtazapine or antipsychotics. We designed a transparent, fully reproducible openFDA sensitivity study to disentangle these biases.

---

## 2. Methods

### 2.1 Data Source and Reporting Standard
We queried the public openFDA Drug Adverse Event API (`https://api.fda.gov/drug/event.json`) on December 10, 2026, restricting the background population to reports with mapped generic names (`_exists_:patient.drug.openfda.generic_name`, `N = 18,410,528`). Analyses follow key principles of the READUS-PV guidelines for disproportionality studies: explicit background definition, active and negative comparators, masking/co-prescription adjustment, case-level role verification, and temporal notoriety stratification.

### 2.2 Outcomes and Exclusion Universe
We first verified whether MedDRA Preferred Terms (PTs) explicitly naming `"POST-SSRI SEXUAL DYSFUNCTION"`, `"PERSISTENT SEXUAL DYSFUNCTION"`, or `"POST-FINASTERIDE SYNDROME"` exist in FAERS (all returned `0` reports). Our primary endpoint was therefore the composite of **`GENITAL HYPOAESTHESIA`** or **`GENITAL ANAESTHESIA`**; secondary endpoints were each PT individually, **`EMOTIONAL POVERTY`**, and **`SEXUAL DYSFUNCTION`**.

To address both co-prescription confounding and masking bias simultaneously, we constructed a **confounder-excluded universe** (`n_clean = 17,424,886`) by excluding every FAERS report mentioning any of 16 drugs known to dominate genital-numbness reporting: 8 SSRIs (`sertraline`, `fluoxetine`, `paroxetine`, `citalopram`, `escitalopram`, `fluvoxamine`, `vilazodone`, `vortioxetine`), 5 SNRIs (`venlafaxine`, `desvenlafaxine`, `duloxetine`, `levomilnacipran`, `milnacipran`), 2 5-ARIs (`finasteride`, `dutasteride`), and `isotretinoin`. Exclusions were applied identically to both the drug numerator and the background denominator.

### 2.3 Comparators, Case Audit, and Temporal Split
We evaluated 5 focus non-SSRI psychotropics (`mirtazapine`, `aripiprazole`, `olanzapine`, `quetiapine`, `risperidone`), 4 **active psychiatric comparators** (`bupropion`, `lamotrigine`, `lithium`, `buspirone`) to test psychiatric indication confounding, and 4 **non-psychiatric negative controls** (`metformin`, `atorvastatin`, `omeprazole`, `amoxicillin`). Disproportionality was quantified via ROR with Woolf 95% confidence intervals; a screening signal required `a ≥ 3` and `ROR lower 95% CI > 1.0`.

For `mirtazapine`, `aripiprazole`, `olanzapine`, and `quetiapine`, we retrieved all individual anonymized FAERS records coded with `GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA` to audit Primary Suspect designation (`drugcharacterization = 1`), strict single-drug monotherapy, age, sex, and seriousness/disability flags. Finally, we stratified the clean universe before (`2004-01-01` to `2019-05-31`, `n = 8,591,357`) vs. after (`2019-06-01` to `2026-12-31`, `n = 8,833,227`) the EMA's June 2019 PSSD label update to evaluate notoriety bias.

### 2.4 Bayesian Shrinkage
Because most focus-drug cells contain fewer than 25 reports, we also computed the information component (IC) with closed-form shrinkage, IC = log2((a + 0.5) / (E + 0.5)) with E the count expected under independence, and its 95% credibility interval from the Gamma(a + 0.5, E + 0.5) distribution (Norén et al., 2013). A signal required IC025 > 0. The IC was computed from the same 2×2 counts as the ROR (`research/faers_bayesian.py`); no additional queries were made.

---

## 3. Results

### 3.1 Unmasking in the SSRI/SNRI/5-ARI-Excluded Universe
In unadjusted FAERS (`data/faers.csv`), `olanzapine` (`ROR 0.90`, CI `0.37–2.16`) and `quetiapine` (`ROR 1.34`, CI `0.77–2.31`) did not signal for `GENITAL HYPOAESTHESIA`. Once SSRI/SNRI/5-ARI/isotretinoin reports were removed from both drug and background counts, statistically significant composite genital-numbness signals emerged for **mirtazapine** (`a = 23`, ROR `25.70`, CI `16.76–39.39`), **aripiprazole** (`a = 14`, ROR `9.82`, CI `5.73–16.81`), **olanzapine** (`a = 5`, ROR `3.85`, CI `1.59–9.31`), and **quetiapine** (`a = 7`, ROR `3.37`, CI `1.59–7.15`), while **risperidone** (`a = 2`, ROR `1.15`) did not signal (Figure 1, Table 1).

![Figure 1: FAERS Genital Numbness Forest Plot](faers_forest_plot.svg)

**Table 1. Genital numbness composite (`GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`) in the SSRI/SNRI/5-ARI-excluded universe (`n_clean = 17,424,886`).**

| Drug | Group | Clean drug reports | Cases (`a`) | ROR (95% CI) | Signal |
|---|---|---:|---:|---|---|
| **mirtazapine** | Focus (NaSSA) | 61,940 | 23 | 25.70 (16.76–39.39) | Yes |
| **aripiprazole** | Focus (Antipsychotic) | 95,054 | 14 | 9.82 (5.73–16.81) | Yes |
| **olanzapine** | Focus (Antipsychotic) | 83,826 | 5 | 3.85 (1.59–9.31) | Yes |
| **quetiapine** | Focus (Antipsychotic) | 134,378 | 7 | 3.37 (1.59–7.15) | Yes |
| **risperidone** | Focus (Antipsychotic) | 111,013 | 2 | 1.15 (0.29–4.61) | No |
| **bupropion** | Active psych comparator | 106,545 | 10 | 6.16 (3.27–11.58) | Yes |
| **lamotrigine** | Active psych comparator | 102,865 | 0 | — | No |
| **lithium** | Active psych comparator | 31,091 | 2 | 4.11 (1.02–16.53) | No |
| **buspirone** | Active psych comparator | 5,889 | 0 | — | No |
| **metformin** | Non-psych comparator | 386,693 | 6 | 0.99 (0.44–2.22) | No |
| **atorvastatin** | Non-psych comparator | 215,965 | 2 | 0.59 (0.15–2.35) | No |
| **omeprazole** | Non-psych comparator | 362,803 | 9 | 1.60 (0.82–3.10) | No |
| **amoxicillin** | Non-psych comparator | 88,300 | 1 | 0.72 (0.10–5.12) | No |

### 3.2 Case-Level Primary Suspect and Monotherapy Audit
Across all individual genital-numbness reports (`GENITAL HYPOAESTHESIA` / `GENITAL ANAESTHESIA`):
- **Mirtazapine (`n = 35`):** `28` Primary Suspect, `21` Primary Suspect with zero SSRI/SNRI/5-ARI co-reported, **`12` strict single-drug monotherapy**; median age `31.0` years (`17–69`), `28M / 5F / 2Unk`, `34/35` serious, `14/35` disabling.
- **Aripiprazole (`n = 23`):** `15` Primary Suspect, `11` Primary Suspect with zero SSRI/SNRI/5-ARI, **`3` strict monotherapy**; median age `35.0` years (`21–46`), `20M / 3F`, `23/23` serious, `13/23` disabling.
- **Quetiapine (`n = 13`):** `6` Primary Suspect, `5` Primary Suspect with zero SSRI/SNRI/5-ARI, `0` strict monotherapy; median age `39.0` years (`27–66`), `11/13` serious, `5/13` disabling.
- **Olanzapine (`n = 5`):** `4` Primary Suspect, **`5/5` zero SSRI/SNRI/5-ARI**, **`1` strict monotherapy**; median age `33.5` years (`29–38`), `5M / 0F`, `4/5` serious, `1/5` disabling.

### 3.3 Temporal Stratification (Pre- vs. Post-June 2019 EMA PSSD Warning)
Reporting volume increased sharply after June 2019 across focus drugs and `bupropion`:
- **Mirtazapine:** `2` pre-2019 cases (`ROR 5.77`, CI `1.42–23.42`) → `21` post-2019 cases (`ROR 38.60`, CI `24.47–60.88`).
- **Olanzapine:** `2` pre-2019 cases (`ROR 3.93`, CI `0.97–15.94`) → `3` post-2019 cases (`ROR 3.99`, CI `1.27–12.48`).
- **Aripiprazole:** `0` pre-2019 → `14` post-2019 (`ROR 21.09`, CI `12.22–36.40`).
- **Quetiapine:** `1` pre-2019 (`ROR 1.11`) → `6` post-2019 (`ROR 5.67`, CI `2.51–12.81`).
- **Bupropion:** `1` pre-2019 (`ROR 1.51`) → `9` post-2019 (`ROR 9.85`, CI `5.04–19.27`).
- **Lamotrigine & buspirone:** `0` pre-2019 and `0` post-2019.

### 3.4 Sex-Stratified Sensitivity Analysis (`research/faers_stratified.md`)
Stratifying the SSRI/SNRI/5-ARI-excluded universe by biological sex (`male n = 5,999,650`, `177` numbness reports; `female n = 9,219,630`, `76` numbness reports) sharpened the contrast against active psychiatric comparators:
- **Mirtazapine** signaled in **both** men (`a = 20`, ROR `30.90`, CI `19.40–49.21`) and women (`a = 3`, ROR `11.62`, CI `3.66–36.86`).
- In the **male** stratum, **all four focus drugs signaled**—**mirtazapine** (`30.90`), **aripiprazole** (`12.43`, CI `6.92–22.34`), **olanzapine** (`4.38`, CI `1.80–10.66`), and **quetiapine** (`4.03`, CI `1.79–9.10`)—while **0/8 comparators** (including `bupropion`: `a = 2`, ROR `2.58`, CI `0.64–10.38`; `lamotrigine`: `0`; `lithium`: `1`; `buspirone`: `0`; plus all 4 non-psych controls) met signal criteria. `Bupropion`'s overall signal was concentrated in the female stratum (`a = 6`, ROR `11.66`).

### 3.5 Bayesian Shrinkage (`research/faers_bayesian.md`)
IC and ROR agreed on signal status for all 65 drug-endpoint pairs. For the composite genital-numbness endpoint, shrinkage left the mirtazapine (IC `4.00`, 95% CrI `3.35` to `4.52`) and aripiprazole (IC `2.86`, `2.01` to `3.52`) signals clearly positive, but the olanzapine (IC `1.60`, `0.07` to `2.59`) and quetiapine (IC `1.52`, `0.26` to `2.40`) signals only just exceeded the threshold. Bupropion also signaled (IC `2.27`, `1.24` to `3.03`). The olanzapine and quetiapine signals therefore rest on 5 and 7 reports and should be described as weak.

---

## 4. Discussion

Three insights emerge from this sensitivity framework. First, **competition masking** in full FAERS hid statistically significant genital-numbness signals for olanzapine and quetiapine and attenuated mirtazapine's ROR by nearly five-fold (`5.48` → `21.92` for `GENITAL HYPOAESTHESIA`). Second, **active psychiatric comparators refute pure indication confounding**: `lamotrigine` (`102,865` clean reports) and `buspirone` generated zero genital-numbness cases in either era, whereas `bupropion` signaled post-2019 (`ROR 6.16`), illustrating classic protopathic/switch confounding because bupropion is widely prescribed as an antidote or switch option for patients with existing SSRI-induced sexual dysfunction. Importantly, mirtazapine's signal (`ROR 25.70`) exceeded bupropion's by more than four-fold and included `12` strict single-drug monotherapy cases. Third, **notoriety bias is real and must be weighed honestly**: post-2019 reporting surged after the EMA's PSSD warning, yet elevated pre-2019 point estimates for mirtazapine (`5.77`) and olanzapine (`3.93`)—paired with zero cases for lamotrigine—argue against pure publicity artefact.

Pharmacologically, convergence across SSRIs, mirtazapine, olanzapine, quetiapine, and aripiprazole challenges `SERT`-only models and motivates testing shared downstream mechanisms: neuroactive steroid (`allopregnanolone`/`SRD5A2`) disruption, `HTR2A`/`HTR2C`/`HTR7`/`ADRA2A`/`HRH1` receptor-adaptation cascades, hypothalamic sleep–autonomic coupling, and peripheral small-fiber sensory neuropathy.

### Limitations
FAERS spontaneous reports cannot establish causality, true incidence, or whether symptoms persisted after drug discontinuation. Most critically, FAERS does not capture *historical* SSRI or finasteride exposures discontinued prior to the reported event, so sequential-switch confounding cannot be excluded for mirtazapine, aripiprazole, or bupropion without longitudinal electronic health record (EHR) or prospective cohort data. Small case counts (`a = 5` to `23`) yield wide confidence intervals; after Bayesian shrinkage the olanzapine and quetiapine signals are only marginally above threshold (section 3.5).

Further limits a reviewer will raise:
- **Augmentation and switching.** Aripiprazole and quetiapine are widely used to augment antidepressants, and mirtazapine is often added to or substituted for an SSRI. An SSRI stopped before the reported event is invisible in FAERS, so the excluded universe removes concurrent but not previous SSRI exposure. Bupropion's signal shows this mechanism operating.
- **Population evidence pointing the other way.** In a 2022 survey of 2,179 young people in the US and Canada who had used psychiatric medication, persistent genital numbness after stopping was reported by 13.2% of antidepressant users but 1.0% of those who had used sedatives or antipsychotics only (Pirani et al., 2025). Mirtazapine falls inside the antidepressant group there. The antipsychotic signals here are compatible with a rare effect but cannot establish it.
- **Persistence is not captured.** The endpoint is genital numbness at any time, not numbness persisting after discontinuation, which is what defines PSSD (Healy et al., 2022).
- **Notoriety.** Most focus-drug cases were reported after June 2019 (section 3.3); stimulated reporting may differ by drug class.
- **Multiplicity.** Five endpoints across 13 drugs were screened without correction; the composite endpoint was prespecified as primary.

---

## 5. Data and Code Availability
All collection scripts, raw count tables, case-audit outputs, and the SVG forest plot are openly available under MIT / CC BY 4.0 at https://github.com/R0N1N9/pssdatlas (`research/`).

---

## References

1. Healy D, Bahrick A, Bak M, et al. Diagnostic criteria for enduring sexual dysfunction after treatment with antidepressants, finasteride and isotretinoin. *Int J Risk Saf Med.* 2022;33(1):65-76. doi:10.3233/JRS-210023
2. Fusaroli M, Salvo F, Begaud B, et al. The Reporting of a Disproportionality Analysis for Drug Safety Signal Detection Using Individual Case Safety Reports in PharmacoVigilance (READUS-PV): development and statement. *Drug Saf.* 2024;47(6):575-584. doi:10.1007/s40264-024-01421-9
3. Norén GN, Hopstadius J, Bate A. Shrinkage observed-to-expected ratios for robust and transparent large-scale pattern discovery. *Stat Methods Med Res.* 2013;22(1):57-69. doi:10.1177/0962280211403604
4. Pirani et al. Antidepressant use and persistent genital numbness in young people (UnACoRN survey). *Soc Psychiatry Psychiatr Epidemiol.* 2025. `[full citation and DOI to be checked against the original]`
