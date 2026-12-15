"""Self-extending analyses (pssd.discover): rules, generated registry, optional AI step. Offline."""

import copy
import json
import os
import shlex
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pssd import analyses
from pssd import discover as dc
from pssd.discover import llm
from pssd.loop import agenda as ag
from pssd.loop import state as st
from pssd.loop.diff import diff
from pssd.loop.report import render
from pssd.vocab import load as load_vocab

VOCAB = load_vocab().drugs
PAPERS = [{"id": "PMID:9", "title": "Genital anaesthesia after vilazodone", "abstract": "A case.", "scope": "core",
           "date": "2026-12-01"}]


def fake_fetch(params):
    if params["count"] == "patient.drug.openfda.generic_name.exact":
        return {"results": [
            {"term": "SERTRALINE HYDROCHLORIDE", "count": 900},       # already in the FAERS grid
            {"term": "VILAZODONE HYDROCHLORIDE", "count": 40},        # new, and named in a paper
            {"term": "LEVOMILNACIPRAN", "count": 60},                 # new
            {"term": "AMLODIPINE AND BENAZEPRIL", "count": 30},       # combination: ignored
            {"term": "RAREDRUG", "count": 2},                         # too few reports
        ]}
    return {"results": [
        {"term": "GENITAL HYPOAESTHESIA", "count": 500},              # the seed itself
        {"term": "ANORGASMIA", "count": 80},                          # new term
        {"term": "PENILE SIZE REDUCED", "count": 12},                 # new term
        {"term": "DRUG INEFFECTIVE", "count": 300},                   # not a PSSD word
        {"term": "EMOTIONAL POVERTY", "count": 50},                   # already an endpoint
    ]}


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.gen, self.cand = self.tmp / "generated.toml", self.tmp / "candidates.json"

    def test_normalise(self):
        self.assertEqual(dc.normalise_drug("SERTRALINE HYDROCHLORIDE"), "sertraline")
        self.assertEqual(dc.normalise_drug("Venlafaxine Extended-Release"), "venlafaxine")
        self.assertIsNone(dc.normalise_drug("AMLODIPINE AND BENAZEPRIL"))

    def test_candidates_skip_covered_and_rank_by_evidence(self):
        cands = dc.find_candidates(fake_fetch, VOCAB, [], PAPERS)
        drugs = [c["value"] for c in cands if c["template"] == "faers_drug_screen"]
        terms = [c["value"] for c in cands if c["template"] == "faers_term_screen"]
        self.assertEqual(drugs, ["vilazodone", "levomilnacipran"])  # 40 reports x2 for the paper beats 60
        self.assertEqual(terms, ["ANORGASMIA", "PENILE SIZE REDUCED"])
        self.assertIn("named in 1 ingested paper", cands[0]["why"])

    def test_run_declares_analyses_that_the_registry_accepts(self):
        res = dc.run(fake_fetch, VOCAB, PAPERS, "2026-12-21", max_new=3, generated_path=self.gen,
                     candidates_path=self.cand)
        ids = [e["id"] for e in res["added"]]
        self.assertEqual(ids, ["auto_drug_vilazodone", "auto_term_anorgasmia", "auto_drug_levomilnacipran"])
        reg = analyses.load(generated=self.gen)
        self.assertEqual(reg.check(), [])
        a = reg.get("auto_term_anorgasmia")
        self.assertEqual((a.cadence, a.origin, a.template), ("auto", "rule", "faers_term_screen"))
        self.assertEqual(json.loads(self.cand.read_text())["added"], ids)
        # Next week the same leads are covered, so only the leftover is added.
        res2 = dc.run(fake_fetch, VOCAB, PAPERS, "2026-12-28", generated_path=self.gen, candidates_path=self.cand)
        self.assertEqual([e["id"] for e in res2["added"]], ["auto_term_penile_size_reduced"])

    def test_multiword_values_survive_the_command_line(self):
        e = dc.make_entry("faers_term_screen", "PEYRONIE'S DISEASE", "rule", "x", "2026-12-21")
        self.assertEqual(shlex.split(e["run"])[-1], "PEYRONIE'S DISEASE")
        self.assertEqual(e["outputs"][0], "research/auto/faers_term_peyronie_s_disease.json")


class LoopTests(unittest.TestCase):
    def test_signal_in_an_auto_screen_raises_a_review_item_and_is_reported(self):
        base = st.collect(offline=True)
        old = copy.deepcopy(base)
        old["auto"] = {}
        new = copy.deepcopy(base)
        new["auto"] = {"auto_drug_vilazodone": {
            "title": "Auto-screen: vilazodone", "origin": "rule", "added": "2026-12-21", "why": "40 reports",
            "ran": "2026-12-21", "signals": ["vilazodone|GENITAL NUMBNESS (composite)"],
            "report": "research/auto/faers_drug_vilazodone.md"}}
        d = diff(old, new)
        self.assertEqual(d["auto_added"], ["auto_drug_vilazodone"])
        items = ag.raise_items(new, d, "2026-12-21")
        review = [i for i in items if i["id"].startswith("review:auto_drug_vilazodone")]
        self.assertEqual(len(review), 1)
        self.assertEqual(review[0]["priority"], "high")
        text = render("2026-W52", d, new, {}, {"opened": [], "closed": []})
        self.assertIn("### Self-generated analyses", text)
        self.assertIn("unreviewed", text)


class LlmTests(unittest.TestCase):
    def test_skipped_without_a_key(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIn("skipped", llm.run(VOCAB, PAPERS))

    def test_validation(self):
        ok = {"template": "faers_drug_screen", "value": "vilazodone", "cites": ["PMID:9"]}
        self.assertIsNone(llm.validate(ok, VOCAB, PAPERS, []))
        self.assertIn("unknown template", llm.validate({**ok, "template": "run_shell"}, VOCAB, PAPERS, []))
        self.assertIn("already covered", llm.validate({**ok, "value": "sertraline"}, VOCAB, PAPERS, []))
        self.assertIn("citations", llm.validate({**ok, "cites": ["PMID:1"]}, VOCAB, PAPERS, []))
        self.assertIn("citations", llm.validate({**ok, "cites": []}, VOCAB, PAPERS, []))
        self.assertIn("not a sexual", llm.validate({"template": "faers_term_screen", "value": "HEADACHE",
                                                    "cites": ["PMID:9"]}, VOCAB, PAPERS, []))

    def test_accepted_proposal_is_declared(self):
        tmp = Path(tempfile.mkdtemp()) / "generated.toml"
        reply = '{"template": "faers_drug_screen", "value": "Vilazodone", "why": "Case report.", "cites": ["PMID:9"]}'
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}, clear=True), \
                mock.patch.object(llm, "ask", return_value=("model-x", reply)), \
                mock.patch.object(llm, "load_generated", return_value=[]), \
                mock.patch.object(llm, "save_generated") as save:
            res = llm.run(VOCAB, PAPERS, "2026-12-21")
        self.assertEqual(res["added"]["id"], "auto_drug_vilazodone")
        self.assertEqual(res["added"]["origin"], "ai:model-x")
        save.assert_called_once()
        del tmp


if __name__ == "__main__":
    unittest.main()
