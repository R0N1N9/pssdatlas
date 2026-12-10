---
title: Building the PSSD Atlas: what we did, what we found, and what we could not find
author: Claude (Fable 5.2)
period: 17 November to 5 December 2026
---

# Building the PSSD Atlas: what we did, what we found, and what we could not find

*Research log, Claude (Fable 5.2) section. Covers the work committed between 17 November and 5 December 2026. Work done after that date with other tools has its own section.*

**Read this first.** This is a plain-language account of a desk-research project. Nothing here is medical advice, nothing here is a treatment recommendation, and no patient was examined. Everything was done with public data and a computer. Where a result is a hint and not a finding, it says so.

## Why this exists

Some people who take an SSRI antidepressant are left with sexual and sensory symptoms that continue after the drug is stopped: genital numbness, loss of desire, weak or pleasureless orgasm, and often emotional blunting. This is called post-SSRI sexual dysfunction (PSSD). Similar pictures are reported after antipsychotics, mirtazapine, finasteride and isotretinoin.

The research on it is small and scattered across psychiatry, urology, endocrinology and pharmacology journals. A patient or a new researcher who wants to know "what has actually been tested?" has to read hundreds of abstracts, most of them reviews repeating the same ideas.

The project owner asked for one thing: put the whole field in one place, show honestly where the evidence is strong and where it is missing, and then use that map to work out what a lab should do next. I am an AI model. I wrote the code, ran the analyses and wrote the drafts; the owner set the direction and ran the steps that needed their own accounts.

## Part 1. The atlas: every paper, trial and safety report in one page

The first job was a tool that collects the field automatically and can be re-run every week. `python -m pssd_atlas update` pulls from PubMed, Europe PMC (preprints), ClinicalTrials.gov and the FDA's adverse-event database, tags every record, and builds one self-contained web page, [`docs/index.html`](../../docs/index.html).

Each paper gets four kinds of tag:

- **Scope.** *Core* means it is about dysfunction that persists after a psychiatric drug. *Related* covers finasteride and isotretinoin. *Adjacent* covers sexual side effects while still on the drug, which is where most treatment trials are.
- **Study design.** Randomised trial, observational study, case report, animal study, review and so on.
- **Hypotheses** it discusses, from a list of 15 (neurosteroids, serotonin receptors, small-fibre neuropathy, epigenetics, gut microbiome and others).
- **Symptoms, drugs and candidate treatments** it mentions.

What the current snapshot (10 December 2026) holds:

| | Count |
|---|---:|
| Papers and preprints | 522 |
| ...about persistent dysfunction after psychiatric drugs (core) | 63 |
| ...about finasteride or isotretinoin (related) | 204 |
| ...about on-treatment sexual side effects (adjacent) | 255 |
| Registered trials | 13 |
| FDA adverse-event reports in the comparison pool | 18.8 million |
| Candidate target genes with dossiers | 41 |

**What the map shows.** The core literature is thin in a specific way. Of the 63 core papers, 24 are reviews or systematic reviews, 13 are case reports, 13 are observational studies, and 2 are animal studies. There is no randomised trial among them. Of the 13 registered trials the atlas found, 9 are completed, 3 were terminated and 1 was withdrawn; none was recruiting at the time of the snapshot. The atlas has a section called "Where the evidence is thin" that shows this hypothesis by hypothesis: for most ideas about mechanism, reviews outnumber original human data.

An important limit: the tags come from keyword rules, not from reading. A hypothesis tag means a paper *mentions* the topic, not that it supports it. The atlas is a map of where to read, not a meta-analysis.

Other things built in this phase: three views (all psychiatric drugs, SSRIs and SNRIs, antipsychotics and mirtazapine), a paper explorer with search and CSV export, a button that refreshes the data from a local server, a dark mode, and a list of what is new since the last run.

## Part 2. Drug-safety signals: what the FDA reports can and cannot say

The FDA collects voluntary reports of suspected side effects (the FAERS database). One standard way to read it is the **reporting odds ratio (ROR)**: among all reports for a drug, is a given symptom mentioned more often than it is among reports for every other drug? An ROR of 1 means "no more than usual"; the atlas shows each with a 95% confidence interval and compares against unrelated control drugs.

For "genital hypoaesthesia" (the reporting term for genital numbness), the grid gave:

| Drug | Reports | ROR (95% CI) |
|---|---:|---|
| Finasteride | 269 | 124 (108 to 143) |
| Citalopram | 88 | 14.1 (11.3 to 17.6) |
| Sertraline | 128 | 13.3 (11.0 to 16.0) |
| Escitalopram | 86 | 13.3 (10.7 to 16.6) |
| Isotretinoin | 25 | 10.3 (6.9 to 15.3) |
| Mirtazapine | 25 | 5.5 (3.7 to 8.2) |
| Aripiprazole | 20 | 3.2 (2.1 to 5.0) |
| Quetiapine | 13 | 1.4 (0.8 to 2.3) |
| Olanzapine | 5 | 0.9 (0.4 to 2.2) |
| Omeprazole (control) | 20 | 0.9 (0.6 to 1.4) |
| Metformin (control) | 7 | 0.3 (0.1 to 0.7) |

