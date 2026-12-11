# FAERS Primary-Suspect & Sex-Stratified Sensitivity Analysis

Generated on **2026-12-11** via openFDA (`https://api.fda.gov/drug/event.json`) inside the SSRI/SNRI/5-ARI/isotretinoin-excluded universe.
- Primary-Suspect stratum (`drugcharacterization:1`): `n = 17,400,546`, numbness reports = `274`
- Male stratum (`patientsex:1`): `n = 5,999,650`, numbness reports = `177`
- Female stratum (`patientsex:2`): `n = 9,219,630`, numbness reports = `76`

| Drug | Group | Male `a` / ROR (95% CI) | Female `a` / ROR (95% CI) | PS-stratum `a` / ROR (95% CI) |
|---|---|---|---|---|
| **mirtazapine** | Focus (NaSSA) | 20 / 30.90 (19.40–49.21) ✅ | 3 / 11.62 (3.66–36.86) ✅ | 23 / 25.84 (16.86–39.60) ✅ |
| **aripiprazole** | Focus (Antipsychotic) | 12 / 12.43 (6.92–22.34) ✅ | 2 / 5.47 (1.34–22.27) | 14 / 9.86 (5.76–16.88) ✅ |
| **olanzapine** | Focus (Antipsychotic) | 5 / 4.38 (1.80–10.66) ✅ | 0 / — | 5 / 3.87 (1.60–9.37) ✅ |
| **quetiapine** | Focus (Antipsychotic) | 6 / 4.03 (1.79–9.10) ✅ | 0 / — | 7 / 3.40 (1.60–7.19) ✅ |
| **risperidone** | Focus (Antipsychotic) | 2 / 1.03 (0.26–4.14) | 0 / — | 2 / 1.15 (0.29–4.62) |
| **bupropion** | Active psych comparator | 2 / 2.58 (0.64–10.38) | 6 / 11.66 (5.07–26.85) ✅ | 10 / 6.16 (3.28–11.59) ✅ |
| **lamotrigine** | Active psych comparator | 0 / — | 0 / — | 0 / — |
| **lithium** | Active psych comparator | 1 / 2.77 (0.39–19.81) | 1 / 7.67 (1.07–55.19) | 2 / 4.14 (1.03–16.65) |
| **buspirone** | Active psych comparator | 0 / — | 0 / — | 0 / — |
| **metformin** | Non-psych comparator | 4 / 0.80 (0.30–2.16) | 2 / 1.30 (0.32–5.28) | 6 / 0.99 (0.44–2.22) |
| **atorvastatin** | Non-psych comparator | 2 / 0.72 (0.18–2.91) | 0 / — | 2 / 0.59 (0.15–2.35) |
| **omeprazole** | Non-psych comparator | 6 / 1.54 (0.68–3.48) | 2 / 1.28 (0.31–5.22) | 9 / 1.60 (0.82–3.11) |
| **amoxicillin** | Non-psych comparator | 1 / 1.00 (0.14–7.15) | 0 / — | 1 / 0.72 (0.10–5.13) |

## Methodological Note
- OpenFDA's flat Lucene query syntax matches `patient.drug.drugcharacterization:1` at the report level; for exact drug-level Primary Suspect verification on individual cases (`mirtazapine: 21/35`, `aripiprazole: 11/23`, `olanzapine: 4/5`, `quetiapine: 5/13` Primary Suspect + zero SSRI/SNRI/5-ARI), see `research/faers_deep_dive.md`.
