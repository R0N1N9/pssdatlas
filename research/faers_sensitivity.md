# FAERS co-prescription & monotherapy sensitivity analysis

Generated on **2026-12-10** via openFDA (`https://api.fda.gov/drug/event.json`).

## Design
- **Full FAERS mapped universe (`n_full`):** `18,410,528` reports (`_exists_:patient.drug.openfda.generic_name`).
- **Confounder-excluded universe (`n_clean`):** `17,424,886` reports after removing every report that co-lists any SSRI, SNRI, 5-alpha-reductase inhibitor, or isotretinoin (`sertraline, fluoxetine, paroxetine, citalopram, escitalopram, fluvoxamine, vilazodone, vortioxetine, venlafaxine, desvenlafaxine, duloxetine, levomilnacipran, milnacipran, finasteride, dutasteride, isotretinoin`).
- Removing co-reported SSRIs/SNRIs/5-ARIs from **both** the drug numerator and the background denominator tests whether non-SSRI signals are merely inherited from co-prescribed PSSD/PFS drugs.
- **Limitations:** FAERS is spontaneous-reporting data. It does not record whether symptoms persisted after drug discontinuation, cannot measure incidence, and remains subject to indication confounding, notoriety bias, and unrecorded prior (non-co-prescribed) SSRI exposure.

## 1. Case-level audit: `GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`

| Drug | Total matching reports | Fetched | Primary Suspect (`char=1`) | No SSRI/SNRI/5ARI on report | Primary Suspect + No SSRI/SNRI/5ARI | Strict single-drug monotherapy | Top co-reported drugs |
|---|---:|---:|---:|---:|---:|---:|---|
| mirtazapine | 35 | 35 | 28 | 23 | 21 | 12 | escitalopram (7), escitalopram oxalate (7), escitslopram (5), tadalafil (3), sildenafil citrate (3) |
| olanzapine | 5 | 5 | 4 | 5 | 4 | 1 | tadalafil (1), aripiprazole (1), bupropion (1), lithium carbonate (1) |
| quetiapine | 13 | 13 | 6 | 7 | 5 | 0 | ergocalciferol (5), citalopram (4), finasteride (3), citalopram hydrobromide (3), sertraline (2) |

## 2. Disproportionality before vs. after removing SSRI/SNRI/5-ARI/isotretinoin co-reports