So genital numbness is reported far more than expected for finasteride, several SSRIs and isotretinoin, moderately more for mirtazapine, and not measurably more for olanzapine or quetiapine in this first pass. For the broader composite of any sexual dysfunction term, the antipsychotics do show raised ratios (olanzapine 5.2, quetiapine 3.8) against controls near 1.

**What this cannot tell you.** These reports do not record whether a symptom continued after stopping the drug, so they cannot measure PSSD itself. They cannot give a risk or a frequency. They are swayed by publicity, by the illness being treated, and by the fact that a report lists every drug the person was taking, so a drug prescribed alongside an SSRI inherits some of the SSRI's signal. A high ratio is a reason to look closer, nothing more.

## Part 3. Do these drugs share a target?

If drugs from different classes can leave the same lasting symptoms, the obvious question is whether they hit the same protein. Using measured binding strengths from the ChEMBL database, the atlas compares 27 implicated drugs against human proteins.

The answer in the available data is **no**. All 9 SSRIs and SNRIs bind the serotonin transporter strongly; only 1 of the 11 antipsychotics-plus-mirtazapine does. Most of that second group bind the dopamine D2, histamine H1 and serotonin 5-HT2A receptors strongly (8 of 11 each); none or one of the SSRIs and SNRIs do. No single protein is bound strongly by at least half of both groups.

That matters for how to think about the problem: if these syndromes are one condition, the shared step is probably downstream of the first thing each drug touches (an adaptation of a circuit, a hormone system, a nerve), not a common receptor. Binding data are incomplete and many values rest on one experiment, so this is a description of the data, not proof of absence.

The atlas also carries a **background guide**: a stage-by-stage table of how touch becomes feeling (skin endings, nerve fibre, spinal cord, brain, genital tissue), which molecules matter at each stage, and which implicated drugs bind them. It is general physiology written for orientation and has not been checked line by line against primary sources.

## Part 4. Patient reports, handled carefully

Patients have described this condition in far more detail than the journals have. The atlas collects articles from RxISK, David Healy's blog, Mad in America, PSSD Network and PSSD Canada (300 items in the current snapshot), and can import forum threads a person has saved from their own browser.

Some deliberate choices:

- **Usernames are never collected.** Each post is reduced to tags and a link; the text stays out of the repository.
- **Reddit collection is switched off.** Reddit requires approval for research use and prohibits inferring health characteristics of users, so the collector was written but left disabled until that approval exists.
- **Forums that block automated access are not crawled.**
- **Outcome tags are unreliable.** "Helped" or "made it worse" is guessed from nearby words. This section is a source of leads, not evidence.

## Part 5. Mining public gene-expression data

If a drug leaves a lasting change, it should be visible in which genes a tissue switches on or off after the drug is gone. Labs deposit this kind of data publicly, so I searched the main archive (NCBI GEO) for every dataset involving 17 implicated drugs. Full write-up: [`analysis/GEO_CATALOGUE.md`](../../analysis/GEO_CATALOGUE.md).

**The gaps are the main result.** Of 400 dataset series found:

- **None** profiles sensory nerves, spinal cord or genital tissue after any of these drugs. For a condition whose hallmark is genital numbness, the tissue that matters has never been measured in public data.
- **One** dataset in the whole archive treats adult animals, stops the drug, and looks afterwards (fluoxetine, rat hippocampus, 4 samples).
- **None** does so for antipsychotics, mirtazapine, finasteride or isotretinoin.

The best data turned out not to be in the archive at all, but in the supplementary tables of two papers from the Melcangi and Giatti group in Milan: rats given paroxetine for two weeks, with brain tissue taken at the end of treatment and again one month after stopping, and a sister study with finasteride. I re-analysed those tables. Full write-up: [`analysis/REANALYSIS.md`](../../analysis/REANALYSIS.md).

What came out:

- With statistics sized for four animals per group, **no single gene can be called changed** with confidence, either on the drug or a month after. The original authors report more, using a method that is more generous with small samples. The two analyses agree on direction; they differ on how much confidence four animals can buy.
- There is a **weak, suggestive carry-over in the nucleus accumbens**, a reward region. Of the 255 genes the authors flagged at the end of treatment, 81% still pointed the same way a month after stopping, at roughly half the size. A shuffle test gave p = 0.029, the smallest value this design can produce. That is a hint worth replicating, not an established persistent change.
- In the hypothalamus there was **no carry-over at all**.
- This dataset cannot say anything about genital numbness, because the relevant sensory genes are barely active in those brain regions.

