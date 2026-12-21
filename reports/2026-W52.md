# Weekly research report, 2026-W52

**13 new agenda items.**

Tracking 524 papers, 13 trials, 32 drugs in the FAERS grid, 79 quoted sentences (467 of 524 abstracts matched to PubMed). Atlas data of 2026-12-21.

## What changed

### Literature
No new papers or preprints.

### Trials
No trial changes.

### Drug-safety signals (FAERS)
No signal changes. (FAERS data refreshes quarterly.)

### Quoted evidence
No new quoted sentences.

### Simulator
No change in the simulator's headline results.

### Self-generated analyses
- New (rule): Auto-screen: levonorgestrel in FAERS against the PSSD endpoints (ROR and Bayesian IC). Why: 1533 FAERS reports name levonorgestrel with a core PSSD reaction.
- New (rule): Auto-screen: oxycodone in FAERS against the PSSD endpoints (ROR and Bayesian IC). Why: 565 FAERS reports name oxycodone with a core PSSD reaction; named in 1 ingested paper.
- New (rule): Auto-screen: 'ERECTILE DYSFUNCTION' reports across the focus drugs (ROR and Bayesian IC). Why: Reported together with genital hypoaesthesia in 507 FAERS reports.
- Signal in auto_drug_oxycodone: oxycodone / emotional poverty (unreviewed; see `research/auto/faers_drug_oxycodone.md`)
- Signal in auto_drug_oxycodone: oxycodone / sexual dysfunction (unreviewed; see `research/auto/faers_drug_oxycodone.md`)
- Signal in auto_term_erectile_dysfunction: mirtazapine / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: aripiprazole / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: olanzapine / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: quetiapine / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: risperidone / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: bupropion / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: lamotrigine / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: lithium / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: metformin / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: atorvastatin / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)
- Signal in auto_term_erectile_dysfunction: omeprazole / erectile dysfunction (unreviewed; see `research/auto/faers_term_erectile_dysfunction.md`)

### Analyses re-run
auto_drug_levonorgestrel, auto_drug_oxycodone, auto_term_erectile_dysfunction, open_trials, trial_candidates

## Where things stand

- Simulator vs FAERS: rank correlation -0.03 over 6 drugs (it fails the check). Best 2-target combination: lasting recovery in 67% of model cases.
- Bayesian genital-numbness signals (IC025 > 0): aripiprazole, bupropion, mirtazapine, olanzapine, quetiapine.
- Self-generated screens: 3 (auto-generated, unreviewed); drugs with a signal in one: aripiprazole, atorvastatin, bupropion, lamotrigine, lithium, metformin, mirtazapine, olanzapine, omeprazole, oxycodone, quetiapine, risperidone.
- Analyses out of date: none.

## Agenda

- [high] Review auto-screen signal: oxycodone / emotional poverty **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_drug_oxycodone.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_drug_oxycodone:oxycodone|EMOTIONAL POVERTY`
- [high] Review auto-screen signal: oxycodone / sexual dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_drug_oxycodone.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_drug_oxycodone:oxycodone|SEXUAL DYSFUNCTION`
- [high] Review auto-screen signal: aripiprazole / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:aripiprazole|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: atorvastatin / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:atorvastatin|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: bupropion / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:bupropion|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: lamotrigine / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:lamotrigine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: lithium / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:lithium|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: metformin / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:metformin|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: mirtazapine / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:mirtazapine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: olanzapine / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:olanzapine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: omeprazole / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:omeprazole|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: quetiapine / erectile dysfunction **(new)**  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:quetiapine|ERECTILE DYSFUNCTION`
- and 2 more in `data/loop/agenda.json`

_Not medical advice. This report describes what changed in a research data set. A signal or a model result is a reason to look closer, not evidence that a drug causes or treats anything._
