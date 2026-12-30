#!/usr/bin/env python3
"""Build a reproducible TSIR release archive and SHA-256 checksum.

The archive contains only installation files and release metadata. It excludes
tests, fixtures, transcripts, evaluation results, blueprints, local env files,
and other development-only files by using an explicit allowlist.
"""
import argparse
import gzip
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT_FILES = [
    "Makefile",
    "VERSION",
    "README.md",
    "HOWTO.md",
    "LICENSE",
    "CHANGELOG.md",
    "scripts/install-release.sh",
    "docs/versioning.md",
    "docs/agent-compatibility.md",
]
INCLUDE_DIRS = ["skills/tsir"]
REQUIRED_IN_ARCHIVE = [
    "Makefile",
    "VERSION",
    "README.md",
    "HOWTO.md",
    "LICENSE",
    "CHANGELOG.md",
    "scripts/install-release.sh",
    "skills/tsir/SKILL.md",
]
FORBIDDEN_PARTS = {
    ".git", "node_modules", "__pycache__", ".dev", ".wrangler", "dist", "transcripts",
    "results", "fixtures", "tests", "blueprints",
}
FORBIDDEN_NAMES = {".env", ".dev.vars", ".env.local", ".env.production", ".DS_Store"}
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bsk-ant-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
]
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")


def fail(message):
    print("error: {}".format(message), file=sys.stderr)
    sys.exit(1)


def git_output(root, args):
    result = subprocess.run(["git", "-C", str(root)] + args, capture_output=True, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def collect_allowlist(root):
    entries = []
    for rel in ROOT_FILES:
        path = root / rel
        if not path.is_file():
            fail("required release file is missing: {}".format(rel))
        entries.append(rel)
    for directory in INCLUDE_DIRS:
        base = root / directory
        if not base.is_dir():
            fail("required release directory is missing: {}".format(directory))
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            if "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo"):
                continue
            entries.append(rel)
    return sorted(set(entries))


def validate_entries(root, entries):
    for rel in entries:
        path = root / rel
        parts = set(Path(rel).parts)
        if parts & FORBIDDEN_PARTS:
            fail("forbidden path in release allowlist: {}".format(rel))
        if path.name in FORBIDDEN_NAMES or path.name.startswith(".env.") and path.name not in (".env.example", ".env.sample"):
            fail("secret or local environment file would be included: {}".format(rel))
        if rel.endswith((".sqlite", ".sqlite-wal", ".sqlite-shm", ".log", ".pyc")):
            fail("development artifact would be included: {}".format(rel))
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            fail("cannot read {}: {}".format(rel, exc))
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                fail("credential-like literal found in release file: {}".format(rel))
    missing_required = [rel for rel in REQUIRED_IN_ARCHIVE if rel not in entries]
    if missing_required:
        fail("release archive is missing required entries: {}".format(missing_required))


def build_archive(root, version, out_dir):
    entries = collect_allowlist(root)
    validate_entries(root, entries)
    prefix = "tsir-{}".format(version)
    out_dir.mkdir(parents=True, exist_ok=True)
    archive_path = out_dir / "{}.tar.gz".format(prefix)
    temp_path = out_dir / ".{}.tmp".format(prefix)

    def add_directory(tar, name, mode=0o755):
        info = tarfile.TarInfo(name)
        info.type = tarfile.DIRTYPE
        info.mode = mode
        info.mtime = 0
        info.uid = 0
        info.gid = 0
        info.uname = ""
        info.gname = ""
        tar.addfile(info)

    fileobj = open(str(temp_path), "wb")
    try:
        gz = gzip.GzipFile(filename="", mode="wb", fileobj=fileobj, mtime=0)
        tar = tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT)
        added_dirs = set()
        add_directory(tar, prefix)
        added_dirs.add(prefix)
        for rel in entries:
            parts = rel.split("/")[:-1]
            current = prefix
            for part in parts:
                current = current + "/" + part
                if current not in added_dirs:
                    add_directory(tar, current)
                    added_dirs.add(current)
        for rel in entries:
            data = (root / rel).read_bytes()
            info = tarfile.TarInfo("{}/{}".format(prefix, rel))
            info.size = len(data)
            mode = 0o755 if rel.endswith(".sh") else 0o644
            info.mode = mode
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            tar.addfile(info, io.BytesIO(data))
        tar.close()
        gz.close()
    finally:
        fileobj.close()
    os.replace(str(temp_path), str(archive_path))

    expected_names = sorted(entries)
    with tarfile.open(str(archive_path), "r:gz") as tar:
        names = tar.getnames()
        file_names = sorted(name[len(prefix) + 1:] for name in names if not tar.getmember(name).isdir() and name.startswith(prefix + "/"))
        if file_names != expected_names:
            fail("archive verification failed: file list mismatch")
        for required in REQUIRED_IN_ARCHIVE:
            if required not in file_names:
                fail("archive verification failed: missing {}".format(required))
        for name in names:
            rel = name[len(prefix) + 1:] if name.startswith(prefix + "/") else ""
            if not rel:
                continue
            if set(Path(rel).parts) & FORBIDDEN_PARTS or Path(rel).name in FORBIDDEN_NAMES:
                fail("archive verification failed: forbidden entry {}".format(rel))

    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    checksum_path = out_dir / "{}.tar.gz.sha256".format(prefix)
    checksum_path.write_text("{}  {}\n".format(digest, archive_path.name), encoding="utf-8")
    return archive_path, checksum_path, digest, len(entries)


def main():
    parser = argparse.ArgumentParser(description="Build a reproducible TSIR release archive")
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--out", default=None)
    parser.add_argument("--allow-dirty", action="store_true", help="Allow building from a working tree with uncommitted tracked changes (local candidate testing only)")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not VERSION_RE.match(version):
        fail("VERSION is not valid semantic version text: {!r}".format(version))
    dirty_code, dirty_out, _ = git_output(root, ["status", "--porcelain", "--untracked-files=no"])
    if dirty_code == 0 and dirty_out and not args.allow_dirty:
        fail("tracked files have uncommitted changes; commit first or pass --allow-dirty for a local test build")
    entries = collect_allowlist(root)
    if not args.allow_dirty:
        for rel in entries:
            code, _, _ = git_output(root, ["ls-files", "--error-unmatch", rel])
            if code != 0:
                fail("release file is not tracked by Git: {}".format(rel))
    out_dir = Path(args.out).resolve() if args.out else root / "dist"
    archive_path, checksum_path, digest, count = build_archive(root, version, out_dir)
    print("Release archive: {}".format(archive_path))
    print("Checksum file:   {}".format(checksum_path))
    print("SHA-256:         {}".format(digest))
    print("Files included:  {}".format(count))
    return 0


if __name__ == "__main__":
    sys.exit(main())
