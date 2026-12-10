"""Build the self-contained HTML report."""

from __future__ import annotations

import html
import json
import posixpath
import re
import tomllib
from pathlib import Path

from . import classify
from .config import Config

TEMPLATE = Path(__file__).with_name("template.html")


LOG_DIR = Path(__file__).with_name("log")
REPO_URL = "https://github.com/R0N1N9/pssdatlas/blob/main/"


def _inline(text: str) -> str:
    """Inline markdown (code, links, bold, emphasis) to HTML. Input is escaped first."""
    def link(m):
        url = html.unescape(m.group(2))
        if not re.match(r"(https?:|mailto:|#)", url):
            # Relative links point at repository files; the report is a single page, so send them to GitHub.
            url = REPO_URL + posixpath.normpath(posixpath.join("pssd_atlas/log", url))
        return f'<a href="{html.escape(url)}">{m.group(1)}</a>'
    out = []
    for i, part in enumerate(html.escape(text, quote=False).split("`")):
        if i % 2:
            out.append(f"<code>{part}</code>")
            continue
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
        part = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", part)
        out.append(part)
    # Links last, over the joined text, so link text may contain code spans.
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, "".join(out))


def markdown(text: str) -> str:
    """Convert the small markdown subset used by the research log: headings, paragraphs, lists and tables."""
    out, para, kind = [], [], None

    def flush():
        nonlocal kind
        if para:
            out.append(f"<p>{_inline(' '.join(para))}</p>")
            para.clear()
        if kind:
            out.append(f"</{kind}>")
            kind = None

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        i += 1
        if m := re.match(r"(#{1,4})\s+(.*)", line):
            flush()
            n = min(len(m.group(1)) + 1, 5)     # the page owns h1; an entry sits under an h2
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
        elif m := re.match(r"(-|\d+\.)\s+(.*)", line):
            want = "ul" if m.group(1) == "-" else "ol"
            if kind != want:
                flush()
                kind = want
                out.append(f"<{want}>")
            out.append(f"<li>{_inline(m.group(2))}</li>")
        elif line.startswith("|"):
            flush()
            rows = [line]
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i].rstrip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body = [r for r in cells[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            out.append('<div class="scroll"><table><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in cells[0]) + "</tr>"
                       + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</table></div>")
        elif not line:
            flush()
        else:
            if kind:
                flush()
            para.append(line.strip())
    flush()
    return "".join(out)


def research_log(folder: Path = LOG_DIR) -> list[dict]:
    """One entry per markdown file in pssd_atlas/log/: front matter (title, author, period) plus the body as HTML."""
    entries = []
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        text = path.read_text(encoding="utf-8")
        head = {}
        if m := re.match(r"---\n(.*?)\n---\n", text, re.S):
            head = dict((k.strip(), v.strip()) for k, v in (ln.split(":", 1) for ln in m.group(1).splitlines() if ":" in ln))
            text = text[m.end():]
        text = re.sub(r"\A\s*#\s+.*\n", "", text)      # the title is shown from the front matter
        entries.append({"id": path.stem, "title": head.get("title", path.stem), "author": head.get("author", ""),
                        "period": head.get("period", ""), "html": markdown(text)})
    return entries


def _read(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def payload(cfg: Config, data: Path) -> dict:
    return {
        "meta": _read(data / "meta.json", {}),
        "papers": _read(data / "papers.json", []),
        "trials": _read(data / "trials.json", []),
        "faers": _read(data / "faers.json", {"rows": [], "reactions": [], "n_reports": 0}),
        "guide": tomllib.loads(TEMPLATE.with_name("guide.toml").read_text(encoding="utf-8")),
        "log": research_log(),
        "targets": _read(data / "targets.json", {"targets": [], "binding": {}}),
        "drugClasses": {d["name"]: d.get("class", "") for d in cfg.faers_drugs},
        "community": _read(data / "community.json", []),
        "partitions": [{"id": p.id, "label": p.label, "description": p.description, "drugs": sorted(p.drugs),
                        "everything": p.everything} for p in cfg.partitions],
        "symptoms": [{"id": s.id, "label": s.label} for s in cfg.symptoms],
        "communityInterventions": [{"id": i.id, "label": i.label} for i in cfg.community_interventions],
        "studyTypes": [{"id": i, "label": l} for i, l in classify.STUDY_TYPES],
        "humanPrimary": sorted(classify.HUMAN_PRIMARY),
        "hypotheses": [{"id": h.id, "label": h.label, "kind": h.kind, "description": h.description}
                       for h in cfg.hypotheses],
        "interventions": [{"id": i.id, "label": i.label} for i in cfg.interventions],
        "queries": [{"id": q["id"], "scope": q["scope"], "label": q["label"]} for q in cfg.queries],
    }


def build(cfg: Config, data: Path, out: Path) -> None:
    blob = json.dumps(payload(cfg, data), ensure_ascii=False, separators=(",", ":"))
    # Keep the embedded JSON from terminating the <script> element or opening a comment.
    blob = blob.replace("</", "<\\/").replace("<!--", "<\\!--")
    app = TEMPLATE.with_name("app.js").read_text(encoding="utf-8")
    # Replace the script first so text inside the data can never be mistaken for the placeholder.
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__APP__*/", app).replace("/*__DATA__*/null", blob)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
