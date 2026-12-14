# Shared vocabulary

`vocab.toml` is the one list of drugs, drug classes, hypotheses, candidate
treatments, drug targets, molecules and outcomes for the whole PSSD research
pipeline. It was merged on 2026-12-14 from three lists that had drifted apart:

| Was in | Now |
|---|---|
| `pssd_atlas/config.toml`: `[[hypothesis]]`, `[[intervention]]`, `[[faers.drug]]`, `[[target]]` | `[[hypothesis]]`, `[[intervention]]`, `[[drug]]` with `faers = true`, `[[target]]` |
| `genesislab/vocab.toml`: `[[entity]]` classes, drugs, molecules, outcomes; `[alias]`; `[target_alias]`; `[target_plain]`; `[relation]` | `[[class]]`, `[[drug]]` (`patterns`, `plain`), `[[molecule]]`, `[[outcome]]`, `[[target]]` (`patterns`, `plain`), `[relation]` |
| `pssdsim/cohorts.py`: `DRUG_CLASSES` | `[[drug]] class` |

The Atlas reads it today (its output is unchanged). GenesisLab and pssdsim switch
to it when they move into this repository.

Disagreements found while merging, and what the vocabulary now says:

- **Vortioxetine**: pssdsim called it an SSRI; the Atlas groups it with other
  antidepressants. It is a multimodal drug, so it is `other_antidepressant`.
- **Isotretinoin**: the Atlas grouped it with 5-alpha-reductase inhibitors as
  "5-ARI / retinoid", pssdsim called it "Retinoid". Its class is now `retinoid`;
  the Atlas FAERS table keeps its old `group` label so the report does not change.

## Use

```python
from pssd import vocab

v = vocab.default()
v.drug("Zoloft")["id"]          # 'sertraline'
v.drug_class("vortioxetine")    # 'Other antidepressants'
v.members("antidepressant")     # every antidepressant id, sub-classes included
v.check()                       # [] when consistent; the tests fail otherwise
```
