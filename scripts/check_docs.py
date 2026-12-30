#!/usr/bin/env python3
"""Validate documentation links and required public README sections."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README_REQUIRED = [
    "What TSIR is",
    "Problem it solves",
    "How the orchestrator works",
    "Technology boundaries",
    "Product discovery",
    "New projects",
    "Existing projects",
    "Subskills",
    "Install TSIR",
    "Update TSIR",
    "Uninstall TSIR",
    "Run validation",
    "Contributing",
    "Versioning and releases",
    "Booking application example",
    "Legacy modernization example",
]
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"```.*?```", re.S)


def strip_code(text):
    return FENCE_RE.sub("", text)


def iter_docs():
    paths = [ROOT / "README.md", ROOT / "HOWTO.md", ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md", ROOT / "CODE_OF_CONDUCT.md"]
    for folder in ("docs", "skills/tsir", "tests/acceptance", "tests/evaluation", ".github"):
        base = ROOT / folder
        if base.is_dir():
            paths.extend(sorted(base.rglob("*.md")))
    return sorted({path.resolve() for path in paths if path.is_file()})


def main():
    errors = []
    readme_path = ROOT / "README.md"
    if not readme_path.is_file():
        print("FAIL  README.md is missing")
        return 1
    readme = strip_code(readme_path.read_text(encoding="utf-8"))
    for heading in README_REQUIRED:
        if heading.lower() not in readme.lower():
            errors.append("README.md missing required section or token: {}".format(heading))

    checked = 0
    docs = iter_docs()
    for path in docs:
        text = strip_code(path.read_text(encoding="utf-8"))
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if target.startswith("<") or "{{" in target or "}}" in target:
                continue
            cleaned = target.split("#", 1)[0].split("?", 1)[0]
            if not cleaned:
                continue
            if cleaned.startswith("/"):
                resolved = ROOT / cleaned.lstrip("/")
            else:
                resolved = (path.parent / cleaned).resolve()
            checked += 1
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                errors.append("{}: link escapes repository: {}".format(path.relative_to(ROOT), target))
                continue
            if not resolved.exists():
                errors.append("{}: broken link: {}".format(path.relative_to(ROOT), target))

    if errors:
        for item in errors:
            print("FAIL  {}".format(item))
        return 1
    print("PASS  checked {} relative documentation link(s) in {} markdown file(s)".format(checked, len(docs)))
    print("PASS  README.md contains all required public sections")
    return 0


if __name__ == "__main__":
    sys.exit(main())
