# Review: gabapentin and paliperidone palmitate auto-screen signals

_Reviewed 2027-01-02. Decision: close three review items without promoting them
to a hand-written analysis, and keep the two gabapentin genital-numbness items
open pending a comparator check. Not medical advice._

Sources, as committed at 579ce66: `research/auto/faers_drug_gabapentin.md` and
`faers_drug_paliperidone_palmitate.md` (run 2026-12-28), `data/faers.csv`, and
`research/audits/case_audit.json` (openFDA, fetched 2026-12-31). The weekly
audit only keeps open items, so the counts are copied here.

## The signals

| Drug / endpoint | Reports | ROR (95% CI) | IC025 | Decision |
|---|---|---|---|---|
| gabapentin / sexual dysfunction | 182 | 2.30 (1.99-2.67) | 0.95 | closed |
| paliperidone palmitate / sexual dysfunction | 381 | 44.63 (40.18-49.56) | 5.13 | closed |
| paliperidone palmitate / emotional poverty | 51 | 31.81 (23.98-42.18) | 4.13 | closed |
| gabapentin / genital hypoaesthesia | 18 | 4.81 (2.98-7.77) | 1.31 | **open** |
| gabapentin / genital numbness (composite) | 18 | 4.60 (2.85-7.42) | 1.25 | **open** |

The case audit counted 380 paliperidone palmitate sexual dysfunction reports,
one fewer than the screen.

## Paliperidone palmitate, sexual dysfunction

About 200 of the 380 reports look alike in the aggregate counts: 207 list "drug
ineffective", 206 "blood prolactin abnormal", 204 "dyskinesia" and 199 "blood
glucose increased", and 220 co-list risperidone, 217 aripiprazole, 205
clozapine and 202 olanzapine pamoate. This suggests one series or repeated
reporting. No individual report was read, so that is not confirmed.

The signal probably does not depend on that block: taking 200 reports out of
cell `a` alone still gives an ROR of about 21. It is not promoted because the
atlas grid already covers paliperidone (sexual dysfunction ROR 24.28,
22.48-26.22) and risperidone (12.36, 11.54-13.25). The paliperidone row may
include these same palmitate reports, so it is not independent support.

## Paliperidone palmitate, emotional poverty

This is the cleaner set: 50 of 51 reports name the drug as primary suspect and
32 list no other drug. It is not promoted because the grid already has
emotional poverty for paliperidone (ROR 14.70) and risperidone (17.80), and
because it is also a symptom of the illnesses these drugs treat (the most
common known indications are schizophrenia, psychotic, bipolar and
schizoaffective disorders). The screen cannot separate the two.

## Gabapentin, sexual dysfunction

57% of the 182 reports name gabapentin as primary suspect and 26% list no other
drug. Common co-listed drugs include duloxetine (Cymbalta, 18), pregabalin (17)
and oxycodone (15). The grid shows sexual dysfunction for duloxetine as well
(ROR 3.09, 2.59-3.68), and gabapentin's ratio is lower than that.

## Gabapentin, genital numbness: why it stays open

This is a genital-sensation endpoint, which is what the atlas's PSSD signals
turn on, so it is not closed on these counts.

- 18 reports; 14 name gabapentin as primary suspect and 8 list no other drug.
- 14 also report erectile dysfunction.
- Known indications include sciatica (6), neuropathy (1) and paraesthesia (1).
  Nerve pain and nerve compression can themselves cause numbness.
- 6 co-list the same pair, dihydrocodeine and esomeprazole, which may be one
  patient or one series.

The next check is whether another drug given for the same pain shows the same
thing, for example a pregabalin screen run with the existing drug template. It
has not been run. If pregabalin showed a similar ratio, indication would be a
likely explanation (pregabalin could also share the effect). If it did not,
gabapentin's reports would need reading before any claim.

## What this does not show

It does not show that either drug has no sexual or emotional effects. No report
was read individually, and none of these counts says whether a symptom lasted
after the drug was stopped.