| Drug | Class | Reaction | Full `a` | Full ROR (95% CI) | Full sig | Clean `a` | Clean ROR (95% CI) | Clean sig |
|---|---|---|---:|---|---|---:|---|---|
| mirtazapine | Other antidepressant | SEXUAL DYSFUNCTION | 221 | 4.11 (3.60–4.70) | True | 88 | 4.75 (3.85–5.87) | True |
| mirtazapine | Other antidepressant | GENITAL HYPOAESTHESIA | 25 | 5.48 (3.68–8.15) | True | 19 | 21.92 (13.74–34.97) | True |
| mirtazapine | Other antidepressant | GENITAL ANAESTHESIA | 10 | 7.97 (4.23–15.00) | True | 4 | 140.17 (42.21–465.50) | True |
| mirtazapine | Other antidepressant | ANORGASMIA | 64 | 5.26 (4.10–6.74) | True | 19 | 5.49 (3.49–8.65) | True |
| mirtazapine | Other antidepressant | LOSS OF LIBIDO | 117 | 2.94 (2.45–3.53) | True | 35 | 2.31 (1.66–3.23) | True |
| mirtazapine | Other antidepressant | ERECTILE DYSFUNCTION | 252 | 2.26 (2.00–2.56) | True | 113 | 2.17 (1.80–2.61) | True |
| mirtazapine | Other antidepressant | EMOTIONAL POVERTY | 44 | 5.61 (4.15–7.57) | True | 25 | 7.56 (5.08–11.25) | True |
| mirtazapine | Other antidepressant | ANHEDONIA | 353 | 3.30 (2.97–3.67) | True | 151 | 2.37 (2.02–2.78) | True |
| mirtazapine | Other antidepressant | DEPERSONALISATION/DEREALISATION DISORDER | 148 | 21.75 (18.35–25.78) | True | 34 | 11.89 (8.44–16.76) | True |
| mirtazapine | Other antidepressant | COGNITIVE DISORDER | 647 | 2.99 (2.77–3.23) | True | 406 | 3.14 (2.84–3.46) | True |
| mirtazapine | Other antidepressant | INSOMNIA | 3075 | 2.64 (2.54–2.74) | True | 1875 | 2.62 (2.50–2.74) | True |
| olanzapine | Antipsychotic | SEXUAL DYSFUNCTION | 817 | 13.52 (12.59–14.53) | True | 701 | 31.90 (29.45–34.55) | True |
| olanzapine | Antipsychotic | GENITAL HYPOAESTHESIA | 5 | 0.90 (0.37–2.16) | False | 5 | 4.02 (1.66–9.75) | True |
| olanzapine | Antipsychotic | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| olanzapine | Antipsychotic | ANORGASMIA | 36 | 2.44 (1.76–3.39) | True | 23 | 4.93 (3.26–7.45) | True |
| olanzapine | Antipsychotic | LOSS OF LIBIDO | 57 | 1.19 (0.91–1.54) | False | 47 | 2.30 (1.73–3.07) | True |
| olanzapine | Antipsychotic | ERECTILE DYSFUNCTION | 426 | 3.23 (2.93–3.55) | True | 308 | 4.43 (3.95–4.95) | True |
| olanzapine | Antipsychotic | EMOTIONAL POVERTY | 191 | 22.50 (19.34–26.18) | True | 173 | 46.03 (39.04–54.29) | True |
| olanzapine | Antipsychotic | ANHEDONIA | 239 | 1.86 (1.63–2.11) | True | 118 | 1.36 (1.14–1.63) | True |
| olanzapine | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 40 | 4.54 (3.32–6.22) | True | 15 | 3.78 (2.27–6.30) | True |
| olanzapine | Antipsychotic | COGNITIVE DISORDER | 910 | 3.54 (3.31–3.78) | True | 617 | 3.54 (3.27–3.83) | True |
| olanzapine | Antipsychotic | INSOMNIA | 2974 | 2.12 (2.04–2.20) | True | 2043 | 2.10 (2.01–2.19) | True |
| quetiapine | Antipsychotic | SEXUAL DYSFUNCTION | 830 | 7.82 (7.28–8.39) | True | 689 | 19.39 (17.89–21.01) | True |
| quetiapine | Antipsychotic | GENITAL HYPOAESTHESIA | 13 | 1.34 (0.77–2.31) | False | 7 | 3.53 (1.67–7.48) | True |
| quetiapine | Antipsychotic | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| quetiapine | Antipsychotic | ANORGASMIA | 60 | 2.34 (1.81–3.03) | True | 33 | 4.44 (3.14–6.29) | True |
| quetiapine | Antipsychotic | LOSS OF LIBIDO | 180 | 2.17 (1.87–2.52) | True | 104 | 3.21 (2.64–3.90) | True |
| quetiapine | Antipsychotic | ERECTILE DYSFUNCTION | 568 | 2.46 (2.27–2.68) | True | 348 | 3.12 (2.80–3.46) | True |
| quetiapine | Antipsychotic | EMOTIONAL POVERTY | 223 | 15.32 (13.29–17.65) | True | 174 | 28.81 (24.44–33.96) | True |
| quetiapine | Antipsychotic | ANHEDONIA | 498 | 2.23 (2.04–2.44) | True | 181 | 1.30 (1.13–1.51) | True |
| quetiapine | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 143 | 9.96 (8.38–11.84) | True | 42 | 6.81 (4.99–9.29) | True |
| quetiapine | Antipsychotic | COGNITIVE DISORDER | 1581 | 3.56 (3.39–3.74) | True | 981 | 3.54 (3.32–3.77) | True |
| quetiapine | Antipsychotic | INSOMNIA | 9378 | 4.00 (3.92–4.09) | True | 6997 | 4.71 (4.60–4.83) | True |
| risperidone | Antipsychotic | SEXUAL DYSFUNCTION | 882 | 12.21 (11.40–13.09) | True | 781 | 27.23 (25.24–29.39) | True |
| risperidone | Antipsychotic | GENITAL HYPOAESTHESIA | 6 | 0.89 (0.40–2.00) | False | 2 | 1.20 (0.30–4.82) | False |
| risperidone | Antipsychotic | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| risperidone | Antipsychotic | ANORGASMIA | 31 | 1.75 (1.22–2.49) | True | 20 | 3.22 (2.07–5.01) | True |
| risperidone | Antipsychotic | LOSS OF LIBIDO | 144 | 2.52 (2.14–2.98) | True | 75 | 2.79 (2.22–3.50) | True |
| risperidone | Antipsychotic | ERECTILE DYSFUNCTION | 563 | 3.57 (3.28–3.88) | True | 414 | 4.52 (4.10–4.98) | True |
| risperidone | Antipsychotic | EMOTIONAL POVERTY | 181 | 17.60 (15.08–20.55) | True | 159 | 31.31 (26.41–37.13) | True |
| risperidone | Antipsychotic | ANHEDONIA | 277 | 1.79 (1.59–2.02) | True | 142 | 1.24 (1.05–1.46) | True |
| risperidone | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 30 | 2.81 (1.96–4.04) | True | 21 | 4.02 (2.61–6.20) | True |
| risperidone | Antipsychotic | COGNITIVE DISORDER | 873 | 2.82 (2.63–3.01) | True | 637 | 2.75 (2.54–2.98) | True |
| risperidone | Antipsychotic | INSOMNIA | 2812 | 1.65 (1.59–1.72) | True | 2054 | 1.58 (1.51–1.65) | True |
| aripiprazole | Antipsychotic | SEXUAL DYSFUNCTION | 1211 | 18.27 (17.21–19.40) | True | 1030 | 44.62 (41.67–47.77) | True |
| aripiprazole | Antipsychotic | GENITAL HYPOAESTHESIA | 20 | 3.18 (2.04–4.96) | True | 14 | 10.29 (6.01–17.64) | True |
| aripiprazole | Antipsychotic | GENITAL ANAESTHESIA | 3 | 1.70 (0.54–5.30) | False | 0 | — | False |
| aripiprazole | Antipsychotic | ANORGASMIA | 75 | 4.52 (3.59–5.69) | True | 40 | 7.69 (5.60–10.55) | True |
| aripiprazole | Antipsychotic | LOSS OF LIBIDO | 166 | 3.07 (2.63–3.58) | True | 133 | 5.86 (4.93–6.96) | True |
| aripiprazole | Antipsychotic | ERECTILE DYSFUNCTION | 427 | 2.82 (2.57–3.11) | True | 304 | 3.85 (3.43–4.31) | True |
| aripiprazole | Antipsychotic | EMOTIONAL POVERTY | 239 | 25.48 (22.20–29.24) | True | 199 | 48.28 (41.29–56.45) | True |
| aripiprazole | Antipsychotic | ANHEDONIA | 805 | 5.63 (5.25–6.05) | True | 577 | 6.05 (5.57–6.58) | True |
| aripiprazole | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 56 | 5.62 (4.30–7.34) | True | 27 | 6.09 (4.15–8.93) | True |
| aripiprazole | Antipsychotic | COGNITIVE DISORDER | 817 | 2.77 (2.58–2.96) | True | 495 | 2.49 (2.28–2.72) | True |
| aripiprazole | Antipsychotic | INSOMNIA | 4052 | 2.55 (2.47–2.63) | True | 3037 | 2.78 (2.68–2.88) | True |
| metformin | Comparator | SEXUAL DYSFUNCTION | 137 | 0.52 (0.44–0.61) | False | 107 | 0.91 (0.75–1.10) | False |
| metformin | Comparator | GENITAL HYPOAESTHESIA | 7 | 0.31 (0.15–0.65) | False | 6 | 1.03 (0.46–2.32) | False |
| metformin | Comparator | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| metformin | Comparator | ANORGASMIA | 44 | 0.73 (0.54–0.99) | False | 34 | 1.57 (1.11–2.21) | True |
| metformin | Comparator | LOSS OF LIBIDO | 98 | 0.50 (0.41–0.61) | False | 79 | 0.83 (0.66–1.04) | False |
| metformin | Comparator | ERECTILE DYSFUNCTION | 811 | 1.53 (1.42–1.64) | True | 679 | 2.13 (1.97–2.30) | True |
| metformin | Comparator | EMOTIONAL POVERTY | 21 | 0.54 (0.35–0.83) | False | 7 | 0.33 (0.16–0.69) | False |
| metformin | Comparator | ANHEDONIA | 554 | 1.07 (0.98–1.16) | False | 377 | 0.94 (0.85–1.04) | False |
| metformin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 14 | 0.38 (0.23–0.65) | False | 11 | 0.59 (0.32–1.06) | False |
| metformin | Comparator | COGNITIVE DISORDER | 1099 | 1.04 (0.98–1.11) | False | 789 | 0.96 (0.90–1.03) | False |
| metformin | Comparator | INSOMNIA | 6777 | 1.19 (1.16–1.21) | True | 5231 | 1.15 (1.12–1.18) | True |
| atorvastatin | Comparator | SEXUAL DYSFUNCTION | 156 | 1.05 (0.90–1.23) | False | 102 | 1.57 (1.29–1.91) | True |
| atorvastatin | Comparator | GENITAL HYPOAESTHESIA | 2 | 0.16 (0.04–0.63) | False | 2 | 0.61 (0.15–2.46) | False |
| atorvastatin | Comparator | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| atorvastatin | Comparator | ANORGASMIA | 43 | 1.28 (0.95–1.73) | False | 28 | 2.32 (1.59–3.38) | True |
| atorvastatin | Comparator | LOSS OF LIBIDO | 62 | 0.57 (0.44–0.73) | False | 50 | 0.94 (0.71–1.25) | False |
| atorvastatin | Comparator | ERECTILE DYSFUNCTION | 759 | 2.55 (2.37–2.74) | True | 614 | 3.47 (3.20–3.76) | True |
| atorvastatin | Comparator | EMOTIONAL POVERTY | 2 | 0.09 (0.02–0.36) | False | 0 | — | False |
| atorvastatin | Comparator | ANHEDONIA | 661 | 2.29 (2.12–2.48) | True | 495 | 2.25 (2.06–2.46) | True |
| atorvastatin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 3 | 0.15 (0.05–0.45) | False | 3 | 0.29 (0.09–0.89) | False |
| atorvastatin | Comparator | COGNITIVE DISORDER | 669 | 1.13 (1.04–1.22) | True | 506 | 1.11 (1.02–1.21) | True |
| atorvastatin | Comparator | INSOMNIA | 5215 | 1.63 (1.59–1.68) | True | 4049 | 1.61 (1.56–1.66) | True |
| omeprazole | Comparator | SEXUAL DYSFUNCTION | 168 | 0.62 (0.54–0.73) | False | 91 | 0.82 (0.67–1.01) | False |
| omeprazole | Comparator | GENITAL HYPOAESTHESIA | 20 | 0.88 (0.56–1.37) | False | 9 | 1.67 (0.86–3.25) | False |
| omeprazole | Comparator | GENITAL ANAESTHESIA | 0 | — | False | 0 | — | False |
| omeprazole | Comparator | ANORGASMIA | 42 | 0.69 (0.51–0.93) | False | 19 | 0.92 (0.58–1.45) | False |
| omeprazole | Comparator | LOSS OF LIBIDO | 107 | 0.54 (0.45–0.65) | False | 69 | 0.77 (0.61–0.98) | False |
| omeprazole | Comparator | ERECTILE DYSFUNCTION | 661 | 1.21 (1.12–1.31) | True | 503 | 1.66 (1.52–1.82) | True |
| omeprazole | Comparator | EMOTIONAL POVERTY | 26 | 0.66 (0.45–0.97) | False | 20 | 1.01 (0.65–1.57) | False |
| omeprazole | Comparator | ANHEDONIA | 1006 | 1.95 (1.83–2.08) | True | 628 | 1.70 (1.57–1.84) | True |
| omeprazole | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 76 | 2.13 (1.69–2.68) | True | 21 | 1.21 (0.79–1.87) | False |
| omeprazole | Comparator | COGNITIVE DISORDER | 2326 | 2.25 (2.15–2.34) | True | 1782 | 2.40 (2.28–2.51) | True |
| omeprazole | Comparator | INSOMNIA | 9166 | 1.60 (1.57–1.64) | True | 6865 | 1.63 (1.59–1.67) | True |
| amoxicillin | Comparator | SEXUAL DYSFUNCTION | 39 | 0.64 (0.47–0.88) | False | 24 | 0.90 (0.60–1.34) | False |
| amoxicillin | Comparator | GENITAL HYPOAESTHESIA | 1 | 0.19 (0.03–1.37) | False | 1 | 0.75 (0.11–5.36) | False |
| amoxicillin | Comparator | GENITAL ANAESTHESIA | 1 | 0.70 (0.10–4.96) | False | 0 | — | False |
| amoxicillin | Comparator | ANORGASMIA | 3 | 0.22 (0.07–0.67) | False | 2 | 0.40 (0.10–1.59) | False |
| amoxicillin | Comparator | LOSS OF LIBIDO | 19 | 0.43 (0.27–0.67) | False | 13 | 0.60 (0.35–1.03) | False |
| amoxicillin | Comparator | ERECTILE DYSFUNCTION | 127 | 1.02 (0.86–1.22) | False | 75 | 1.00 (0.80–1.26) | False |
| amoxicillin | Comparator | EMOTIONAL POVERTY | 2 | 0.22 (0.06–0.90) | False | 1 | 0.21 (0.03–1.47) | False |
| amoxicillin | Comparator | ANHEDONIA | 781 | 6.77 (6.31–7.28) | True | 505 | 5.68 (5.20–6.21) | True |
| amoxicillin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 13 | 1.57 (0.91–2.71) | False | 8 | 1.90 (0.95–3.81) | False |
| amoxicillin | Comparator | COGNITIVE DISORDER | 261 | 1.08 (0.95–1.22) | False | 180 | 0.96 (0.83–1.12) | False |
| amoxicillin | Comparator | INSOMNIA | 1792 | 1.36 (1.30–1.43) | True | 1223 | 1.17 (1.11–1.24) | True |
