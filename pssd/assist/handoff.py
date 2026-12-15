"""A ready-to-paste prompt that brings Claude (Claude Code, claude.ai, or any capable model) up to speed.

It names the repository, the files to read first, the latest report and open
agenda, the latest local AI review if there is one, and the project's rules,
so a fresh session can start on the top agenda item without questions.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .review import REPO_ROOT, latest_review

REPO_URL = "https://github.com/R0N1N9/pssdatlas"

PROMPT = """You are joining a volunteer research project on post-SSRI sexual dysfunction (PSSD) and related
persistent post-drug syndromes. Repository: {repo_url}
{where}
**Read first:** README.md, RESEARCHERS.md (methods and limits of every analysis), reports/latest.md (this
week's report and agenda), and research/HANDOFF.md. The weekly loop runs in GitHub Actions
(.github/workflows/update.yml): Atlas update, citation ledger and evidence graph, registered analyses
(pssd/analyses), self-extension (pssd/discover), simulator, then the report (pssd/loop).

**Open agenda (highest first):**
{agenda}
{review}
**Your task:** {task}

**Rules:**
- Work on a new branch and open a pull request; never push to main. Run `python -m unittest` before you push.
- Standard library only (no new dependencies) unless there is a strong reason; say why in the PR.
- Every factual statement must trace to a paper in data/papers.json or the citation ledger. Do not invent
  papers, numbers or PMIDs; say what you verified and what you did not.
- A FAERS signal or a model result is a reason to look closer, not evidence of cause or treatment.
- No medical advice, doses or self-treatment protocols. Keep personal medical details out of the repository.
- Add new analyses through pssd/analyses/registry.toml so the weekly loop keeps them up to date.
"""

DEFAULT_TASK = ("Take the top open agenda item, propose a concrete plan in 3-5 steps, then carry it out and open a "
                "pull request. If the local AI review above suggests something better supported, say so first.")


def _agenda(root: Path) -> str:
    try:
        data = json.loads((root / "data" / "loop" / "agenda.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "- (no agenda file found)"
    rank = {"high": 0, "medium": 1, "low": 2}
    items = sorted((a for a in data.values() if a.get("status") == "open"),
                   key=lambda a: rank.get(a.get("priority", "low"), 3))
    return "\n".join(f"- [{a.get('priority')}] {a.get('title')} (`{a.get('id')}`): {a.get('why', '')}"
                     for a in items) or "- nothing open"


def build(root: Path = REPO_ROOT, task: str | None = None, local_checkout: bool = True) -> str:
    rv = latest_review(root)
    review = ""
    if rv:
        body = rv.read_text(encoding="utf-8")
        review = (f"\n**Latest local AI review** ({rv.relative_to(root).as_posix()}; machine-written, check it):\n\n"
                  + "\n".join("> " + line if line else ">" for line in body.splitlines()[:60]) + "\n")
    where = (f"A local checkout is at: {root}\n" if local_checkout else "")
    return PROMPT.format(repo_url=REPO_URL, where=where, agenda=_agenda(root), review=review,
                         task=task or DEFAULT_TASK)


def copy_to_clipboard(text: str) -> bool:
    for cmd in (["pbcopy"], ["clip"], ["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "-b", "-i"]):
        if shutil.which(cmd[0]):
            try:
                subprocess.run(cmd, input=text.encode("utf-16" if cmd[0] == "clip" else "utf-8"), check=True,
                               timeout=5)
                return True
            except (OSError, subprocess.SubprocessError):
                continue
    return False


HOW_TO = """How to use it:
  - Claude Code (best for edits): in this folder run `claude`, then paste the prompt.{cc}
  - Claude on the web: open https://claude.ai/code, pick the pssdatlas repository, paste the prompt.
  - Any other assistant: paste it; it needs read access to the repository to do the work."""


def how_to() -> str:
    cc = "" if shutil.which("claude") else "\n    (Claude Code is not installed here: https://claude.com/claude-code)"
    return HOW_TO.format(cc=cc)


def claude_code_available() -> bool:
    return bool(shutil.which("claude")) and os.environ.get("PSSD_NO_CLAUDE_CODE") is None
