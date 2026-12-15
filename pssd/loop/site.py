"""Publish the weekly reports on the site: docs/reports/index.html (latest report and
the archive) and docs/reports/YYYY-Www.html (one page per week)."""

from __future__ import annotations

import html
import re

from pssd.site import markdown_to_html, with_tabs

from .state import REPO_ROOT

REPORTS = REPO_ROOT / "reports"
OUT = REPO_ROOT / "docs" / "reports"

_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ --bg:#f6f5f2; --surface:#fcfcfb; --text:#1d1d1b; --muted:#6b6a64; --border:#dedcd5; --link:#2f6f5e; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#111110; --surface:#1a1a19; --text:#e9e7e1; --muted:#a19f97; --border:#34332f; --link:#8fc6b4; }}
}}
body {{ margin:0; background:var(--bg); color:var(--text); font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:860px; margin:0 auto; padding:28px 20px 60px; }}
a {{ color:var(--link); }}
h1 {{ font-size:28px; line-height:1.25; margin:8px 0 12px; }}
h2 {{ font-size:21px; margin:34px 0 10px; padding-top:14px; border-top:1px solid var(--border); }}
h3 {{ font-size:17px; margin:22px 0 6px; }}
ul {{ padding-left:22px; }} li {{ margin:6px 0; }}
code {{ font:13px ui-monospace,SFMono-Regular,Menlo,monospace; color:var(--muted); }}
.note {{ color:var(--muted); font-size:14px; }}
.archive {{ background:var(--surface); border:1px solid var(--border); border-radius:8px; padding:14px 18px; margin:0 0 24px; }}
.archive a {{ margin-right:14px; white-space:nowrap; }}
</style>
</head>
<body>
<main>
{archive}
{body}
<p class="note">Written by the weekly research loop from data in
<a href="https://github.com/R0N1N9/pssdatlas">R0N1N9/pssdatlas</a>.
Source: <a href="https://github.com/R0N1N9/pssdatlas/blob/main/reports/{week}.md">reports/{week}.md</a>.</p>
</main>
</body>
</html>
"""


def _weeks() -> list[str]:
    return sorted((p.stem for p in REPORTS.glob("*.md") if re.fullmatch(r"\d{4}-W\d{2}", p.stem)), reverse=True)


def _page(week: str, archive: str) -> str:
    md = (REPORTS / f"{week}.md").read_text(encoding="utf-8")
    title = (md.splitlines() or ["Weekly research report"])[0].lstrip("# ").strip()
    page = _PAGE.format(title=html.escape(title), body=markdown_to_html(md), archive=archive, week=week)
    return with_tabs(page, "reports", "../")


def build() -> list[str]:
    """Rewrite every report page; return the paths written."""
    weeks = _weeks()
    if not weeks:
        return []
    OUT.mkdir(parents=True, exist_ok=True)
    links = " ".join(f'<a href="{w}.html">{w}</a>' for w in weeks)
    archive = (f'<div class="archive"><strong>All weekly reports:</strong> {links}<br>'
               f'<span class="note">A new report is written every Monday. Each one lists what changed in the '
               f'literature, trials, drug-safety signals, quoted evidence and simulator, and a ranked agenda.</span></div>')
    written = []
    for w in weeks:
        (OUT / f"{w}.html").write_text(_page(w, ""), encoding="utf-8")
        written.append(f"docs/reports/{w}.html")
    (OUT / "index.html").write_text(_page(weeks[0], archive), encoding="utf-8")
    written.append("docs/reports/index.html")
    return written
