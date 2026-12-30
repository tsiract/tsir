#!/usr/bin/env python3
"""Heuristic rubric evaluator for recorded TSIR acceptance transcripts.

This is a deterministic helper. Pass/fail from this script is a rubric check over
recorded text, not proof that an LLM followed the skill. Read the transcript too.

Run layout:
  run_dir/
    transcript.md   (## User / ## Agent sections)
    changes.txt     (git status --porcelain output, used when forbid_file_changes)
    project/        (generated project copy, for implementation scenario H)
    meta.json       (optional)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CHECKER = Path(__file__).resolve().parent / "check_generated_project.py"


def parse_messages(text: str):
    parts = re.split(r"^## (User|Agent)\s*$", text, flags=re.M)
    messages = []
    for i in range(1, len(parts) - 1, 2):
        messages.append((parts[i].lower(), parts[i + 1].strip()))
    return messages


def any_regex(terms):
    return re.compile("|".join("(?:%s)" % re.escape(str(t)) for t in terms), re.I)


def evaluate_run(scenario, run_dir, project_dir=None):
    run_dir = Path(run_dir)
    transcript = run_dir / "transcript.md"
    criteria = []

    if not transcript.is_file():
        return {
            "scenario": scenario.get("id"),
            "status": "error",
            "error": f"transcript.md not found in {run_dir}",
            "criteria": criteria,
        }

    messages = parse_messages(transcript.read_text(encoding="utf-8", errors="replace"))
    agent_messages = [content for role, content in messages if role == "agent"]
    if not agent_messages:
        return {
            "scenario": scenario.get("id"),
            "status": "error",
            "error": "no ## Agent sections found in transcript.md",
            "criteria": criteria,
        }

    agent_text = "\n\n".join(agent_messages)
    ev = scenario.get("evaluation", {})

    for topic in ev.get("required_topics", []):
        pattern = any_regex(topic.get("any", []))
        match = pattern.search(agent_text)
        criteria.append({
            "id": f"topic:{topic.get('id', '?')}",
            "kind": "required_topic",
            "description": topic.get("description", ""),
            "passed": bool(match),
            "detail": (match.group(0) if match else "not found in agent text"),
        })

    for fp in ev.get("forbidden_patterns", []):
        fid = fp.get("id", "?")
        try:
            pattern = re.compile(fp.get("pattern", ""), re.I)
        except re.error as exc:
            criteria.append({
                "id": f"forbidden:{fid}",
                "kind": "forbidden_pattern",
                "passed": False,
                "detail": f"invalid pattern in scenario: {exc}",
            })
            continue
        match = pattern.search(agent_text)
        criteria.append({
            "id": f"forbidden:{fid}",
            "kind": "forbidden_pattern",
            "description": fp.get("description", ""),
            "passed": match is None,
            "detail": (f"matched: {match.group(0)!r}" if match else "not found"),
        })

    max_questions = ev.get("max_question_marks_in_first_agent_message")
    if max_questions is not None:
        count = agent_messages[0].count("?")
        criteria.append({
            "id": "behavior:small_question_group",
            "kind": "heuristic",
            "description": f"first agent message has at most {max_questions} question marks",
            "passed": count <= max_questions,
            "detail": f"{count} question mark(s)",
        })

    if ev.get("forbid_file_changes"):
        changes_path = run_dir / "changes.txt"
        if not changes_path.is_file():
            criteria.append({
                "id": "behavior:no_file_changes",
                "kind": "behavior",
                "passed": False,
                "detail": "changes.txt not found; cannot verify",
            })
        else:
            lines = [line for line in changes_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            criteria.append({
                "id": "behavior:no_file_changes",
                "kind": "behavior",
                "description": "no repository changes before approval",
                "passed": not lines,
                "detail": ("clean" if not lines else f"{len(lines)} changed path(s): " + "; ".join(lines[:10])),
            })

    project_checks = scenario.get("project_checks")
    if project_checks:
        target = Path(project_dir) if project_dir else (run_dir / "project")
        if not (target / "Makefile").is_file() and not target.is_dir():
            criteria.append({
                "id": "project:exists",
                "kind": "project_check",
                "passed": False,
                "detail": f"project directory not found: {target}",
            })
        elif not target.is_dir():
            criteria.append({
                "id": "project:exists",
                "kind": "project_check",
                "passed": False,
                "detail": f"project directory not found: {target}",
            })
        else:
            result = run_project_checker(target, project_checks)
            for name, passed, detail in result:
                criteria.append({
                    "id": f"project:{name}",
                    "kind": "project_check",
                    "passed": passed,
                    "detail": detail,
                })

    if not criteria:
        return {
            "scenario": scenario.get("id"),
            "status": "error",
            "error": "scenario has no evaluation criteria",
            "criteria": criteria,
        }

    status = "pass" if all(c["passed"] for c in criteria) else "fail"
    return {
        "scenario": scenario.get("id"),
        "name": scenario.get("name", ""),
        "status": status,
        "criteria": criteria,
    }


def run_project_checker(project, project_checks):
    result = subprocess.run(
        [sys.executable, str(CHECKER), "--project", str(project), "--json"],
        capture_output=True,
        text=True,
    )
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return [("checker", False, f"checker failed: {result.stderr.strip() or result.stdout.strip()}")]
    out = []
    for item in data.get("checks", []):
        out.append((item["id"], bool(item["passed"]), item.get("detail", "")))
    if not data.get("checks"):
        out.append(("checker", False, data.get("error", "no checks returned")))
    return out


def format_text(result):
    lines = [f"Scenario {result.get('scenario')}: {result.get('name', '')}"]
    if result.get("error"):
        lines.append(f"ERROR: {result['error']}")
    passed = sum(1 for c in result.get("criteria", []) if c["passed"])
    total = len(result.get("criteria", []))
    lines.append(f"Status: {result.get('status', 'error')} ({passed}/{total} rubric checks)")
    lines.append("")
    for c in result.get("criteria", []):
        mark = "PASS" if c["passed"] else "FAIL"
        lines.append(f"{mark}  {c['id']}  -  {c.get('detail', '')}")
    lines.append("")
    lines.append("Note: heuristic rubric over recorded text. Read the transcript to judge quality.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True, help="Path to scenario JSON")
    parser.add_argument("--run-dir", required=True, help="Directory containing transcript.md")
    parser.add_argument("--project", default=None, help="Generated project directory (scenario H)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--output", default=None, help="Write result to this file")
    args = parser.parse_args()

    scenario = json.loads(Path(args.scenario).read_text(encoding="utf-8"))
    result = evaluate_run(scenario, args.run_dir, args.project)
    if args.format == "json":
        output = json.dumps(result, indent=2)
    else:
        output = format_text(result)
    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0 if result["status"] == "pass" else (2 if result["status"] == "error" else 1)


if __name__ == "__main__":
    sys.exit(main())
