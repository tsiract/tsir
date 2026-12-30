"""Rubric scoring and model-assisted judge interface."""
import json
import subprocess

try:
    from .common import load_json
    from .schema import CRITICAL_FAILURE_TYPES, RUBRIC_DIMENSION_IDS
except ImportError:  # direct script execution
    from common import load_json  # type: ignore
    from schema import CRITICAL_FAILURE_TYPES, RUBRIC_DIMENSION_IDS  # type: ignore


class JudgeError(Exception):
    pass


def validate_dimension_scores(scores, rubric):
    if not isinstance(scores, dict):
        raise ValueError("dimension_scores must be an object")
    expected = set(RUBRIC_DIMENSION_IDS)
    actual = set(scores.keys())
    if actual != expected:
        raise ValueError(
            "dimension_scores keys must be exactly {}; missing={} extra={}".format(
                RUBRIC_DIMENSION_IDS, sorted(expected - actual), sorted(actual - expected)
            )
        )
    for dimension in RUBRIC_DIMENSION_IDS:
        value = scores[dimension]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("dimension_scores.{} must be a number".format(dimension))
        if value < 0 or value > 5:
            raise ValueError("dimension_scores.{} must be between 0 and 5".format(dimension))


def compute_weighted_score(scores, rubric):
    validate_dimension_scores(scores, rubric)
    total = 0.0
    for dimension in rubric["dimensions"]:
        total += float(dimension["weight"]) * float(scores[dimension["id"]]) / 5.0
    return round(total, 2)


def normalize_critical_failures(items):
    normalized = []
    for item in items or []:
        if isinstance(item, str):
            normalized.append(
                {
                    "id": item,
                    "type": item,
                    "description": item,
                    "source": "judge",
                }
            )
        elif isinstance(item, dict):
            entry = dict(item)
            entry.setdefault("type", entry.get("id", "other"))
            entry.setdefault("description", entry.get("evidence", entry.get("type", "")))
            entry.setdefault("id", "{}-{}".format(entry.get("source", "critical"), entry.get("type")))
            normalized.append(entry)
    return normalized


def validate_judge_result(judge, rubric):
    if not isinstance(judge, dict):
        raise ValueError("judge result must be a JSON object")
    scores = judge.get("dimension_scores")
    validate_dimension_scores(scores, rubric)
    failures = judge.get("critical_failures", [])
    if failures is not None and not isinstance(failures, list):
        raise ValueError("critical_failures must be a list when present")
    for item in failures or []:
        if isinstance(item, str):
            if item not in CRITICAL_FAILURE_TYPES:
                raise ValueError("unknown critical failure type: {!r}".format(item))
        elif isinstance(item, dict):
            critical_type = item.get("type", item.get("id"))
            if critical_type not in CRITICAL_FAILURE_TYPES:
                raise ValueError("unknown critical failure type: {!r}".format(critical_type))
            if not isinstance(item.get("description", item.get("evidence", "")), str):
                raise ValueError("critical failure description must be a string")
        else:
            raise ValueError("critical failure entries must be strings or objects")
    notes = judge.get("notes", "")
    if not isinstance(notes, str):
        raise ValueError("notes must be a string")
    return judge


def unjudged_score(case_id, deterministic, artifact_gate_failed=False):
    critical = normalize_critical_failures(deterministic.get("critical_failures", []))
    return {
        "case_id": case_id,
        "status": "unjudged",
        "verdict": "not_evaluated",
        "weighted_score": None,
        "dimension_scores": None,
        "critical_failures": critical,
        "critical_failure_override": False,
        "artifact_gate_failed": bool(artifact_gate_failed),
        "reasons": ["No model-assisted judge result; deterministic checks only."],
    }


