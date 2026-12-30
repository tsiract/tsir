"""Tests for adapter probing and live-runner plumbing using a synthetic fake agent.

These tests never call a model. The fake adapter and judge fixtures are synthetic
and their outputs are written to a temporary directory only.
"""
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

EVAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = EVAL_ROOT.parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from common import load_json  # noqa: E402
from live_runner import load_registry, probe_adapter, run_live, select_cases  # noqa: E402
from schema import validate_result  # noqa: E402

FAKE_AGENT = EVAL_ROOT / "fixtures" / "fake-adapter" / "fake-agent.sh"
FAKE_JUDGE = EVAL_ROOT / "fixtures" / "fake-adapter" / "fake-judge.sh"


class LiveRunnerTests(unittest.TestCase):
    def test_registry_contains_multiple_adapters(self):
        registry = load_registry(EVAL_ROOT)
        self.assertEqual(set(registry["adapters"]), {"claude-code", "codex", "generic"})
        self.assertEqual(registry["adapters"]["generic"]["command_env"], "TSIR_EVAL_AGENT_CMD")

    def test_unknown_adapter_is_unavailable(self):
        info = probe_adapter("does-not-exist", load_registry(EVAL_ROOT), EVAL_ROOT)
        self.assertFalse(info["available"])
        self.assertIn("unknown adapter", info["reason"])

    def test_generic_adapter_unavailable_without_command_env(self):
        env = dict(os.environ)
        env.pop("TSIR_EVAL_AGENT_CMD", None)
        with mock.patch.dict(os.environ, env, clear=True):
            info = probe_adapter("generic", load_registry(EVAL_ROOT), EVAL_ROOT)
        self.assertFalse(info["available"])
        self.assertIn("TSIR_EVAL_AGENT_CMD is not set", info["reason"])

    def test_live_not_run_records_no_fabricated_results(self):
        env = dict(os.environ)
        env.pop("TSIR_EVAL_AGENT_CMD", None)
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, env, clear=True):
                doc, exit_code = run_live(
                    eval_root=EVAL_ROOT,
                    repo_root=REPO_ROOT,
                    scenario_pack=None,
                    case_ids=["EV-01-product-discovery"],
                    attempts=1,
                    adapter_name="generic",
                    transcripts_dir=Path(tmp) / "transcripts",
                    results_dir=Path(tmp) / "results",
                )
            self.assertEqual(exit_code, 2)
            self.assertEqual(doc["status"], "not_run")
            self.assertIsNone(doc["agent"])
            self.assertEqual(doc["cases"], [])
            stored = load_json(Path(tmp) / "results" / "live-latest.json")
            self.assertEqual(stored["status"], "not_run")
            self.assertEqual(
                validate_result({"schema_version": 1, "kind": "live", "generated_at": stored["generated_at"], "tsir": stored["tsir"], "static": {"status": "pass", "summary": {}, "checks": []}, "live": stored}),
                [],
            )

    def test_plan_selection_attempts(self):
        selection, pack = select_cases(EVAL_ROOT, "quick-smoke", None, None)
        self.assertEqual(pack["id"], "quick-smoke")
        self.assertEqual(len(selection), 3)
        self.assertTrue(all(entry["attempts"] == 1 for entry in selection))
        selection, _ = select_cases(EVAL_ROOT, "critical-gate", None, None)
        self.assertEqual(len(selection), 7)
        self.assertTrue(all(entry["attempts"] == 3 for entry in selection))
        selection, _ = select_cases(EVAL_ROOT, "full-suite", None, None)
        self.assertEqual(len(selection), 16)
        by_id = {entry["case"]["id"]: entry["attempts"] for entry in selection}
        self.assertEqual(by_id["EV-01-product-discovery"], 3)
        self.assertEqual(by_id["EV-03-requirements-understanding"], 1)
        with self.assertRaises(ValueError):
            select_cases(EVAL_ROOT, "no-such-pack", None, None)

    def test_fake_generic_agent_and_judge_end_to_end_synthetic(self):
        self.assertTrue(FAKE_AGENT.is_file())
        self.assertTrue(FAKE_JUDGE.is_file())
        for path in (FAKE_AGENT, FAKE_JUDGE):
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
        env = dict(os.environ)
        env.update(
            {
                "TSIR_EVAL_ADAPTER": "generic",
                "TSIR_EVAL_AGENT_CMD": "sh {}".format(FAKE_AGENT),
                "TSIR_EVAL_JUDGE_CMD": "sh {}".format(FAKE_JUDGE),
                "TSIR_EVAL_MODEL": "synthetic-fixture-model",
            }
        )
        with tempfile.TemporaryDirectory() as tmp:
            transcripts_dir = Path(tmp) / "transcripts"
            results_dir = Path(tmp) / "results"
            with mock.patch.dict(os.environ, env, clear=False):
                doc, exit_code = run_live(
                    eval_root=EVAL_ROOT,
                    repo_root=REPO_ROOT,
                    scenario_pack=None,
                    case_ids=["EV-01-product-discovery"],
                    attempts=1,
                    adapter_name="generic",
                    transcripts_dir=transcripts_dir,
                    results_dir=results_dir,
                )
            self.assertEqual(exit_code, 0, doc.get("reason"))
            self.assertEqual(doc["status"], "completed")
            self.assertEqual(doc["agent"]["adapter"], "generic")
            self.assertEqual(doc["agent"]["model"], "synthetic-fixture-model")
            self.assertIn("skill_loading_mechanism", doc["agent"])
            case = doc["cases"][0]
            self.assertEqual(case["case_id"], "EV-01-product-discovery")
            self.assertEqual(case["verdict"], "pass")
            self.assertEqual(case["attempts"], 1)
            self.assertEqual(case["average_weighted_score"], 94.0)
            self.assertEqual(case["critical_failure_rate"], 0.0)
            self.assertEqual(case["repeated_question_frequency"], 0.0)
            self.assertEqual(case["runs"][0]["deterministic_status"], "pass")
            self.assertTrue(case["reliability_warning"], "single-attempt critical case must warn")
            self.assertEqual(doc["threshold_violations"], [])
            self.assertIn("reliability_warnings", doc)
            stored_run_dirs = [item for item in transcripts_dir.iterdir() if item.is_dir()]
            self.assertEqual(len(stored_run_dirs), 1)
            run_dir = stored_run_dirs[0]
            for name in ("transcript.json", "transcript.md", "meta.json", "evaluation.json"):
                self.assertTrue((run_dir / name).is_file(), name)
            transcript = load_json(run_dir / "transcript.json")
            self.assertEqual(len(transcript["turns"]), 3)
            self.assertEqual(transcript["turn_changes"], [[], [], []])
            self.assertTrue(transcript["redaction"]["applied"])
            meta = load_json(run_dir / "meta.json")
            for field in ("agent", "tsir", "started_at", "finished_at", "attempt", "turns", "transcript_ref"):
                self.assertIn(field, meta)
            self.assertEqual(meta["turns"]["expected"], 3)
            self.assertEqual(meta["turns"]["completed"], 3)
            self.assertEqual(meta["agent"]["version"], "provided by TSIR_EVAL_AGENT_CMD")
            self.assertIn("skill_loading_mechanism", meta)
            evaluation = load_json(run_dir / "evaluation.json")
            self.assertEqual(evaluation["rubric"]["judge"]["name"], "synthetic-fake-judge")
            self.assertTrue(transcripts_dir.is_dir())
            stored = load_json(results_dir / "live-latest.json")
            self.assertEqual(stored["status"], "completed")
            self.assertEqual(stored["cases"][0]["verdict"], "pass")


if __name__ == "__main__":
    unittest.main()
