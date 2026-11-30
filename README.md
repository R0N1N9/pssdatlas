# PSSD Atlas

A living evidence map for post-SSRI sexual dysfunction (PSSD) and related
persistent post-drug syndromes.

Research on PSSD is small, scattered across psychiatry, urology, endocrinology
and pharmacology journals, and dominated by reviews that repeat the same
hypotheses. This tool pulls the whole field into one place, tags it, and shows
where the evidence is and where it is missing, so that researchers and patients
can see what has actually been tested.

It also covers enduring sexual dysfunction after non-SSRI drugs
(antipsychotics, mirtazapine, finasteride, isotretinoin), since these may share
mechanisms and are routinely left out of SSRI-only searches.

<p align="center">
  <img src="docs/screenshots/overview.png" width="900" alt="PSSD Atlas report header with the view selector, section links and summary tiles">
  <br><em>The generated report (<code>docs/index.html</code>): view selector, section links and headline counts from the current data snapshot.</em>
</p>

## What it does

`pssd-atlas update` fetches four public sources and builds a single
self-contained report at `docs/index.html`:

| Source | What is collected |
|---|---|
| PubMed | Every paper matching the searches in `config.toml` |
| Europe PMC | Preprints not yet indexed in PubMed |
| ClinicalTrials.gov | Registered studies, filtered for relevance |
| openFDA (FAERS) | Adverse-event report counts for a drug × reaction grid |
| Reddit, blogs, advocacy sites | Patient posts and articles, reduced to tags and links |

Each paper is tagged with:

- **scope**: `core` (persistent dysfunction after psychotropics), `related`
  (post-finasteride / post-retinoid), or `adjacent` (on-treatment dysfunction,
  where most treatment trials are)
- **study design**: randomised trial, observational, case report, animal, review, …
- **hypotheses** it discusses (neurosteroids, serotonin receptors, neuropathy,
  epigenetics, microbiome, …)
- **candidate treatments** and **drugs** it mentions

The report then shows:

- **Evidence matrix**: hypothesis × study design, click any cell to read those papers
- **Where the evidence is thin**: per hypothesis, original human data versus
  animal work versus reviews
- **Candidate treatments**: literature and trial-registry counts for each
- **Registered trials**
- **Drug-safety signals**: reporting odds ratios with 95% CIs for sexual
  adverse events, per drug, with comparator drugs
- **World map**: where the problem is reported, studied and trialled, country by
  country (see below)
- **Paper explorer**: full-text search and filters over every record, with CSV export

The same data is written to `data/` as JSON and CSV for your own analysis.

## Screenshots

| Evidence matrix | Drug-safety signals |
|---|---|
| <img src="docs/screenshots/evidence-matrix.png" alt="Evidence matrix of hypotheses against study designs, shaded by paper count"> | <img src="docs/screenshots/drug-safety-signals.png" alt="Forest plot of reporting odds ratios with 95% confidence intervals per drug"> |
| Papers per hypothesis and study design; select a cell to list them. | Reporting odds ratios with 95% CIs from FAERS, grouped by drug class. |

<p align="center">
  <img src="docs/screenshots/drug-targets.png" width="900" alt="Heatmap of binding strength (pKi) for implicated drugs against human proteins">
  <br><em>Drug targets: binding strength of each implicated drug against human proteins, from ChEMBL.</em>
</p>

All screenshots are of the committed `docs/index.html` (data snapshot 2026-11-18).

## Usage

Python 3.11+, no dependencies.

```bash
python -m pssd_atlas update
```

Then open `docs/index.html` in a browser. The first run takes about five
minutes (the openFDA grid is ~500 rate-limited queries); responses are cached
in `.cache/` for a day.

```bash
python -m pssd_atlas update --skip faers      # literature and trials only
python -m pssd_atlas report                   # rebuild the report after editing config
python -m pssd_atlas new --since 2026-11-01   # what has appeared since a date
python -m unittest                            # tests
```

### Live updating from the report

```bash
python -m pssd_atlas serve
```

Then open http://127.0.0.1:8765. The **Update data** button in the report
re-fetches papers, preprints and trials (under a minute, with an option to
refresh the FDA data too) and reloads the page. Opened as a plain file, the
report is a snapshot and the button explains how to start the server.

### Three views

A selector at the top of the report switches every section between **all
psychiatric medication**, **SSRIs and SNRIs**, and **antipsychotics and
mirtazapine**. A record belongs to a view when it names one of that group's
drugs (generic or brand name). The groups are defined under `[[partition]]`
in the config.

### Patient reports and community sources

| Source | How | Status |
|---|---|---|
| Reddit | Official API | Off by default: needs Reddit's approval (see below) |
| RxISK, David Healy, Mad in America | Each site's WordPress search API | Works out of the box |
| PSSD Network, PSSD Canada | RSS feeds (most recent items only) | Works out of the box |
| pssdforum.org, survivingantidepressants.org | Not crawled: both block automated access | Use `import` for pages you saved yourself |

Reddit collection is **off by default**. Reddit's
[Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy)
requires explicit approval before any API access, says research use must go
through its Reddit for Researchers programme, and prohibits processing data to
infer health characteristics of users. Apply through the link in that policy;
if approved, set `enabled = true` under `[community.reddit]` and provide
`REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` as environment variables. The
collector has only been tested against a stand-in, never against Reddit itself.

To add forum threads, save them from your own browser as you read them
(Ctrl+S or Cmd+S, "Webpage, HTML only") into one folder, then import the folder:

```bash
python -m pssd_atlas import ~/pssd-saved --source "PSSD Forum"
```

