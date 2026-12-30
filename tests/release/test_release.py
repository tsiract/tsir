#!/usr/bin/env python3
"""Deterministic tests for Phase 5 versioning, pinned install, update, revert, uninstall, and archive."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def run(cmd, cwd=None, env=None, check=False):
    merged = dict(os.environ)
    if env:
        merged.update(env)
    result = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=merged, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise AssertionError("command failed {}: {}\n{}".format(cmd, result.returncode, result.stderr))
    return result


def git(repo, args, env=None):
    return run(["git", "-C", str(repo)] + args, env=env, check=True)


def commit_env():
    return {
        "GIT_AUTHOR_NAME": "TSIR Release Test",
        "GIT_AUTHOR_EMAIL": "release-test@example.test",
        "GIT_COMMITTER_NAME": "TSIR Release Test",
        "GIT_COMMITTER_EMAIL": "release-test@example.test",
    }


class ReleaseWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tsir-release-test-"))

    def tearDown(self):
        shutil.rmtree(str(self.tmp), ignore_errors=True)

    def test_version_is_valid_and_consistent(self):
        self.assertRegex(VERSION, r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
        result = run([sys.executable, str(ROOT / "scripts" / "check_version.py")])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_install_verify_incomplete_detection_and_uninstall(self):
        target = self.tmp / "project"
        (target / ".agents" / "skills" / "other").mkdir(parents=True)
        other = target / ".agents" / "skills" / "other" / "SKILL.md"
        other.write_text("keep me\n", encoding="utf-8")

        result = run(["make", "-s", "-C", str(ROOT), "install", "TARGET={}".format(target), "AGENT=agents"])
        self.assertEqual(result.returncode, 0, result.stderr)
        dest = target / ".agents" / "skills" / "tsir"
        self.assertEqual((dest / "VERSION").read_text(encoding="utf-8").strip(), VERSION)
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertEqual(other.read_text(encoding="utf-8"), "keep me\n")

        verify = run(["make", "-s", "-C", str(ROOT), "verify-install", "TARGET={}".format(target), "AGENT=agents"])
        self.assertEqual(verify.returncode, 0, verify.stderr)
        self.assertIn("Verified TSIR {}".format(VERSION), verify.stdout)
        version_out = run(["make", "-s", "-C", str(ROOT), "version", "TARGET={}".format(target), "AGENT=agents"])
        self.assertEqual(version_out.returncode, 0, version_out.stderr)
        self.assertIn("Installed TSIR version", version_out.stdout)
        self.assertIn(VERSION, version_out.stdout)

        # Invalid installation: VERSION missing.
        (dest / "VERSION").unlink()
        invalid = run(["make", "-s", "-C", str(ROOT), "verify-install", "TARGET={}".format(target), "AGENT=agents"])
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("VERSION missing", invalid.stderr)

        # Reinstall reports the invalid existing destination and replaces only tsir.
        reinstall = run(["make", "-s", "-C", str(ROOT), "install", "TARGET={}".format(target), "AGENT=agents"])
        self.assertEqual(reinstall.returncode, 0, reinstall.stderr)
        self.assertIn("incomplete or invalid", reinstall.stderr)
        self.assertTrue((dest / "VERSION").is_file())

        # Incomplete installation: SKILL.md missing.
        (dest / "SKILL.md").unlink()
        incomplete = run(["make", "-s", "-C", str(ROOT), "verify-install", "TARGET={}".format(target), "AGENT=agents"])
        self.assertNotEqual(incomplete.returncode, 0)
        self.assertIn("incomplete (SKILL.md missing)", incomplete.stderr)

        uninstall = run(["make", "-s", "-C", str(ROOT), "uninstall", "TARGET={}".format(target), "AGENT=agents"])
        self.assertEqual(uninstall.returncode, 0, uninstall.stderr)
        self.assertIn("incomplete (SKILL.md missing)", uninstall.stderr)
        self.assertFalse(dest.exists())
        self.assertEqual(other.read_text(encoding="utf-8"), "keep me\n")

    def test_version_pinned_install_update_revert_and_mismatch(self):
        remote = self.tmp / "remote"
        remote.mkdir()
        shutil.copy2(str(ROOT / "Makefile"), str(remote / "Makefile"))
        shutil.copy2(str(ROOT / "scripts" / "install-release.sh"), str(remote / "install-release.sh"))
        shutil.copytree(str(ROOT / "skills" / "tsir"), str(remote / "skills" / "tsir"))
        git(remote, ["init", "-q"])
        env = commit_env()

        (remote / "VERSION").write_text("9.9.9\n", encoding="utf-8")
        git(remote, ["add", "-A"])
        git(remote, ["commit", "-q", "-m", "release 9.9.9"], env=env)
        git(remote, ["tag", "v9.9.9"])

        skill = remote / "skills" / "tsir" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nRelease 9.9.10 marker.\n", encoding="utf-8")
        (remote / "VERSION").write_text("9.9.10\n", encoding="utf-8")
        git(remote, ["add", "-A"])
        git(remote, ["commit", "-q", "-m", "release 9.9.10"], env=env)
        git(remote, ["tag", "v9.9.10"])

        target = self.tmp / "pinned-project"
        (target / ".claude" / "skills" / "other").mkdir(parents=True)
        other = target / ".claude" / "skills" / "other" / "SKILL.md"
        other.write_text("other skill stays\n", encoding="utf-8")
        script = str(ROOT / "scripts" / "install-release.sh")

        install_old = run(["sh", script, "--repo", str(remote), "--version", "v9.9.9", "--target", str(target), "--agent", "claude"])
        self.assertEqual(install_old.returncode, 0, install_old.stderr + install_old.stdout)
        dest = target / ".claude" / "skills" / "tsir"
        self.assertEqual((dest / "VERSION").read_text(encoding="utf-8").strip(), "9.9.9")
        self.assertNotIn("Release 9.9.10 marker", (dest / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(other.read_text(encoding="utf-8"), "other skill stays\n")

        update = run(["sh", script, "--repo", str(remote), "--version", "v9.9.10", "--target", str(target), "--agent", "claude"])
        self.assertEqual(update.returncode, 0, update.stderr + update.stdout)
        self.assertEqual((dest / "VERSION").read_text(encoding="utf-8").strip(), "9.9.10")
        self.assertIn("Release 9.9.10 marker", (dest / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(other.read_text(encoding="utf-8"), "other skill stays\n")

        revert = run(["sh", script, "--repo", str(remote), "--version", "v9.9.9", "--target", str(target), "--agent", "claude"])
        self.assertEqual(revert.returncode, 0, revert.stderr + revert.stdout)
        self.assertEqual((dest / "VERSION").read_text(encoding="utf-8").strip(), "9.9.9")
        self.assertNotIn("Release 9.9.10 marker", (dest / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(other.read_text(encoding="utf-8"), "other skill stays\n")

        missing = run(["sh", script, "--repo", str(remote), "--version", "v0.0.0", "--target", str(target), "--agent", "claude"])
        self.assertNotEqual(missing.returncode, 0)
        self.assertEqual((dest / "VERSION").read_text(encoding="utf-8").strip(), "9.9.9")

        wrong_ref = run(["sh", script, "--repo", str(remote), "--version", "9.9.9", "--target", str(target), "--agent", "claude"])
        self.assertNotEqual(wrong_ref.returncode, 0)

    def test_archive_is_reproducible_clean_and_has_checksum(self):
        out_a = self.tmp / "dist-a"
        out_b = self.tmp / "dist-b"
        for out in (out_a, out_b):
            result = run([sys.executable, str(ROOT / "scripts" / "build_release.py"), "--out", str(out), "--allow-dirty"])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        archive_a = out_a / "tsir-{}.tar.gz".format(VERSION)
        archive_b = out_b / "tsir-{}.tar.gz".format(VERSION)
        checksum_a = out_a / "tsir-{}.tar.gz.sha256".format(VERSION)
        self.assertTrue(archive_a.is_file())
        self.assertTrue(checksum_a.is_file())
        digest_a = hashlib.sha256(archive_a.read_bytes()).hexdigest()
        digest_b = hashlib.sha256(archive_b.read_bytes()).hexdigest()
        self.assertEqual(digest_a, digest_b, "archive must be reproducible from the same files")
        line = checksum_a.read_text(encoding="utf-8").strip()
        self.assertEqual(line, "{}  {}".format(digest_a, archive_a.name))

        prefix = "tsir-{}".format(VERSION)
        with tarfile.open(str(archive_a), "r:gz") as tar:
            names = tar.getnames()
            files = sorted(name[len(prefix) + 1:] for name in names if tar.getmember(name).isfile())
            self.assertIn("skills/tsir/SKILL.md", files)
            self.assertIn("Makefile", files)
            self.assertIn("VERSION", files)
            self.assertIn("LICENSE", files)
            self.assertIn("CHANGELOG.md", files)
            self.assertIn("scripts/install-release.sh", files)
            self.assertIn("docs/versioning.md", files)
            version_text = tar.extractfile("{}/VERSION".format(prefix)).read().decode("utf-8").strip()
            self.assertEqual(version_text, VERSION)
        for rel in files:
            self.assertFalse(rel.startswith(("tests/", "blueprints/", ".github/")), rel)
            self.assertNotIn("fixtures/", rel)
            self.assertNotIn("transcripts/", rel)
            self.assertNotIn("results/", rel)
            self.assertNotIn("docs/release-readiness", rel)
            self.assertNotEqual(Path(rel).name, ".env")
            self.assertNotEqual(Path(rel).name, ".dev.vars")
        skill_count = len(list((ROOT / "skills" / "tsir").rglob("SKILL.md")))
        self.assertEqual(sum(1 for rel in files if rel.startswith("skills/tsir/") and rel.endswith("SKILL.md")), skill_count)
        for name in names:
            self.assertFalse(any(part in (".git", "node_modules", "__pycache__", ".dev", ".wrangler") for part in Path(name).parts), name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
