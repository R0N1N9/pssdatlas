"""Shared site tabs and report pages. Offline."""

import unittest
from pathlib import Path

from pssd import site

ROOT = Path(__file__).resolve().parent.parent
PAGES = {"docs/index.html": "atlas", "docs/evidence/index.html": "evidence", "docs/sim/index.html": "sim",
         "docs/sim/workbench.html": "sim", "docs/reports/index.html": "reports"}


class Tabs(unittest.TestCase):
    def test_idempotent(self):
        page = "<html><body class='x'><p>hi</p></body></html>"
        once = site.with_tabs(page, "sim", "../")
        self.assertEqual(site.with_tabs(once, "sim", "../"), once)
        self.assertIn('href="../evidence/"', once)
        self.assertIn('href="../"', once)

    def test_every_published_page_has_the_tabs_once_with_its_own_tab_current(self):
        labels = {tid: label for tid, label, _ in site.TABS}
        for rel, current in PAGES.items():
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertEqual(html.count('class="pssd-tabs"'), 1, rel)
            self.assertIn(f'aria-current=page>{labels[current]}</a>', html, rel)


class Markdown(unittest.TestCase):
    def test_subset(self):
        out = site.markdown_to_html("# T\n\n**b** and [l](https://x.org) `c`\n\n- one  \n  two\n- three\n")
        self.assertIn("<h1>T</h1>", out)
        self.assertIn('<strong>b</strong> and <a href="https://x.org">l</a> <code>c</code>', out)
        self.assertIn("<li>one<br>two</li>", out)
        self.assertIn("<li>three</li>", out)

    def test_escapes_html(self):
        self.assertIn("&lt;script&gt;", site.markdown_to_html("<script>x</script>"))


if __name__ == "__main__":
    unittest.main()
