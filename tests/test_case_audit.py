"""Case-report audit of open review items. Offline: openFDA is faked."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "templates"))

import faers_case_audit as ca  # noqa: E402


def report(qual="5", co=None, role="1"):
    drugs = [{"openfda": {"generic_name": ["ARIPIPRAZOLE"]}, "drugcharacterization": role,
              "drugindication": "Depression"}]
    if co:
        drugs.append({"openfda": {"generic_name": [co]}, "drugcharacterization": "2"})
    return {"receivedate": "20200301", "primarysource": {"qualification": qual},
            "patient": {"patientsex": "1", "drug": drugs,
                        "reaction": [{"reactionmeddrapt": "Loss of libido"}, {"reactionmeddrapt": "Fatigue"}]}}


class Fake:
    def __init__(self, reports, total=None, fail=""):
        self.reports, self.total, self.fail, self.searches = reports, total, fail, []

    def get(self, url, params, ok_statuses=()):
        self.searches.append(params["search"])
        if self.fail and self.fail in params["search"]:
            raise RuntimeError("boom")
        page = self.reports[params["skip"]:params["skip"] + params["limit"]]
        if not self.reports:
            return json.dumps({"error": {"code": "NOT_FOUND"}})
        return json.dumps({"meta": {"results": {"total": self.total or len(self.reports)}}, "results": page})


AGENDA = {
    "review:auto_term_loss_of_libido:aripiprazole|LOSS OF LIBIDO": {"status": "open"},
    "review:auto_drug_gabapentin:gabapentin|GENITAL NUMBNESS (composite)": {"status": "open"},
    "review:auto_drug_oxycodone:oxycodone|SEXUAL DYSFUNCTION": {"status": "closed"},
    "sim-faers-check": {"status": "open"},
}


class CaseAuditTests(unittest.TestCase):
    def test_only_open_review_items(self):
        self.assertEqual([(d, e) for _, d, e in ca.open_signals(AGENDA)],
                         [("gabapentin", "GENITAL NUMBNESS (composite)"), ("aripiprazole", "LOSS OF LIBIDO")])

    def test_composite_endpoint_expands_to_its_terms(self):
        self.assertEqual(ca.terms_for("GENITAL NUMBNESS (composite)"),
                         ["GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA"])
        self.assertEqual(ca.terms_for("LOSS OF LIBIDO"), ["LOSS OF LIBIDO"])

    def test_summary_counts(self):
        s = ca.summarise("aripiprazole", ["LOSS OF LIBIDO"], [report("4"), report("5", co="LITHIUM", role="2")])
        self.assertEqual((s["reports_read"], s["primary_suspect"], s["only_drug"]), (2, 1, 1))
        self.assertEqual(s["reporter"], [["consumer", 1], ["lawyer", 1]])
        self.assertEqual(s["indications"], [["DEPRESSION", 2]])
        self.assertEqual(s["co_drugs"], [["lithium", 1]])
        self.assertEqual(s["co_reactions"], [["FATIGUE", 2]])

    def test_paging_stops_at_the_cap(self):
        total, reports = ca.fetch_reports(Fake([report()] * 2500), "x", cap=1500)
        self.assertEqual((total, len(reports)), (2500, 1500))
        self.assertEqual(ca.fetch_reports(Fake([]), "x"), (0, []))

    def test_run_keeps_going_after_a_failure_and_stores_no_report_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            fake = Fake([report()], fail="gabapentin")
            self.assertEqual(ca.run(fake, AGENDA, out, "2026-12-31"), (1, 1))
            data = json.loads((out / "case_audit.json").read_text())
            self.assertEqual(list(data["signals"]), ["aripiprazole|LOSS OF LIBIDO"])
            self.assertNotIn("patient", json.dumps(data))
            self.assertIn("aripiprazole / loss of libido", (out / "case_audit.md").read_text())
            # The same excluded-drug universe as the screens.
            self.assertTrue(all("NOT (" in s for s in fake.searches))


if __name__ == "__main__":
    unittest.main()
