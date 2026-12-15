"""Render the self-contained page at docs/index.html."""

from __future__ import annotations

import json

from . import DOCS_DIR, FAMILY, PACKAGE_DIR
from pssd.site import with_tabs

from .graph import load_graph

STARTS = ["out:sexual_function", "class:ssri", "out:sensation", "drug:bupropion", "drug:finasteride", "target:HTR1A"]


def render() -> bool:
    graph = load_graph()
    payload = json.dumps({"graph": graph, "family": FAMILY, "starts": STARTS},
                         ensure_ascii=False, separators=(",", ":"), sort_keys=True).replace("</", "<\\/")
    html = (PACKAGE_DIR / "template.html").read_text(encoding="utf-8")
    html = html.replace("/*DATA*/", payload).replace("/*APP*/", (PACKAGE_DIR / "app.js").read_text(encoding="utf-8"))
    html = with_tabs(html, "evidence", "../")
    out = DOCS_DIR / "index.html"
    if out.exists() and out.read_text(encoding="utf-8") == html:
        return False
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return True
