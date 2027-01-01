"""Weekly research loop: diff rules, agenda lifecycle and report. Offline."""

import copy
import unittest

from pssd.loop import agenda as ag
from pssd.loop import state as st
from pssd.loop.diff import changed, diff
from pssd.loop.report import render

BASE = st.collect(offline=True)


def week_later(mutate):
    new = copy.deepcopy(BASE)
    mutate(new)
    return new


class DiffTests(unittest.TestCase):
    def test_first_run_is_a_baseline(self):
        d = diff({}, BASE)
        self.assertTrue(d["baseline"])
        self.assertIn("Baseline", render("2026-W51", d, BASE, {}, {"opened": [], "closed": []}))

    def test_no_change(self):
        d = diff(BASE, copy.deepcopy(BASE))
        self.assertFalse(changed(d))

    def test_new_human_paper_raises_a_reading_item(self):
        def m(s):
            s["papers"]["PMID:1"] = {"title": "Persistent genital numbness after sertraline: a cohort", "scope": "core",
                                     "design": "observational", "hypotheses": ["neuropathy"], "drugs": ["sertraline"],
                                     "interventions": [], "year": 2026, "url": "https://pubmed.ncbi.nlm.nih.gov/1/"}
        new = week_later(m)
        d = diff(BASE, new)
        self.assertEqual(d["papers_added"], ["PMID:1"])
        items = ag.raise_items(new, d, "2026-12-21")
        self.assertIn("read:PMID:1", {i["id"] for i in items})
        text = render("2026-W52", d, new, {}, {"opened": [], "closed": []})
        self.assertIn("1 new paper", text)
        self.assertIn("Persistent genital numbness after sertraline", text)

    def test_signal_crossing_zero_is_reported(self):
        key = next(k for k, v in BASE["faers_ic"].items() if v["signal"])
        new = week_later(lambda s: s["faers_ic"][key].update(signal=False, ic025=-0.1))
        d = diff(BASE, new)
        self.assertEqual([f[0] for f in d["ic_flips"]], [key])
        self.assertIn("disappeared", render("2026-W52", d, new, {}, {"opened": [], "closed": []}))

    def test_trial_results_posted(self):
        tid = next(iter(BASE["trials"]))
        new = week_later(lambda s: s["trials"][tid].update(has_results=True))
        d = diff(BASE, new)
        self.assertEqual(d["trials_results"], [tid])
        self.assertIn(f"results:{tid}", {i["id"] for i in ag.raise_items(new, d, "2026-12-21")})


class AgendaTests(unittest.TestCase):
    def test_condition_items_close_themselves_and_event_items_do_not(self):
        agenda: dict = {}
        items = [{"id": "e", "title": "E", "why": "", "priority": "high", "kind": "event"},
                 {"id": "c", "title": "C", "why": "", "priority": "low", "kind": "condition"}]
        self.assertEqual(ag.update(agenda, items, "2026-12-14")["opened"], ["e", "c"])
        change = ag.update(agenda, [], "2026-12-21")
        self.assertEqual(change["closed"], ["c"])
        self.assertEqual(agenda["e"]["status"], "open")
        ag.close(agenda, "e", "2026-12-21")
        self.assertEqual(ag.ranked(agenda), [])

    def test_a_reviewed_item_stays_closed_when_its_signal_is_raised_again(self):
        agenda: dict = {}
        item = {"id": "review:a:d|E", "title": "R", "why": "", "priority": "high", "kind": "event"}
        ag.update(agenda, [item], "2026-12-21")
        ag.close(agenda, item["id"], "2027-01-01", "reviewed, not promoted")
        self.assertEqual(ag.update(agenda, [item], "2027-01-04")["opened"], [])
        self.assertEqual(ag.ranked(agenda), [])

    def test_ranked_by_priority(self):
        agenda: dict = {}
        ag.update(agenda, [{"id": "l", "title": "L", "why": "", "priority": "low", "kind": "event"},
                           {"id": "h", "title": "H", "why": "", "priority": "high", "kind": "event"}], "2026-12-14")
        self.assertEqual([i["id"] for i in ag.ranked(agenda)], ["h", "l"])

    def test_committed_state_is_consistent(self):
        self.assertTrue(st.load(), "run `python -m pssd.loop --offline run` to create data/loop/state.json")


if __name__ == "__main__":
    unittest.main()
