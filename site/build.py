"""Assemble the public website (Cloudflare Pages) into site/dist.

site/index.html is the home page; the other pages are copied from docs/, so the
weekly refresh reaches the site too. Nothing published may point at the
maintainer's GitHub; the build fails if something still does.

Cloudflare Pages: build command `python3 site/build.py`, output `site/dist`.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DIST = ROOT / "site" / "dist"
PAGES = {
    "atlas/index.html": "index.html",
    "evidence/index.html": "evidence/index.html",
    "act/index.html": "act/index.html",
    "sim/index.html": "sim/index.html",
    "sim/workbench.html": "sim/workbench.html",
    "sim/report.md": "sim/report.md",
}
# Absolute GitHub Pages addresses used by the family bar in docs/, longest first.
URLS = [
    (r"https://r0n1n9\.github\.io/pssdatlas/evidence/", "/evidence/"),
    (r"https://r0n1n9\.github\.io/pssdatlas/sim/", "/sim/"),
    (r"https://r0n1n9\.github\.io/pssdsim/", "/sim/"),
    (r"https://r0n1n9\.github\.io/pssdatlas/", "/atlas/"),
    (r"https://r0n1n9\.github\.io/roninrxisk/", "/"),
]


def clean(page: str, text: str) -> str:
    for pattern, path in URLS:
        text = re.sub(pattern, path, text)
    # Links to the source code, and to the weekly reports (which link to GitHub).
    text = re.sub(r'<a\b[^>]*href="(?:https://github\.com/R0N1N9/[^"]*|\.\./reports/)"[^>]*>(.*?)</a>',
                  "", text, flags=re.S)
    text = re.sub(r"(?:https://github\.com/)?R0N1N9/[\w./-]+", "the project source", text)
    # In docs/ the Atlas sits at the root; here it is under /atlas/.
    text = text.replace('<span class="home">PSSD research</span>', '<a class="tab" href="/">Home</a>')
    if page == "atlas/index.html":
        text = re.sub(r'<a\b[^>]*href="reports/"[^>]*>.*?</a>', "", text, flags=re.S)
        text = text.replace('href="./"', 'href="/atlas/"')
        text = text.replace('href="evidence/"', 'href="/evidence/"').replace('href="sim/"', 'href="/sim/"')
    if page.startswith(("evidence/", "sim/")):
        text = text.replace('href="../"', 'href="../atlas/"')
    return text


def main() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir(parents=True)
    shutil.copy(ROOT / "site" / "index.html", DIST / "index.html")
    for out, src in PAGES.items():
        target = DIST / out
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(clean(out, (DOCS / src).read_text(encoding="utf-8")), encoding="utf-8")
    bad = [str(f.relative_to(DIST)) for f in DIST.rglob("*")
           if f.is_file() and re.search(r"r0n1n9|jrgumarin", f.read_text(encoding="utf-8"), re.I)]
    if bad:
        sys.exit(f"still pointing at GitHub: {', '.join(bad)}")
    print(f"built {len(PAGES) + 1} pages in {DIST}")


if __name__ == "__main__":
    main()
