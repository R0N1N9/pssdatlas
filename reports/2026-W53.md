# Weekly research report, 2026-W53

**1 new paper; 1 newly quoted sentences; 12 new agenda items.**

Tracking 525 papers, 13 trials, 32 drugs in the FAERS grid, 80 quoted sentences (468 of 525 abstracts matched to PubMed). Atlas data of 2026-12-28.

## What changed

### Literature
1 new: by scope related 1; by design observational 1; by hypothesis neurosteroid 1, epidemiology 1.

- [The Post-Finasteride Syndrome: Real-World Evidence from the UK Biobank.](https://pubmed.ncbi.nlm.nih.gov/43228276/) (related, observational, 2026)

### Trials
No trial changes.

### Drug-safety signals (FAERS)
No signal changes. (FAERS data refreshes quarterly.)

### Quoted evidence
- class:5ari worsens out:sexual_function: "In fully adjusted models, 5ARI use was associated with a higher hazard of sexual dysfunction (HR=1.63, 95% CI: 1.34-1.99), neuropsychiatric disorders (HR=1.62, 95% CI: 1.38-1.90), and physical symptoms (HR=1.42, 95% CI: " (PMID:43228276)

### Simulator
No change in the simulator's headline results.

### Self-generated analyses
- New (rule): Auto-screen: gabapentin in FAERS against the PSSD endpoints (ROR and Bayesian IC). Why: 520 FAERS reports name gabapentin with a core PSSD reaction; named in 1 ingested paper.
- New (rule): Auto-screen: paliperidone palmitate in FAERS against the PSSD endpoints (ROR and Bayesian IC). Why: 552 FAERS reports name paliperidone palmitate with a core PSSD reaction; named in 1 ingested paper.
- New (rule): Auto-screen: 'LOSS OF LIBIDO' reports across the focus drugs (ROR and Bayesian IC). Why: Reported together with genital hypoaesthesia in 327 FAERS reports.
- Signal in auto_drug_gabapentin: gabapentin / genital numbness (composite) (unreviewed; see `research/auto/faers_drug_gabapentin.md`)
- Signal in auto_drug_gabapentin: gabapentin / genital hypoaesthesia (unreviewed; see `research/auto/faers_drug_gabapentin.md`)
- Signal in auto_drug_gabapentin: gabapentin / sexual dysfunction (unreviewed; see `research/auto/faers_drug_gabapentin.md`)
- Signal in auto_drug_paliperidone_palmitate: paliperidone palmitate / emotional poverty (unreviewed; see `research/auto/faers_drug_paliperidone_palmitate.md`)
- Signal in auto_drug_paliperidone_palmitate: paliperidone palmitate / sexual dysfunction (unreviewed; see `research/auto/faers_drug_paliperidone_palmitate.md`)
- Signal in auto_term_loss_of_libido: mirtazapine / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: aripiprazole / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: olanzapine / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: quetiapine / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: risperidone / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: bupropion / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)
- Signal in auto_term_loss_of_libido: lamotrigine / loss of libido (unreviewed; see `research/auto/faers_term_loss_of_libido.md`)

### Analyses re-run
auto_drug_gabapentin, auto_drug_paliperidone_palmitate, auto_term_loss_of_libido, open_trials, trial_candidates

## Where things stand

- Simulator vs FAERS: rank correlation -0.03 over 6 drugs (it fails the check). Best 2-target combination: lasting recovery in 67% of model cases.
- Bayesian genital-numbness signals (IC025 > 0): aripiprazole, bupropion, mirtazapine, olanzapine, quetiapine.
- Self-generated screens: 6 (auto-generated, unreviewed); drugs with a signal in one: aripiprazole, atorvastatin, bupropion, gabapentin, lamotrigine, lithium, metformin, mirtazapine, olanzapine, omeprazole, oxycodone, paliperidone palmitate, quetiapine, risperidone.
- Analyses out of date: none.

## Agenda

- [high] Review auto-screen signal: oxycodone / emotional poverty  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_drug_oxycodone.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_drug_oxycodone:oxycodone|EMOTIONAL POVERTY`
- [high] Review auto-screen signal: oxycodone / sexual dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_drug_oxycodone.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_drug_oxycodone:oxycodone|SEXUAL DYSFUNCTION`
- [high] Review auto-screen signal: aripiprazole / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:aripiprazole|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: atorvastatin / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:atorvastatin|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: bupropion / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:bupropion|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: lamotrigine / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:lamotrigine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: lithium / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:lithium|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: metformin / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:metformin|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: mirtazapine / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:mirtazapine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: olanzapine / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:olanzapine|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: omeprazole / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:omeprazole|ERECTILE DYSFUNCTION`
- [high] Review auto-screen signal: quetiapine / erectile dysfunction  
  Bayesian IC025 > 0 in an auto-generated, unreviewed screen (rule). Read research/auto/faers_term_erectile_dysfunction.md, check the case reports, and either promote it to a hand-written analysis or close it.  
  `review:auto_term_erectile_dysfunction:quetiapine|ERECTILE DYSFUNCTION`
- and 14 more in `data/loop/agenda.json`

_Not medical advice. This report describes what changed in a research data set. A signal or a model result is a reason to look closer, not evidence that a drug causes or treats anything._
