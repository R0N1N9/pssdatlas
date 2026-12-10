# Cross-class FAERS & ChEMBL target synthesis (olanzapine, quetiapine, mirtazapine vs. SSRIs)

Derived from `data/faers.csv` and `data/targets.json` (snapshot 2026-11-18), plus openFDA MedDRA term check.

## 1. openFDA MedDRA term check for post-SSRI / persistent sexual terms

- `POST-SSRI SEXUAL DYSFUNCTION`: **0** total FAERS reports
- `POST SSRI SEXUAL DYSFUNCTION`: **0** total FAERS reports
- `PERSISTENT SEXUAL DYSFUNCTION`: **0** total FAERS reports
- `POST-FINASTERIDE SYNDROME`: **0** total FAERS reports
- `GENITAL HYPOAESTHESIA`: **1021** total FAERS reports
- `GENITAL ANAESTHESIA`: **269** total FAERS reports

## 2. FAERS disproportionality: olanzapine, quetiapine, mirtazapine vs. SSRIs & controls

| Drug | Class | Reaction | Cases (`a`) | ROR (95% CI) | Signal? |
|---|---|---|---:|---|---|
| olanzapine | Antipsychotic | ANY SEXUAL DYSFUNCTION (composite) | 1453 | 5.22 (4.95–5.50) | True |
| olanzapine | Antipsychotic | SEXUAL DYSFUNCTION | 817 | 13.69 (12.75–14.71) | True |
| olanzapine | Antipsychotic | GENITAL HYPOAESTHESIA | 5 | 0.90 (0.38–2.18) | False |
| olanzapine | Antipsychotic | GENITAL ANAESTHESIA | 0 | — | False |
| olanzapine | Antipsychotic | ANORGASMIA | 36 | 2.47 (1.77–3.43) | True |
| olanzapine | Antipsychotic | LOSS OF LIBIDO | 57 | 1.20 (0.93–1.56) | False |
| olanzapine | Antipsychotic | ERECTILE DYSFUNCTION | 426 | 3.27 (2.97–3.60) | True |
| olanzapine | Antipsychotic | ANHEDONIA | 238 | 1.87 (1.64–2.12) | True |
| olanzapine | Antipsychotic | EMOTIONAL POVERTY | 191 | 22.75 (19.56–26.47) | True |
| olanzapine | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 40 | 4.57 (3.34–6.25) | True |
| olanzapine | Antipsychotic | COGNITIVE DISORDER | 911 | 3.60 (3.37–3.85) | True |
| olanzapine | Antipsychotic | INSOMNIA | 2976 | 2.14 (2.07–2.22) | True |
| quetiapine | Antipsychotic | ANY SEXUAL DYSFUNCTION (composite) | 1832 | 3.77 (3.59–3.95) | True |
| quetiapine | Antipsychotic | SEXUAL DYSFUNCTION | 830 | 7.91 (7.37–8.49) | True |
| quetiapine | Antipsychotic | GENITAL HYPOAESTHESIA | 13 | 1.35 (0.78–2.33) | False |
| quetiapine | Antipsychotic | GENITAL ANAESTHESIA | 0 | — | False |
| quetiapine | Antipsychotic | ANORGASMIA | 60 | 2.37 (1.83–3.06) | True |
| quetiapine | Antipsychotic | LOSS OF LIBIDO | 180 | 2.20 (1.90–2.55) | True |
| quetiapine | Antipsychotic | ERECTILE DYSFUNCTION | 568 | 2.50 (2.30–2.72) | True |
| quetiapine | Antipsychotic | ANHEDONIA | 498 | 2.26 (2.06–2.46) | True |
| quetiapine | Antipsychotic | EMOTIONAL POVERTY | 223 | 15.48 (13.44–17.84) | True |
| quetiapine | Antipsychotic | DEPERSONALISATION/DEREALISATION DISORDER | 143 | 10.01 (8.43–11.89) | True |
| quetiapine | Antipsychotic | COGNITIVE DISORDER | 1581 | 3.62 (3.44–3.81) | True |
| quetiapine | Antipsychotic | INSOMNIA | 9378 | 4.05 (3.96–4.13) | True |
| mirtazapine | Other antidepressant | ANY SEXUAL DYSFUNCTION (composite) | 695 | 2.92 (2.71–3.15) | True |
| mirtazapine | Other antidepressant | SEXUAL DYSFUNCTION | 221 | 4.16 (3.64–4.76) | True |
| mirtazapine | Other antidepressant | GENITAL HYPOAESTHESIA | 25 | 5.53 (3.71–8.22) | True |
| mirtazapine | Other antidepressant | GENITAL ANAESTHESIA | 10 | 8.11 (4.31–15.26) | True |
| mirtazapine | Other antidepressant | ANORGASMIA | 64 | 5.31 (4.14–6.80) | True |
| mirtazapine | Other antidepressant | LOSS OF LIBIDO | 117 | 2.98 (2.48–3.58) | True |
| mirtazapine | Other antidepressant | ERECTILE DYSFUNCTION | 252 | 2.29 (2.03–2.60) | True |
| mirtazapine | Other antidepressant | ANHEDONIA | 353 | 3.34 (3.00–3.71) | True |
| mirtazapine | Other antidepressant | EMOTIONAL POVERTY | 44 | 5.67 (4.21–7.66) | True |
| mirtazapine | Other antidepressant | DEPERSONALISATION/DEREALISATION DISORDER | 148 | 21.86 (18.44–25.90) | True |
| mirtazapine | Other antidepressant | COGNITIVE DISORDER | 648 | 3.04 (2.81–3.29) | True |
| mirtazapine | Other antidepressant | INSOMNIA | 3076 | 2.67 (2.58–2.77) | True |
| sertraline | SSRI | ANY SEXUAL DYSFUNCTION (composite) | 2801 | 5.16 (4.96–5.36) | True |
| sertraline | SSRI | SEXUAL DYSFUNCTION | 960 | 8.11 (7.59–8.66) | True |
| sertraline | SSRI | GENITAL HYPOAESTHESIA | 128 | 13.29 (11.03–16.01) | True |
| sertraline | SSRI | GENITAL ANAESTHESIA | 83 | 39.73 (30.59–51.59) | True |
| sertraline | SSRI | ANORGASMIA | 419 | 16.97 (15.28–18.85) | True |
| sertraline | SSRI | LOSS OF LIBIDO | 585 | 6.61 (6.07–7.19) | True |
| sertraline | SSRI | ERECTILE DYSFUNCTION | 900 | 3.52 (3.29–3.76) | True |
| sertraline | SSRI | ANHEDONIA | 902 | 3.65 (3.41–3.90) | True |
| sertraline | SSRI | EMOTIONAL POVERTY | 198 | 11.80 (10.17–13.69) | True |
| sertraline | SSRI | DEPERSONALISATION/DEREALISATION DISORDER | 187 | 11.83 (10.15–13.78) | True |
| sertraline | SSRI | COGNITIVE DISORDER | 1263 | 2.50 (2.37–2.65) | True |
| sertraline | SSRI | INSOMNIA | 7351 | 2.71 (2.64–2.77) | True |
| fluoxetine | SSRI | ANY SEXUAL DYSFUNCTION (composite) | 1323 | 3.93 (3.72–4.15) | True |
| fluoxetine | SSRI | SEXUAL DYSFUNCTION | 475 | 6.38 (5.82–6.99) | True |
| fluoxetine | SSRI | GENITAL HYPOAESTHESIA | 36 | 5.60 (4.01–7.81) | True |
| fluoxetine | SSRI | GENITAL ANAESTHESIA | 50 | 33.61 (24.68–45.77) | True |
| fluoxetine | SSRI | ANORGASMIA | 180 | 10.90 (9.37–12.69) | True |
| fluoxetine | SSRI | LOSS OF LIBIDO | 292 | 5.30 (4.71–5.95) | True |
| fluoxetine | SSRI | ERECTILE DYSFUNCTION | 387 | 2.46 (2.23–2.72) | True |
| fluoxetine | SSRI | ANHEDONIA | 516 | 3.42 (3.13–3.73) | True |
| fluoxetine | SSRI | EMOTIONAL POVERTY | 85 | 7.83 (6.29–9.74) | True |
| fluoxetine | SSRI | DEPERSONALISATION/DEREALISATION DISORDER | 112 | 11.19 (9.23–13.57) | True |
| fluoxetine | SSRI | COGNITIVE DISORDER | 689 | 2.25 (2.08–2.42) | True |
| fluoxetine | SSRI | INSOMNIA | 4401 | 2.67 (2.59–2.75) | True |
| paroxetine | SSRI | ANY SEXUAL DYSFUNCTION (composite) | 1633 | 7.16 (6.82–7.53) | True |
| paroxetine | SSRI | SEXUAL DYSFUNCTION | 528 | 10.40 (9.53–11.36) | True |
| paroxetine | SSRI | GENITAL HYPOAESTHESIA | 19 | 4.22 (2.68–6.65) | True |
| paroxetine | SSRI | GENITAL ANAESTHESIA | 21 | 18.04 (11.55–28.19) | True |
| paroxetine | SSRI | ANORGASMIA | 166 | 14.57 (12.44–17.05) | True |
| paroxetine | SSRI | LOSS OF LIBIDO | 277 | 7.31 (6.48–8.24) | True |
| paroxetine | SSRI | ERECTILE DYSFUNCTION | 423 | 3.93 (3.57–4.33) | True |
| paroxetine | SSRI | ANHEDONIA | 365 | 3.50 (3.15–3.88) | True |
| paroxetine | SSRI | EMOTIONAL POVERTY | 67 | 8.88 (6.95–11.34) | True |
| paroxetine | SSRI | DEPERSONALISATION/DEREALISATION DISORDER | 107 | 15.52 (12.75–18.89) | True |
| paroxetine | SSRI | COGNITIVE DISORDER | 569 | 2.70 (2.48–2.93) | True |
| paroxetine | SSRI | INSOMNIA | 3905 | 3.48 (3.37–3.59) | True |
| citalopram | SSRI | ANY SEXUAL DYSFUNCTION (composite) | 1400 | 4.05 (3.84–4.27) | True |
| citalopram | SSRI | SEXUAL DYSFUNCTION | 442 | 5.75 (5.23–6.33) | True |
| citalopram | SSRI | GENITAL HYPOAESTHESIA | 88 | 14.13 (11.35–17.60) | True |
| citalopram | SSRI | GENITAL ANAESTHESIA | 21 | 12.05 (7.71–18.83) | True |
| citalopram | SSRI | ANORGASMIA | 246 | 14.93 (13.09–17.03) | True |
| citalopram | SSRI | LOSS OF LIBIDO | 330 | 5.85 (5.24–6.53) | True |
| citalopram | SSRI | ERECTILE DYSFUNCTION | 516 | 3.22 (2.95–3.51) | True |
| citalopram | SSRI | ANHEDONIA | 503 | 3.24 (2.96–3.54) | True |
| citalopram | SSRI | EMOTIONAL POVERTY | 80 | 7.14 (5.70–8.94) | True |
| citalopram | SSRI | DEPERSONALISATION/DEREALISATION DISORDER | 62 | 5.82 (4.51–7.50) | True |
| citalopram | SSRI | COGNITIVE DISORDER | 932 | 2.98 (2.79–3.18) | True |
| citalopram | SSRI | INSOMNIA | 3680 | 2.15 (2.08–2.22) | True |
| escitalopram | SSRI | ANY SEXUAL DYSFUNCTION (composite) | 1492 | 4.18 (3.97–4.41) | True |
| escitalopram | SSRI | SEXUAL DYSFUNCTION | 588 | 7.51 (6.91–8.16) | True |
| escitalopram | SSRI | GENITAL HYPOAESTHESIA | 86 | 13.32 (10.67–16.63) | True |
| escitalopram | SSRI | GENITAL ANAESTHESIA | 53 | 34.00 (25.13–45.98) | True |
| escitalopram | SSRI | ANORGASMIA | 164 | 9.28 (7.92–10.87) | True |
| escitalopram | SSRI | LOSS OF LIBIDO | 342 | 5.87 (5.27–6.54) | True |
| escitalopram | SSRI | ERECTILE DYSFUNCTION | 520 | 3.13 (2.87–3.42) | True |
| escitalopram | SSRI | ANHEDONIA | 669 | 4.20 (3.89–4.54) | True |
| escitalopram | SSRI | EMOTIONAL POVERTY | 97 | 8.47 (6.89–10.40) | True |
| escitalopram | SSRI | DEPERSONALISATION/DEREALISATION DISORDER | 78 | 7.15 (5.70–8.98) | True |
| escitalopram | SSRI | COGNITIVE DISORDER | 884 | 2.73 (2.55–2.91) | True |
| escitalopram | SSRI | INSOMNIA | 4555 | 2.60 (2.52–2.68) | True |
| venlafaxine | SNRI | ANY SEXUAL DYSFUNCTION (composite) | 1444 | 4.31 (4.09–4.54) | True |
| venlafaxine | SNRI | SEXUAL DYSFUNCTION | 394 | 5.25 (4.75–5.81) | True |
| venlafaxine | SNRI | GENITAL HYPOAESTHESIA | 30 | 4.64 (3.23–6.68) | True |
| venlafaxine | SNRI | GENITAL ANAESTHESIA | 43 | 28.00 (20.18–38.85) | True |
| venlafaxine | SNRI | ANORGASMIA | 158 | 9.49 (8.08–11.15) | True |
| venlafaxine | SNRI | LOSS OF LIBIDO | 284 | 5.15 (4.58–5.80) | True |
| venlafaxine | SNRI | ERECTILE DYSFUNCTION | 517 | 3.32 (3.04–3.62) | True |
| venlafaxine | SNRI | ANHEDONIA | 441 | 2.91 (2.65–3.20) | True |
| venlafaxine | SNRI | EMOTIONAL POVERTY | 114 | 10.72 (8.86–12.97) | True |
| venlafaxine | SNRI | DEPERSONALISATION/DEREALISATION DISORDER | 90 | 8.86 (7.16–10.97) | True |
| venlafaxine | SNRI | COGNITIVE DISORDER | 877 | 2.88 (2.69–3.08) | True |
| venlafaxine | SNRI | INSOMNIA | 4907 | 3.00 (2.91–3.09) | True |
| finasteride | 5-ARI / retinoid | ANY SEXUAL DYSFUNCTION (composite) | 6083 | 48.38 (47.04–49.76) | True |
| finasteride | 5-ARI / retinoid | SEXUAL DYSFUNCTION | 2426 | 91.14 (87.06–95.42) | True |
| finasteride | 5-ARI / retinoid | GENITAL HYPOAESTHESIA | 269 | 124.29 (107.85–143.22) | True |
| finasteride | 5-ARI / retinoid | GENITAL ANAESTHESIA | 14 | 17.58 (10.26–30.13) | True |
| finasteride | 5-ARI / retinoid | ANORGASMIA | 189 | 25.24 (21.76–29.28) | True |
| finasteride | 5-ARI / retinoid | LOSS OF LIBIDO | 1724 | 86.39 (81.86–91.17) | True |
| finasteride | 5-ARI / retinoid | ERECTILE DYSFUNCTION | 4258 | 77.28 (74.67–79.98) | True |
| finasteride | 5-ARI / retinoid | ANHEDONIA | 647 | 9.51 (8.79–10.29) | True |
| finasteride | 5-ARI / retinoid | EMOTIONAL POVERTY | 52 | 10.27 (7.79–13.54) | True |
| finasteride | 5-ARI / retinoid | DEPERSONALISATION/DEREALISATION DISORDER | 64 | 13.55 (10.55–17.41) | True |
| finasteride | 5-ARI / retinoid | COGNITIVE DISORDER | 1561 | 11.63 (11.05–12.24) | True |
| finasteride | 5-ARI / retinoid | INSOMNIA | 2160 | 2.85 (2.73–2.98) | True |
| isotretinoin | 5-ARI / retinoid | ANY SEXUAL DYSFUNCTION (composite) | 380 | 2.96 (2.68–3.28) | True |
| isotretinoin | 5-ARI / retinoid | SEXUAL DYSFUNCTION | 48 | 1.66 (1.25–2.20) | True |
| isotretinoin | 5-ARI / retinoid | GENITAL HYPOAESTHESIA | 25 | 10.31 (6.93–15.34) | True |
| isotretinoin | 5-ARI / retinoid | GENITAL ANAESTHESIA | 8 | 12.01 (5.94–24.28) | True |
| isotretinoin | 5-ARI / retinoid | ANORGASMIA | 14 | 2.12 (1.25–3.59) | True |
| isotretinoin | 5-ARI / retinoid | LOSS OF LIBIDO | 88 | 4.17 (3.38–5.15) | True |
| isotretinoin | 5-ARI / retinoid | ERECTILE DYSFUNCTION | 243 | 4.13 (3.64–4.69) | True |
| isotretinoin | 5-ARI / retinoid | ANHEDONIA | 71 | 1.23 (0.98–1.56) | False |
| isotretinoin | 5-ARI / retinoid | EMOTIONAL POVERTY | 6 | 1.41 (0.63–3.14) | False |
| isotretinoin | 5-ARI / retinoid | DEPERSONALISATION/DEREALISATION DISORDER | 12 | 3.00 (1.70–5.30) | True |
| isotretinoin | 5-ARI / retinoid | COGNITIVE DISORDER | 33 | 0.28 (0.20–0.40) | False |
| isotretinoin | 5-ARI / retinoid | INSOMNIA | 450 | 0.70 (0.64–0.77) | False |
| metformin | Comparator | ANY SEXUAL DYSFUNCTION (composite) | 1175 | 1.02 (0.96–1.08) | False |
| metformin | Comparator | SEXUAL DYSFUNCTION | 137 | 0.52 (0.44–0.62) | False |
| metformin | Comparator | GENITAL HYPOAESTHESIA | 7 | 0.31 (0.15–0.65) | False |
| metformin | Comparator | GENITAL ANAESTHESIA | 0 | — | False |
| metformin | Comparator | ANORGASMIA | 44 | 0.74 (0.55–1.00) | False |
| metformin | Comparator | LOSS OF LIBIDO | 98 | 0.51 (0.42–0.62) | False |
| metformin | Comparator | ERECTILE DYSFUNCTION | 811 | 1.55 (1.44–1.66) | True |
| metformin | Comparator | ANHEDONIA | 554 | 1.08 (0.99–1.17) | False |
| metformin | Comparator | EMOTIONAL POVERTY | 21 | 0.55 (0.35–0.84) | False |
| metformin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 14 | 0.38 (0.23–0.65) | False |
| metformin | Comparator | COGNITIVE DISORDER | 1099 | 1.06 (1.00–1.13) | False |
| metformin | Comparator | INSOMNIA | 6777 | 1.20 (1.17–1.23) | True |
| atorvastatin | Comparator | ANY SEXUAL DYSFUNCTION (composite) | 1151 | 1.78 (1.68–1.89) | True |
| atorvastatin | Comparator | SEXUAL DYSFUNCTION | 154 | 1.05 (0.90–1.23) | False |
| atorvastatin | Comparator | GENITAL HYPOAESTHESIA | 2 | 0.16 (0.04–0.63) | False |
| atorvastatin | Comparator | GENITAL ANAESTHESIA | 0 | — | False |
| atorvastatin | Comparator | ANORGASMIA | 43 | 1.29 (0.96–1.75) | False |
| atorvastatin | Comparator | LOSS OF LIBIDO | 62 | 0.57 (0.45–0.74) | False |
| atorvastatin | Comparator | ERECTILE DYSFUNCTION | 759 | 2.59 (2.40–2.78) | True |
| atorvastatin | Comparator | ANHEDONIA | 661 | 2.32 (2.14–2.50) | True |
| atorvastatin | Comparator | EMOTIONAL POVERTY | 2 | 0.09 (0.02–0.37) | False |
| atorvastatin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 3 | 0.15 (0.05–0.45) | False |
| atorvastatin | Comparator | COGNITIVE DISORDER | 669 | 1.14 (1.06–1.23) | True |
| atorvastatin | Comparator | INSOMNIA | 5215 | 1.65 (1.60–1.70) | True |
| omeprazole | Comparator | ANY SEXUAL DYSFUNCTION (composite) | 1096 | 0.93 (0.88–0.99) | False |
| omeprazole | Comparator | SEXUAL DYSFUNCTION | 168 | 0.63 (0.54–0.74) | False |
| omeprazole | Comparator | GENITAL HYPOAESTHESIA | 20 | 0.88 (0.57–1.38) | False |
| omeprazole | Comparator | GENITAL ANAESTHESIA | 0 | — | False |
| omeprazole | Comparator | ANORGASMIA | 42 | 0.69 (0.51–0.94) | False |
| omeprazole | Comparator | LOSS OF LIBIDO | 107 | 0.55 (0.45–0.66) | False |
| omeprazole | Comparator | ERECTILE DYSFUNCTION | 661 | 1.23 (1.14–1.33) | True |
| omeprazole | Comparator | ANHEDONIA | 1005 | 1.97 (1.85–2.10) | True |
| omeprazole | Comparator | EMOTIONAL POVERTY | 26 | 0.67 (0.45–0.98) | False |
| omeprazole | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 76 | 2.14 (1.70–2.70) | True |
| omeprazole | Comparator | COGNITIVE DISORDER | 2326 | 2.28 (2.19–2.38) | True |
| omeprazole | Comparator | INSOMNIA | 9163 | 1.62 (1.59–1.66) | True |
| amoxicillin | Comparator | ANY SEXUAL DYSFUNCTION (composite) | 218 | 0.82 (0.71–0.93) | False |
| amoxicillin | Comparator | SEXUAL DYSFUNCTION | 39 | 0.65 (0.48–0.89) | False |
| amoxicillin | Comparator | GENITAL HYPOAESTHESIA | 1 | 0.19 (0.03–1.38) | False |
| amoxicillin | Comparator | GENITAL ANAESTHESIA | 1 | 0.71 (0.10–5.05) | False |
| amoxicillin | Comparator | ANORGASMIA | 3 | 0.22 (0.07–0.68) | False |
| amoxicillin | Comparator | LOSS OF LIBIDO | 19 | 0.43 (0.28–0.68) | False |
| amoxicillin | Comparator | ERECTILE DYSFUNCTION | 127 | 1.04 (0.87–1.24) | False |
| amoxicillin | Comparator | ANHEDONIA | 781 | 6.84 (6.37–7.35) | True |
| amoxicillin | Comparator | EMOTIONAL POVERTY | 2 | 0.23 (0.06–0.91) | False |
| amoxicillin | Comparator | DEPERSONALISATION/DEREALISATION DISORDER | 13 | 1.58 (0.91–2.72) | False |
| amoxicillin | Comparator | COGNITIVE DISORDER | 261 | 1.09 (0.97–1.24) | False |
| amoxicillin | Comparator | INSOMNIA | 1792 | 1.38 (1.31–1.44) | True |

