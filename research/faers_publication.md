# Peer-review FAERS sensitivity suite: active psychiatric comparators & pre/post-2019 notoriety split

Generated on **2026-12-10** via openFDA (`https://api.fda.gov/drug/event.json`) inside the SSRI/SNRI/5-ARI/isotretinoin-excluded universe (`n_clean = 17,424,886`; pre-June 2019 `n = 8,591,357`; post-June 2019 `n = 8,833,227`).

![FAERS Genital Numbness Forest Plot](faers_forest_plot.svg)

## 1. Genital numbness composite (`GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`) — active psych & non-psych comparators

| Drug | Group | Clean drug reports | Cases (`a`) | ROR (95% CI) | Signal? |
|---|---|---:|---:|---|---|
| **mirtazapine** | Focus (NaSSA) | 61,940 | 23 | 25.70 (16.76–39.39) | True |
| **aripiprazole** | Focus (Antipsychotic) | 95,054 | 14 | 9.82 (5.73–16.81) | True |
| **olanzapine** | Focus (Antipsychotic) | 83,826 | 5 | 3.85 (1.59–9.31) | True |
| **quetiapine** | Focus (Antipsychotic) | 134,378 | 7 | 3.37 (1.59–7.15) | True |
| **risperidone** | Focus (Antipsychotic) | 111,013 | 2 | 1.15 (0.29–4.61) | False |
| **bupropion** | Active psych comparator | 106,545 | 10 | 6.16 (3.27–11.58) | True |
| **lamotrigine** | Active psych comparator | 102,865 | 0 | — | False |
| **lithium** | Active psych comparator | 31,091 | 2 | 4.11 (1.02–16.53) | False |
| **buspirone** | Active psych comparator | 5,889 | 0 | — | False |
| **metformin** | Non-psych comparator | 386,693 | 6 | 0.99 (0.44–2.22) | False |
| **atorvastatin** | Non-psych comparator | 215,965 | 2 | 0.59 (0.15–2.35) | False |
| **omeprazole** | Non-psych comparator | 362,803 | 9 | 1.60 (0.82–3.10) | False |
| **amoxicillin** | Non-psych comparator | 88,300 | 1 | 0.72 (0.10–5.12) | False |

## 2. Pre-2019 vs. Post-2019 notoriety-bias split (EMA June 2019 PSSD label warning)

| Drug | Group | Pre-2019 `a` | Pre-2019 ROR (95% CI) | Pre sig | Post-2019 `a` | Post-2019 ROR (95% CI) | Post sig |
|---|---|---:|---|---|---:|---|---|
| **mirtazapine** | Focus (NaSSA) | 2 | 5.77 (1.42–23.42) | False | 21 | 38.60 (24.47–60.88) | True |
| **aripiprazole** | Focus (Antipsychotic) | 0 | — | False | 14 | 21.09 (12.22–36.40) | True |
| **olanzapine** | Focus (Antipsychotic) | 2 | 3.93 (0.97–15.94) | False | 3 | 3.99 (1.27–12.48) | True |
| **quetiapine** | Focus (Antipsychotic) | 1 | 1.11 (0.15–7.94) | False | 6 | 5.67 (2.51–12.81) | True |
| **risperidone** | Focus (Antipsychotic) | 2 | 2.32 (0.57–9.41) | False | 0 | — | False |
| **bupropion** | Active psych comparator | 1 | 1.51 (0.21–10.85) | False | 9 | 9.85 (5.04–19.27) | True |
| **lamotrigine** | Active psych comparator | 0 | — | False | 0 | — | False |
| **lithium** | Active psych comparator | 0 | — | False | 2 | 8.75 (2.17–35.25) | False |
| **buspirone** | Active psych comparator | 0 | — | False | 0 | — | False |

## 3. All five endpoints in the SSRI/SNRI/5-ARI-excluded universe

