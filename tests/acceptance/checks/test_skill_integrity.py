#!/usr/bin/env python3
"""Static skill-integrity tests.

These tests check the skill files only. They do not prove that an LLM follows
the skills. Agent behavior is validated by the live acceptance runs.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills" / "tsir"
MAIN = SKILLS / "SKILL.md"

RETIRED = [
    "deep-interview",
    "sharpen",
    "interrogate",
    "one-three-one",
    "figure-it-out",
    "pathfinder",
    "minimal-code-discipline",
    "minimal-prose-discipline",
    "ai-slop-cleaner",
    "frontend-spa",
    "desktop-tauri",
    "infrastructure-docker",
]

UNSUPPORTED_TERMS = [
    "express",
    "nestjs",
    "django",
    "flask",
    "flutter",
    "react native",
    "angular",
    "next.js",
    "cloudflare pages",
]

NEGATIONS = [
    "never",
    "not ",
    "no ",
    "do not",
    "don't",
    "without",
    "avoid",
    "instead of",
]

failures = []
checks = 0


def check(condition: bool, name: str, detail: str = "") -> None:
    global checks
    checks += 1
    if condition:
        print(f"PASS  {name}")
    else:
        print(f"FAIL  {name}: {detail}")
        failures.append(name)


def main() -> int:
    check(MAIN.is_file(), "main skill exists")
    main_text = MAIN.read_text(encoding="utf-8")

    indexed = set(re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|", main_text, re.M))
    actual = {
        d.name
        for d in SKILLS.iterdir()
        if d.is_dir() and d.name != "reference" and (d / "SKILL.md").is_file()
    }
    check(indexed == actual, "main index matches skill folders",
          f"missing={sorted(indexed - actual)} unindexed={sorted(actual - indexed)}")
    check(len(actual) >= 30, "active skill count is sane", f"{len(actual)} skills")

    refs = set(re.findall(r"reference/([a-z0-9-]+\.md)", main_text))
    check(bool(refs), "main skill references shared references")
    for ref in sorted(refs):
        check((SKILLS / "reference" / ref).is_file(), f"reference exists: {ref}")

    missing_when = []
    for skill_file in sorted(SKILLS.rglob("SKILL.md")):
        body = skill_file.read_text(encoding="utf-8")
        if "## When to use" not in body:
            missing_when.append(str(skill_file.relative_to(ROOT)))
    check(not missing_when, "every SKILL.md has a When to use section", str(missing_when))

    all_docs = [MAIN, *(SKILLS / "reference").glob("*.md"), *SKILLS.rglob("SKILL.md")]
    retired_hits = []
    for doc in all_docs:
        text = doc.read_text(encoding="utf-8")
        for name in RETIRED:
            if name in text:
                retired_hits.append(f"{doc.relative_to(ROOT)} -> {name}")
    check(not retired_hits, "no retired skill is referenced", str(retired_hits))

    unsupported_hits = []
    for doc in [MAIN, ROOT / "README.md", *all_docs]:
        if not doc.is_file():
            continue
        for line_no, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            low = line.lower()
            for term in UNSUPPORTED_TERMS:
                if term in low and not any(neg in low for neg in NEGATIONS):
                    unsupported_hits.append(f"{doc.relative_to(ROOT)}:{line_no} -> {term}")
    check(not unsupported_hits, "unsupported technologies only appear in negation rules",
          str(unsupported_hits))

    required_frontend = [
        "svelte 5",
        "typescript strict",
        "static site generation",
        "client islands",
        "progressive enhancement",
        "view transition api",
    ]
    missing = [t for t in required_frontend if t not in main_text.lower()]
    check(not missing, "orchestrator states default frontend rules", str(missing))
    for phrase in ["vue", "react"]:
        check(phrase in main_text.lower(), f"orchestrator allows frontend alternative: {phrase}")

    for phrase in ["cloudflare workers + hono", "rust", "bun", "zig", "go", "sqlite", "postgresql", "mobile-first pwa"]:
        check(phrase in main_text.lower(), f"orchestrator states boundary: {phrase}")

    stages = [f"Stage {i}:" for i in range(1, 9)]
    missing_stages = [s for s in stages if s not in main_text]
    check(not missing_stages, "orchestrator has all 8 stages", str(missing_stages))

    print(f"\n{checks - len(failures)}/{checks} static skill checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
