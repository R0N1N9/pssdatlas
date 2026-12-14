"""Offline tests. They need no network and no dependencies beyond the standard library."""

import json
import unittest

from pssd.core.pubmed import parse as parse_pubmed_records
from pssd.core.text import abstract_key, judge, same_text, title_overlap
from pssd.graph import check, graph, site
from pssd.graph.extract import read_sentence, split_sentences
from pssd.graph.mcp_server import handle
from pssd.graph.query import search
from pssd.ledger import audited_ok
from pssd.graph.vocab import Vocabulary

VOCAB = Vocabulary()


def read(sentence):
    return {(c["subject"], c["relation"], c["object"]) for c in read_sentence(sentence, VOCAB)}


class Reader(unittest.TestCase):
    def test_direct_statement(self):
        self.assertIn(("drug:sildenafil", "improves", "out:erection"),
                      read("In our study, sildenafil effectively improved erectile function in men."))

    def test_reducing_a_problem_is_an_improvement(self):
        self.assertIn(("drug:saffron", "improves", "out:sexual_function"),
                      read("Saffron reduced some aspects of sexual dysfunction in treated women."))

    def test_named_condition_is_not_a_finding(self):
        self.assertEqual(set(), read("Antidepressant-induced sexual dysfunction is a common cause of distress."))
        self.assertEqual({("drug:maca", "improves", "out:sexual_function")},
                         read("Maca root alleviated SSRI-induced sexual dysfunction in women."))

    def test_negation(self):
        self.assertEqual({("drug:buspirone", "no_effect", "out:sexual_function"),
                          ("drug:amantadine", "no_effect", "out:sexual_function")},
                         read("Neither buspirone nor amantadine was more effective than placebo in ameliorating "
                              "antidepressant-associated sexual dysfunction."))

    def test_comparator_is_not_the_actor(self):
        self.assertEqual(set(), read("Sexual function improved more than with paroxetine in the placebo group."))

    def test_favourable_comparison_is_not_harm(self):
        self.assertEqual(set(), read("Bupropion and nefazodone were associated with the lowest risk for sexual dysfunction."))

    def test_persistence_after_stopping(self):
        self.assertIn(("drug:sertraline", "persists_after", "out:sensation"),
                      read("A man experienced genital anaesthesia during sertraline treatment and continued to be "
                           "symptomatic despite medication discontinuation 6 years previously."))

    def test_disputed_persistence_is_skipped(self):
        self.assertEqual(set(), read("To date, there have been no published reports of sexual side-effects "
                                     "persisting beyond SSRI discontinuation."))

    def test_aims_and_questions_are_skipped(self):
        self.assertEqual(set(), read("We investigated whether bupropion improved sexual function in these patients."))
        self.assertEqual(set(), read("Does bupropion really improve sexual function in these patients?"))

    def test_hedging_is_flagged(self):
        claims = read_sentence("Maca root may alleviate SSRI-induced sexual dysfunction.", VOCAB)
        self.assertTrue(claims and claims[0]["hedged"])

    def test_spans_point_at_the_words(self):
        s = "Risperidone was significantly associated with elevated prolactin levels."
        c = read_sentence(s, VOCAB)[0]
        self.assertEqual("Risperidone", s[c["spans"][0][0]:c["spans"][0][1]])
        self.assertTrue(s[c["spans"][1][0]:c["spans"][1][1]].startswith("prolactin"))

    def test_structured_abstract_sections(self):
        parts = split_sentences("OBJECTIVE: To test a drug in patients fully. RESULTS: The drug improved things a lot here.")
        self.assertEqual(["OBJECTIVE", "RESULTS"], [p[0] for p in parts])


class Audit(unittest.TestCase):
    PAPER = {"id": "PMID:1", "title": "Persistent sexual dysfunction after SSRIs",
             "abstract": "Sexual side effects can persist.  After stopping."}

    def test_title_and_text_matching(self):
        self.assertGreater(title_overlap("Post-SSRI sexual dysfunction: a review", "Post-SSRI Sexual Dysfunction: A Review."), 0.99)
        self.assertLess(title_overlap("Buspirone for sexual dysfunction", "Cisplatin regimens in lung cancer"), 0.2)
        self.assertTrue(same_text("Sexual side-effects  persist.", "sexual side effects persist"))
        self.assertFalse(same_text("Sexual side effects persist.", "An unrelated abstract about oncology."))

    def test_fabricated_and_mismatched_citations_are_rejected(self):
        self.assertEqual("not_found", judge(self.PAPER, None))
        self.assertEqual("title_mismatch", judge(self.PAPER, {"title": "Cisplatin in lung cancer", "abstract": "x"}))
        self.assertEqual("title_only", judge(self.PAPER, {"title": self.PAPER["title"], "abstract": "Other text."}))
        self.assertEqual("verified", judge(self.PAPER, {"title": self.PAPER["title"], "abstract": self.PAPER["abstract"]}))

    def test_edited_abstract_loses_its_audit(self):
        ledger = {"PMID:1": {"status": "verified", "key": abstract_key(self.PAPER["abstract"])}}
        self.assertTrue(audited_ok(self.PAPER, ledger))
        self.assertFalse(audited_ok({**self.PAPER, "abstract": "An invented sentence."}, ledger))

    def test_pubmed_xml(self):
        xml = (b"<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>7</PMID><Article><ArticleTitle>A <i>B</i>"
               b"</ArticleTitle><Abstract><AbstractText Label='RESULTS'>Good.</AbstractText></Abstract></Article>"
               b"</MedlineCitation></PubmedArticle></PubmedArticleSet>")
        rec = parse_pubmed_records(xml.decode())[0]
        self.assertEqual(("PMID:7", "A B", "RESULTS: Good."), (rec["id"], rec["title"], rec["abstract"]))


class Published(unittest.TestCase):
    """The committed graph must satisfy every guarantee the page states."""

    def test_integrity(self):
        self.assertEqual([], check.run())

    def test_build_is_reproducible(self):
        before = graph.GRAPH_PATH.read_text(encoding="utf-8")
        graph.build()
        self.assertEqual(before, graph.GRAPH_PATH.read_text(encoding="utf-8"))
        self.assertFalse(site.render(), "docs/index.html is out of date; run `python -m pssd.graph update --offline`")

    def test_reader_accuracy_on_hand_check(self):
        ledger = graph.load_graph()["ledger"]
        self.assertGreaterEqual(ledger["gold_checked"], 50)
        self.assertGreaterEqual(ledger["gold_correct"] / ledger["gold_checked"], 0.9)

    def test_known_wrong_labels_are_not_published(self):
        gold = graph.read_gold()
        published = {s["id"] for s in graph.load_graph()["statements"]}
        self.assertFalse({i for i, ok in gold.items() if not ok} & published)

    def test_mcp_round_trip(self):
        g = graph.load_graph()
        tools = handle(g, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]
        self.assertEqual({"find", "evidence", "summary", "disagreements"}, {t["name"] for t in tools})
        hit = search(g, "bupropion")[0]["id"]
        reply = handle(g, {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                           "params": {"name": "evidence", "arguments": {"id": hit}}})
        self.assertTrue(json.loads(reply["result"]["content"][0]["text"])["statements"])
        bad = handle(g, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                         "params": {"name": "evidence", "arguments": {"id": "drug:nope"}}})
        self.assertTrue(bad["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
