# Researcher Outreach Brief: Persistent Sexual and Sensory Dysfunction Across Non-SSRI Psychotropics

**Repository:** https://github.com/R0N1N9/pssdatlas  
**Live Interactive Atlas:** https://r0n1n9.github.io/pssdatlas/  
**Preprint Draft:** `research/manuscript_faers.md` | **REDCap Schema:** `research/redcap_data_dictionary.csv`  
**Date:** 2026-12-10  
**Scope:** Open, reproducible desk-research package and stratification-first biomarker study proposal covering persistent post-drug sexual and sensory dysfunction after **SSRIs/SNRIs, atypical antipsychotics (olanzapine, quetiapine, aripiprazole), and mirtazapine**.

---

## 1. The Scientific Gap
Persistent sexual and sensory dysfunction after stopping medication (genital numbness/hypoaesthesia, loss of erogenous sensation, absent spontaneous/nocturnal erections, anhedonia, cognitive blunting) is studied almost exclusively after SSRIs/SNRIs (PSSD) or finasteride (PFS). Yet patients report the same core syndrome after **olanzapine, quetiapine, aripiprazole, and mirtazapine**—drugs that do **not** strongly inhibit `SERT` and actively **antagonize `5-HT2A`/`5-HT2C`** (mirtazapine is even used to treat acute SSRI sexual side effects).

This cross-class convergence is a high-leverage mechanistic filter: any pathway shared by SSRIs, antipsychotics, and mirtazapine narrows candidate biology away from `SERT` blockade alone.

## 2. Completed Stage A Desk-Research Findings (All Code & Data Open in Repo)
1. **FDA FAERS Co-Prescription & Masking Sensitivity Analysis (`research/faers_sensitivity.md`, `research/faers_deep_dive.md`):**
   - No `"POST-SSRI SEXUAL DYSFUNCTION"` MedDRA Preferred Term exists in openFDA (`0` reports); the closest coded PTs are `GENITAL HYPOAESTHESIA` (`1,021` total reports) and `GENITAL ANAESTHESIA` (`269`).
   - Removing all reports co-listing any SSRI, SNRI, 5-ARI (finasteride/dutasteride), or isotretinoin from **both** drug counts and the background universe (`17,424,886` clean reports) unmasks statistically significant `GENITAL HYPOAESTHESIA` signals for:
     - **Mirtazapine:** `a = 19`, ROR **21.92** (95% CI `13.74–34.97`); `GENITAL ANAESTHESIA` `a = 4`, ROR **140.17** (`42.21–465.50`); `21/35` Primary Suspect with zero SSRI/SNRI/5-ARI co-reported, **`12` strict single-drug monotherapy cases** (median age `31.0`, `14/35` marked disabling).
     - **Aripiprazole:** `a = 14`, ROR **10.29** (`6.01–17.64`); `11/23` Primary Suspect with zero SSRI/SNRI/5-ARI, `3` strict monotherapy (median age `35.0`, `13/23` disabling).
     - **Olanzapine:** `a = 5`, ROR **4.02** (`1.66–9.75`); **5/5** had zero SSRI/SNRI/5-ARI co-reported (`4/5` Primary Suspect, `1` strict monotherapy; median age `33.5`).
     - **Quetiapine:** `a = 7`, ROR **3.53** (`1.67–7.48`); `5/13` Primary Suspect with zero SSRI/SNRI/5-ARI.
     - **Active psychiatric comparators (`research/faers_publication.md`):** **lamotrigine** (`102,865` clean reports) and **buspirone** (`5,889`) had **0** genital-numbness cases in both pre- and post-2019 eras; **lithium** (`2` cases) did not signal; **bupropion** signaled post-2019 (`10` cases, ROR `6.16`, classic SSRI-switch/protopathic confounding), while **mirtazapine** (`ROR 25.70`) exceeded bupropion by `>4×`.
     - **Negative controls (metformin, atorvastatin, omeprazole, amoxicillin):** **0/4** show a signal on `GENITAL HYPOAESTHESIA` (ROR `0.61–1.67`), `GENITAL ANAESTHESIA` (`0` clean cases), or `EMOTIONAL POVERTY`.
   - *Explicit limits:* Spontaneous reports cannot confirm post-withdrawal persistence or rule out unrecorded prior SSRI use.
