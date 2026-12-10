# Target tractability & clinical-trial candidate matrix

Generated on **2026-12-10** from committed `data/targets.json`, `pssd_atlas/config.toml`, and `data/papers.json`.

> **Research use only:** This matrix maps molecular targets, neural expression (GTEx), cross-class drug binding (`pKi >= 6.0` in ChEMBL), and existing marketed drugs (Open Targets) to help clinicians and researchers prioritize **controlled trials and biomarker studies**. It is not medical advice or a self-treatment list.

## 1. Cross-class bound & druggable targets (`n_ap_mirt_bound > 0` or `n_ssri_bound > 0`)

| Target | Hypothesis | Bound by AP/mirtazapine (`pKi ≥ 6`) | Bound by SSRIs (`pKi ≥ 6`) | Hypothal / NAc / Spinal TPM | Marketed drugs (count & examples) |
|---|---|---|---|---|---|
| `SLC6A4` | serotonin | olanzapine (6.3) | sertraline (10.1); fluoxetine (8.7); paroxetine (10.0); citalopram (8.4); escitalopram (8.7) | 0.1 / 0.1 / 0.1 | **25** (Amitriptyline, Amoxapine, Citalopram, Clomipramine, Dasotraline, Desvenlafaxine, Dothiepin, Duloxetine) |
| `ADRA2A` | serotonin | olanzapine (6.7); quetiapine (6.0); mirtazapine (7.7) | sertraline (7.0); fluoxetine (8.2) | 6.2 / 0.5 / 1.0 | **31** (Alseroxylon, Apraclonidine, Brimonidine, Celiprolol, Clonidine, Dexmedetomidine, Dipivefrin, Droxidopa) |
| `HTR2A` | serotonin | olanzapine (8.4); quetiapine (6.9); mirtazapine (7.6) | sertraline (6.1); fluoxetine (7.3) | 2.8 / 1.7 / 0.5 | **31** (Amisulpride, Aripiprazole, Asenapine, Blonanserin, Brexpiprazole, Chlorpromazine, Chlorprothixene, Clothiapine) |
| `CHRM1` | experience | olanzapine (8.2); quetiapine (6.4) | sertraline (6.5); fluoxetine (6.1); paroxetine (7.5) | 1.6 / 40.9 / 0.3 | **27** (Anisotropine, Atropine, Benztropine, Biperiden, Cevimeline, Clidinium, Cycrimine, Dicyclomine) |
| `HTR2C` | serotonin | olanzapine (8.1); mirtazapine (7.4) | sertraline (6.2); fluoxetine (7.2); citalopram (6.8) | 13.7 / 34.0 / 0.5 | **15** (Amisulpride, Chlorprothixene, Clothiapine, Cyclobenzaprine, Loxapine, Methixene, Methysergide, Mirtazapine) |
| `HRH1` | serotonin | olanzapine (8.5); quetiapine (8.0); mirtazapine (8.8) | citalopram (6.4) | 1.8 / 1.4 / 0.8 | **56** (Acrivastine, Alcaftadine, Antazoline, Azatadine, Azelastine, Bepotastine, Betahistine, Bilastine) |
| `SIGMAR1` | serotonin | quetiapine (6.0) | sertraline (7.4); fluoxetine (6.7); citalopram (6.8) | 29.4 / 24.5 / 27.1 | **3** (Carbetapentane, Dextromethorphan, Pentazocine) |
| `CHRM3` | vascular | olanzapine (7.0) | fluoxetine (6.1); paroxetine (7.4) | 0.9 / 0.5 / 0.1 | **35** (Acetylcholine, Aclidinium, Anisotropine, Atropine, Bethanechol, Carbachol, Cevimeline, Clidinium) |
| `HTR7` | serotonin | olanzapine (6.7); quetiapine (6.6); mirtazapine (6.6) | — | 1.7 / 0.2 / 0.3 | **1** (Amisulpride) |
| `DRD2` | dopamine | olanzapine (7.7); quetiapine (6.5) | — | 6.9 / 54.2 / 0.7 | **54** (Acetophenazine, Alizapride, Amisulpride, Amoxapine, Apomorphine, Aripiprazole, Asenapine, Benperidol) |
| `DRD3` | dopamine | olanzapine (7.4); quetiapine (6.4) | — | 0.1 / 5.6 / 0.0 | **19** (Amisulpride, Amoxapine, Apomorphine, Blonanserin, Bromocriptine, Cariprazine, Chlorpromazine, Chlorprothixene) |
| `HTR1A` | serotonin | quetiapine (6.6); mirtazapine (7.8) | — | 1.2 / 0.2 / 0.1 | **10** (Alverine, Amisulpride, Aripiprazole, Brexpiprazole, Buspirone, Ergoloid, Gepirone, Methysergide) |
| `HTR3A` | serotonin | olanzapine (6.0) | — | 0.0 / 1.5 / 0.0 | **13** (Alosetron, Amisulpride, Cilansetron, Clothiapine, Dolasetron, Granisetron, Metoclopramide, Mosapride) |
| `HTR1B` | serotonin | olanzapine (6.0) | — | 0.7 / 2.9 / 0.2 | **9** (Almotriptan, Amisulpride, Eletriptan, Ergoloid, Frovatriptan, Naratriptan, Rizatriptan, Sumatriptan) |

