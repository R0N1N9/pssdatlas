"""Comparator floor for the erectile dysfunction auto screen. Offline."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))

import faers_ed_calibration as cal  # noqa: E402
from pssd import analyses  # noqa: E402


def row(drug, ic025, ic975):
    return {"drug": drug, "a": 10, "ic": ic025, "ic025": ic025, "ic975": ic975}


class CalibrationTest(unittest.TestCase):
    def test_runs_after_the_screen_it_reads(self):
        ids = [a.id for a in analyses.load().order()]
        screen = "auto_term_erectile_dysfunction"
        if screen in ids:
            self.assertLess(ids.index(screen), ids.index("faers_ed_calibration"))

    def test_verdicts(self):
        rows = [row("atorvastatin", 1.6, 1.9), row("omeprazole", 0.6, 0.85),
                row("high", 2.0, 2.3), row("mid", 1.0, 1.5), row("low", 0.5, 2.5), row("none", None, None)]
        got = cal.calibrate(rows)
        self.assertEqual(got["floor_all"], {"drug": "atorvastatin", "ic975": 1.9})
        self.assertEqual(got["floor_without_confounded"], {"drug": "omeprazole", "ic975": 0.85})
        self.assertEqual({r["drug"]: r["verdict"] for r in got["rows"]},
                         {"high": "above", "mid": "depends", "low": "within", "none": "within"})

    def test_no_comparators_is_an_error(self):
        with self.assertRaises(ValueError):
            cal.calibrate([row("risperidone", 1.0, 2.0)])

    def test_committed_output_matches_committed_counts(self):
        screen = json.loads(cal.SOURCE.read_text(encoding="utf-8"))
        saved = json.loads((cal.RESEARCH / "faers_ed_calibration.json").read_text(encoding="utf-8"))
        if saved["date"] != screen["date"]:
            self.skipTest("the screen was re-run and the calibration has not caught up")
        self.assertEqual(saved, {"date": screen["date"], **cal.calibrate(screen["rows"])})


if __name__ == "__main__":
    unittest.main()
