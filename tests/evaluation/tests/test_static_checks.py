"""Tests for deterministic repository static checks."""
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = EVAL_ROOT.parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from static_checks import run_static_checks  # noqa: E402


class StaticCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_static_checks(EVAL_ROOT, REPO_ROOT)

    def test_static_evaluation_passes_with_only_known_baseline_gaps(self):
        static = self.result["static"]
        summary = static["summary"]
        self.assertEqual(static["status"], "pass")
        self.assertEqual(summary["unexpected_failures"], [])
        self.assertEqual(
            set(summary["accepted_baseline_gaps"]),
            {
                "blueprint.mobile_ios",
                "blueprint.mobile_android",
                "blueprint.shared_postgres_migration",
                "skills.migration_kits",
            },
        )
        failed = {check["id"] for check in static["checks"] if check["status"] == "fail"}
        self.assertEqual(failed, set(summary["accepted_baseline_gaps"]))
        for check in static["checks"]:
            if check["id"] in summary["accepted_baseline_gaps"]:
                self.assertTrue(check["baseline_gap"])
            else:
                self.assertNotEqual(check["status"], "fail", check["id"])

    def test_required_check_categories_are_present(self):
        ids = {check["id"] for check in self.result["static"]["checks"]}
        for expected in (
            "eval.layout", "eval.rubric", "eval.thresholds", "eval.cases", "eval.scenarios",
            "eval.docs", "eval.unit_tests", "eval.fixtures", "fixtures.migration_baseline",
            "skills.integrity", "make.targets", "blueprint.web_cloudflare", "blueprint.web_rust",
            "blueprint.reference_artifact_quality", "blueprint.boundaries",
            "blueprint.database_boundaries", "repository.secrets",
        ):
            self.assertIn(expected, ids)

    def test_static_does_not_report_live_scores(self):
        live = self.result["live"]
        self.assertEqual(live["status"], "not_run")
        self.assertNotIn("cases", live)


if __name__ == "__main__":
    unittest.main()