## 2. Downstream / non-directly-bound targets (neurosteroid, sensory neuropathy, hormonal, vascular)

| Target | Hypothesis | Rationale | Hypothal / NAc / Spinal TPM | Marketed drugs (count & examples) |
|---|---|---|---|---|
| `GABRA4` | neurosteroid | GABA-A subunit that confers neurosteroid sensitivity. | 1.9 / 11.6 / 0.1 | **49** (Acamprosate, Alprazolam, Brexanolone, Butabarbital, Butalbital, Cenobamate, Chlordiazepoxide, Cipepofol) |
| `GABRD` | neurosteroid | GABA-A subunit that confers neurosteroid sensitivity. | 3.3 / 56.9 / 2.0 | **49** (Acamprosate, Alprazolam, Brexanolone, Butabarbital, Butalbital, Cenobamate, Chlordiazepoxide, Cipepofol) |
| `SCN10A` | neuropathy | Nav1.8, sensory-neuron sodium channel. | 0.0 / 0.0 / 0.0 | **41** (Articaine, Benoxinate, Carbamazepine, Cenobamate, Chloroprocaine, Cocaine, Dibucaine, Disopyramide) |
| `SCN11A` | neuropathy | Nav1.9, sets sensory-neuron excitability. | 0.3 / 0.4 / 0.4 | **40** (Articaine, Benoxinate, Carbamazepine, Cenobamate, Chloroprocaine, Cocaine, Disopyramide, Dronedarone) |
| `SCN9A` | neuropathy | Nav1.7, the main pain and touch sodium channel in sensory neurons; several SSRIs block sodium channels. | 7.3 / 1.8 / 0.8 | **40** (Articaine, Benoxinate, Carbamazepine, Cenobamate, Chloroprocaine, Cocaine, Disopyramide, Dronedarone) |
| `OPRM1` | experience | Mu opioid receptor: pleasure ('liking') and spinal sensory gating. | 1.2 / 1.4 / 0.1 | **37** (Alfentanil, Alvimopan, Anileridine, Benzhydrocodone, Buprenorphine, Butorphanol, Codeine, Dextromoramide) |
| `ESR1` | hormonal | Oestrogen receptor alpha. | 0.4 / 0.2 / 0.2 | **21** (Arzoxifene, Bazedoxifene, Clomiphene, Diethylstilbestrol, Elacestrant, Estetrol, Estradiol, Estriol) |
| `AR` | hormonal | Androgen receptor; expression changes reported in post-finasteride patients. | 1.1 / 0.5 / 0.7 | **16** (Abiraterone, Apalutamide, Bicalutamide, Clascoterone, Danazol, Darolutamide, Enzalutamide, Ethylestrenol) |
| `PDE5A` | vascular | Target of sildenafil and tadalafil. | 1.8 / 1.2 / 1.0 | **8** (Avanafil, Dipyridamole, Ibudilast, Pentoxifylline, Sildenafil, Tadalafil, Udenafil, Vardenafil) |
| `NTRK1` | neuropathy | TrkA, the nerve growth factor receptor that maintains small sensory fibres. | 0.5 / 1.1 / 0.2 | **6** (Cenegermin, Entrectinib, Larotrectinib, Lestaurtinib, Regorafenib, Repotrectinib) |
| `TACR1` | neuropathy | NK1 receptor for substance P at the spinal sensory relay. | 1.2 / 2.1 / 0.2 | **6** (Aprepitant, Elinzanetant, Fosaprepitant, Fosnetupitant, Netupitant, Rolapitant) |
| `CNR1` | experience | CB1 cannabinoid receptor: pleasure and sensory modulation. | 9.1 / 7.7 / 1.7 | **3** (Cannabidiol, Dronabinol, Nabilone) |
| `HCRTR2` | experience | Orexin receptor: wakefulness and the feeling of sleepiness. | 0.8 / 0.2 / 0.0 | **3** (Daridorexant, Lemborexant, Suvorexant) |
| `TRPV1` | neuropathy | Heat and chemical sensor on small sensory fibres. | 6.5 / 5.0 / 7.9 | **3** (Acetaminophen, Capsaicin, Zucapsaicin) |
| `SRD5A2` | neurosteroid | Finasteride target. | 0.0 / 0.0 / 0.0 | **3** (Abiraterone, Dutasteride, Finasteride) |
| `OXTR` | vascular | Oxytocin receptor. | 4.6 / 6.2 / 2.7 | **3** (Atosiban, Carbetocin, Oxytocin) |
| `MC4R` | dopamine | Target of bremelanotide, approved for low desire. | 3.4 / 1.1 / 0.1 | **2** (Bremelanotide, Setmelanotide) |
| `SRD5A1` | neurosteroid | Makes neuroactive steroids in brain and nerve. | 6.6 / 5.8 / 5.4 | **2** (Abiraterone, Dutasteride) |
| `TRPA1` | neuropathy | Irritant sensor on small sensory fibres. | 0.0 / 0.0 / 0.0 | **1** (Menthol) |
| `TRPM8` | neuropathy | Cold sensor on small sensory fibres. | 0.1 / 0.0 / 0.0 | **1** (Menthol) |
| `TGFB1` | vascular | Main pro-scarring signal in erectile tissue deprived of oxygen. | 12.4 / 8.6 / 18.2 | **1** (Luspatercept) |
| `PRLR` | hormonal | Prolactin receptor; prolactin rises with antipsychotics. | 1.1 / 1.6 / 0.1 | **0** (—) |
| `ASIC3` | neuropathy | Acid-sensing channel in sensory neurons. | 15.5 / 17.8 / 21.4 | **0** (—) |
| `PIEZO2` | neuropathy | Principal light-touch mechanosensor. | 1.0 / 0.5 / 7.2 | **0** (—) |
| `AKR1C2` | neurosteroid | Final step in allopregnanolone synthesis. | 4.0 / 0.8 / 1.8 | **0** (—) |
| `TSPO` | neurosteroid | Rate-limiting cholesterol transport for neurosteroid synthesis. | 30.7 / 21.5 / 65.1 | **0** (—) |
| `NOS1` | vascular | Neuronal nitric-oxide synthase, required for genital arousal. | 3.3 / 3.6 / 1.4 | **0** (—) |

## 3. Notes on data coverage
- GTEx in Open Targets lacks dorsal root ganglion (DRG) and genital peripheral-nerve samples, so sensory-channel targets (`SCN9A`, `SCN10A`, `PIEZO2`, `TRPV1`, `TRPM8`) appear low or absent in brain/spinal TPM despite high biological relevance to genital numbness.
- Total registered trials currently in `data/trials.json`: **13** (all `adjacent` on-treatment studies; **0** open interventional RCTs for persistent post-drug sexual dysfunction in `research/open_trials.md`).