| Drug | Group | Endpoint | Cases (`a`) | ROR (95% CI) | Signal? |
|---|---|---|---:|---|---|
| mirtazapine | Focus (NaSSA) | GENITAL NUMBNESS (composite) | 23 | 25.70 (16.76–39.39) | True |
| mirtazapine | Focus (NaSSA) | GENITAL HYPOAESTHESIA | 19 | 21.92 (13.74–34.97) | True |
| mirtazapine | Focus (NaSSA) | GENITAL ANAESTHESIA | 4 | 140.17 (42.21–465.50) | True |
| mirtazapine | Focus (NaSSA) | EMOTIONAL POVERTY | 25 | 7.56 (5.08–11.25) | True |
| mirtazapine | Focus (NaSSA) | SEXUAL DYSFUNCTION | 88 | 4.75 (3.85–5.87) | True |
| aripiprazole | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 14 | 9.82 (5.73–16.81) | True |
| aripiprazole | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 14 | 10.29 (6.01–17.64) | True |
| aripiprazole | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | — | False |
| aripiprazole | Focus (Antipsychotic) | EMOTIONAL POVERTY | 199 | 48.28 (41.29–56.45) | True |
| aripiprazole | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 1030 | 44.62 (41.67–47.77) | True |
| olanzapine | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 5 | 3.85 (1.59–9.31) | True |
| olanzapine | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 5 | 4.02 (1.66–9.75) | True |
| olanzapine | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | — | False |
| olanzapine | Focus (Antipsychotic) | EMOTIONAL POVERTY | 173 | 46.03 (39.04–54.29) | True |
| olanzapine | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 701 | 31.90 (29.45–34.55) | True |
| quetiapine | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 7 | 3.37 (1.59–7.15) | True |
| quetiapine | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 7 | 3.53 (1.67–7.48) | True |
| quetiapine | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | — | False |
| quetiapine | Focus (Antipsychotic) | EMOTIONAL POVERTY | 174 | 28.81 (24.44–33.96) | True |
| quetiapine | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 689 | 19.39 (17.89–21.01) | True |
| risperidone | Focus (Antipsychotic) | GENITAL NUMBNESS (composite) | 2 | 1.15 (0.29–4.61) | False |
| risperidone | Focus (Antipsychotic) | GENITAL HYPOAESTHESIA | 2 | 1.20 (0.30–4.82) | False |
| risperidone | Focus (Antipsychotic) | GENITAL ANAESTHESIA | 0 | — | False |
| risperidone | Focus (Antipsychotic) | EMOTIONAL POVERTY | 159 | 31.31 (26.41–37.13) | True |
| risperidone | Focus (Antipsychotic) | SEXUAL DYSFUNCTION | 781 | 27.23 (25.24–29.39) | True |
| bupropion | Active psych comparator | GENITAL NUMBNESS (composite) | 10 | 6.16 (3.27–11.58) | True |
| bupropion | Active psych comparator | GENITAL HYPOAESTHESIA | 8 | 5.12 (2.53–10.35) | True |
| bupropion | Active psych comparator | GENITAL ANAESTHESIA | 2 | 32.51 (7.12–148.38) | False |
| bupropion | Active psych comparator | EMOTIONAL POVERTY | 31 | 5.47 (3.83–7.83) | True |
| bupropion | Active psych comparator | SEXUAL DYSFUNCTION | 199 | 6.37 (5.53–7.34) | True |
| lamotrigine | Active psych comparator | GENITAL NUMBNESS (composite) | 0 | — | False |
| lamotrigine | Active psych comparator | GENITAL HYPOAESTHESIA | 0 | — | False |
| lamotrigine | Active psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| lamotrigine | Active psych comparator | EMOTIONAL POVERTY | 13 | 2.33 (1.35–4.03) | True |
| lamotrigine | Active psych comparator | SEXUAL DYSFUNCTION | 75 | 2.43 (1.93–3.05) | True |
| lithium | Active psych comparator | GENITAL NUMBNESS (composite) | 2 | 4.11 (1.02–16.53) | False |
| lithium | Active psych comparator | GENITAL HYPOAESTHESIA | 1 | 2.14 (0.30–15.28) | False |
| lithium | Active psych comparator | GENITAL ANAESTHESIA | 1 | 50.86 (6.57–393.97) | False |
| lithium | Active psych comparator | EMOTIONAL POVERTY | 15 | 8.96 (5.38–14.92) | True |
| lithium | Active psych comparator | SEXUAL DYSFUNCTION | 58 | 6.22 (4.80–8.06) | True |
| buspirone | Active psych comparator | GENITAL NUMBNESS (composite) | 0 | — | False |
| buspirone | Active psych comparator | GENITAL HYPOAESTHESIA | 0 | — | False |
| buspirone | Active psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| buspirone | Active psych comparator | EMOTIONAL POVERTY | 2 | 6.23 (1.56–24.95) | False |
| buspirone | Active psych comparator | SEXUAL DYSFUNCTION | 7 | 3.93 (1.87–8.25) | True |
| metformin | Non-psych comparator | GENITAL NUMBNESS (composite) | 6 | 0.99 (0.44–2.22) | False |
| metformin | Non-psych comparator | GENITAL HYPOAESTHESIA | 6 | 1.03 (0.46–2.32) | False |
| metformin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| metformin | Non-psych comparator | EMOTIONAL POVERTY | 7 | 0.33 (0.16–0.69) | False |
| metformin | Non-psych comparator | SEXUAL DYSFUNCTION | 107 | 0.91 (0.75–1.10) | False |
| atorvastatin | Non-psych comparator | GENITAL NUMBNESS (composite) | 2 | 0.59 (0.15–2.35) | False |
| atorvastatin | Non-psych comparator | GENITAL HYPOAESTHESIA | 2 | 0.61 (0.15–2.46) | False |
| atorvastatin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| atorvastatin | Non-psych comparator | EMOTIONAL POVERTY | 0 | — | False |
| atorvastatin | Non-psych comparator | SEXUAL DYSFUNCTION | 102 | 1.57 (1.29–1.91) | True |
| omeprazole | Non-psych comparator | GENITAL NUMBNESS (composite) | 9 | 1.60 (0.82–3.10) | False |
| omeprazole | Non-psych comparator | GENITAL HYPOAESTHESIA | 9 | 1.67 (0.86–3.25) | False |
| omeprazole | Non-psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| omeprazole | Non-psych comparator | EMOTIONAL POVERTY | 20 | 1.01 (0.65–1.57) | False |
| omeprazole | Non-psych comparator | SEXUAL DYSFUNCTION | 91 | 0.82 (0.67–1.01) | False |
| amoxicillin | Non-psych comparator | GENITAL NUMBNESS (composite) | 1 | 0.72 (0.10–5.12) | False |
| amoxicillin | Non-psych comparator | GENITAL HYPOAESTHESIA | 1 | 0.75 (0.11–5.36) | False |
| amoxicillin | Non-psych comparator | GENITAL ANAESTHESIA | 0 | — | False |
| amoxicillin | Non-psych comparator | EMOTIONAL POVERTY | 1 | 0.21 (0.03–1.47) | False |
| amoxicillin | Non-psych comparator | SEXUAL DYSFUNCTION | 24 | 0.90 (0.60–1.34) | False |
