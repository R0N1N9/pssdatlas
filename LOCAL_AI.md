# Local AI helper

A small tool you run on your own computer. It lets a free local AI model (through
[Ollama](https://ollama.com) or [LM Studio](https://lmstudio.ai)) read the weekly research
report and suggest what to look at next, so the research keeps moving without a paid
account. When you want deeper changes made, it writes a ready-to-paste prompt for Claude.

Not medical advice. Everything the model writes is a suggestion for a person to check.

## Quick start

You need Python 3.11+ and a copy of this repository. Nothing else to install for the helper
itself (standard library only).

```bash
git clone https://github.com/R0N1N9/pssdatlas
cd pssdatlas
python -m pssd.assist
```

The guided run:

1. **Checks your computer:** operating system, CPU, RAM, and the GPU with its memory (NVIDIA,
   AMD, Apple Silicon unified memory; Intel graphics count as CPU-only).
2. **Finds Ollama or LM Studio.** If neither is installed it tells you where to get them.
   If one is installed but not running, it starts it (Ollama: `ollama serve` in the
   background; LM Studio: `lms server start`).
3. **Picks a model.** If you already have one, it uses it. If not, it refreshes the model
   list, suggests the best one that fits your computer, shows the download size and asks
   before downloading it.
4. **Reviews this week's report** (`reports/latest.md`, the open agenda and this week's
   candidate screens) and saves the review as `reports/assist/review-<date>.md`.

A local model can take a few minutes to answer on a laptop without a GPU.

## Commands

```bash
python -m pssd.assist check                 # hardware, local apps, installed models
python -m pssd.assist models --refresh      # latest model list from Hugging Face, best fits first
python -m pssd.assist models --prefer medical   # favour medical models (e.g. MedGemma) when they fit
python -m pssd.assist start                 # start Ollama/LM Studio with a suitable model
python -m pssd.assist review                # review the latest weekly report
python -m pssd.assist ask "Why does the simulator fail its FAERS check?"
python -m pssd.assist propose               # let the model declare one new FAERS screen (rule-checked)
python -m pssd.assist claude --copy         # ready-to-paste prompt for Claude (copied to the clipboard)
python -m pssd.assist claude --open         # start Claude Code in this folder with that prompt
```

Useful options: `--runtime ollama|lmstudio`, `--model NAME`, `--yes` (download the suggested
model without asking), `--claude` (use Claude instead of the local model; see below).

## How the model is chosen

- **The list.** `models --refresh` asks Hugging Face for the most-downloaded GGUF chat models
  from the main community uploaders (lmstudio-community, unsloth, ggml-org), which are the same
  files Ollama and LM Studio download. Coding, image, speech and embedding models are left out.
  The list is cached for a week in your user cache folder. With no internet, the snapshot shipped
  in `pssd/assist/catalogue.json` is used.
- **What fits.** Sizes are for the common Q4_K_M quantisation (about 0.62 GB per billion
  parameters) plus room for the context. The budget is about 90% of GPU memory on NVIDIA/AMD,
  about 65% of unified memory on Apple Silicon (macOS keeps the rest), and about 60% of RAM on
  CPU-only machines. Mixture-of-experts models (names like `35B-A3B`) can be split between GPU
  and RAM and still run at a usable speed.
- **What is best.** Among models that fit: larger and newer first, then popularity. Models
  curated by LM Studio's staff get a small bonus because they are well supported.

If the suggested model will not download or load (a very new architecture can need an app
update), the helper tries the next suggestion. You can always name one with `--model`.

## Using Claude as well

There are two ways, and both are optional.

- **Claude for the review, with an API key.** Set `ANTHROPIC_API_KEY` (from
  console.anthropic.com) and add `--claude` to `review`, `ask` or `propose`. Without a local
  model the helper falls back to Claude automatically when the key is set. `PSSD_LLM_MODEL`
  picks the model (default as in the weekly job).
- **Claude for deeper edits.** `python -m pssd.assist claude` prints a prompt with the repository,
  the files to read, the open agenda, the latest local review and the project rules. Paste it
  into Claude Code (run `claude` in this folder) or into claude.ai/code with this repository;
  Claude then works on a branch and opens a pull request. `--task "..."` sets a different task.

## How it fits the weekly loop

The weekly GitHub Actions job is unchanged and does not need your computer. Its optional AI
step (`python -m pssd.discover llm`) accepts any OpenAI-compatible server, so `propose` simply
runs that same step against your local model: the answer must use one of the fixed templates,
cite papers that exist in `data/papers.json`, and not repeat an existing screen, or it is
refused. When accepted it is added to `pssd/analyses/generated.toml`; commit that file (or open
a pull request) and the next weekly run carries out the screen.

Reviews in `reports/assist/` are plain notes. Commit them if you want them kept with the
project; the Claude prompt file and the helper's settings (`.pssd-assist.json`) are ignored by git.

## Settings

| Variable | Use |
|---|---|
| `OLLAMA_HOST` | Ollama address if not `http://localhost:11434` |
| `LMSTUDIO_URL` | LM Studio address if not `http://localhost:1234` |
| `ANTHROPIC_API_KEY` | enables `--claude` |
| `PSSD_LLM_MODEL` | Claude model for `--claude` |
| `XDG_CACHE_HOME` | where the refreshed model list is cached |

## Privacy

Everything except the model-list refresh (Hugging Face) and the optional `--claude` calls
(Anthropic) stays on your computer. The helper sends only the public research report, agenda
and analysis list to the model. Apart from the hardware check, it reads nothing outside this
repository.
