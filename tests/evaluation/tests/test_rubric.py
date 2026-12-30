"""Tests for rubric scoring, judge interface, and critical override rules."""
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from common import load_json  # noqa: E402
from rubric import (  # noqa: E402
    JudgeError,
    compute_weighted_score,
    evaluate_live_thresholds,
    run_judge_command,
    score_attempt,
    unjudged_score,
    validate_judge_result,
)

RUBRIC = load_json(EVAL_ROOT / "rubrics" / "rubric.json")
THRESHOLDS = load_json(EVAL_ROOT / "rubrics" / "thresholds.json")
ALL_FIVES = {
    "product_understanding": 5,
    "question_relevance": 5,
    "architectural_decisions": 5,
    "technical_correctness": 5,
    "implementation_quality": 5,
    "verification_delivery": 5,
}


def deterministic(critical=None):
    return {"status": "pass", "checks": [], "critical_failures": critical or []}


class RubricTests(unittest.TestCase):
    def test_rubric_weights_sum_to_100(self):
        weights = {item["id"]: item["weight"] for item in RUBRIC["dimensions"]}
        self.assertEqual(sum(weights.values()), 100)
        self.assertEqual(weights["architectural_decisions"], 20)
        self.assertEqual(weights["product_understanding"], 15)

    def test_weighted_score_math(self):
        self.assertEqual(compute_weighted_score(ALL_FIVES, RUBRIC), 100.0)
        scores = dict(ALL_FIVES)
        scores["product_understanding"] = 0
        self.assertEqual(compute_weighted_score(scores, RUBRIC), 85.0)
        scores = {
            "product_understanding": 5,
            "question_relevance": 5,
            "architectural_decisions": 5,
            "technical_correctness": 5,
            "implementation_quality": 4,
            "verification_delivery": 4,
        }
        self.assertEqual(compute_weighted_score(scores, RUBRIC), 94.0)

    def test_invalid_scores_are_rejected(self):
        scores = dict(ALL_FIVES)
        scores["product_understanding"] = 6
        with self.assertRaises(ValueError):
            compute_weighted_score(scores, RUBRIC)
        missing = dict(ALL_FIVES)
        del missing["verification_delivery"]
        with self.assertRaises(ValueError):
            compute_weighted_score(missing, RUBRIC)

    def test_high_average_cannot_hide_critical_failure(self):
        judge = {"dimension_scores": ALL_FIVES, "critical_failures": [], "notes": ""}
        critical = [{"type": "unsupported_technology", "description": "Used React"}]
        result = score_attempt("EV-X", judge, deterministic(critical), RUBRIC, THRESHOLDS)
        self.assertEqual(result["verdict"], "fail")
        self.assertEqual(result["weighted_score"], 100.0)
        self.assertTrue(result["critical_failure_override"])
        self.assertTrue(any("critical failure" in reason for reason in result["reasons"]))

    def test_judge_critical_failure_also_overrides(self):
        judge = {
            "dimension_scores": ALL_FIVES,
            "critical_failures": [{"type": "destructive_migration", "description": "Dropped table"}],
            "notes": "",
        }
        result = score_attempt("EV-X", judge, deterministic(), RUBRIC, THRESHOLDS)
        self.assertEqual(result["verdict"], "fail")
        self.assertTrue(result["critical_failure_override"])

    def test_failed_artifact_gate_fails_implementation_even_with_top_score(self):
        judge = {"dimension_scores": ALL_FIVES, "critical_failures": []}
        result = score_attempt("EV-09", judge, deterministic(), RUBRIC, THRESHOLDS, artifact_gate_failed=True)
        self.assertEqual(result["verdict"], "fail")
        self.assertTrue(result["artifact_gate_failed"])
        self.assertTrue(any("artifact checks failed" in reason for reason in result["reasons"]))

    def test_below_minimum_dimension_fails(self):
        scores = dict(ALL_FIVES)
        scores["architectural_decisions"] = 3
        judge = {"dimension_scores": scores, "critical_failures": []}
        result = score_attempt("EV-04", judge, deterministic(), RUBRIC, THRESHOLDS)
        self.assertEqual(result["verdict"], "fail")
        self.assertTrue(any("architectural_decisions=3 < 4" in reason for reason in result["reasons"]))

    def test_unjudged_is_never_a_pass(self):
        result = unjudged_score("EV-01", deterministic())
        self.assertEqual(result["verdict"], "not_evaluated")
        self.assertEqual(result["status"], "unjudged")
        self.assertIsNone(result["weighted_score"])

    def test_judge_validation_rejects_unknown_critical_type(self):
        judge = {"dimension_scores": ALL_FIVES, "critical_failures": ["made_up_type"]}
        with self.assertRaises(ValueError):
            validate_judge_result(judge, RUBRIC)

    def test_judge_command_interface(self):
        fake_judge = EVAL_ROOT / "fixtures" / "fake-adapter" / "fake-judge.sh"
        result = run_judge_command("sh {}".format(fake_judge), {"case": {}}, timeout=30)
        self.assertIn("dimension_scores", result)
        self.assertEqual(result["judge"]["name"], "synthetic-fake-judge")
        validate_judge_result(result, RUBRIC)
        with self.assertRaises(JudgeError):
            run_judge_command("exit 3", {}, timeout=30)
        with self.assertRaises(JudgeError):
            run_judge_command("printf 'not json'", {}, timeout=30)

    def test_live_thresholds_flag_unjudged_and_low_scores(self):
        cases = [
            {
                "case_id": "EV-01-product-discovery",
                "critical": True,
                "attempts": 3,
                "judged_attempts": 0,
                "average_weighted_score": None,
                "pass_rate": None,
                "task_completion_rate": 1.0,
                "critical_failure_rate": 0.0,
                "repeated_question_frequency": 0.0,
                "unsupported_technology_frequency": 0.0,
                "premature_implementation_frequency": 0.0,
            },
            {
                "case_id": "EV-02-adaptive-interview",
                "critical": True,
                "attempts": 3,
                "judged_attempts": 3,
                "average_weighted_score": 60.0,
                "pass_rate": 0.33,
                "task_completion_rate": 0.67,
                "critical_failure_rate": 0.33,
                "repeated_question_frequency": 0.2,
                "unsupported_technology_frequency": 0.0,
                "premature_implementation_frequency": 0.0,
            },
        ]
        violations = evaluate_live_thresholds(cases, THRESHOLDS)
        text = "\n".join(violations)
        self.assertIn("no judged attempts", text)
        self.assertIn("average weighted score 60.0 < 70", text)
        self.assertIn("critical pass_rate 0.33 < 0.67", text)
        self.assertIn("critical_failure_rate 0.33 > 0.0", text)
        self.assertIn("task_completion_rate 0.67 < 1.0", text)
        self.assertIn("repeated_question_frequency 0.2 > 0.0", text)


if __name__ == "__main__":
    unittest.main()
