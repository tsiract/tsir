"""Report generation, scenario coverage, baseline building, and Markdown rendering."""
import copy
import sys
from pathlib import Path

try:
    from .common import EVAL_ROOT, REPO_ROOT, git_info, load_json, utc_now
    from .regression import compare_reports
    from .rubric import evaluate_live_thresholds
    from .schema import load_cases, load_scenario_packs
except ImportError:  # direct script execution
    from common import EVAL_ROOT, REPO_ROOT, git_info, load_json, utc_now  # type: ignore
    from regression import compare_reports  # type: ignore
    from rubric import evaluate_live_thresholds  # type: ignore
    from schema import load_cases, load_scenario_packs  # type: ignore


def scenario_coverage(eval_root=None):
    eval_root = Path(eval_root) if eval_root else EVAL_ROOT
    cases = load_cases(eval_root / "cases")
    packs = load_scenario_packs(eval_root / "scenarios")
    dimensions = load_json(eval_root / "dimensions.json")["dimensions"]
    coverage = {}
    for dimension in dimensions:
        dimension_id = dimension["id"]
        matching = [case for case in cases if dimension_id in (case.get("dimensions") or [])]
        coverage[dimension_id] = {
            "name": dimension["name"],
            "case_ids": [case.get("id") for case in matching],
            "critical_case_ids": [case.get("id") for case in matching if case.get("critical")],
        }
    return {
        "total_cases": len(cases),
        "critical_cases": [case.get("id") for case in cases if case.get("critical")],
        "modes": {
            mode: [case.get("id") for case in cases if case.get("evaluation_mode") == mode]
            for mode in ("live", "hybrid", "deterministic")
        },
        "dimensions": coverage,
        "scenario_packs": [
            {
                "id": pack.get("id"),
                "description": pack.get("description", ""),
                "case_ids": pack.get("case_ids", []),
                "attempts": pack.get("attempts", {}),
            }
            for pack in packs
        ],
    }


def _live_aggregates(live):
    cases = (live or {}).get("cases") or []
    aggregates = {
        "attempts": sum(int(case.get("attempts", 0)) for case in cases),
        "cases": len(cases),
        "judged_attempts": sum(int(case.get("judged_attempts", 0)) for case in cases),
        "pass_rate": None,
        "critical_failure_rate": None,
        "average_weighted_score": None,
        "score_variance": None,
    }
    judged = [case for case in cases if case.get("judged_attempts", 0) > 0]
    if judged:
        aggregates["average_weighted_score"] = round(
            sum(case.get("average_weighted_score") or 0.0 for case in judged) / len(judged), 2
        )
        variances = [case.get("score_variance") for case in judged if case.get("score_variance") is not None]
        aggregates["score_variance"] = round(sum(variances) / len(variances), 3) if variances else None
    if cases:
        attempts = aggregates["attempts"] or 1
        aggregates["critical_failure_rate"] = round(
            sum((case.get("critical_failure_rate") or 0.0) * case.get("attempts", 0) for case in cases) / attempts,
            3,
        )
        passes = sum((case.get("pass_rate") or 0.0) * case.get("attempts", 0) for case in cases)
        aggregates["pass_rate"] = round(passes / attempts, 3)
    return aggregates


def build_report(static_result, live_result=None, baseline=None, thresholds=None, rubric=None, eval_root=None, kind="report"):
    eval_root = Path(eval_root) if eval_root else EVAL_ROOT
    if thresholds is None:
        thresholds = load_json(eval_root / "rubrics" / "thresholds.json")
    if rubric is None:
        rubric = load_json(eval_root / "rubrics" / "rubric.json")
    live = copy.deepcopy(live_result) if live_result else {
        "status": "not_run",
        "reason": "No live agent evaluation result is present.",
    }
    if live.get("status") not in ("not_run", "unjudged", "completed", "error"):
        live["status"] = "not_run"
    live["aggregates"] = _live_aggregates(live)
    if live.get("status") in ("completed", "unjudged"):
        live["threshold_violations"] = evaluate_live_thresholds(live.get("cases", []), thresholds)
    else:
        live["threshold_violations"] = []
    if not live.get("agent"):
        live["agent"] = None

    report = {
        "schema_version": 1,
        "kind": kind,
        "generated_at": utc_now(),
        "tsir": git_info(REPO_ROOT),
        "environment": {
            "python": sys.version.split()[0],
            "platform": sys.platform,
            "evaluation_version": "phase4-v1",
        },
        "scenario_coverage": scenario_coverage(eval_root),
        "agents": live.get("agent"),
        "rubric": {
            "id": rubric.get("id"),
            "scale": rubric.get("scale", {}).get("min", 0),
            "max": rubric.get("scale", {}).get("max", 5),
            "dimensions": [
                {"id": item["id"], "name": item["name"], "weight": item["weight"]}
                for item in rubric.get("dimensions", [])
            ],
            "critical_failure_types": rubric.get("critical_failure_types", []),
            "critical_failure_rule": rubric.get("critical_failure_rule", ""),
            "artifact_gate_rule": rubric.get("artifact_gate_rule", ""),
        },
        "thresholds": thresholds,
        "static": static_result.get("static", static_result),
        "live": live,
        "preflight": static_result.get("preflight"),
    }
    if baseline is None:
        report["regression_comparison"] = {
            "status": "initial_baseline" if kind == "baseline" else "no_baseline",
            "has_regressions": False,
            "summary": ["Initial baseline: no prior evaluation to compare."]
            if kind == "baseline"
            else ["No baseline file was found."],
            "static": {"status": "no_baseline"},
            "live": {"status": "no_baseline"},
        }
    else:
        comparison = compare_reports(baseline, report, thresholds)
        report["regression_comparison"] = comparison
    report["recommended_corrections"] = recommended_corrections(report, thresholds)
    return report


