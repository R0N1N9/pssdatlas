# Brief for the next session

Paste this into a new session on this repository, in an environment with unrestricted network access.

---

Continue a research project on persistent sexual and sensory dysfunction after psychotropic drugs, with emphasis on non-SSRI drugs: olanzapine, quetiapine and mirtazapine.

**Existing work to build on, do not redo:**
- This repository already has the PSSD Atlas (drug and target profiles) and a GEO reanalysis under `analysis/`. Check what `analysis/` already covers before starting step 3.
- The `research/` folder of this repository holds `proposal.md` (six hypotheses, abstract-level draft), `corpus.json` (223 PubMed records), `build_corpus.py`, `variants.csv`, `alphagenome_score.py` and `alphagenome_results.md`. Read `proposal.md` first.

**Do these, in order, and report after each:**
1. **FDA adverse event analysis.** Using openFDA (api.fda.gov), compute reporting odds ratios with confidence intervals for reaction terms covering persistent sexual dysfunction and genital numbness (start from: genital hypoaesthesia, anorgasmia, erectile dysfunction, loss of libido, sexual dysfunction, and any "post-SSRI" style term that exists; list the exact terms used). Compare olanzapine, quetiapine and mirtazapine against SSRIs as positive controls and against several unrelated drugs as negative controls. State the limits of spontaneous-report data plainly. Save code and a results table.
2. **Open trials.** Query the ClinicalTrials.gov API for recruiting or not-yet-recruiting trials on Peyronie's disease, penile tissue engineering, small-fibre neuropathy and post-drug sexual dysfunction. Include NCT03463239 with its current status, dates, eligibility and contact. Output a table.
3. **Public transcriptome data.** Check GEO for the datasets behind PMID 39495228 (paroxetine withdrawal, rat) and PMID 38493246 (finasteride withdrawal, rat). If available, test for genes or pathways altered at withdrawal in both.
4. **Full-text pass on `proposal.md`.** Replace abstract-level claims with checked ones, correct anything wrong, and mark what could not be verified.
5. **AlphaGenome variant scoring (genetics arm).** Read the current AlphaGenome documentation first (API access, package name, input limits, available tissues); do not rely on memory. An API key is needed and is for non-commercial use: request it through the credential form, never in chat or in the repository. Then:
   - Build a table of published variants associated with sexual side effects of antidepressants or antipsychotics, and variants in the candidate genes (HTR1A, HTR2A, HTR2C, HRH1, ADRA2A, DRD2, SRD5A1, SRD5A2, AR, and the CYP enzymes that clear olanzapine, quetiapine and mirtazapine). Verify each association from the paper and record the rsID, alleles, coordinates and genome build.
   - Score each variant for predicted effect on expression, splicing and chromatin accessibility in brain, spinal cord, peripheral nerve and genital-relevant tissues where the model offers them.
   - Report which variants have a predicted regulatory effect and in which tissue, and which do not. State that these are model predictions, not findings, and that no patient genomes exist to test them against.
   - Map the regulatory elements around SRD5A2 in the available neural tissues, as groundwork for any future targeted epigenetic approach.

**Rules:**
- This is research for clinicians and researchers to test. Do not write self-treatment protocols, doses or DIY device instructions.
- Say what was verified by reading or running, and what was not. Do not present a hypothesis as a finding.
- Keep personal medical details out of the repository.
