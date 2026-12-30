"""Tests for baseline regression comparison."""
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from common import load_json  # noqa: E402
from regression import compare_live, compare_reports, compare_static  # noqa: E402

THRESHOLDS = load_json(EVAL_ROOT / "rubrics" / "thresholds.json")


def static_doc(checks):
    return {
        "status": "pass" if all(item["status"] == "pass" for item in checks) else "fail",
        "summary": {},
        "checks": checks,
    }


class RegressionTests(unittest.TestCase):
    def test_identical_static_results_have_no_regressions(self):
        baseline = static_doc([{"id": "a", "status": "pass"}, {"id": "b", "status": "fail"}])
        current = static_doc([{"id": "a", "status": "pass"}, {"id": "b", "status": "fail"}])
        result = compare_static(baseline, current, THRESHOLDS)
        self.assertEqual(result["status"], "compared")
        self.assertTrue(result["ok"])
        self.assertEqual(result["regressions"], [])
        self.assertEqual([item["id"] for item in result["unchanged_limitations"]], ["b"])

    def test_pass_to_fail_is_a_regression(self):
        result = compare_static(static_doc([{"id": "a", "status": "pass"}]), static_doc([{"id": "a", "status": "fail"}]), THRESHOLDS)
        self.assertEqual(result["status"], "regression")
        self.assertFalse(result["ok"])
        self.assertEqual([item["id"] for item in result["regressions"]], ["a"])

    def test_new_failing_check_is_a_regression(self):
        result = compare_static(
            static_doc([{"id": "a", "status": "pass"}]),
            static_doc([{"id": "a", "status": "pass"}, {"id": "new", "status": "fail"}]),
            THRESHOLDS,
        )
        self.assertEqual(result["status"], "regression")
        self.assertEqual([item["id"] for item in result["new_failures"]], ["new"])

    def test_failure_to_pass_is_an_improvement(self):
        result = compare_static(
            static_doc([{"id": "a", "status": "pass"}, {"id": "b", "status": "fail"}]),
            static_doc([{"id": "a", "status": "pass"}, {"id": "b", "status": "pass"}]),
            THRESHOLDS,
        )
        self.assertEqual(result["status"], "compared")
        self.assertEqual([item["id"] for item in result["improvements"]], ["b"])
        self.assertEqual(result["resolved_failures"], ["b"])

    def test_missing_live_rerun_is_not_a_pass_or_regression(self):
        baseline = {"status": "completed", "cases": [{"case_id": "EV-01", "pass_rate": 1.0}]}
        result = compare_live(baseline, {"status": "not_run", "cases": []}, THRESHOLDS)
        self.assertEqual(result["status"], "live_not_rerun")
        self.assertTrue(result["ok"])
        self.assertEqual(result["regressions"], [])
        report_cmp = compare_reports(
            {"static": static_doc([{"id": "a", "status": "pass"}]), "live": baseline},
            {"static": static_doc([{"id": "a", "status": "pass"}]), "live": {"status": "not_run", "cases": []}},
            THRESHOLDS,
        )
        self.assertEqual(report_cmp["status"], "compared_live_not_rerun")
        self.assertFalse(report_cmp["has_regressions"])

    def test_live_regressions_detected(self):
        baseline = {
            "status": "completed",
            "cases": [{
                "case_id": "EV-01", "pass_rate": 1.0, "average_weighted_score": 90.0,
                "critical_failure_rate": 0.0, "critical_failures": [],
            }],
        }
        current = {
            "status": "completed",
            "cases": [{
                "case_id": "EV-01", "pass_rate": 0.33, "average_weighted_score": 60.0,
                "critical_failure_rate": 0.67, "critical_failures": [{"type": "unsupported_technology"}],
            }],
        }
        result = compare_live(baseline, current, THRESHOLDS)
        self.assertEqual(result["status"], "regression")
        self.assertFalse(result["ok"])
        metrics = {item.get("metric") for item in result["regressions"]}
        self.assertIn("pass_rate", metrics)
        self.assertIn("average_weighted_score", metrics)
        self.assertIn("critical_failure_rate", metrics)
        self.assertTrue(any(item.get("critical_failure_types") for item in result["regressions"]))

    def test_first_live_run_is_marked(self):
        result = compare_live({"status": "not_run", "cases": []}, {"status": "completed", "cases": [{"case_id": "EV-01"}]}, THRESHOLDS)
        self.assertEqual(result["status"], "first_live_run")
        self.assertEqual(result["newly_run"], ["EV-01"])


if __name__ == "__main__":
    unittest.main()