Each thread is split into its individual posts where the forum layout is
recognised (phpBB and Invision Community), with the link and dates read from
the page; quoted text and signatures are dropped. Re-importing the same folder
adds only what is new. Plain `.txt` or `.md` notes work too. The splitter has
been tested on sample pages only, so check the post count it prints for your
first real thread.

Each patient post is reduced to tags (drugs, symptoms, treatments and a rough
reading of how each went) plus a link. Usernames are never collected. Post text
is kept only in `data_raw/`, which is git-ignored, so that tags can be
re-derived when the config changes. Blog articles keep their titles.

Outcome tags come from nearby words ("didn't help", "made it worse"), not from
understanding the post, and are frequently wrong. Posts are self-selected.
Treat this section as a source of leads, not evidence.

### Drug targets

The report's **Drug targets** section has two parts, both following the view
selector:

- **What the implicated drugs bind**: a heatmap of binding strength for every
  implicated drug against human proteins, from ChEMBL, with a computed summary
  of which proteins most drugs in the view share.
- **Candidate target dossiers**: for each gene under `[[target]]` in the
  config, the marketed drugs that already act on it and its tissue expression,
  from the Open Targets Platform.

Binding data are incomplete and uneven across drugs, and many values rest on a
single experiment. No sensory-ganglion expression data are available from this
source.

### World map

A map of the world with three layers, all following the view selector:

| Layer | What each country's shade means | Source |
|---|---|---|
| Adverse-event reports | FDA reports of sexual dysfunction for the view's drugs, by country where the event happened; optionally as a share of all reports for those drugs from that country | openFDA (`occurcountry`) |
| Research | Persistent-dysfunction papers (core and related) with at least one author working there | PubMed affiliations |
| Trials | Registered studies with a site there | ClinicalTrials.gov |

Select a country for all three counts and a link to its papers; the paper
explorer can also be filtered by author country. A table beside the map lists
every country, including ones too small to draw.

**No layer shows where the condition is most common.** No data source measures
that. FAERS is a US database, so US reports dominate and foreign reports are
mostly serious cases sent in by manufacturers; the share view corrects for some
of this. Research and trials show where researchers work. Affiliations are
matched to countries by name, province, zip code or e-mail domain; about 12% of
papers cannot be placed, and a few placements will be wrong.

Country outlines are Natural Earth 1:110m (public domain), pre-projected into
`pssd_atlas/world.json` by `tools/build_world.py`.

### Keeping it current automatically

`.github/workflows/update.yml` runs the full update every Monday (and on demand
from the Actions tab), then commits the new data and report. To get a live page,
turn on GitHub Pages for the repository with `docs/` as the source; the page then
refreshes itself weekly. Patient posts are left out of these runs because their
text is only on your machine; run `update` locally to refresh them. GitHub pauses
scheduled workflows in repositories with no activity for 60 days; the weekly
commits count as activity.

The report also has a light/dark toggle, and the paper explorer sorts by
publication date (newest or oldest first).

Each update prints the papers and trials that are new since the previous
snapshot, so running it weekly works as an alerting service.

## Adapting it

Everything domain-specific lives in [`pssd_atlas/config.toml`](pssd_atlas/config.toml):
search strings, the hypothesis taxonomy, the treatment list and the
pharmacovigilance grid. Adding a hypothesis is a five-line edit:

```toml
[[hypothesis]]
id = "my_idea"
kind = "mechanism"
label = "My idea"
description = "One sentence."
patterns = ['regex one', 'regex two']
```

## Expression-dataset mining

[`analysis/`](analysis/) holds a separate piece of work: a catalogue of public
gene-expression datasets for the implicated drugs
([`GEO_CATALOGUE.md`](analysis/GEO_CATALOGUE.md)) and a re-analysis of the one
usable treatment-then-withdrawal dataset
([`REANALYSIS.md`](analysis/REANALYSIS.md)). The re-analysis script needs
numpy, pandas, scipy and openpyxl; the atlas itself does not.

## Structure

```
pssd_atlas/
  cli.py            update, report, new, serve, import
  pubmed.py, europepmc.py, trials.py, faers.py, targets.py
                    one collector per public source
  geo.py            country names in affiliations and registries; FAERS reports by country
  world.json        country outlines for the world map
  community.py, blogs.py, reddit.py, forumpage.py
                    patient posts and articles, reduced to tags
  classify.py       scope, study design, hypothesis and treatment tagging
  report.py         builds docs/index.html from template.html and app.js
  server.py         local server behind the report's Update data button
  config.toml       searches, hypotheses, treatments, drug groups, FAERS grid
  guide.toml        background guide text
data/               papers, trials, FAERS, targets and community data (JSON, CSV)
docs/index.html     the self-contained report
analysis/           expression-dataset catalogue and re-analysis
tests/              unittest suite
tools/              build_world.py (regenerates world.json)
.github/workflows/  weekly scheduled update
```

## Limitations

- **Tagging is keyword-based.** A hypothesis tag means the title or abstract
  mentions the topic, not that the paper supports it. Study design comes from
  PubMed publication types with text fallbacks; roughly 9% of records are left
  unclassified. Treat counts as a map of where to read, not as a meta-analysis.
- **Abstracts only.** Full texts are not analysed.
- **FAERS cannot measure PSSD.** Spontaneous reports do not record whether a
  symptom persisted after stopping the drug, cannot give incidence, and are
  distorted by publicity, by the underlying illness and by under-reporting.
  Reports list every drug the patient was taking, so a co-prescribed drug
  inherits its partner's signal. Comparator drugs are imperfect (statins, for
  instance, are taken by an older, more male population).
- **ClinicalTrials.gov only.** EU CTIS, ISRCTN and other registries are not searched.

This is a research-navigation aid, not medical advice.
