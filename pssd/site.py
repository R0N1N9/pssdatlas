"""Shared pieces of the published site (docs/ on GitHub Pages).

`with_tabs` puts the same row of tabs at the top of every page, so the Atlas, the
evidence graph, the simulator and the weekly reports are one click apart.
`markdown_to_html` turns the weekly report (plain Markdown we write ourselves)
into a page.
"""

from __future__ import annotations

import html
import re

# (id, label, path from the site root)
TABS = [
    ("atlas", "Atlas", ""),
    ("evidence", "Evidence graph", "evidence/"),
    ("sim", "Simulator", "sim/"),
    ("reports", "Weekly reports", "reports/"),
]

_START, _END = "<!--pssd-tabs-->", "<!--/pssd-tabs-->"

_CSS = (
    ".pssd-tabs{all:initial;display:block;background:#1c1e1d;border-bottom:1px solid #2f3331;"
    "font:500 14px/1 system-ui,-apple-system,'Segoe UI',sans-serif;position:relative;z-index:30}"
    ".pssd-tabs nav{display:flex;align-items:stretch;gap:2px;max-width:1200px;margin:0 auto;padding:0 12px;"
    "overflow-x:auto;white-space:nowrap}"
    ".pssd-tabs .home{color:#e9e7e1;font-weight:700;letter-spacing:.01em;padding:13px 14px 13px 4px;text-decoration:none}"
    ".pssd-tabs a.tab{color:#b9b6ad;text-decoration:none;padding:13px 14px 11px;border-bottom:2px solid transparent}"
    ".pssd-tabs a.tab:hover{color:#fff;background:#262928}"
    ".pssd-tabs a.tab[aria-current=page]{color:#fff;border-bottom-color:#7fb3a3}"
    ".pssd-tabs a:focus-visible{outline:2px solid #7fb3a3;outline-offset:-2px}"
    "@media (max-width:560px){.pssd-tabs .home{display:none}.pssd-tabs a.tab{padding:13px 10px 11px}}"
)


def tabs(current: str, prefix: str) -> str:
    """The tab row. `prefix` is the path from this page back to the site root ('' or '../')."""
    links = "".join(
        f'<a class="tab" href="{prefix}{path or "./"}"{" aria-current=page" if tid == current else ""}>{label}</a>'
        if path else
        f'<a class="tab" href="{prefix or "./"}"{" aria-current=page" if tid == current else ""}>{label}</a>'
        for tid, label, path in TABS
    )
    return (f'{_START}<style>{_CSS}</style><div class="pssd-tabs"><nav aria-label="PSSD research sites">'
            f'<span class="home">PSSD research</span>{links}</nav></div>{_END}')


def with_tabs(page: str, current: str, prefix: str) -> str:
    """Insert (or replace) the tab row right after <body>. Safe to call twice."""
    page = re.sub("\n?" + re.escape(_START) + ".*?" + re.escape(_END), "", page, flags=re.S)
    m = re.search(r"<body[^>]*>", page)
    if not m:
        raise ValueError("page has no <body> tag")
    return page[:m.end()] + "\n" + tabs(current, prefix) + page[m.end():]


# ---------------------------------------------------------------- Markdown (the subset our reports use)
def _inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])_(.+?)_(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|[\w./#-]+)\)", r'<a href="\2">\1</a>', t)
    return t


def markdown_to_html(md: str) -> str:
    out: list[str] = []
    para: list[str] = []
    in_list = False
    item: list[str] = []

    def flush_para():
        if para:
            out.append("<p>" + "<br>".join(_inline(x) for x in para) + "</p>")
            para.clear()

    def flush_item():
        if item:
            out.append("<li>" + "<br>".join(_inline(x) for x in item) + "</li>")
            item.clear()

    def close_list():
        nonlocal in_list
        flush_item()
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush_para()
            continue
        h = re.match(r"(#{1,4})\s+(.*)", line)
        if h:
            flush_para(); close_list()
            n = len(h.group(1))
            out.append(f"<h{n}>{_inline(h.group(2))}</h{n}>")
        elif line.startswith("- "):
            flush_para(); flush_item()
            if not in_list:
                out.append("<ul>")
                in_list = True
            item.append(line[2:].rstrip())
        elif in_list and raw.startswith("  "):
            item.append(line.strip())
        elif line.strip() == "---":
            flush_para(); close_list()
            out.append("<hr>")
        else:
            close_list()
            para.append(line.strip())
    flush_para(); close_list()
    return "\n".join(out)
