# CellGemma (`google/cellgemma-e4b`) virtual cross-class perturbation screen

Generated on **2026-12-11** in Google Colab (`--4bit`, `1.0 uM`, `2` replicates per drug × context) using `research/cellgemma_screen.py`.

> **In-silico hypothesis generator only:** CellGemma predicts acute single-cell transcriptional responses; these are computational leads requiring wet-lab validation, not clinical findings.

## Key Interpretation & Negative-Control Reality Check

1. **Most top shared predictions are NOT specific to PSSD/implicated drugs:** Nearly all top-ranked genes (`ALDOA`, `GPI`, `CPEB2`, `NFKBIZ`, `NR3C1`, `TRHDE`, `TRPA1`, `MT-ND5`, `MT-CYB`, `SCG2`, `BHLHE40`, `SYVN1`, `NUCB1`) were **also predicted for the active psychiatric negative controls (`lamotrigine` and/or `buspirone`)**, which have `0` genital-numbness reports in FAERS. This reflects generic acute small-molecule metabolic/glycolytic/mitochondrial/ER-stress responses in CellGemma's training corpus rather than a PSSD-specific mechanism. Including negative controls prevented false-positive interpretation (for example, `-TRPA1` appeared across all 7 implicated drugs, but also fired for both `buspirone` and `lamotrigine`).
2. **Negative-control-free hits (`0` hits in both `lamotrigine` and `buspirone`):**
   - **DRG sensory neuron context:** `+SAPCD2` (3 AP + 3 SSRI), `-BMERB1` (2 AP + 3 SSRI), `+CGNL1` (mirtazapine, quetiapine + 3 SSRI), `-PLEKHH2` (3 focus + 2 SSRI), `-SF3B4` (RNA splicing; 3 AP + 2 SSRI), `-WDR1` (actin/cytoskeletal dynamics; olanzapine, quetiapine + 3 SSRI).
   - **Hypothalamus / NAc neuron context:**
     - `+DPYSL2` (`CRMP2`; mirtazapine, olanzapine + fluoxetine, sertraline) — axonal guidance, microtubule assembly, and regulator of `Nav1.7` (`SCN9A`) / calcium-channel trafficking.
     - `-ARID4B` (aripiprazole, quetiapine + fluoxetine, sertraline) — Sin3-HDAC chromatin-remodeling / epigenetic co-repressor subunit.
     - `+MAP1A` (aripiprazole, olanzapine + fluoxetine, paroxetine) — neuronal microtubule-associated protein (note: hit `buspirone` in the DRG context).
     - `+SLC2A1` (`GLUT1`; mirtazapine, quetiapine + fluoxetine, sertraline) — neural glucose transporter.
3. **Limits:** This exploratory run used curated ~60-gene baseline cell sentences rather than full 1,000-gene human snRNA-seq cell sentences, and CellGemma models acute exposure rather than multi-month post-withdrawal persistence. Treat these negative-control-free genes strictly as weak, hypothesis-generating leads.

---

## Raw Summary Tables (`2026-12-11`, `1.0 uM`, `2` replicates)

### Context: `human_drg_sensory_neuron`

| Direction | Gene | Focus non-SSRI hits | SSRI hits | Active neg-control hits |
|---|---|---|---|---|
| `+` | `ALDOA` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `-` | `CPEB2` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `GPI` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `NFKBIZ` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `NR3C1` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `TRHDE` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `TRPA1` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `SAPCD2` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | — |
| `-` | `MT-ND5` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `+` | `RPL13A` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `-` | `SGMS2` | mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `+` | `TTYH3` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, sertraline | buspirone |
| `+` | `XAB2` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone |
| `-` | `CXCL2` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `INHBA` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `NUCB1` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `POR` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `SCG2` | mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `SRP72` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, sertraline | buspirone, lamotrigine |
| `+` | `VAT1` | aripiprazole, mirtazapine, olanzapine, quetiapine | paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `BMERB1` | aripiprazole, quetiapine | fluoxetine, paroxetine, sertraline | — |
| `+` | `CGNL1` | mirtazapine, quetiapine | fluoxetine, paroxetine, sertraline | — |
| `-` | `PLEKHH2` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine | — |
| `-` | `SF3B4` | aripiprazole, olanzapine, quetiapine | fluoxetine, sertraline | — |
| `-` | `WDR1` | olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | — |
| `+` | `CFL1` | olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `+` | `MAP1A` | aripiprazole, olanzapine | fluoxetine, paroxetine, sertraline | buspirone |
| `-` | `MT-CYB` | olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `-` | `MT-ND4` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine | lamotrigine |
| `-` | `NTS` | olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone |

