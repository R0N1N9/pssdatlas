# GenesisLab (evidence graph)

> Formerly the separate `R0N1N9/genesislab` repository; merged into PSSD Atlas on 2026-12-14.

> **Start here**
> - **New to this, or a patient or family member?** Read **[GUIDE.md](GUIDE.md)**: what this is, how to read it, and what it does not show.
> - **Researcher or developer?** Read **[RESEARCHERS.md](RESEARCHERS.md)**: the audit, the sentence reader, its measured accuracy, limits and how to reproduce.
> - **Just want to look?** Open [`docs/index.html`](../../docs/evidence/index.html) in a browser.
>
> Not medical advice.

**What do the papers on post-SSRI sexual dysfunction (PSSD) actually say?**

GenesisLab reads the abstracts that [PSSD Atlas](https://github.com/R0N1N9/pssdatlas) collects and keeps
only statements it can show as an exact sentence from a paper whose citation was re-checked against PubMed.
Pick a drug, a symptom or a receptor, and read the sentences yourself.

<p align="center">
  <img src="../../docs/evidence/screenshots/overview.png" width="900" alt="GenesisLab opening screen: the question, a search box and one quoted sentence from a case report">
</p>

| Explore a link | How it was checked |
|---|---|
| <img src="../../docs/evidence/screenshots/explorer.png" alt="Map of drugs acting on sexual function, with the quoted sentences for one link shown on the right"> | <img src="../../docs/evidence/screenshots/checked.png" alt="Ledger: 522 citations re-checked, 465 abstracts matched, 79 sentences kept, 79 of 82 labels read correctly"> |
| Everything that acts on one outcome. Choose a line to read its sentences. | The page states its own audit results and error rate. |

## One project, four parts

| Part | What it does |
|---|---|
| [RoninRxISK](https://github.com/R0N1N9/roninrxisk) | The front door: what PSSD is, who is researching it, how to report harm |
| [PSSD Atlas](https://github.com/R0N1N9/pssdatlas) | Finds and tags every paper, trial and FDA signal |
| **GenesisLab** (this repository) | Reads those papers sentence by sentence |
| [pssdsim](https://github.com/R0N1N9/pssdsim) | A what-if simulator of the hypotheses |

GenesisLab has no literature search of its own. It reads the Atlas snapshot, so the whole family works from one
corpus, and it shares the family's conventions: a single self-contained page in `docs/`, a Plain English switch,
standard-library Python, and a weekly update that commits only when something changed.

## What is in the graph

Current snapshot (PSSD Atlas data of 2026-12-10):

| | |
|---|---|
| Citations re-checked against PubMed / Europe PMC | 522 of 522 matched by title |
| Abstracts matched word for word, so quotable | 465 (the other 57 have no abstract to compare) |
| Quoted sentences kept | 79, from 63 papers |
| Lab binding links (ChEMBL, pKi 6 or stronger) | 148 |
| FDA report signals (FAERS) | 32 drugs |
| Reader accuracy on a full hand check | 79 of 82 labels correct; the 3 wrong ones are not published |

The reader is deliberately strict. It finds few sentences and gets most of them right, rather than many and
unreliable. See [RESEARCHERS.md](RESEARCHERS.md) for what it misses.

## Use it

No dependencies. Python 3.11 or newer. Run from the repository root.

```bash
python -m pssd.graph update
```

That audits any new citations against PubMed into the shared ledger (`data/ledger/citations.json`), rebuilds
`data/graph/graph.json` and rewrites `docs/evidence/index.html`. It reads the Atlas data in `data/` directly, so
run `python -m pssd_atlas update` first when you want fresh papers. Add `--offline` to rebuild from the stored
data and ledger with no network.

```bash
python -m pssd.graph ask bupropion
python -m pssd.graph check
python -m unittest
```

To let an AI assistant quote the graph, register `python -m pssd.graph mcp` as a stdio MCP server. It offers
`find`, `evidence`, `summary` and `disagreements`, all read-only.

## Layout

```text
pssd/graph/
  atlas.py       read the Atlas data in data/*.json, trimmed to the fields the reader uses
  vocab.py       reader entities built from the shared pssd/vocab/vocab.toml
  extract.py     the sentence reader
  graph.py       build data/graph/graph.json and data/graph/statements.csv
  check.py       integrity checks run in CI and before every automatic commit
  site.py        render docs/evidence/index.html from template.html + app.js
  mcp_server.py  read-only MCP server
pssd/ledger.py   re-fetch every citation and compare title and abstract (shared by all modules)
data/ledger/citations.json   the citation ledger
evals/graph_gold.json        the hand check of every extracted statement
docs/evidence/index.html     the page
```

## History

The first version of this repository shipped a hand-written "seed corpus" in which most PubMed IDs pointed at
unrelated papers, and a verifier that checked that data against itself. All of it has been removed. Nothing in
the graph now comes from anywhere but the Atlas snapshot, and `python -m pssd.graph check` fails if a quote is
not an exact part of an abstract that was matched to its registry.