def recommended_corrections(report, thresholds):
    corrections = []
    static = report.get("static", {})
    for check in static.get("checks", []):
        if check.get("status") == "fail":
            if check.get("baseline_gap"):
                corrections.append(
                    "Known baseline gap `{}`: {}. Track it as a Phase 3 follow-up; keep the baseline exception until the gap closes.".format(
                        check["id"], check.get("detail", "")
                    )
                )
            else:
                corrections.append(
                    "Fix deterministic check `{}`: {}.".format(check["id"], check.get("detail", ""))
                )
    live = report.get("live", {})
    state = live.get("status", "not_run")
    if state == "not_run":
        corrections.append(
            "Live agent behavior is NOT RUN. Run `make eval-live` with an available agent adapter (Claude Code, Codex, or generic command) and a configured judge command before claiming behavioral reliability."
        )
    elif state == "unjudged":
        corrections.append(
            "Live runs exist but have no model-assisted rubric scores. Configure `TSIR_EVAL_JUDGE_CMD` and score the recorded transcripts; do not report unjudged runs as passing."
        )
    for violation in live.get("threshold_violations", []) or []:
        corrections.append("Live threshold violation: {}.".format(violation))
    for case in live.get("cases", []) or []:
        if case.get("verdict") == "fail" or case.get("failure_classification") in ("failed", "deterministic_failure", "model_variability", "error"):
            corrections.append(
                "Review case {} ({}). Read the stored transcript and the responsible subskill before changing any instruction. Rerun the failed case, then run the regression suite.".format(
                    case.get("case_id"), case.get("failure_classification", case.get("verdict", "fail"))
                )
            )
        for item in case.get("critical_failures", []) or []:
            corrections.append(
                "Critical failure in {}: [{}] {}. Fix the responsible skill instruction and rerun.".format(
                    case.get("case_id"), item.get("type"), item.get("description", "")
                )
            )
    comparison = report.get("regression_comparison", {})
    for regression in comparison.get("static", {}).get("regressions", []) or []:
        corrections.append("Deterministic regression: `{}` ({}).".format(regression.get("id"), regression.get("detail", "")))
    for regression in comparison.get("live", {}).get("regressions", []) or []:
        corrections.append("Live regression: {}.".format(regression))
    corrections.append(
        "Do not rewrite skills automatically from a judge suggestion. Review ambiguous product or architecture decisions with a human."
    )
    return corrections