### Context: `human_hypothalamus_nac_neuron`

| Direction | Gene | Focus non-SSRI hits | SSRI hits | Active neg-control hits |
|---|---|---|---|---|
| `+` | `GPI` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `BCL2L1` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | lamotrigine |
| `+` | `MTSS2` | aripiprazole, mirtazapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone |
| `+` | `BHLHE40` | aripiprazole, olanzapine, quetiapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `SYVN1` | aripiprazole, mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `NUCB1` | aripiprazole, mirtazapine, olanzapine, quetiapine | fluoxetine | lamotrigine |
| `-` | `SLC38A2` | aripiprazole, mirtazapine | fluoxetine, paroxetine, sertraline | buspirone |
| `+` | `ALDOA` | aripiprazole, mirtazapine, quetiapine | paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `MT-ND5` | aripiprazole, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `PRRC2A` | mirtazapine, olanzapine | fluoxetine, paroxetine, sertraline | buspirone, lamotrigine |
| `-` | `ARID4B` | aripiprazole, quetiapine | fluoxetine, sertraline | — |
| `+` | `DPYSL2` | mirtazapine, olanzapine | fluoxetine, sertraline | — |
| `+` | `MAP1A` | aripiprazole, olanzapine | fluoxetine, paroxetine | — |
| `+` | `SLC2A1` | mirtazapine, quetiapine | fluoxetine, sertraline | — |
| `+` | `BICRA` | aripiprazole, mirtazapine, olanzapine | sertraline | lamotrigine |
| `-` | `LTBP1` | aripiprazole, olanzapine | paroxetine, sertraline | lamotrigine |
| `-` | `MEST` | mirtazapine, quetiapine | paroxetine, sertraline | buspirone |
| `-` | `NFKBIZ` | aripiprazole, mirtazapine | fluoxetine, sertraline | buspirone |
| `+` | `PFKFB4` | mirtazapine, quetiapine | fluoxetine, sertraline | lamotrigine |
| `+` | `PGK1` | aripiprazole, mirtazapine | paroxetine, sertraline | lamotrigine |
| `+` | `RELA` | aripiprazole, quetiapine | fluoxetine, sertraline | lamotrigine |
| `-` | `SCG2` | aripiprazole, mirtazapine, olanzapine | paroxetine | lamotrigine |
| `-` | `SRSF1` | aripiprazole, mirtazapine | fluoxetine, sertraline | buspirone |
| `+` | `VAT1` | aripiprazole, olanzapine | paroxetine, sertraline | lamotrigine |
| `+` | `AP5Z1` | aripiprazole, olanzapine, quetiapine | fluoxetine | buspirone, lamotrigine |
| `-` | `CPEB2` | aripiprazole, mirtazapine, olanzapine | paroxetine | buspirone, lamotrigine |
| `-` | `MT-CYB` | aripiprazole, olanzapine | paroxetine, sertraline | buspirone, lamotrigine |
| `+` | `P4HB` | aripiprazole, quetiapine | fluoxetine, sertraline | buspirone, lamotrigine |
| `-` | `PAK3` | aripiprazole, olanzapine, quetiapine | paroxetine | buspirone, lamotrigine |
| `-` | `PCM1` | olanzapine, quetiapine | fluoxetine, sertraline | buspirone, lamotrigine |
