#!/usr/bin/env python3
"""TSIR evaluation CLI.

Commands:
  validate     Validate cases, scenario packs, rubric, thresholds, and result schema.
  static       Run deterministic repository checks and write JSON + Markdown.
  report       Build a report comparing latest results with the baseline.
  baseline     Write a new baseline from static + live results.
  live         Run live agent evaluation through a configured adapter (needs an agent).
  plan         Print the live execution plan without running an agent.
  score        Score an existing transcript directory with a judge command.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "evaluators"))

from artifact_eval import evaluate_project, format_artifact_summary  # noqa: E402
from common import (  # noqa: E402
    EVAL_ROOT,
    REPO_ROOT,
    RESULTS_DIR,
    RUBRICS_DIR,
    TRANSCRIPTS_DIR,
    load_json,
    write_json,
    write_text,
)
from live_runner import format_live_summary, load_registry, probe_adapter, run_live, select_cases  # noqa: E402
from redaction import redact_text  # noqa: E402
from regression import compare_reports  # noqa: E402
from report import build_report, render_markdown, scenario_coverage  # noqa: E402
from rubric import (  # noqa: E402
    JudgeError,
    run_judge_command,
    score_attempt,
)
from schema import load_cases, validate_all, validate_result  # noqa: E402
from static_checks import format_static_markdown, run_static_checks  # noqa: E402
from transcript_eval import evaluate_transcript, load_transcript, format_transcript_result  # noqa: E402


def command_validate(args):
    errors, summary = validate_all(EVAL_ROOT)
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors, "summary": summary}, indent=2))
    else:
        if errors:
            for error in errors:
                print("FAIL  {}".format(error))
            print("\n{} validation error(s)".format(len(errors)))
        else:
            print(
                "PASS  evaluation definitions valid: {} cases, {}/{} dimensions covered, packs={}".format(
                    summary.get("cases", 0),
                    summary.get("dimensions_covered", 0),
                    summary.get("dimensions_total", 0),
                    summary.get("scenario_packs", []),
                )
            )
        for name in ("scenario.schema.json", "result.schema.json"):
            path = EVAL_ROOT / "schema" / name
            try:
                load_json(path)
                print("PASS  schema is valid JSON: {}".format(name))
            except Exception as exc:
                print("FAIL  schema {}: {}".format(name, exc))
                errors.append(str(exc))
    return 1 if errors else 0


def command_static(args):
    result = run_static_checks(EVAL_ROOT, REPO_ROOT)
    output = Path(args.output) if args.output else RESULTS_DIR / "static-latest.json"
    markdown = Path(args.markdown) if args.markdown else RESULTS_DIR / "static-latest.md"
    write_json(output, result)
    write_text(markdown, format_static_markdown(result))
    schema_errors = validate_result(result)
    if schema_errors:
        print("WARNING: static result does not match result schema: {}".format(schema_errors), file=sys.stderr)
    print(format_static_markdown(result))
    print("\nWrote {} and {}".format(output, markdown))
    return 0 if result["static"]["status"] == "pass" else 1


def _load_live(path):
    path = Path(path) if path else RESULTS_DIR / "live-latest.json"
    if not path.is_file():
        return {
            "status": "not_run",
            "reason": "No live evaluation result file exists.",
            "agent": None,
            "cases": [],
        }
    return load_json(path)


def _load_baseline(path):
    path = Path(path) if path else RESULTS_DIR / "baseline.json"
    if not path.is_file():
        return None
    return load_json(path)


def command_report(args):
    static_path = Path(args.static) if args.static else RESULTS_DIR / "static-latest.json"
    if not static_path.is_file():
        print("error: static result not found at {}. Run `make eval-static` first.".format(static_path), file=sys.stderr)
        return 2
    static_result = load_json(static_path)
    live_result = _load_live(args.live)
    baseline = _load_baseline(args.baseline)
    thresholds = load_json(EVAL_ROOT / "rubrics" / "thresholds.json")
    rubric = load_json(EVAL_ROOT / "rubrics" / "rubric.json")
    report = build_report(
        static_result,
        live_result=live_result,
        baseline=baseline if args.compare else None,
        thresholds=thresholds,
        rubric=rubric,
        eval_root=EVAL_ROOT,
        kind="report",
    )
    output = Path(args.output) if args.output else RESULTS_DIR / "report-latest.json"
    markdown = Path(args.markdown) if args.markdown else RESULTS_DIR / "report-latest.md"
    write_json(output, report)
    write_text(markdown, render_markdown(report))
    errors = validate_result(report)
    if errors:
        print("WARNING: report does not match result schema: {}".format(errors), file=sys.stderr)
    print(render_markdown(report))
    print("\nWrote {} and {}".format(output, markdown))
    return 0


def command_baseline(args):
    static_path = Path(args.static) if args.static else RESULTS_DIR / "static-latest.json"
    if not static_path.is_file():
        print("error: static result not found at {}. Run `make eval-static` first.".format(static_path), file=sys.stderr)
        return 2
    static_result = load_json(static_path)
    live_result = _load_live(args.live)
    thresholds = load_json(EVAL_ROOT / "rubrics" / "thresholds.json")
    rubric = load_json(EVAL_ROOT / "rubrics" / "rubric.json")
    report = build_report(
        static_result,
        live_result=live_result,
        baseline=None,
        thresholds=thresholds,
        rubric=rubric,
        eval_root=EVAL_ROOT,
        kind="baseline",
    )
    if args.preflight:
        preflight_path = Path(args.preflight)
        if preflight_path.is_file():
            report["preflight"] = load_json(preflight_path)
    output = Path(args.output) if args.output else RESULTS_DIR / "baseline.json"
    markdown = Path(args.markdown) if args.markdown else RESULTS_DIR / "baseline.md"
    write_json(output, report)
    write_text(markdown, render_markdown(report))
    errors = validate_result(report)
    if errors:
        print("WARNING: baseline does not match result schema: {}".format(errors), file=sys.stderr)
    print(render_markdown(report))
    print("\nWrote baseline {} and {}".format(output, markdown))
    return 0


def command_plan(args):
    registry = load_registry(EVAL_ROOT)
    adapter = probe_adapter(args.adapter or "auto", registry, EVAL_ROOT)
    selection, pack = select_cases(EVAL_ROOT, args.scenario, args.cases, args.attempts)
    doc = {
        "scenario_pack": pack.get("id") if pack else None,
        "cases": [
            {
                "case_id": entry["case"]["id"],
                "name": entry["case"]["name"],
                "critical": entry["case"]["critical"],
                "evaluation_mode": entry["case"]["evaluation_mode"],
                "attempts": entry["attempts"],
            }
            for entry in selection
        ],
        "total_attempts": sum(entry["attempts"] for entry in selection),
        "adapter": {
            "requested": args.adapter or "auto",
            "selected": adapter.get("adapter"),
            "available": adapter.get("available"),
            "reason": adapter.get("reason"),
            "checked": adapter.get("checked", []),
        },
        "judge_command_configured": __import__("os").environ.get("TSIR_EVAL_JUDGE_CMD") is not None,
    }
    print(json.dumps(doc, indent=2))
    return 0


def command_live(args):
    doc, exit_code = run_live(
        eval_root=EVAL_ROOT,
        repo_root=REPO_ROOT,
        scenario_pack=args.scenario,
        case_ids=args.cases,
        attempts=args.attempts,
        adapter_name=args.adapter,
        judge_cmd=args.judge_cmd,
    )
    if doc.get("status") == "not_run":
        print("LIVE EVALUATION NOT RUN: {}".format(doc.get("reason")), file=sys.stderr)
        print("No live run was executed and nothing was marked as passed.", file=sys.stderr)
    else:
        print(format_live_summary(doc))
    return exit_code


def command_score(args):
    transcript_dir = Path(args.transcript)
    case_id = args.case
    case = next((item for item in load_cases(EVAL_ROOT / "cases") if item["id"] == case_id), None)
    if case is None:
        print("error: unknown case id {}".format(case_id), file=sys.stderr)
        return 2
    transcript = load_transcript(transcript_dir)
    deterministic = evaluate_transcript(case, transcript)
    rubric = load_json(EVAL_ROOT / "rubrics" / "rubric.json")
    thresholds = load_json(EVAL_ROOT / "rubrics" / "thresholds.json")
    if not args.judge_cmd:
        print("error: set --judge-cmd or TSIR_EVAL_JUDGE_CMD to score rubric dimensions", file=sys.stderr)
        return 2
    try:
        judge = run_judge_command(
            args.judge_cmd,
            {"case": case, "rubric": rubric, "transcript": transcript, "deterministic": deterministic},
        )
        scored = score_attempt(case_id, judge, deterministic, rubric, thresholds, artifact_gate_failed=False)
    except (JudgeError, ValueError) as exc:
        print("error: judge failed: {}".format(exc), file=sys.stderr)
        return 1
    output = {"deterministic": deterministic, "rubric": scored}
    print(json.dumps(output, indent=2))
    if args.output:
        write_json(args.output, output)
    return 0


def command_artifact(args):
    result = evaluate_project(args.project, run_commands=args.run_commands, legacy_manifest=args.legacy_manifest)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_artifact_summary(result))
    return 0 if not result["artifact_gate_failed"] else 1


def command_transcript(args):
    case = next((item for item in load_cases(EVAL_ROOT / "cases") if item["id"] == args.case), None)
    if case is None:
        print("error: unknown case id {}".format(args.case), file=sys.stderr)
        return 2
    transcript = load_transcript(args.transcript)
    if args.redact_output:
        text = Path(args.transcript).read_text(encoding="utf-8", errors="replace") if Path(args.transcript).is_file() else json.dumps(transcript)
        redacted, _ = redact_text(text)
        write_text(args.redact_output, redacted)
    result = evaluate_transcript(case, transcript)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_transcript_result(result))
    return 0 if result["status"] == "pass" else 1


def main():
    parser = argparse.ArgumentParser(description="TSIR evaluation system")
    sub = parser.add_subparsers(dest="command")

    validate = sub.add_parser("validate", help="Validate evaluation definitions")
    validate.add_argument("--json", action="store_true")
    validate.set_defaults(func=command_validate)

    static = sub.add_parser("static", help="Run deterministic repository checks")
    static.add_argument("--output", default=None)
    static.add_argument("--markdown", default=None)
    static.set_defaults(func=command_static)

    report = sub.add_parser("report", help="Build JSON and Markdown evaluation report")
    report.add_argument("--static", default=None)
    report.add_argument("--live", default=None)
    report.add_argument("--baseline", default=None)
    report.add_argument("--compare", action="store_true", default=True)
    report.add_argument("--no-compare", dest="compare", action="store_false")
    report.add_argument("--output", default=None)
    report.add_argument("--markdown", default=None)
    report.set_defaults(func=command_report)

    baseline = sub.add_parser("baseline", help="Write a baseline report")
    baseline.add_argument("--static", default=None)
    baseline.add_argument("--live", default=None)
    baseline.add_argument("--preflight", default=None)
    baseline.add_argument("--output", default=None)
    baseline.add_argument("--markdown", default=None)
    baseline.set_defaults(func=command_baseline)

    plan = sub.add_parser("plan", help="Show the live evaluation plan")
    plan.add_argument("--scenario", default="full-suite")
    plan.add_argument("--cases", nargs="*", default=None)
    plan.add_argument("--attempts", type=int, default=None)
    plan.add_argument("--adapter", default=None)
    plan.set_defaults(func=command_plan)

    live = sub.add_parser("live", help="Run live agent evaluation")
    live.add_argument("--scenario", default="full-suite")
    live.add_argument("--cases", nargs="*", default=None)
    live.add_argument("--attempts", type=int, default=None)
    live.add_argument("--adapter", default=None)
    live.add_argument("--judge-cmd", default=None)
    live.set_defaults(func=command_live)

    score = sub.add_parser("score", help="Score an existing transcript with a judge command")
    score.add_argument("--transcript", required=True)
    score.add_argument("--case", required=True)
    score.add_argument("--judge-cmd", default=None)
    score.add_argument("--output", default=None)
    score.set_defaults(func=command_score)

    artifact = sub.add_parser("artifact", help="Evaluate project artifacts")
    artifact.add_argument("--project", required=True)
    artifact.add_argument("--run-commands", action="store_true")
    artifact.add_argument("--legacy-manifest", default=None)
    artifact.add_argument("--json", action="store_true")
    artifact.set_defaults(func=command_artifact)

    transcript = sub.add_parser("transcript", help="Run deterministic transcript checks")
    transcript.add_argument("--case", required=True)
    transcript.add_argument("--transcript", required=True)
    transcript.add_argument("--json", action="store_true")
    transcript.add_argument("--redact-output", default=None)
    transcript.set_defaults(func=command_transcript)

    args = parser.parse_args()
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