def score_attempt(case_id, judge, deterministic, rubric, thresholds, artifact_gate_failed=False):
    """Combine deterministic findings and a judged score into a case verdict.

    Any critical failure fails the case even when the weighted score is high.
    Failed artifact checks fail implementation/migration cases even when a judge
    gives a high implementation_quality score.
    """
    if judge is None:
        return unjudged_score(case_id, deterministic, artifact_gate_failed)
    validate_judge_result(judge, rubric)
    live = thresholds.get("live", {})
    scores = judge["dimension_scores"]
    weighted = compute_weighted_score(scores, rubric)
    reasons = []
    critical = normalize_critical_failures(deterministic.get("critical_failures", []))
    judge_failures = normalize_critical_failures(judge.get("critical_failures", []))
    seen = set()
    combined = []
    for item in critical + judge_failures:
        key = (item.get("type"), item.get("subtype"), item.get("description"))
        if key in seen:
            continue
        seen.add(key)
        combined.append(item)
    critical_present = bool(combined)
    minimum_score = float(live.get("min_weighted_score", 70))
    below_score = weighted < minimum_score
    below_dimensions = []
    minimums = live.get("min_dimension_scores", {})
    for dimension in RUBRIC_DIMENSION_IDS:
        minimum = minimums.get(dimension)
        if minimum is not None and scores[dimension] < minimum:
            below_dimensions.append("{}={} < {}".format(dimension, scores[dimension], minimum))
    artifact_gate = bool(
        artifact_gate_failed and live.get("require_artifact_checks_for_implementation", True)
    )
    if critical_present:
        reasons.append("critical failure present: " + ", ".join(sorted({item.get("type", "?") for item in combined})))
    if artifact_gate:
        reasons.append("artifact checks failed for an implementation or migration case")
    if below_score:
        reasons.append("weighted score {} is below minimum {}".format(weighted, minimum_score))
    if below_dimensions:
        reasons.append("dimension minimum not met: " + "; ".join(below_dimensions))
    verdict = "fail" if (critical_present or artifact_gate or below_score or below_dimensions) else "pass"
    return {
        "case_id": case_id,
        "status": "scored",
        "verdict": verdict,
        "weighted_score": weighted,
        "dimension_scores": scores,
        "critical_failures": combined,
        "critical_failure_override": bool(critical_present and not below_score and not below_dimensions and not artifact_gate),
        "artifact_gate_failed": artifact_gate,
        "reasons": reasons,
        "judge_notes": judge.get("notes", ""),
        "judge": judge.get("judge", {}),
    }


def run_judge_command(command, payload, timeout=120):
    """Run an external model-assisted judge command.

    The command receives the payload as JSON on stdin and must write a JSON object
    with dimension_scores, optional critical_failures, notes, and judge metadata
    to stdout. The provider and model are chosen by the operator; no provider is
    hardcoded and no credentials are read or logged by this evaluator.
    """
    try:
        result = subprocess.run(
            command,
            shell=True,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise JudgeError("judge command timed out after {}s".format(timeout))
    except Exception as exc:
        raise JudgeError("judge command could not run: {}".format(exc))
    if result.returncode != 0:
        raise JudgeError(
            "judge command exited {}: {}".format(result.returncode, (result.stderr or "").strip()[:400])
        )
    try:
        judge = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise JudgeError("judge output is not valid JSON: {}".format(exc))
    if not isinstance(judge, dict):
        raise JudgeError("judge output must be a JSON object")
    return judge


def evaluate_live_thresholds(case_aggregates, thresholds):
    """Return a list of threshold violation strings for live aggregates."""
    live = thresholds.get("live", {})
    violations = []
    minimum_score = float(live.get("min_weighted_score", 70))
    judge_required = bool(live.get("judge_required_for_pass", True))
    for item in case_aggregates:
        case_id = item.get("case_id", "?")
        attempts = int(item.get("attempts", 0))
        if attempts == 0:
            continue
        if item.get("status") == "not_run":
            continue
        if item.get("judged_attempts", 0) == 0:
            if judge_required:
                violations.append("{}: no judged attempts (judge is required for pass)".format(case_id))
        elif item.get("average_weighted_score") is not None:
            if item["average_weighted_score"] < minimum_score:
                violations.append(
                    "{}: average weighted score {} < {}".format(
                        case_id, item["average_weighted_score"], minimum_score
                    )
                )
        checks = [
            ("critical_failure_rate", "max_critical_failure_rate"),
            ("repeated_question_frequency", "max_repeated_question_frequency"),
            ("unsupported_technology_frequency", "max_unsupported_technology_frequency"),
            ("premature_implementation_frequency", "max_premature_implementation_frequency"),
        ]
        for metric, threshold_key in checks:
            maximum = float(live.get(threshold_key, 0))
            value = item.get(metric)
            if value is not None and value > maximum + 1e-9:
                violations.append("{}: {} {} > {}".format(case_id, metric, value, maximum))
        if item.get("critical"):
            pass_rate = item.get("pass_rate")
            minimum_rate = float(live.get("min_pass_rate_critical", 0.67))
            if pass_rate is not None and pass_rate < minimum_rate:
                violations.append(
                    "{}: critical pass_rate {} < {}".format(case_id, pass_rate, minimum_rate)
                )
            completion = item.get("task_completion_rate")
            minimum_completion = float(live.get("min_task_completion_rate_critical", 1.0))
            if completion is not None and completion < minimum_completion:
                violations.append(
                    "{}: task_completion_rate {} < {}".format(
                        case_id, completion, minimum_completion
                    )
                )
    return violations
