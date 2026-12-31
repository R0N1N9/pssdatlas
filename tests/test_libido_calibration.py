"""Comparator floors for the loss of libido auto screen. Offline."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))

import faers_libido_calibration as cal  # noqa: E402
from pssd import analyses  # noqa: E402


def row(drug, ic025, ic975):
    return {"drug": drug, "a": 10, "ic": ic025, "ic025": ic025, "ic975": ic975}


class CalibrationTest(unittest.TestCase):
    def test_runs_after_the_screen_it_reads(self):
        ids = [a.id for a in analyses.load().order()]
        screen = "auto_term_loss_of_libido"
        if screen in ids:
            self.assertLess(ids.index(screen), ids.index("faers_libido_calibration"))

    def test_verdicts(self):
        rows = [row("metformin", -0.5, 0.1), row("bupropion", 1.0, 1.8),
                row("aripiprazole", 2.2, 2.7), row("olanzapine", 0.7, 1.5),
                row("quetiapine", 0.1, 2.0), row("mirtazapine", None, None)]
        got = cal.calibrate(rows)
        self.assertEqual(got["floor_non_psych"], {"drug": "metformin", "ic975": 0.1})
        self.assertEqual(got["floor_psych"], {"drug": "bupropion", "ic975": 1.8})
        self.assertEqual({r["drug"]: r["verdict"] for r in got["rows"]},
                         {"aripiprazole": "both", "olanzapine": "non_psych",
                          "quetiapine": "within", "mirtazapine": "within"})

    def test_committed_output_matches_committed_counts(self):
        screen = json.loads(cal.SOURCE.read_text(encoding="utf-8"))
        saved = json.loads((cal.RESEARCH / "faers_libido_calibration.json").read_text(encoding="utf-8"))
        if saved["date"] != screen["date"]:
            self.skipTest("the screen was re-run and the calibration has not caught up")
        self.assertEqual(saved, {"date": screen["date"], **cal.calibrate(screen["rows"])})


if __name__ == "__main__":
    unittest.main()
