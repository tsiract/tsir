#!/usr/bin/env python3
"""Verify that VERSION, CHANGELOG.md, release notes, and Makefile agree."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    errors = []
    version_path = ROOT / "VERSION"
    if not version_path.is_file():
        print("FAIL  VERSION file is missing")
        return 1
    version = version_path.read_text(encoding="utf-8").strip()
    if not re.match(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$", version):
        errors.append("VERSION is not valid semantic version text: {!r}".format(version))
    if "\n" in version:
        errors.append("VERSION must contain one version only")

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / "CHANGELOG.md").is_file() else ""
    if not re.search(r"(?m)^## \[{}\] - \d{{4}}-\d{{2}}-\d{{2}}\s*$".format(re.escape(version)), changelog):
        errors.append("CHANGELOG.md has no dated entry for [{}]".format(version))

    release_notes = ROOT / "docs" / "releases" / "v{}.md".format(version)
    if not release_notes.is_file():
        errors.append("missing release notes: docs/releases/v{}.md".format(version))
    else:
        notes = release_notes.read_text(encoding="utf-8")
        if version not in notes:
            errors.append("release notes do not contain version {}".format(version))
        for field in ("Version:", "Release date:", "Known limitations"):
            if field not in notes:
                errors.append("release notes missing field: {}".format(field))

    makefile = (ROOT / "Makefile").read_text(encoding="utf-8") if (ROOT / "Makefile").is_file() else ""
    for token in ("VERSION", "verify-install", "release-archive"):
        if token not in makefile:
            errors.append("Makefile is missing version-aware token: {}".format(token))

    versioning = ROOT / "docs" / "versioning.md"
    if not versioning.is_file():
        errors.append("docs/versioning.md is missing")
    else:
        text = versioning.read_text(encoding="utf-8")
        for token in ("Semantic Versioning", "VERSION", "single authoritative version source"):
            if token not in text:
                errors.append("docs/versioning.md missing required statement: {}".format(token))

    skill_version_files = sorted((ROOT / "skills" / "tsir").rglob("VERSION")) if (ROOT / "skills" / "tsir").is_dir() else []
    if skill_version_files:
        errors.append("skills/tsir must not contain a second VERSION file: {}".format([str(p.relative_to(ROOT)) for p in skill_version_files]))

    if errors:
        for item in errors:
            print("FAIL  {}".format(item))
        return 1
    print("PASS  version source is consistent: {}".format(version))
    print("PASS  CHANGELOG.md, docs/releases/v{}.md, Makefile, and docs/versioning.md agree".format(version))
    return 0


if __name__ == "__main__":
    sys.exit(main())
