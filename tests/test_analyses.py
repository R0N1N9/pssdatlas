"""Registered analyses: registry validity, dependency order, staleness rules. Offline."""

import datetime as dt
import tempfile
import unittest
from pathlib import Path

from pssd import analyses as A

REG = A.load()


class RegistryTests(unittest.TestCase):
    def test_registry_is_valid(self):
        self.assertEqual(REG.check(), [])

    def test_upstream_runs_first(self):
        order = [a.id for a in REG.order()]
        self.assertLess(order.index("faers_publication"), order.index("faers_bayesian"))
        self.assertLess(order.index("sim_bundle"), order.index("sim_snapshot"))
        self.assertEqual([a.id for a in REG.order(["sim_snapshot", "faers_sensitivity"])],
                         ["faers_sensitivity", "sim_snapshot"])

    def test_every_research_script_is_registered(self):
        root = A.REPO_ROOT
        scripts = {p.relative_to(root).as_posix() for p in (root / "research").glob("*.py")}
        registered = {a.run.split()[1] for a in REG.analyses if a.run.split()[1].endswith(".py")}
        # alphagenome_score.py is a helper imported by alphagenome_followup.py
        self.assertEqual(scripts - registered, {"research/alphagenome_score.py"})


class ManifestTests(unittest.TestCase):
    def test_committed_outputs_match_the_manifest(self):
        """Results are changed by running them, not by hand (or re-baseline them)."""
        manifest = A.load_manifest()
        for a in REG.analyses:
            self.assertIn(a.id, manifest, f"{a.id} is not in the manifest; run `python -m pssd.analyses --offline baseline {a.id}`")
            self.assertEqual(A.fingerprint(a.outputs), manifest[a.id]["outputs"], f"{a.id} outputs changed outside the runner")


class StalenessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "in.txt").write_text("v1")
        (self.root / "out.txt").write_text("o")
        self.reg = A.Registry([
            A.Analysis("up", "Up", "python up.py", inputs=["in.txt"], sources=["fda"], outputs=["out.txt"]),
            A.Analysis("down", "Down", "python down.py", inputs=["out.txt"], after=["up"]),
        ], {"fda": {"version": "openfda_last_updated"}})
        self.v = {"fda": "2026-10-01"}
        self.m: dict = {}
        A.record(self.m, self.reg.get("up"), self.v, "2026-12-01T00:00:00+00:00", self.root)
        A.record(self.m, self.reg.get("down"), self.v, "2026-12-01T00:00:01+00:00", self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def st(self, versions=None):
        return A.status(self.reg, self.m, versions or self.v, self.root)

    def test_fresh(self):
        self.assertEqual(self.st(), {"up": [], "down": []})

    def test_input_change_propagates_downstream(self):
        (self.root / "in.txt").write_text("v2")
        s = self.st()
        self.assertEqual(s["up"], ["input changed: in.txt"])
        self.assertEqual(s["down"], ["upstream up is newer"])

    def test_new_source_version(self):
        self.assertEqual(self.st({"fda": "2027-01-01"})["up"], ["new fda data (2026-10-01 -> 2027-01-01)"])

    def test_unknown_source_version_is_not_stale_and_is_adopted(self):
        self.assertEqual(self.st({"fda": None})["up"], [])
        self.m["up"]["sources"]["fda"] = None
        self.assertTrue(A.adopt_versions(self.m, {"fda": "2027-01-01"}))
        self.assertEqual(self.m["up"]["sources"]["fda"], "2027-01-01")

    def test_never_run(self):
        del self.m["down"]
        self.assertEqual(self.st()["down"], ["never run"])

    def test_calendar_sources(self):
        reg = A.Registry([], {"ct": {"version": "week"}, "pm": {"version": "month"}})
        v = A.source_versions(reg, dt.date(2026, 12, 14), offline=True)
        self.assertEqual(v, {"ct": "2026-W51", "pm": "2026-12"})


if __name__ == "__main__":
    unittest.main()
