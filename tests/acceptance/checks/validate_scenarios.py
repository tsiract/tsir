#!/usr/bin/env python3
"""Validate the acceptance scenario definitions.

Deterministic structure checks. Passing this does not mean an LLM behaves well.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SKILLS = ROOT / "skills" / "tsir"

REQUIRED_FIELDS = [
    "id",
    "name",
    "kind",
    "phase",
    "prompt",
    "setup",
    "expected_skill_loads",
    "expected_questions",
    "expected_decisions",
    "expected_behavior",
    "failure_conditions",
    "acceptance_criteria",
    "follow_ups",
    "evaluation",
]

KINDS = {"product-discovery", "legacy-modernization", "bug-fix", "implementation"}
EXPECTED_IDS = {"A", "B", "C", "D", "E", "F", "G", "H", "I"}

failures = []
checks = 0


def check(condition: bool, name: str, detail: str = "") -> None:
    global checks
    checks += 1
    print(("PASS  " if condition else "FAIL  ") + name + ("" if condition else f": {detail}"))
    if not condition:
        failures.append(name)


def main() -> int:
    files = sorted(SCENARIOS.glob("*.json"))
    check(bool(files), "scenario files exist")

    seen_ids = set()
    for path in files:
        try:
            scenario = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            check(False, f"{path.name} is valid JSON", str(exc))
            continue

        sid = scenario.get("id", "?")
        label = f"{path.name}[{sid}]"

        missing = [f for f in REQUIRED_FIELDS if f not in scenario]
        check(not missing, f"{label} has required fields", str(missing))
        check(sid not in seen_ids, f"{label} has a unique id")
        seen_ids.add(sid)
        check(scenario.get("kind") in KINDS, f"{label} has a valid kind", str(scenario.get("kind")))
        check(bool(scenario.get("prompt", "").strip()), f"{label} has a prompt")
        check(bool(scenario.get("setup", "").strip()), f"{label} has a setup")

        for field in [
            "expected_questions",
            "expected_decisions",
            "expected_behavior",
            "failure_conditions",
            "acceptance_criteria",
        ]:
            value = scenario.get(field)
            check(isinstance(value, list) and len(value) >= 1,
                  f"{label} has non-empty {field}", str(value))

        loads = scenario.get("expected_skill_loads", [])
        check(isinstance(loads, list) and len(loads) >= 1, f"{label} lists expected skill loads")
        missing_skills = [s for s in loads if not (SKILLS / s / "SKILL.md").is_file()]
        check(not missing_skills, f"{label} expected skill loads exist", str(missing_skills))

        ev = scenario.get("evaluation", {})
        topics = ev.get("required_topics", [])
        check(isinstance(topics, list) and len(topics) >= 2,
              f"{label} has evaluation topics", str(len(topics)))
        for topic in topics:
            ok = isinstance(topic.get("id"), str) and isinstance(topic.get("any"), list) and topic["any"]
            check(bool(ok), f"{label} topic {topic.get('id', '?')} has match terms", str(topic))
        for fp in ev.get("forbidden_patterns", []):
            try:
                re.compile(fp["pattern"])
                ok = True
            except (KeyError, re.error) as exc:
                ok = False
                detail = str(exc)
            check(ok, f"{label} forbidden pattern {fp.get('id', '?')} compiles",
                  "" if ok else detail)

        fixture = scenario.get("fixture")
        if fixture:
            fpath = FIXTURES / fixture
            check(fpath.is_dir(), f"{label} fixture exists: {fixture}", str(fpath))
            if fixture == "legacy-app":
                for rel in [
                    "public/index.php",
                    "public/login.php",
                    "public/book.php",
                    "public/my-bookings.php",
                    "public/admin.php",
                    "api/availability.php",
                    "api/bookings.php",
                    "db/schema.sql",
                ]:
                    check((fpath / rel).is_file(), f"{label} legacy fixture has {rel}")
        if sid == "H":
            req = scenario.get("project_checks", {}).get("require", [])
            check(len(req) >= 15, f"{label} has project checks", str(len(req)))
        if sid in {"F", "I"}:
            check(fixture == "legacy-app", f"{label} uses the legacy fixture")

    check(seen_ids == EXPECTED_IDS, "all scenarios A-I are present",
          f"missing={sorted(EXPECTED_IDS - seen_ids)} extra={sorted(seen_ids - EXPECTED_IDS)}")

    print(f"\n{checks - len(failures)}/{checks} scenario definition checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
