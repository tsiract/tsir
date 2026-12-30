"""Tests for evaluation definition validation."""
import copy
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = EVAL_ROOT.parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from schema import load_cases, load_scenario_packs, validate_all, validate_case  # noqa: E402


class SchemaValidationTests(unittest.TestCase):
    def test_all_definitions_are_valid(self):
        errors, summary = validate_all(EVAL_ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(summary["cases"], 14)
        self.assertEqual(summary["dimensions_covered"], 14)
        self.assertEqual(summary["dimensions_total"], 14)
        self.assertIn("full-suite", summary["scenario_packs"])
        self.assertEqual(len(set(summary["case_ids"])), 14)

    def test_every_case_is_multi_turn(self):
        for case in load_cases(EVAL_ROOT / "cases"):
            self.assertGreaterEqual(len(case["conversation_turns"]), 1, case["id"])
            self.assertTrue(case["required_questions"], case["id"])
            self.assertTrue(case["failure_conditions"], case["id"])

    def test_full_suite_pack_covers_all_cases(self):
        cases = {case["id"] for case in load_cases(EVAL_ROOT / "cases")}
        packs = {pack["id"]: pack for pack in load_scenario_packs(EVAL_ROOT / "scenarios")}
        self.assertEqual(set(packs["full-suite"]["case_ids"]), cases)
        self.assertGreaterEqual(len(packs), 4)

    def test_invalid_case_is_reported(self):
        missing = copy.deepcopy(load_cases(EVAL_ROOT / "cases")[0])
        del missing["initial_prompt"]
        errors = validate_case(missing, skills_dir=REPO_ROOT / "skills" / "tsir", fixtures_dir=EVAL_ROOT / "fixtures")
        self.assertTrue(any("initial_prompt" in item for item in errors))
        case = copy.deepcopy(load_cases(EVAL_ROOT / "cases")[0])
        case["id"] = "bad-id"
        case["required_questions"] = []
        errors = validate_case(case, skills_dir=REPO_ROOT / "skills" / "tsir", fixtures_dir=EVAL_ROOT / "fixtures")
        self.assertTrue(any("id must match" in item for item in errors))
        self.assertTrue(any("required_questions" in item for item in errors))

    def test_unknown_dimension_and_subskill_are_rejected(self):
        case = copy.deepcopy(load_cases(EVAL_ROOT / "cases")[0])
        case["dimensions"] = ["not_a_dimension"]
        case["expected_subskills"] = ["not-a-subskill"]
        errors = validate_case(case, skills_dir=REPO_ROOT / "skills" / "tsir", fixtures_dir=EVAL_ROOT / "fixtures")
        self.assertTrue(any("unknown dimension" in item for item in errors))
        self.assertTrue(any("expected subskill does not exist" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
