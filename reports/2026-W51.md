# Weekly research report, 2026-W51

**Baseline: the loop starts tracking from this snapshot.**

Tracking 522 papers, 13 trials, 32 drugs in the FAERS grid, 79 quoted sentences (465 of 522 abstracts matched to PubMed). Atlas data of 2026-12-10.

This is the first run, so there is nothing to compare against yet. Next week's report lists what changed.

## Where things stand

- Simulator vs FAERS: rank correlation -0.03 over 6 drugs (it fails the check). Best 2-target combination: lasting recovery in 67% of model cases.
- Bayesian genital-numbness signals (IC025 > 0): aripiprazole, bupropion, mirtazapine, olanzapine, quetiapine.
- Analyses out of date: none.

## Agenda

- [medium] Simulator fails its FAERS check (rank correlation -0.03 over 6 drugs) **(new)**  
  Calibrate the model or revise the hypothesis; more drugs with binding data would also sharpen the test.  
  `sim-faers-check`

_Not medical advice. This report describes what changed in a research data set. A signal or a model result is a reason to look closer, not evidence that a drug causes or treats anything._