## 3. ChEMBL target overlap (`pKi >= 6.0`, i.e., Ki <= 1 µM)

Proteins bound at `pKi >= 6.0` by **at least 2 of {olanzapine, quetiapine, mirtazapine}** AND **at least 1 SSRI**:

| Gene | Olanzapine pKi | Quetiapine pKi | Mirtazapine pKi | SSRIs with pKi >= 6.0 (pKi) |
|---|---:|---:|---:|---|
| `ADRA2A` | 6.69 | 6.03 | 7.70 | sertraline (6.96), fluoxetine (8.20) |
| `ADRA2B` | 6.86 | 6.67 | — | sertraline (7.08), fluoxetine (6.16) |
| `ADRA2C` | 7.09 | 7.11 | 7.75 | sertraline (6.19) |
| `CHRM1` | 8.16 | 6.40 | — | sertraline (6.51), fluoxetine (6.11), paroxetine (7.46) |
| `CHRM4` | 7.66 | 6.66 | — | sertraline (6.43), paroxetine (7.47) |
| `HRH1` | 8.51 | 8.00 | 8.80 | citalopram (6.43) |
| `HTR2A` | 8.40 | 6.92 | 7.62 | sertraline (6.11), fluoxetine (7.26) |
| `HTR2C` | 8.07 | 5.76 | 7.41 | sertraline (6.25), fluoxetine (7.21), citalopram (6.81) |

Proteins bound at `pKi >= 6.0` by **all three of {olanzapine, quetiapine, mirtazapine}** (even if not SSRIs):

| Gene | Olanzapine pKi | Quetiapine pKi | Mirtazapine pKi |
|---|---:|---:|---:|
| `HTR7` | 6.69 | 6.60 | 6.58 |