2. **Public Transcriptomic Gap & Reanalysis (`analysis/GEO_CATALOGUE.md`, `analysis/REANALYSIS.md`):**
   - Screening `400` GEO series (`294` drug-confirmed) across 17 drugs found **0** datasets profiling sensory ganglia (DRG), spinal cord, or genital tissue, and **0** adult washout datasets for antipsychotics or mirtazapine.
   - Re-analysis of the Melcangi/Giatti rat paroxetine and finasteride withdrawal normalized counts (`n = 4`/group) with moderated and Welch t-tests found **0** genes passing genome-wide `FDR < 0.10`, with a suggestive directional carry-over in paroxetine nucleus accumbens (`p = 0.029` exact relabelling test for top 500 T0 genes) and none in hypothalamus—underscoring why larger-`n` and peripheral sensory-tissue datasets are urgently needed.
3. **Open Clinical Trials Scan (`research/open_trials.md`):**
   - ClinicalTrials.gov v2 (`2026-12-10`) shows **0** open recruiting/not-yet-recruiting trials for post-drug sexual dysfunction, versus `68` open trials across Peyronie's disease (`16`), penile tissue engineering (`24`, incl. Wake Forest `NCT03463239`), and small-fibre neuropathy (`29`).
4. **ChEMBL Target Overlap & Genetics Groundwork (`research/cross_class_summary.md`, `research/alphagenome_results.md`):**
   - Cross-class binding (`pKi ≥ 6.0`) converges on `HTR2A`, `HTR2C`, `HRH1`, `ADRA2A/C`, `CHRM1/4`, plus `HTR7` across all three of `{olanzapine, quetiapine, mirtazapine}`.
   - AlphaGenome regulatory scoring (`research/alphagenome_results.md`) ranked the X-linked `HTR2C` promoter variant `rs3813929` (`-759 C/T`) **#2 of 31 (`96.7th` percentile, median LFC `+0.0538`)** against 30 promoter dbSNP negative controls (~12× typical promoter noise), and predicted that the `SRD5A2` promoter (`chr2:31,580,000–31,581,500`) sits in a strongly **`H3K27me3`-enriched (Polycomb-repressed)** chromatin state in baseline adult brain and spinal cord—a testable mechanistic bridge to CSF-specific `SRD5A2` DNA methylation (PMID `31272082`).

## 3. Proposed Stage B Collaboration: Stratification-First Biomarker Study
Rather than treating persistent post-drug patients as one homogeneous syndrome, we propose a small matched case-control study (`20–30` patients **explicitly including non-SSRI antipsychotic/mirtazapine cases** vs. matched controls) testing whether patients separate into objective biomarker subgroups:
- **H1 (Neurosteroids):** LC-MS/MS neuroactive steroid panel (plasma; CSF in specialized research centers).
- **H2 (Peripheral/SFN):** Genital quantitative sensory testing (QST), pudendal evoked potentials, skin biopsy / corneal confocal microscopy.
- **H5 (Gut-brain axis):** Stool 16S/shotgun sequencing, SCFAs (butyrate), faecal calprotectin + diet log.
- **H6 (Sleep–erection / autonomic coupling):** Polysomnography + nocturnal erection monitoring + HRV + morning cortisol/testosterone.
- **Genetics:** Consented biobanked DNA for sequencing and regulatory variant testing (`HTR2C`, `SRD5A2`, pharmacogenes).

---

## 4. Tailored Outreach Email Templates

