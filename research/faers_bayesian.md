# FAERS genital numbness: Bayesian shrinkage (information component)

Source counts: `faers_publication.json` (2026-12-10), SSRI/SNRI/5-ARI/isotretinoin-excluded universe, N = 17,424,886 reports. Method: BCPNN information component with closed-form shrinkage (Noren et al. 2013); signal if IC025 > 0. Script: `faers_bayesian.py`.

| Drug | Group | Endpoint | a | Expected | IC (95% CrI) | IC signal | ROR (95% CI) | ROR signal |
|---|---|---|---|---|---|---|---|---|
| mirtazapine | Focus (NaSSA) | GENITAL NUMBNESS (composite) | 23 | 0.97 | 4.00 (3.35 to 4.52) | yes | 25.70 (16.76–39.39) | yes |
| mirtazapine | Focus (NaSSA) | GENITAL HYPOAESTHESIA | 19 | 0.93 | 3.77 (3.05 to 4.34) | yes | 21.92 (13.74–34.97) | yes |
| mirtazapine | Focus (NaSSA) | GENITAL ANAESTHESIA | 4 | 0.04 | 3.05 (1.31 to 4.13) | yes | 140.17 (42.21–465.50) | yes |
| mirtazapine | Focus (NaSSA) | EMOTIONAL POVERTY | 25 | 3.38 | 2.71 (2.09 to 3.23) | yes | 7.56 (5.08–11.25) | yes |
| mirtazapine | Focus (NaSSA) | SEXUAL DYSFUNCTION | 88 | 18.78 | 2.20 (1.88 to 2.48) | yes | 4.75 (3.85–5.87) | yes |
| aripiprazole | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 14 | 1.50 | 2.86 (2.01 to 3.52) | yes | 9.82 (5.73–16.81) | yes |
| aripiprazole | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 14 | 1.43 | 2.91 (2.06 to 3.57) | yes | 10.29 (6.01–17.64) | yes |
| aripiprazole | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | 0.07 | -0.18 (-10.17 to 2.15) | no | — | no |
| aripiprazole | Focus (Antipsychotic) | EMOTIONAL POVERTY | 199 | 5.19 | 5.13 (4.92 to 5.32) | yes | 48.28 (41.29–56.45) | yes |
| aripiprazole | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 1030 | 28.82 | 5.13 (5.05 to 5.22) | yes | 44.62 (41.67–47.77) | yes |
| olanzapine | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 5 | 1.32 | 1.60 (0.07 to 2.59) | yes | 3.85 (1.59–9.31) | yes |
| olanzapine | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 5 | 1.26 | 1.64 (0.12 to 2.64) | yes | 4.02 (1.66–9.75) | yes |
| olanzapine | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | 0.06 | -0.16 (-10.15 to 2.17) | no | — | no |
| olanzapine | Focus (Antipsychotic) | EMOTIONAL POVERTY | 173 | 4.58 | 5.09 (4.87 to 5.30) | yes | 46.03 (39.04–54.29) | yes |
| olanzapine | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 701 | 25.42 | 4.76 (4.65 to 4.86) | yes | 31.90 (29.45–34.55) | yes |
| quetiapine | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 7 | 2.11 | 1.52 (0.26 to 2.40) | yes | 3.37 (1.59–7.15) | yes |
| quetiapine | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 7 | 2.02 | 1.57 (0.31 to 2.45) | yes | 3.53 (1.67–7.48) | yes |
| quetiapine | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | 0.09 | -0.24 (-10.24 to 2.08) | no | — | no |
| quetiapine | Focus (Antipsychotic) | EMOTIONAL POVERTY | 174 | 7.34 | 4.48 (4.25 to 4.68) | yes | 28.81 (24.44–33.96) | yes |
| quetiapine | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 689 | 40.75 | 4.06 (3.95 to 4.17) | yes | 19.39 (17.89–21.01) | yes |
| risperidone | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 2 | 1.75 | 0.15 (-2.43 to 1.51) | no | 1.15 (0.29–4.61) | no |
| risperidone | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 2 | 1.67 | 0.20 (-2.38 to 1.56) | no | 1.20 (0.30–4.82) | no |
| risperidone | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | 0.08 | -0.20 (-10.20 to 2.12) | no | — | no |
| risperidone | Focus (Antipsychotic) | EMOTIONAL POVERTY | 159 | 6.07 | 4.60 (4.37 to 4.82) | yes | 31.31 (26.41–37.13) | yes |
| risperidone | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 781 | 33.66 | 4.52 (4.41 to 4.62) | yes | 27.23 (25.24–29.39) | yes |
| bupropion | Active psych comparator | GENITAL NUMBNESS (composite) | 10 | 1.68 | 2.27 (1.24 to 3.03) | yes | 6.16 (3.27–11.58) | yes |
| bupropion | Active psych comparator | GENITAL HYPOAESTHESIA | 8 | 1.60 | 2.02 (0.85 to 2.84) | yes | 5.12 (2.53–10.35) | yes |
| bupropion | Active psych comparator | GENITAL ANAESTHESIA | 2 | 0.07 | 2.12 (-0.46 to 3.48) | no | 32.51 (7.12–148.38) | no |
| bupropion | Active psych comparator | EMOTIONAL POVERTY | 31 | 5.82 | 2.32 (1.76 to 2.78) | yes | 5.47 (3.83–7.83) | yes |
| bupropion | Active psych comparator | SEXUAL DYSFUNCTION | 199 | 32.31 | 2.60 (2.40 to 2.80) | yes | 6.37 (5.53–7.34) | yes |
| lamotrigine | Active psych comparator | GENITAL NUMBNESS (composite) | 0 | 1.62 | -2.08 (-12.07 to 0.25) | no | — | no |
| lamotrigine | Active psych comparator | GENITAL HYPOAESTHESIA | 0 | 1.55 | -2.03 (-12.03 to 0.30) | no | — | no |
| lamotrigine | Active psych comparator | GENITAL ANAESTHESIA | 0 | 0.07 | -0.19 (-10.18 to 2.14) | no | — | no |
| lamotrigine | Active psych comparator | EMOTIONAL POVERTY | 13 | 5.62 | 1.14 (0.25 to 1.82) | yes | 2.33 (1.35–4.03) | yes |
| lamotrigine | Active psych comparator | SEXUAL DYSFUNCTION | 75 | 31.19 | 1.25 (0.91 to 1.56) | yes | 2.43 (1.93–3.05) | yes |
| lithium | Active psych comparator | GENITAL NUMBNESS (composite) | 2 | 0.49 | 1.34 (-1.25 to 2.70) | no | 4.11 (1.02–16.53) | no |
| lithium | Active psych comparator | GENITAL HYPOAESTHESIA | 1 | 0.47 | 0.63 (-3.17 to 2.27) | no | 2.14 (0.30–15.28) | no |
| lithium | Active psych comparator | GENITAL ANAESTHESIA | 1 | 0.02 | 1.52 (-2.27 to 3.16) | no | 50.86 (6.57–393.97) | no |
| lithium | Active psych comparator | EMOTIONAL POVERTY | 15 | 1.70 | 2.82 (2.00 to 3.46) | yes | 8.96 (5.38–14.92) | yes |
| lithium | Active psych comparator | SEXUAL DYSFUNCTION | 58 | 9.43 | 2.56 (2.16 to 2.91) | yes | 6.22 (4.80–8.06) | yes |
| buspirone | Active psych comparator | GENITAL NUMBNESS (composite) | 0 | 0.09 | -0.24 (-10.24 to 2.08) | no | — | no |
| buspirone | Active psych comparator | GENITAL HYPOAESTHESIA | 0 | 0.09 | -0.23 (-10.23 to 2.09) | no | — | no |
| buspirone | Active psych comparator | GENITAL ANAESTHESIA | 0 | 0.00 | -0.01 (-10.00 to 2.32) | no | — | no |
| buspirone | Active psych comparator | EMOTIONAL POVERTY | 2 | 0.32 | 1.60 (-0.98 to 2.96) | no | 6.23 (1.56–24.95) | no |
| buspirone | Active psych comparator | SEXUAL DYSFUNCTION | 7 | 1.79 | 1.71 (0.45 to 2.59) | yes | 3.93 (1.87–8.25) | yes |
| metformin | Non-psych comparator | GENITAL NUMBNESS (composite) | 6 | 6.08 | -0.02 (-1.39 to 0.91) | no | 0.99 (0.44–2.22) | no |
| metformin | Non-psych comparator | GENITAL HYPOAESTHESIA | 6 | 5.81 | 0.04 (-1.33 to 0.97) | no | 1.03 (0.46–2.32) | no |
| metformin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | 0.27 | -0.62 (-10.61 to 1.71) | no | — | no |
| metformin | Non-psych comparator | EMOTIONAL POVERTY | 7 | 21.13 | -1.53 (-2.79 to -0.65) | no | 0.33 (0.16–0.69) | no |
| metformin | Non-psych comparator | SEXUAL DYSFUNCTION | 107 | 117.26 | -0.13 (-0.42 to 0.13) | no | 0.91 (0.75–1.10) | no |
| atorvastatin | Non-psych comparator | GENITAL NUMBNESS (composite) | 2 | 3.40 | -0.64 (-3.23 to 0.72) | no | 0.59 (0.15–2.35) | no |
| atorvastatin | Non-psych comparator | GENITAL HYPOAESTHESIA | 2 | 3.25 | -0.58 (-3.17 to 0.78) | no | 0.61 (0.15–2.46) | no |
| atorvastatin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | 0.15 | -0.38 (-10.37 to 1.95) | no | — | no |
| atorvastatin | Non-psych comparator | EMOTIONAL POVERTY | 0 | 11.80 | -4.62 (-14.61 to -2.29) | no | — | no |
| atorvastatin | Non-psych comparator | SEXUAL DYSFUNCTION | 102 | 65.49 | 0.64 (0.34 to 0.90) | yes | 1.57 (1.29–1.91) | yes |
| omeprazole | Non-psych comparator | GENITAL NUMBNESS (composite) | 9 | 5.71 | 0.61 (-0.48 to 1.41) | no | 1.60 (0.82–3.10) | no |
| omeprazole | Non-psych comparator | GENITAL HYPOAESTHESIA | 9 | 5.46 | 0.67 (-0.42 to 1.46) | no | 1.67 (0.86–3.25) | no |
| omeprazole | Non-psych comparator | GENITAL ANAESTHESIA | 0 | 0.25 | -0.58 (-10.58 to 1.74) | no | — | no |
| omeprazole | Non-psych comparator | EMOTIONAL POVERTY | 20 | 19.82 | 0.01 (-0.69 to 0.57) | no | 1.01 (0.65–1.57) | no |
| omeprazole | Non-psych comparator | SEXUAL DYSFUNCTION | 91 | 110.02 | -0.27 (-0.58 to 0.01) | no | 0.82 (0.67–1.01) | no |
| amoxicillin | Non-psych comparator | GENITAL NUMBNESS (composite) | 1 | 1.39 | -0.33 (-4.13 to 1.31) | no | 0.72 (0.10–5.12) | no |
| amoxicillin | Non-psych comparator | GENITAL HYPOAESTHESIA | 1 | 1.33 | -0.28 (-4.08 to 1.35) | no | 0.75 (0.11–5.36) | no |
| amoxicillin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | 0.06 | -0.17 (-10.16 to 2.16) | no | — | no |
| amoxicillin | Non-psych comparator | EMOTIONAL POVERTY | 1 | 4.82 | -1.83 (-5.62 to -0.19) | no | 0.21 (0.03–1.47) | no |
| amoxicillin | Non-psych comparator | SEXUAL DYSFUNCTION | 24 | 26.78 | -0.15 (-0.79 to 0.36) | no | 0.90 (0.60–1.34) | no |

IC and ROR agree on signal status for 65 of 65 drug-endpoint pairs. IC is a log2 ratio: IC = 3 means about 8 times more reports than expected.

Limits are the same as for the ROR: spontaneous reports, no persistence information, unrecorded earlier SSRI exposure cannot be excluded.
