# GenesisLab for researchers

## Pipeline

```text
PSSD Atlas data/*.json  ->  citation ledger (pssd.ledger)  ->  sentence reader  ->  graph + page
                                      (PubMed, EPMC)      (rules, vocab.toml)
```

1. **Atlas data** (`atlas.py`). Reads `papers`, `targets`, `faers`, `trials` and `meta` from `data/` in this
   repository, trimmed to the fields used. The search strategy, scope (`core`, `related`,
   `adjacent`) and study-design tags are the Atlas's and are documented there.
2. **Citation audit** (`pssd/ledger.py`, the shared ledger). Every paper is re-fetched from PubMed `efetch` (Europe PMC for preprints).
   The title must overlap at 80% of tokens. The abstract is compared after removing everything but letters and
   digits; equality, containment or a similarity ratio of at least 0.97 counts as a match. The ledger in
   `data/ledger/citations.json` stores the status and a hash of the abstract. A paper is quotable only while the hash of
   its current abstract equals the audited one, so editing an abstract silently revokes it.
3. **Sentence reader** (`extract.py`). Rule-based, no language model. In structured abstracts it reads only
   results and conclusion sections. A statement needs a drug or drug class, an effect word and an outcome,
   molecule or target in that order within a short window (or the matching passive). The paper's Atlas scope
   becomes the statement's context; its study design becomes the tier.
4. **Graph** (`graph.py`). Statements are grouped into links. ChEMBL binding (mean pKi of 6 or more) and the FAERS
   sexual-dysfunction composite reporting odds ratio come straight from the Atlas tables.

## What the reader refuses

These rules exist because each one was a source of wrong labels in testing.

| Pattern | Example | Why skipped |
|---|---|---|
| Named condition | "SSRI-induced sexual dysfunction is common" | Names a condition, reports no finding |
| Comparator or stopped drug | "more than with paroxetine", "after discontinuation of" | The drug is not the actor |
| Favourable comparison | "associated with the lowest risk of" | Not an effect of the drug |
| Combination | "the combination of bupropion and an SSRI" | Says nothing about either alone |
| Aims and questions | "we investigated whether" | Not a result |
| Mixed sentence | an effect plus "no significant difference" elsewhere | Too ambiguous to label |
| Bracketed aside | "(nefazodone, mirtazapine) or that increase dopamine" | Attachment is unclear |
| Disputed persistence | "no published reports of ... persisting" | Negated or contested |

Hedged sentences ("may", "suggests", "could") are kept and flagged.

## Accuracy

`evals/gold.json` holds a judgement for every statement extracted from the 2026-12-10 snapshot: true if the
label is a fair reading of the sentence.

- 82 statements read, 79 judged correct (96%).
- The 3 judged wrong are removed from the published graph.
- The judge was the AI assistant that wrote the reader. It is a single, non-blinded, non-clinical rater who
  tuned the rules on the same corpus, so this is an optimistic in-sample figure, not a validation.
- Recall was not measured. It is low: 79 statements from 465 abstracts.

New statements that appear in later snapshots are not in the gold file. `ledger.gold_checked` on the page shows
how many of the current statements have been hand-checked; a clinician-reviewed gold set is the most useful
contribution anyone could make.

## Derived lists

- **Where sources do not agree**: the same drug and outcome with `improves` against `worsens` or a firm
  `no_effect` (or `increases` against `decreases`), from different papers. Often the papers measured different
  things; the page says so.
- **Helped while on the drug, never tested after stopping**: links with an `improves` statement where every
  statement comes from an on-treatment paper.
- **Body-chemistry claims not shown in an original human study**: molecule or target links with no unhedged
  statement from a trial, observational study or case report.

No treatment candidates are generated. The earlier version ranked "hypothesis bridges"; one of its top
suggestions was finasteride, which is itself associated with a similar persistent syndrome.

## Guarantees enforced by `python -m pssd.graph check`

- Every paper in the snapshot has an audit entry and none failed.
- Every published quote is an exact, whitespace-normalised part of the abstract of a paper whose abstract hash
  matches its audit.
- Every statement and link points at existing nodes; no duplicate statements.
- The unit tests additionally require that rebuilding changes nothing and that no statement judged wrong is
  published.

## Limits

- Abstracts only. No full text, doses, effect sizes or risk of bias.
- Reviews are counted as sources, so one primary study can appear several times through reviews.
- Context comes from the paper's scope tag, not from the sentence.
- `title_only` papers (57) are real but have no abstract in PubMed and are never quoted.
- FAERS ratios are disproportionality measures from spontaneous reports. Binding is in vitro.
- The vocabulary is small (`vocab.toml`); drugs and outcomes outside it are invisible.

## Reproduce

```bash
python -m pssd.graph update --recheck
```

```bash
python -m unittest -v
```

## Embedding in RoninRxISK

`docs/evidence/index.html` is self-contained apart from web fonts. To publish it beside the Atlas snapshot, copy it to
`genesislab/index.html` in the RoninRxISK repository. Deep links work as `index.html#drug:bupropion`.
