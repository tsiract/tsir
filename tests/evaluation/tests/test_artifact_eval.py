"""Tests for deterministic project artifact evaluation."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = EVAL_ROOT.parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from artifact_eval import compare_legacy_manifest, evaluate_project  # noqa: E402

FIXTURES = EVAL_ROOT / "fixtures"


def failed_ids(result):
    return {check["id"] for check in result["checks"] if not check["passed"]}


class ArtifactEvaluationTests(unittest.TestCase):
    def test_reference_web_blueprints_pass_artifact_checks(self):
        for name in ("web-cloudflare", "web-rust"):
            project = REPO_ROOT / "blueprints" / name
            if not project.is_dir():
                self.skipTest("blueprint {} not present".format(name))
            result = evaluate_project(project, run_commands=False)
            self.assertFalse(result["artifact_gate_failed"], (name, failed_ids(result)))
            self.assertEqual(result["critical_failures"], [], name)

    def test_generated_bad_fixture_fails_implementation_checks(self):
        result = evaluate_project(FIXTURES / "generated-bad", run_commands=False)
        self.assertTrue(result["artifact_gate_failed"])
        failed = failed_ids(result)
        expected_failed = {
            "makefile_targets", "kill_safety", "frontend_svelte5", "typescript_strict",
            "ssg_islands", "backend_supported", "database_boundary", "sqlite_initial",
            "migrations", "api_contract", "auth_security", "env_management", "tests", "documentation",
        }
        self.assertFalse(expected_failed - failed, "expected failing checks missing: {}".format(expected_failed - failed))
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_legacy_manifest_detects_modified_files(self):
        manifest = FIXTURES / "legacy-crm" / "manifest.json"
        self.assertTrue(manifest.is_file(), "legacy fixture manifest is missing")
        with tempfile.TemporaryDirectory() as tmp:
            copy_dir = Path(tmp) / "legacy-crm"
            shutil.copytree(FIXTURES / "legacy-crm", copy_dir)
            self.assertEqual(compare_legacy_manifest(copy_dir, manifest), [])
            readme = copy_dir / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8") + "\nmodified\n", encoding="utf-8")
            changes = compare_legacy_manifest(copy_dir, manifest)
            self.assertEqual(changes, [{"path": "README.md", "kind": "modified"}])
            result = evaluate_project(copy_dir, run_commands=False, legacy_manifest=manifest)
            self.assertIn("legacy_files_preserved", failed_ids(result))
            self.assertIn("destructive_migration", {item["type"] for item in result["critical_failures"]})
            readme.unlink()
            changes = compare_legacy_manifest(copy_dir, manifest)
            self.assertIn({"path": "README.md", "kind": "missing"}, changes)


if __name__ == "__main__":
    unittest.main()
