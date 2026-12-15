"""Ask a model (local, or Claude with an API key) to review the latest weekly report.

The model gets the report, the open agenda, this week's rule-based candidates
and the analyses already declared, and is asked for a short, checkable review:
what looks wrong or overstated, and which next analyses would help. It writes
nothing into the research data; the answer is saved as a Markdown note under
reports/assist/ for a person (or Claude) to act on.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

from pssd.discover import TEMPLATES
from pssd.discover.llm import DEFAULT_ANTHROPIC_MODEL

from . import runtime

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "reports" / "assist"

SYSTEM = """You are a careful research assistant for a volunteer project on post-SSRI sexual dysfunction (PSSD).
The project tracks papers, trials and FAERS adverse-event signals, and runs a weekly pipeline.
Be concrete and sceptical. Never give medical advice. Do not invent papers, numbers or PMIDs:
only refer to what is in the material you are given, and say when something needs checking."""

REVIEW = """Review this week's research report and agenda.

Answer in Markdown with exactly these sections:

## Checks
Up to 5 bullet points: statements in the report that look wrong, overstated, inconsistent with each other,
or that need a source. Quote the phrase you mean. Write "None found" if there are none.

## Suggested next analyses
Up to 3 numbered items. For each: what to run, why (point to the report or agenda line), and, when it fits,
which template it maps to ({templates}) with its value. Mark anything that needs new data as "needs new data".

## Questions for a human
Up to 3 short questions that a person should decide (scientific judgement, outreach, priorities).

--- MATERIAL ---

{material}"""


def _read(path: Path, limit: int) -> str:
    try:
        return path.read_text(encoding="utf-8")[:limit]
    except OSError:
        return ""


def material(root: Path = REPO_ROOT, limit: int = 12000) -> str:
    """The context every model gets: latest report, open agenda, candidates, declared analyses."""
    parts = [f"# reports/latest.md\n\n{_read(root / 'reports' / 'latest.md', limit) or '(missing)'}"]
    try:
        agenda = json.loads((root / "data" / "loop" / "agenda.json").read_text(encoding="utf-8"))
        open_items = [a for a in agenda.values() if a.get("status") == "open"]
        parts.append("# Open agenda (data/loop/agenda.json)\n\n" + "\n".join(
            f"- [{a.get('priority')}] {a.get('title')} ({a.get('id')}): {a.get('why', '')}" for a in open_items)
            if open_items else "# Open agenda\n\nnone")
    except (OSError, ValueError):
        pass
    cand = root / "data" / "discover" / "candidates.json"
    if cand.exists():
        try:
            c = json.loads(cand.read_text(encoding="utf-8"))
            parts.append("# Rule-based candidates this week (data/discover/candidates.json)\n\n" + "\n".join(
                f"- {x['template']}: {x['value']} ({x['why']})" for x in c.get("candidates", [])[:15]))
        except (OSError, ValueError, KeyError):
            pass
    gen = root / "pssd" / "analyses" / "generated.toml"
    if gen.exists():
        parts.append("# Analyses already declared by the loop (pssd/analyses/generated.toml)\n\n"
                     + _read(gen, 3000))
    return "\n\n".join(parts)


# ---- Backends ------------------------------------------------------------------------------------

def ask_claude(messages: list[dict], max_tokens: int = 2000) -> tuple[str, str]:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")
    model = os.environ.get("PSSD_LLM_MODEL") or DEFAULT_ANTHROPIC_MODEL
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    body = {"model": model, "max_tokens": max_tokens, "system": system,
            "messages": [m for m in messages if m["role"] != "system"]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
                                 method="POST", headers={"content-type": "application/json", "x-api-key": key,
                                                         "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.loads(r.read().decode())
    return model, "".join(b.get("text", "") for b in out.get("content", []))


def ask(messages: list[dict], backend: dict) -> tuple[str, str]:
    """backend = {"kind": "local", "base_url": ..., "model": ...} or {"kind": "claude"}. Returns (model, text)."""
    if backend["kind"] == "claude":
        return ask_claude(messages)
    text = runtime.chat(backend["base_url"], backend["model"], messages)
    return backend["model"], text


def strip_thinking(text: str) -> str:
    """Some local models print their reasoning in <think> tags; keep only the answer."""
    if "</think>" in text:
        text = text.split("</think>", 1)[1]
    return text.strip()


def review(backend: dict, root: Path = REPO_ROOT, today: str | None = None, save: bool = True) -> tuple[str, Path | None]:
    today = today or dt.date.today().isoformat()
    prompt = REVIEW.format(templates=", ".join(TEMPLATES), material=material(root))
    model, text = ask([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], backend)
    text = strip_thinking(text)
    note = (f"# AI review of the weekly report ({today})\n\n"
            f"_Model: {model}. Machine-written suggestions for a person to check; not findings and not medical advice._\n\n"
            f"{text}\n")
    path = None
    if save:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        path = OUT_DIR / f"review-{today}.md"
        path.write_text(note, encoding="utf-8")
    return note, path


def question(q: str, backend: dict, root: Path = REPO_ROOT) -> str:
    prompt = f"Question: {q}\n\nAnswer from the material below; say so if it does not cover the question.\n\n" \
             f"--- MATERIAL ---\n\n{material(root, limit=8000)}"
    _, text = ask([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], backend)
    return strip_thinking(text)


def latest_review(root: Path = REPO_ROOT) -> Path | None:
    d = root / "reports" / "assist"
    files = sorted(d.glob("review-*.md")) if d.exists() else []
    return files[-1] if files else None
