"""Tests for the shared foundation (pssd.core, pssd.vocab). Offline."""

import unittest

from pssd import vocab
from pssd.core import pubmed, text

V = vocab.default()

XML = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article>
<Journal><JournalIssue><PubDate><Year>2020</Year></PubDate></JournalIssue><ISOAbbreviation>J</ISOAbbreviation></Journal>
<ArticleTitle>Persistent <i>sexual</i> dysfunction after SSRIs</ArticleTitle>
<Abstract><AbstractText Label="AIMS">To describe PSSD.</AbstractText><AbstractText>It persists.</AbstractText></Abstract>
</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""


class Vocabulary(unittest.TestCase):
    def test_consistent(self):
        self.assertEqual(V.check(), [])

    def test_brand_names_resolve(self):
        self.assertEqual(V.drug("Zoloft")["id"], "sertraline")
        self.assertEqual(V.drug(" PAXIL ")["id"], "paroxetine")
        self.assertIsNone(V.drug("not a drug"))

    def test_classes_agree_across_modules(self):
        self.assertEqual(V.drug("vortioxetine")["class"], "other_antidepressant")
        self.assertEqual(V.drug("isotretinoin")["class"], "retinoid")
        self.assertEqual(V.drug("finasteride")["class"], "5ari")
        self.assertIn("paroxetine", V.members("antidepressant"))
        self.assertNotIn("olanzapine", V.members("antidepressant"))

    def test_atlas_grid_unchanged(self):
        grid = V.faers_drugs()
        self.assertEqual(len(grid), 32)
        self.assertEqual(sum(1 for d in grid if d.get("control")), 4)
        self.assertEqual(grid[0], {"name": "sertraline", "aliases": ["zoloft", "lustral"], "class": "SSRI"})

    def test_reader_entities_kept(self):
        self.assertEqual(len(V.molecules), 14)
        self.assertEqual(len(V.outcomes), 7)
        self.assertTrue(V.target("HTR1A")["patterns"])
        self.assertTrue(V.drug("sildenafil")["patterns"])


class TextChecks(unittest.TestCase):
    def test_same_text_ignores_case_spacing_and_punctuation(self):
        self.assertTrue(text.same_text("Persistent  sexual\n dysfunction.", "persistent sexual-dysfunction"))
        self.assertFalse(text.same_text("", "x"))

    def test_judge(self):
        paper = {"title": "Persistent sexual dysfunction after SSRIs", "abstract": "AIMS: To describe PSSD. It persists."}
        rec = pubmed.parse(XML)[0]
        self.assertEqual(text.judge(paper, rec), "verified")
        self.assertEqual(text.judge(paper, {"title": "Something else", "abstract": ""}), "title_mismatch")
        self.assertEqual(text.judge(paper, None), "not_found")

    def test_quote_in(self):
        self.assertTrue(text.quote_in("to describe pssd", "<p>AIMS: To describe   PSSD.</p>"))
        self.assertFalse(text.quote_in("cures PSSD", "AIMS: To describe PSSD."))

    def test_sentences(self):
        self.assertEqual(text.sentences("One. Two!  Three?"), ["One.", "Two!", "Three?"])


if __name__ == "__main__":
    unittest.main()
