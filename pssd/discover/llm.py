"""Optional AI step: propose one more screening analysis per week.

Runs only when an API key is in the environment, and does nothing otherwise, so
the weekly job never depends on it:

* ANTHROPIC_API_KEY             Anthropic Messages API (model: PSSD_LLM_MODEL,
                                default below)
* LLM_API_KEY + LLM_BASE_URL    any OpenAI-compatible chat-completions endpoint
  + LLM_MODEL                   (another provider, or a local server)

The model sees this week's report, the rule-based candidates and recent core
papers, and may only answer with one of the fixed templates in
pssd/discover/__init__.py plus a drug or term and the ids of the papers that
motivate it. The answer is checked (known template, valid value, not already
covered, every cited paper exists in data/papers.json) before anything is
written. The model never writes code or text that is published as a finding.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request

from . import (REPO_ROOT, TEMPLATES, TERM_WORDS, _covered, load_generated, make_entry, normalise_drug,
               save_generated)

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"

PROMPT = """You help a volunteer research project on post-SSRI sexual dysfunction (PSSD).
Each week a pipeline screens FAERS adverse-event reports for drugs and reaction terms.
Propose ONE new screen that is not covered yet and is motivated by the papers listed below.

Available templates:
- faers_drug_screen: value = a generic drug name (lower case), screened against the PSSD endpoints
- faers_term_screen: value = a MedDRA preferred term (upper case), screened across the focus drugs

Already covered drugs: {drugs}
Already covered terms: {terms}

Rule-based candidates this week (you may pick one, or something better supported by the papers):
{candidates}

Recent core papers (id: title):
{papers}

This week's report:
{report}

Answer with JSON only, no prose:
{{"template": "...", "value": "...", "why": "one sentence", "cites": ["PMID:...", ...]}}
If nothing is well supported, answer {{"template": null}}."""


def provider() -> str | None:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if all(os.environ.get(k) for k in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL")):
        return "openai-compatible"
    return None


def _post(url: str, body: dict, headers: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def ask(prompt: str) -> tuple[str, str]:
    """Send the prompt; returns (model, text)."""
    if provider() == "anthropic":
        model = os.environ.get("PSSD_LLM_MODEL") or DEFAULT_ANTHROPIC_MODEL
        out = _post("https://api.anthropic.com/v1/messages",
                    {"model": model, "max_tokens": 600, "messages": [{"role": "user", "content": prompt}]},
                    {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
        return model, "".join(b.get("text", "") for b in out.get("content", []))
    model = os.environ["LLM_MODEL"]
    out = _post(os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
                {"model": model, "messages": [{"role": "user", "content": prompt}]},
                {"authorization": f"Bearer {os.environ['LLM_API_KEY']}"})
    return model, out["choices"][0]["message"]["content"]


def build_prompt(vocab_drugs: list[dict], papers: list[dict], candidates: list[dict], report: str) -> str:
    drugs, terms = _covered(vocab_drugs, load_generated())
    core = sorted((p for p in papers if p.get("scope") == "core"), key=lambda p: p.get("date", ""), reverse=True)[:40]
    return PROMPT.format(
        drugs=", ".join(sorted(drugs)), terms=", ".join(sorted(terms)),
        candidates="\n".join(f"- {c['template']}: {c['value']} ({c['why']})" for c in candidates[:20]) or "none",
        papers="\n".join(f"{p['id']}: {p.get('title', '')}" for p in core), report=report[:6000])


def validate(answer: dict, vocab_drugs: list[dict], papers: list[dict], generated: list[dict]) -> str | None:
    """None if the proposal is acceptable, else the reason it was refused."""
    t, v = answer.get("template"), answer.get("value")
    if t not in TEMPLATES:
        return f"unknown template {t!r}"
    if not isinstance(v, str) or not v.strip():
        return "no value"
    drugs, terms = _covered(vocab_drugs, generated)
    if t == "faers_drug_screen":
        if normalise_drug(v) != v.strip().lower():
            return f"not a single generic drug name: {v!r}"
        if v.strip().lower() in drugs:
            return f"{v} is already covered"
    else:
        if not re.fullmatch(r"[A-Z][A-Z' -]{3,60}", v.strip()) or not TERM_WORDS.search(v):
            return f"not a sexual/genital/emotional MedDRA term: {v!r}"
        if v.strip() in terms:
            return f"{v} is already covered"
    ids = {p["id"] for p in papers}
    cites = answer.get("cites") or []
    if not cites or any(c not in ids for c in cites):
        return f"citations must be papers in data/papers.json (got {cites})"
    return None


def run(vocab_drugs: list[dict], papers: list[dict], today: str | None = None) -> dict:
    if provider() is None:
        return {"skipped": "no API key set (ANTHROPIC_API_KEY, or LLM_API_KEY + LLM_BASE_URL + LLM_MODEL)"}
    today = today or dt.date.today().isoformat()
    cand_path = REPO_ROOT / "data" / "discover" / "candidates.json"
    candidates = json.loads(cand_path.read_text())["candidates"] if cand_path.exists() else []
    report_path = REPO_ROOT / "reports" / "latest.md"
    report = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    model, text = ask(build_prompt(vocab_drugs, papers, candidates, report))
    m = re.search(r"\{.*\}", text, re.S)
    try:
        answer = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        answer = {}
    if answer.get("template") is None and m:
        return {"skipped": f"{model} proposed nothing this week"}
    generated = load_generated()
    reason = validate(answer, vocab_drugs, papers, generated)
    if reason:
        return {"refused": reason, "model": model}
    value = answer["value"].strip()
    value = value.lower() if answer["template"] == "faers_drug_screen" else value
    entry = make_entry(answer["template"], value, f"ai:{model}",
                       f"{answer.get('why', '').strip()} (cites {', '.join(answer['cites'])})", today)
    save_generated(generated + [entry])
    return {"added": entry, "model": model}