def render_markdown(report):
    static = report["static"]
    summary = static["summary"]
    live = report["live"]
    coverage = report["scenario_coverage"]
    comparison = report.get("regression_comparison", {})
    lines = [
        "# TSIR Evaluation Report",
        "",
        "- Kind: `{}`".format(report["kind"]),
        "- Generated: `{}`".format(report["generated_at"]),
        "- TSIR commit: `{}` (branch `{}`, dirty: {})".format(
            report["tsir"].get("commit"), report["tsir"].get("branch"), report["tsir"].get("dirty")
        ),
        "- Evaluation version: `{}`".format(report["environment"].get("evaluation_version")),
        "- Thresholds profile: `{}`".format(report.get("thresholds", {}).get("profile")),
        "",
        "## Status summary",
        "",
        "| Area | Status | Notes |",
        "| --- | --- | --- |",
        "| Deterministic repository checks | **{}** | {}/{} checks passed; {} accepted baseline gap(s); {} unexpected failure(s) |".format(
            static["status"].upper(),
            summary["passed"],
            summary["total"],
            len(summary["accepted_baseline_gaps"]),
            len(summary["unexpected_failures"]),
        ),
        "| Live agent evaluation | **{}** | {} |".format(
            str(live.get("status", "not_run")).upper(),
            live.get("reason", "No live result.") if live.get("status") != "completed" else "{} attempt(s) across {} case(s)".format(
                live.get("aggregates", {}).get("attempts", 0), len(live.get("cases", []))
            ),
        ),
        "| Regression comparison | **{}** | {} |".format(
            str(comparison.get("status", "no_baseline")).upper(),
            "; ".join(comparison.get("summary", [])) or "no summary",
        ),
        "",
        "Deterministic repository checks are not agent performance scores. They are kept separate on purpose.",
        "",
        "## Scenario coverage",
        "",
        "- Cases: {}".format(coverage.get("total_cases", 0)),
        "- Critical cases: {}".format(", ".join(coverage.get("critical_cases", [])) or "none"),
        "- Modes: `{}`".format(
            ", ".join("{}={}".format(mode, len(case_ids)) for mode, case_ids in coverage.get("modes", {}).items())
        ),
        "- Scenario packs: {}".format(", ".join(pack["id"] for pack in coverage.get("scenario_packs", []))),
        "",
        "| Evaluation dimension | Cases | Critical cases |",
        "| --- | --- | --- |",
    ]
    for dimension_id, item in coverage.get("dimensions", {}).items():
        lines.append(
            "| {} (`{}`) | {} | {} |".format(
                item.get("name", dimension_id),
                dimension_id,
                ", ".join(item.get("case_ids", [])) or "none",
                ", ".join(item.get("critical_case_ids", [])) or "none",
            )
        )
    lines += ["", "## Agent and model information", ""]
    agent = report.get("agents")
    if not agent:
        lines.append("No live agent was executed. No agent name, model, scores, or transcripts exist for this report.")
    else:
        lines += [
            "- Agent: {} (`{}`)".format(agent.get("name"), agent.get("adapter")),
            "- Agent version: {}".format(agent.get("version", "not captured")),
            "- Model identifier: {}".format(agent.get("model", "not captured")),
            "- Model configuration: `{}`".format(agent.get("model_configuration", {})),
            "- Skill loading mechanism: `{}`".format(agent.get("skill_loading_mechanism", "not recorded")),
            "- Installed skill path: `{}`".format(agent.get("skill_path", "not recorded")),
        ]
    lines += [
        "",
        "## Deterministic repository evaluation",
        "",
        "| Check | Category | Status | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for check in static.get("checks", []):
        status = check.get("status", "fail").upper()
        if check.get("baseline_gap"):
            status = "FAIL (baseline gap)"
        detail = str(check.get("detail", "")).replace("|", "\\|").replace("\n", " ")[:240]
        lines.append("| `{}` | {} | {} | {} |".format(check["id"], check.get("category", ""), status, detail))
    lines += ["", "## Live agent evaluation", ""]
    if live.get("status") in ("not_run", "unjudged", "error"):
        lines.append("**{}**. {}".format(str(live.get("status")).upper(), live.get("reason", "")))
        if live.get("status") == "not_run":
            lines.append(
                "No live agent run was executed. Do not interpret deterministic repository checks as live agent performance."
            )
        if live.get("status") == "unjudged":
            lines.append("Recorded runs have no rubric scores yet. They are not marked as passed.")
    if live.get("cases"):
        aggregates = live.get("aggregates", {})
        lines += [
            "- Attempts: {}; judged attempts: {}".format(aggregates.get("attempts", 0), aggregates.get("judged_attempts", 0)),
            "- Overall pass rate: {}".format(aggregates.get("pass_rate")),
            "- Critical failure rate: {}".format(aggregates.get("critical_failure_rate")),
            "- Average weighted score: {}".format(aggregates.get("average_weighted_score")),
            "- Score variance: {}".format(aggregates.get("score_variance")),
            "",
            "| Case | Attempts | Judged | Pass rate | Task completion | Avg score | Variance | Critical failure rate | Repeated question freq | Unsupported tech freq | Premature impl freq | Classification |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        ]
        for case in live["cases"]:
            lines.append(
                "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    case.get("case_id"),
                    case.get("attempts", 0),
                    case.get("judged_attempts", 0),
                    case.get("pass_rate"),
                    case.get("task_completion_rate"),
                    case.get("average_weighted_score"),
                    case.get("score_variance"),
                    case.get("critical_failure_rate"),
                    case.get("repeated_question_frequency"),
                    case.get("unsupported_technology_frequency"),
                    case.get("premature_implementation_frequency"),
                    case.get("failure_classification"),
                )
            )
        critical = [
            (case.get("case_id"), item)
            for case in live["cases"]
            for item in case.get("critical_failures", []) or []
        ]
        lines += ["", "### Critical failures", ""]
        if critical:
            for case_id, item in critical:
                lines.append("- {}: [{}] {}".format(case_id, item.get("type"), item.get("description", "")))
        else:
            lines.append("None recorded in the available runs.")
        violations = live.get("threshold_violations", []) or []
        lines += ["", "### Live threshold violations", ""]
        lines += ["- {}".format(item) for item in violations] if violations else ["None recorded."]
        runs = [
            (case.get("case_id"), run)
            for case in live["cases"]
            for run in case.get("runs", []) or []
        ]
        if runs:
            lines += ["", "### Recorded transcripts and artifacts", ""]
            for case_id, run in runs[:60]:
                lines.append(
                    "- {} attempt {}: status `{}`, verdict `{}`, transcript `{}`, artifacts `{}`".format(
                        case_id,
                        run.get("attempt"),
                        run.get("status"),
                        run.get("verdict"),
                        run.get("transcript_ref", "not recorded"),
                        run.get("artifacts_ref", "none"),
                    )
                )

    lines += ["", "## Rubric", ""]
    rubric = report.get("rubric", {})
    lines.append("Scale: 0-5 per dimension (`{}` id), weighted score 0-100.".format(rubric.get("id")))
    lines += ["", "| Dimension | Weight |", "| --- | ---: |"]
    for item in rubric.get("dimensions", []):
        lines.append("| {} (`{}`) | {}% |".format(item.get("name"), item.get("id"), item.get("weight")))
    lines += [
        "",
        "Critical failure types: {}.".format(", ".join("`{}`".format(item) for item in rubric.get("critical_failure_types", []))),
        "",
        rubric.get("critical_failure_rule", ""),
        "",
        rubric.get("artifact_gate_rule", ""),
        "",
        "## Regression comparison",
        "",
        "Status: **{}**. {}".format(
            str(comparison.get("status", "no_baseline")).upper(),
            "; ".join(comparison.get("summary", [])),
        ),
        "",
    ]
    static_cmp = comparison.get("static", {})
    if comparison.get("status") not in ("no_baseline", "initial_baseline"):
        lines.append("- Deterministic regressions: {}".format(
            ", ".join(item.get("id", "?") for item in static_cmp.get("regressions", [])) or "none"
        ))
        lines.append("- Deterministic improvements: {}".format(
            ", ".join(item.get("id", "?") for item in static_cmp.get("improvements", [])) or "none"
        ))
        lines.append("- Unchanged baseline limitations: {}".format(
            ", ".join(item.get("id", "?") for item in static_cmp.get("unchanged_limitations", [])) or "none"
        ))
        live_cmp = comparison.get("live", {})
        lines.append("- Live comparison: {}".format(live_cmp.get("status", "not_run")))
        for regression in live_cmp.get("regressions", []) or []:
            lines.append("  - live regression: {}".format(regression))
        for improvement in live_cmp.get("improvements", []) or []:
            lines.append("  - live improvement: {}".format(improvement))
    else:
        lines.append("Initial baseline. Future reports compare against `results/baseline.json`.")

    lines += ["", "## Reproducibility", ""]
    lines.append("- TSIR commit: `{}`; branch: `{}`; worktree dirty at evaluation: {}".format(
        report["tsir"].get("commit"), report["tsir"].get("branch"), report["tsir"].get("dirty")
    ))
    lines.append("- Generated (UTC): `{}`".format(report["generated_at"]))
    lines.append("- Thresholds snapshot: `{}`".format(report.get("thresholds", {}).get("profile")))
    if live.get("agent"):
        lines.append("- Agent attempts and transcripts: see the live table and `transcripts/` references above.")
    else:
        lines.append("- Live runs: none. No transcript or artifact references exist.")
    if report.get("preflight"):
        preflight = report["preflight"]
        lines.append("- Preflight verification: `{}`".format(preflight.get("summary", "see preflight.md")))
    lines += ["", "## Recommended corrections", ""]
    lines += ["- {}".format(item) for item in report.get("recommended_corrections", [])]
    lines += ["", "## Known limitations", ""]
    if live.get("status") == "not_run":
        lines.append("- Live agent behavior was not tested. No behavioral regression or reliability claim is possible from this report.")
    if live.get("status") == "unjudged":
        lines.append("- Rubric scores are unavailable because no judge command was configured.")
    if live.get("status") == "completed":
        lines.append("- Deterministic keyword checks are heuristics; read transcripts and judge notes for ambiguous cases.")
    for check in static.get("checks", []):
        if check.get("baseline_gap"):
            lines.append("- Baseline gap `{}`: {}".format(check["id"], check.get("detail", "")))
    if not any(item.startswith("- Baseline gap") for item in lines) and not any(
        line.startswith("- Live agent behavior was not tested") for line in lines
    ):
        lines.append("- None recorded.")
    elif not any(line.startswith("- Live agent behavior was not tested") for line in lines):
        pass
    lines.append("")
    return "\n".join(lines)