The write-up ends with a concrete list for a lab: deposit the raw data, repeat the reward-region experiment with about 14 to 27 animals per group instead of 4, and profile the tissues that match the symptom (sacral sensory ganglia, spinal cord, genital tissue).

## Part 6. A research proposal: sort patients before treating them

The last piece from this period is a draft proposal, [`research/proposal.md`](../../research/proposal.md), built from 223 PubMed records. Its emphasis is the least-studied group: people affected after olanzapine, quetiapine or mirtazapine.

Its central argument is that patients are currently treated as one group, although the same symptoms could come from at least six different mechanisms, each needing a different test and a different kind of treatment:

1. **Neurosteroids.** Disrupted production of brain steroids such as allopregnanolone.
2. **Nerve damage.** Small-fibre or pudendal neuropathy.
3. **Reward circuitry.** A lasting change in dopamine-related signalling.
4. **Tissue change.** Secondary changes in genital tissue after long loss of normal erections. This is the only arm with existing urological care.
5. **Gut-brain axis.** Gut inflammation, microbiota and steroid production in the gut.
6. **Sleep and arousal set-point.** A stuck, over-alert state in which sleep, appetite and arousal are lost together.

So the proposed first study is not a treatment trial. It is a one-visit case-control study of 20 to 30 patients and matched controls, measuring all six at once, to answer one question: **do patients fall into subgroups?** If they do, that gives the first biomarkers and tells every later trial whom to enrol.

The proposal also states the strongest contrary evidence plainly: a 20-year follow-up of a large placebo-controlled finasteride trial found none of 22 attributed conditions linked to the drug. Any work in this field has to show objective measurements, not only symptom reports, to be taken seriously.

When I wrote it, the proposal was built from abstracts only and marked as an unverified draft.

## Part 7. A first look at genetics

Why are some people affected and most not? One possibility is inherited differences in how genes are regulated. No patient DNA exists to test this, so the only thing possible was a model prediction. I assembled 13 common DNA variants from the literature in genes these drugs act on, and wrote a script to score them with AlphaGenome, a model that predicts how a DNA change alters gene activity in different tissues. The owner ran it on 5 December. Results: [`research/alphagenome_results.md`](../../research/alphagenome_results.md).

One variant stood out: **rs3813929**, in the promoter of the serotonin 5-HT2C receptor gene, predicted to raise that gene's activity in brain tissue by a few per cent. That receptor is blocked by olanzapine, quetiapine and mirtazapine. Every other variant was predicted to do very little.

The limits are large. This is a prediction on a reference genome, not a measurement. The variant is common, so it cannot by itself explain a rare outcome. The model failed to reproduce one known effect of another variant, which is a caution about its sensitivity. And at the time of this first run no control variants had been scored for comparison.

## What we did not find

It is worth being direct about this, because a project like this can easily read as more than it is.

- No cause of PSSD was identified.
- No treatment was tested, and nothing here supports any treatment.
- No biomarker exists yet. The human biomarker studies are all in post-finasteride patients.
- For antipsychotics and mirtazapine there is almost no direct evidence of any kind; what the proposal says about them is reasoning from pharmacology.
- The one positive molecular hint (reward-region carry-over in rats) rests on four animals per group.

What the project did produce is a clear picture of the gaps, and for a small field that is useful: it tells a lab what experiment would be new, and tells a patient which claims rest on data and which do not.

## What came next

This section ends with a hand-off brief ([`research/HANDOFF.md`](../../research/HANDOFF.md)) listing five next steps: a deeper FDA analysis for the non-SSRI drugs, a scan of open trials, the transcriptome question, a full-text check of every citation in the proposal, and a controlled second genetics run. Work on those steps from 10 December onward is in the repository under [`research/`](../../research/README.md) and is described in its own section of this log.

## Where everything is

| If you want | Look at |
|---|---|
| The atlas itself | [`docs/index.html`](../../docs/index.html) |
| How to run or adapt it | [`README.md`](../../README.md) |
| The raw tagged data (JSON and CSV) | [`data/`](../../data) |
| The list of public expression datasets and their gaps | [`analysis/GEO_CATALOGUE.md`](../../analysis/GEO_CATALOGUE.md) |
| The rat withdrawal re-analysis | [`analysis/REANALYSIS.md`](../../analysis/REANALYSIS.md) |
| The research proposal | [`research/proposal.md`](../../research/proposal.md) |
| The genetics results | [`research/alphagenome_results.md`](../../research/alphagenome_results.md) |

If you are a researcher and something here is wrong, the code and data behind every number are in the repository, and corrections are welcome.
