# FAERS manuscript: what is left before a medRxiv submission

Status `2026-12-11`. Draft: `manuscript_faers.md`. Items marked **(you)** need a decision or action from the repository owner.

## Decisions
- [ ] **(you)** Authorship: post under your own name, under a pseudonym/group name, or wait for an academic co-author. medRxiv requires a named corresponding author with a verifiable affiliation or ORCID; independent researchers can submit but screening is stricter.
- [ ] **(you)** Competing interests and funding statement. A personal connection to the condition is worth declaring plainly; it does not disqualify the work.
- [ ] **(you)** Whether to approach a pharmacovigilance academic as co-author first (it would raise the chance of later journal acceptance).

## Analysis
- [x] ROR with active and non-psychiatric comparators, co-prescription exclusion, Primary Suspect audit, sex and era strata
- [x] Bayesian shrinkage (IC) — olanzapine and quetiapine are only marginal (`faers_bayesian.md`)
- [ ] Replicate counts in a second database: WHO VigiAccess (public counts only, no 2x2 background) or the Canada Vigilance / UK Yellow Card interactive data, as a consistency check
- [ ] Re-run all queries on one date and freeze a data snapshot (some tables are dated 2026-12-10, some 2026-12-11)
- [ ] Report the era split with IC as well as ROR
- [ ] Check every number in the abstract against the current JSON outputs

## Writing
- [ ] Full READUS-PV checklist as a supplementary table (Fusaroli et al. 2024)
- [ ] Shorten the abstract and remove promotional language ("unmasking") from title and text
- [ ] Add the Pirani et al. 2025 citation details from the original article
- [ ] Figure: replace the SVG forest plot with one showing ROR and IC side by side
- [ ] Ethics statement: public de-identified data, no approval needed

## Not in scope for this paper
- Persistence after discontinuation (needs EHR or registry data; see `ehr_cohort_protocol.md`)