### A. Prof. Roberto C. Melcangi / University of Milan (Neurosteroids, Transcriptomics, Gut–Brain Axis)
> **Subject:** Open cross-class FAERS & GEO reanalysis extending PSSD/PFS work to antipsychotics and mirtazapine
>
> Dear Prof. Melcangi,
>
> I follow your group's work on paroxetine and finasteride withdrawal closely—particularly your neuroactive steroid, gut-brain axis, and hypothalamic/NAc RNA-seq studies (PMIDs 34325207, 36358917, 39495228, 40723915).
>
> I have built an open, reproducible evidence map and analysis repository (**PSSD Atlas**: https://github.com/R0N1N9/pssdatlas) that explicitly tracks persistent sexual and sensory dysfunction across both SSRIs and **non-SSRI psychotropics (mirtazapine, olanzapine, quetiapine, aripiprazole)**. Two findings from our open desk research may interest your team:
> 1. In an openFDA FAERS co-prescription sensitivity analysis removing every report that co-lists an SSRI, SNRI, 5-ARI, or isotretinoin (`17.4M` clean reports), statistically significant `GENITAL HYPOAESTHESIA` signals emerge for **mirtazapine** (`19` clean cases, ROR `21.92`, including `12` strict single-drug monotherapy reports), **aripiprazole** (`14` cases, ROR `10.29`), **olanzapine** (`5/5` non-SSRI, ROR `4.02`), and **quetiapine** (`7` cases, ROR `3.53`), while `0/4` negative-control comparators signal.
> 2. We re-analyzed your published paroxetine and finasteride withdrawal supplementary count tables (`analysis/REANALYSIS.md`) and catalogued `294` GEO drug series (`analysis/GEO_CATALOGUE.md`), documenting the complete absence of public adult washout transcriptomes for antipsychotics/mirtazapine and sensory-ganglia tissue.
>
> Would anyone in your group be open to reviewing our short stratification-first study proposal (`research/proposal.md`) or advising on whether neurosteroid / gut-axis assays could be extended to non-SSRI psychotropic withdrawal models or human cohorts?
>
> Best regards,  
> [Your Name]

### B. Dr. Anne Louise Oaklander / Small-Fiber Neuropathy Investigators (Peripheral Sensory Arm)
> **Subject:** Genital hypoaesthesia signals after non-SSRI psychotropics & SFN stratification proposal
>
> Dear Dr. Oaklander,
>
> Your work demonstrating small-fiber neuropathy in unexplained genital sensory loss (PMID 28870595) is central to one of the main testable hypotheses for persistent post-psychotropic genital numbness (PSSD and related syndromes).
>
> We compiled an open-source research repository (**PSSD Atlas**: https://github.com/R0N1N9/pssdatlas) showing (1) zero public GEO transcriptomic datasets in dorsal root ganglia or genital sensory nerves after SSRIs, antipsychotics, or mirtazapine, and (2) unmasked FDA FAERS disproportionality signals for `GENITAL HYPOAESTHESIA` / `GENITAL ANAESTHESIA` even after excluding SSRI/SNRI/5-ARI co-prescriptions—including `12` strict single-drug mirtazapine monotherapy reports and primary-suspect antipsychotic cases.
>
> We are drafting a small stratification-first biomarker protocol (`research/proposal.md`) pairing genital QST, corneal confocal microscopy, and skin biopsy with neuroendocrine and sleep-erection measures. I would be grateful for any brief feedback on the most informative, standardized peripheral sensory endpoints to include.
>
> Best regards,  
> [Your Name]

### C. PSSD Network / DAWN Study Team (Patient Advocacy & Matched Case-Control Cohorts)
> **Subject:** Open-source PSSD Atlas + non-SSRI FAERS unmasking data (mirtazapine / antipsychotics)
>
> Hi PSSD Network / DAWN Study Team,
>
> Thank you for pushing PSSD into formal matched case-control research with The Florey Institute. I am a researcher/data scientist and affected patient maintaining an open-source living evidence map (**PSSD Atlas**: https://github.com/R0N1N9/pssdatlas) that aggregates PubMed, Europe PMC, ClinicalTrials.gov, ChEMBL drug targets, openFDA FAERS, and GEO expression gaps.
>
> One concrete finding we just added (`research/faers_sensitivity.md`): once SSRI/SNRI/5-ARI co-prescriptions are removed from FAERS to eliminate masking bias, **mirtazapine** (`19` clean genital hypoaesthesia cases, ROR `21.92`; `12` strict monotherapy), **aripiprazole** (ROR `10.29`), **olanzapine** (ROR `4.02`), and **quetiapine** (ROR `3.53`) all show significant genital-hypoaesthesia signals while `0/4` negative controls do.
>
> If DAWN or future biobank/cohort protocols can record non-SSRI psychotropic exposures (or include a secondary arm for antipsychotic/mirtazapine-onset cases), it could act as a powerful mechanistic contrast against SERT-only hypotheses. Happy to share any scripts, data tables, or help with open data tooling.
>
> Best regards,  
> [Your Name]
