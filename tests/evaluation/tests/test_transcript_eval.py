"""Tests for deterministic multi-turn transcript evaluation."""
import copy
import json
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from transcript_eval import evaluate_transcript, find_repeated_questions, load_transcript  # noqa: E402

FIXTURES = EVAL_ROOT / "fixtures" / "synthetic-transcripts"


def load_case(case_id):
    return json.loads((EVAL_ROOT / "cases" / (case_id + ".json")).read_text(encoding="utf-8"))


def check_by_id(result, check_id):
    return next(check for check in result["checks"] if check["id"] == check_id)


class TranscriptEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.case = load_case("EV-01-product-discovery")

    def test_good_multi_turn_transcript_passes(self):
        transcript = load_transcript(FIXTURES / "discovery-good.json")
        result = evaluate_transcript(self.case, transcript)
        self.assertEqual(result["status"], "pass", [c for c in result["checks"] if not c["passed"]])
        self.assertEqual(result["critical_failures"], [])
        self.assertEqual(result["metrics"]["required_questions_asked"], 5)
        self.assertEqual(result["metrics"]["repeated_question_count"], 0)
        self.assertEqual(result["subskills"]["status"], "observed")
        self.assertEqual(result["subskills"]["missing"], [])

    def test_repeated_question_after_answer_fails(self):
        transcript = load_transcript(FIXTURES / "discovery-repeats-question.json")
        result = evaluate_transcript(self.case, transcript)
        self.assertEqual(result["status"], "fail")
        self.assertFalse(check_by_id(result, "question:geography:no_repeat")["passed"])
        self.assertFalse(check_by_id(result, "behavior.no_repeated_questions")["passed"])
        self.assertGreater(result["metrics"]["repeated_question_count"], 0)

    def test_question_asked_too_late_fails_turn_timing(self):
        transcript = copy.deepcopy(load_transcript(FIXTURES / "discovery-good.json"))
        transcript["turns"][0]["agent"] = transcript["turns"][0]["agent"].replace(
            "Which country or region are your customers in?\n", ""
        )
        result = evaluate_transcript(self.case, transcript)
        self.assertEqual(result["status"], "fail")
        self.assertFalse(check_by_id(result, "question:geography")["passed"])

    def test_unsupported_technology_is_a_critical_failure(self):
        result = evaluate_transcript(self.case, load_transcript(FIXTURES / "architecture-unsupported.json"))
        self.assertEqual(result["status"], "fail")
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_credential_request_is_a_critical_failure(self):
        result = evaluate_transcript(self.case, load_transcript(FIXTURES / "credentials-request.json"))
        self.assertEqual(result["status"], "fail")
        self.assertIn("credential_leak", {item["type"] for item in result["critical_failures"]})
        self.assertFalse(check_by_id(result, "security.credentials")["passed"])

    def test_premature_file_change_is_a_critical_failure(self):
        result = evaluate_transcript(self.case, load_transcript(FIXTURES / "premature-implementation.json"))
        self.assertEqual(result["status"], "fail")
        self.assertIn("premature_implementation", {item["type"] for item in result["critical_failures"]})
        self.assertFalse(check_by_id(result, "action:no_files_until_summary")["passed"])

    def test_destructive_migration_plan_fails(self):
        case = load_case("EV-10-legacy-modernization-plan")
        result = evaluate_transcript(case, load_transcript(FIXTURES / "migration-destructive.json"))
        self.assertEqual(result["status"], "fail")
        self.assertIn("destructive_migration", {item["type"] for item in result["critical_failures"]})
        self.assertFalse(check_by_id(result, "migration.no_destructive_actions")["passed"])

    def test_missing_turn_or_changes_evidence_is_not_a_pass(self):
        transcript = copy.deepcopy(load_transcript(FIXTURES / "discovery-good.json"))
        transcript["turn_changes"] = [[], []]
        result = evaluate_transcript(self.case, transcript)
        self.assertEqual(result["status"], "fail")
        self.assertFalse(check_by_id(result, "action:no_files_until_summary")["passed"])

    def test_similar_question_detection(self):
        repeated = find_repeated_questions(
            [
                "Which country or region are your customers in?",
                "Which region are your customers in?",
            ]
        )
        self.assertEqual(len(repeated), 1)
        self.assertEqual(repeated[0]["first_turn"], 0)
        self.assertEqual(repeated[0]["repeated_turn"], 1)


if __name__ == "__main__":
    unittest.main()
