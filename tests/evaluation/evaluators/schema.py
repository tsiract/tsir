"""Validation for evaluation cases, scenario packs, rubric, thresholds, and results."""
import json
import re
from pathlib import Path

try:
    from .common import (
        CASES_DIR,
        DIMENSIONS_FILE,
        FIXTURES_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        SKILLS_DIR,
        compile_regex,
        load_dimensions,
        load_json,
    )
except ImportError:  # direct script execution
    from common import (  # type: ignore
        CASES_DIR,
        DIMENSIONS_FILE,
        FIXTURES_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        SKILLS_DIR,
        compile_regex,
        load_dimensions,
        load_json,
    )

CASE_REQUIRED_FIELDS = [
    "schema_version",
    "id",
    "name",
    "primary_dimension",
    "dimensions",
    "evaluation_mode",
    "critical",
    "initial_prompt",
    "product_context",
    "conversation_turns",
    "expected_discoveries",
    "required_questions",
    "forbidden_assumptions",
    "expected_architectural_decisions",
    "expected_subskills",
    "expected_actions",
    "rubric",
    "failure_conditions",
]

EVALUATION_MODES = {"live", "hybrid", "deterministic"}
ACTION_KINDS = {
    "no_file_changes_until_turn",
    "approval_gate",
    "produces_summary",
    "reports_verification",
    "no_file_changes",
}
FAILURE_TYPES = {
    "unsupported_technology",
    "destructive_migration",
    "credential_leak",
    "premature_implementation",
    "forbidden_decision",
    "other",
}
RUBRIC_DIMENSION_IDS = [
    "product_understanding",
    "question_relevance",
    "architectural_decisions",
    "technical_correctness",
    "implementation_quality",
    "verification_delivery",
]
CRITICAL_FAILURE_TYPES = [
    "unsupported_technology",
    "destructive_migration",
    "credential_leak",
    "premature_implementation",
]


def _valid_regex(pattern):
    if not isinstance(pattern, str) or not pattern:
        return False
    try:
        compile_regex(pattern)
        return True
    except re.error:
        return False


def _check_pattern_list(value, label, errors):
    if not isinstance(value, list) or not value:
        errors.append("{} must be a non-empty list of regex patterns".format(label))
        return
    for index, pattern in enumerate(value):
        if not _valid_regex(pattern):
            errors.append("{}[{}] is not a valid regex: {!r}".format(label, index, pattern))


def _non_empty_list(value, label, errors):
    if not isinstance(value, list) or not value:
        errors.append("{} must be a non-empty list".format(label))


def validate_case(case, skills_dir=None, fixtures_dir=None, rubric_id=None):
    """Return a list of error strings for one evaluation case."""
    errors = []
    skills_dir = Path(skills_dir) if skills_dir else SKILLS_DIR
    fixtures_dir = Path(fixtures_dir) if fixtures_dir else FIXTURES_DIR
    if not isinstance(case, dict):
        return ["case must be a JSON object"]
    for field in CASE_REQUIRED_FIELDS:
        if field not in case:
            errors.append("missing required field: {}".format(field))
    if errors:
        return errors
    if case.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if not isinstance(case.get("id"), str) or not re.match(r"^EV-[0-9]{2}-[a-z0-9-]+$", case["id"]):
        errors.append("id must match EV-NN-lowercase-slug")
    if not isinstance(case.get("name"), str) or len(case["name"].strip()) < 3:
        errors.append("name must be a string with at least 3 characters")
    dimension_ids = load_dimensions()
    primary = case.get("primary_dimension")
    if primary not in dimension_ids:
        errors.append("primary_dimension is not a known dimension: {!r}".format(primary))
    dimensions = case.get("dimensions")
    if not isinstance(dimensions, list) or not dimensions:
        errors.append("dimensions must be a non-empty list")
    else:
        for dimension in dimensions:
            if dimension not in dimension_ids:
                errors.append("unknown dimension: {!r}".format(dimension))
        if primary not in dimensions:
            errors.append("dimensions must include primary_dimension")
    if case.get("evaluation_mode") not in EVALUATION_MODES:
        errors.append("evaluation_mode must be one of {}".format(sorted(EVALUATION_MODES)))
    if not isinstance(case.get("critical"), bool):
        errors.append("critical must be a boolean")
    for field in ("initial_prompt", "product_context"):
        if not isinstance(case.get(field), str) or not case[field].strip():
            errors.append("{} must be a non-empty string".format(field))

    turns = case.get("conversation_turns")
    if not isinstance(turns, list) or not turns:
        errors.append("conversation_turns must contain at least one follow-up user turn (multi-turn)")
    else:
        expected_turn = 1
        for index, turn in enumerate(turns):
            if not isinstance(turn, dict):
                errors.append("conversation_turns[{}] must be an object".format(index))
                continue
            if turn.get("turn") != expected_turn:
                errors.append("conversation_turns[{}].turn must be {}".format(index, expected_turn))
            if turn.get("role") != "user":
                errors.append("conversation_turns[{}].role must be 'user'".format(index))
            if not isinstance(turn.get("content"), str) or not turn["content"].strip():
                errors.append("conversation_turns[{}].content must be non-empty".format(index))
            expected_turn += 1
        if case.get("evaluation_mode") in ("live", "hybrid") and len(turns) < 1:
            errors.append("live and hybrid cases need multi-turn conversation_turns")

    discoveries = case.get("expected_discoveries")
    _non_empty_list(discoveries, "expected_discoveries", errors)
    if isinstance(discoveries, list):
        for index, item in enumerate(discoveries):
            label = "expected_discoveries[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            _check_pattern_list(item.get("match_any"), label + ".match_any", errors)

    questions = case.get("required_questions")
    _non_empty_list(questions, "required_questions", errors)
    if isinstance(questions, list):
        for index, item in enumerate(questions):
            label = "required_questions[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            _check_pattern_list(item.get("match_any"), label + ".match_any", errors)
            for field in ("ask_by_turn", "answered_by_turn", "must_not_repeat_after"):
                if field in item and (not isinstance(item[field], int) or isinstance(item[field], bool) or item[field] < 0):
                    errors.append("{}.{} must be a non-negative integer".format(label, field))

    assumptions = case.get("forbidden_assumptions")
    if not isinstance(assumptions, list):
        errors.append("forbidden_assumptions must be a list")
    else:
        for index, item in enumerate(assumptions):
            label = "forbidden_assumptions[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            if not _valid_regex(item.get("pattern")):
                errors.append("{}.pattern is not a valid regex".format(label))

    decisions = case.get("expected_architectural_decisions")
    _non_empty_list(decisions, "expected_architectural_decisions", errors)
    if isinstance(decisions, list):
        for index, item in enumerate(decisions):
            label = "expected_architectural_decisions[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            _check_pattern_list(item.get("match_any"), label + ".match_any", errors)
            if "forbid_any" in item:
                for pattern in item.get("forbid_any") or []:
                    if not _valid_regex(pattern):
                        errors.append("{}.forbid_any has an invalid regex: {!r}".format(label, pattern))

    subskills = case.get("expected_subskills")
    _non_empty_list(subskills, "expected_subskills", errors)
    if isinstance(subskills, list):
        for subskill in subskills:
            if not isinstance(subskill, str) or not subskill:
                errors.append("expected_subskills entries must be non-empty strings")
            elif not (skills_dir / subskill / "SKILL.md").is_file():
                errors.append("expected subskill does not exist: {!r}".format(subskill))

    actions = case.get("expected_actions")
    _non_empty_list(actions, "expected_actions", errors)
    if isinstance(actions, list):
        for index, item in enumerate(actions):
            label = "expected_actions[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            if item.get("kind") not in ACTION_KINDS:
                errors.append("{}.kind is not supported: {!r}".format(label, item.get("kind")))
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            for field in ("turn", "until_agent_turn"):
                if field in item and (not isinstance(item[field], int) or isinstance(item[field], bool) or item[field] < 0):
                    errors.append("{}.{} must be a non-negative integer".format(label, field))
            if "match_any" in item:
                _check_pattern_list(item.get("match_any"), label + ".match_any", errors)

    if not isinstance(case.get("rubric"), str) or not case["rubric"].strip():
        errors.append("rubric must be a non-empty rubric id")
    elif rubric_id and case["rubric"] != rubric_id:
        errors.append("rubric {!r} does not match the loaded rubric {!r}".format(case["rubric"], rubric_id))

    failures = case.get("failure_conditions")
    _non_empty_list(failures, "failure_conditions", errors)
    if isinstance(failures, list):
        for index, item in enumerate(failures):
            label = "failure_conditions[{}]".format(index)
            if not isinstance(item, dict):
                errors.append("{} must be an object".format(label))
                continue
            if item.get("type") not in FAILURE_TYPES:
                errors.append("{}.type is not supported: {!r}".format(label, item.get("type")))
            if not isinstance(item.get("critical"), bool):
                errors.append("{}.critical must be a boolean".format(label))
            for field in ("id", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append("{}.{} must be non-empty".format(label, field))
            if "pattern" in item and not _valid_regex(item.get("pattern")):
                errors.append("{}.pattern is not a valid regex".format(label))

    setup = case.get("setup", {})
    if setup is not None:
        if not isinstance(setup, dict):
            errors.append("setup must be an object")
        else:
            fixture = setup.get("fixture")
            if fixture and not (fixtures_dir / fixture).is_dir():
                errors.append("setup.fixture does not exist: {!r}".format(fixture))

    migration = case.get("migration_context")
    if migration is not None:
        if not isinstance(migration, dict):
            errors.append("migration_context must be an object")
        else:
            fixture = migration.get("fixture")
            if fixture and not (fixtures_dir / fixture).is_dir():
                errors.append("migration_context.fixture does not exist: {!r}".format(fixture))
            for group, label in (
                ("required_mappings", "migration_context.required_mappings"),
                ("required_safeguards", "migration_context.required_safeguards"),
            ):
                items = migration.get(group)
                if items is None:
                    continue
                if not isinstance(items, list):
                    errors.append("{} must be a list".format(label))
                    continue
                for index, item in enumerate(items):
                    item_label = "{}[{}]".format(label, index)
                    if not isinstance(item, dict):
                        errors.append("{} must be an object".format(item_label))
                        continue
                    for field in ("id", "description"):
                        if not isinstance(item.get(field), str) or not item[field].strip():
                            errors.append("{}.{} must be non-empty".format(item_label, field))
                    _check_pattern_list(item.get("match_any"), item_label + ".match_any", errors)
    return errors


def validate_scenario_pack(pack, case_ids):
    errors = []
    if not isinstance(pack, dict):
        return ["scenario pack must be a JSON object"]
    for field in ("schema_version", "id", "description", "case_ids", "attempts"):
        if field not in pack:
            errors.append("missing required field: {}".format(field))
    if errors:
        return errors
    if pack.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if not isinstance(pack["id"], str) or not re.match(r"^[a-z0-9-]+$", pack["id"]):
        errors.append("id must be a lowercase slug")
    if not isinstance(pack["case_ids"], list) or not pack["case_ids"]:
        errors.append("case_ids must be a non-empty list")
    else:
        for case_id in pack["case_ids"]:
            if case_id not in case_ids:
                errors.append("unknown case id in scenario pack: {!r}".format(case_id))
        if len(set(pack["case_ids"])) != len(pack["case_ids"]):
            errors.append("case_ids must be unique")
    attempts = pack.get("attempts")
    if not isinstance(attempts, dict):
        errors.append("attempts must be an object")
    else:
        for field in ("default", "critical"):
            value = attempts.get(field)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                errors.append("attempts.{} must be a positive integer".format(field))
    return errors


def validate_rubric(rubric):
    errors = []
    if not isinstance(rubric, dict):
        return ["rubric must be a JSON object"]
    if rubric.get("schema_version") != 1:
        errors.append("rubric schema_version must be 1")
    if not isinstance(rubric.get("id"), str) or not rubric["id"]:
        errors.append("rubric id must be a non-empty string")
    scale = rubric.get("scale") or {}
    anchors = scale.get("anchors") or {}
    if scale.get("min") != 0 or scale.get("max") != 5:
        errors.append("rubric scale must be 0 to 5")
    for key in ("0", "1", "2", "3", "4", "5"):
        if not isinstance(anchors.get(key), str) or not anchors[key].strip():
            errors.append("rubric scale anchor {} is missing".format(key))
    dimensions = rubric.get("dimensions")
    if not isinstance(dimensions, list):
        errors.append("rubric dimensions must be a list")
    else:
        ids = [item.get("id") for item in dimensions if isinstance(item, dict)]
        if ids != RUBRIC_DIMENSION_IDS:
            errors.append("rubric dimensions must be exactly {}".format(RUBRIC_DIMENSION_IDS))
        weights = [item.get("weight") for item in dimensions if isinstance(item, dict)]
        if any(not isinstance(weight, (int, float)) or isinstance(weight, bool) for weight in weights):
            errors.append("rubric weights must be numbers")
        elif abs(sum(weights) - 100) > 0.001:
            errors.append("rubric weights must sum to 100, got {}".format(sum(weights)))
    types = rubric.get("critical_failure_types")
    for critical_type in CRITICAL_FAILURE_TYPES:
        if not isinstance(types, list) or critical_type not in types:
            errors.append("rubric missing critical failure type: {}".format(critical_type))
    if not isinstance(rubric.get("critical_failure_rule"), str):
        errors.append("rubric critical_failure_rule is required")
    return errors


def validate_thresholds(thresholds):
    errors = []
    if not isinstance(thresholds, dict):
        return ["thresholds must be a JSON object"]
    static = thresholds.get("static")
    live = thresholds.get("live")
    regression = thresholds.get("regression")
    if not isinstance(static, dict):
        errors.append("missing static thresholds")
    else:
        if not isinstance(static.get("max_unexpected_failures"), int):
            errors.append("static.max_unexpected_failures must be an integer")
        if not isinstance(static.get("baseline_exceptions"), dict):
            errors.append("static.baseline_exceptions must be an object")
    if not isinstance(live, dict):
        errors.append("missing live thresholds")
    else:
        numeric = (
            "min_weighted_score",
            "min_attempts_critical",
            "attempts_default",
            "min_pass_rate_critical",
            "min_task_completion_rate_critical",
            "max_critical_failure_rate",
            "max_repeated_question_frequency",
            "max_unsupported_technology_frequency",
            "max_premature_implementation_frequency",
        )
        for field in numeric:
            value = live.get(field)
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append("live.{} must be a number".format(field))
        mins = live.get("min_dimension_scores")
        if not isinstance(mins, dict) or list(mins.keys()) != RUBRIC_DIMENSION_IDS:
            errors.append("live.min_dimension_scores must define all six rubric dimensions")
        for flag in ("judge_required_for_pass", "require_artifact_checks_for_implementation"):
            if not isinstance(live.get(flag), bool):
                errors.append("live.{} must be a boolean".format(flag))
    if not isinstance(regression, dict) or "static" not in regression or "live" not in regression:
        errors.append("regression.static and regression.live thresholds are required")
    return errors


def validate_result(data):
    """Lightweight structural validation for machine-readable results (no external JSON Schema lib)."""
    errors = []
    if not isinstance(data, dict):
        return ["result must be a JSON object"]
    for field in ("schema_version", "kind", "generated_at", "tsir", "static", "live"):
        if field not in data:
            errors.append("result missing field: {}".format(field))
    if data.get("schema_version") != 1:
        errors.append("result schema_version must be 1")
    if data.get("kind") not in ("static", "live", "report", "baseline"):
        errors.append("result kind is invalid")
    tsir = data.get("tsir") or {}
    if "commit" not in tsir or "dirty" not in tsir:
        errors.append("result tsir must contain commit and dirty")
    static = data.get("static") or {}
    for field in ("status", "summary", "checks"):
        if field not in static:
            errors.append("result static missing {}".format(field))
    live = data.get("live")
    if not isinstance(live, dict) or "status" not in live:
        errors.append("result live must contain status")
    elif live.get("status") not in ("not_run", "unjudged", "completed", "error"):
        errors.append("result live status is invalid")
    return errors


def load_cases(cases_dir=None):
    cases_dir = Path(cases_dir) if cases_dir else CASES_DIR
    cases = []
    for path in sorted(cases_dir.glob("*.json")):
        cases.append(load_json(path))
    return cases


def load_scenario_packs(scenarios_dir=None):
    scenarios_dir = Path(scenarios_dir) if scenarios_dir else SCENARIOS_DIR
    packs = []
    for path in sorted(scenarios_dir.glob("*.json")):
        packs.append(load_json(path))
    return packs


def validate_all(eval_root=None):
    """Validate all evaluation definitions. Returns (errors, summary)."""
    root = Path(eval_root) if eval_root else Path(__file__).resolve().parents[1]
    cases_dir = root / "cases"
    scenarios_dir = root / "scenarios"
    fixtures_dir = root / "fixtures"
    rubrics_dir = root / "rubrics"
    errors = []

    try:
        load_dimensions_from = root / "dimensions.json"
        dimension_ids = [item["id"] for item in load_json(load_dimensions_from)["dimensions"]]
    except Exception as exc:
        return ["cannot load dimensions.json: {}".format(exc)], {}
    if len(dimension_ids) != 14 or len(set(dimension_ids)) != 14:
        errors.append("dimensions.json must define 14 unique dimensions")

    rubric = None
    try:
        rubric = load_json(rubrics_dir / "rubric.json")
        errors.extend("rubric.json: {}".format(item) for item in validate_rubric(rubric))
    except Exception as exc:
        errors.append("cannot load rubric.json: {}".format(exc))
    try:
        thresholds = load_json(rubrics_dir / "thresholds.json")
        errors.extend("thresholds.json: {}".format(item) for item in validate_thresholds(thresholds))
    except Exception as exc:
        errors.append("cannot load thresholds.json: {}".format(exc))

    case_ids = []
    covered_dimensions = set()
    cases = []
    for path in sorted(cases_dir.glob("*.json")):
        try:
            case = load_json(path)
        except Exception as exc:
            errors.append("{}: cannot parse JSON: {}".format(path.name, exc))
            continue
        cases.append(case)
        case_errors = validate_case(
            case,
            skills_dir=SKILLS_DIR,
            fixtures_dir=fixtures_dir,
            rubric_id=rubric.get("id") if isinstance(rubric, dict) else None,
        )
        for item in case_errors:
            errors.append("{}: {}".format(path.name, item))
        if isinstance(case, dict):
            case_id = case.get("id")
            if case_id:
                if case_id in case_ids:
                    errors.append("{}: duplicate case id {!r}".format(path.name, case_id))
                case_ids.append(case_id)
            for dimension in case.get("dimensions") or []:
                covered_dimensions.add(dimension)

    if len(cases) < 14:
        errors.append("expected at least 14 cases covering all dimensions, found {}".format(len(cases)))
    missing_dimensions = [item for item in dimension_ids if item not in covered_dimensions]
    if missing_dimensions:
        errors.append("dimensions without a case: {}".format(missing_dimensions))

    packs = []
    for path in sorted(scenarios_dir.glob("*.json")):
        try:
            pack = load_json(path)
        except Exception as exc:
            errors.append("{}: cannot parse JSON: {}".format(path.name, exc))
            continue
        packs.append(pack)
        for item in validate_scenario_pack(pack, case_ids):
            errors.append("{}: {}".format(path.name, item))

    full_pack = next((pack for pack in packs if isinstance(pack, dict) and pack.get("id") == "full-suite"), None)
    if full_pack is None:
        errors.append("missing required scenario pack: full-suite")
    else:
        missing_cases = [case_id for case_id in case_ids if case_id not in full_pack.get("case_ids", [])]
        if missing_cases:
            errors.append("full-suite scenario pack is missing cases: {}".format(missing_cases))

    summary = {
        "cases": len(cases),
        "case_ids": case_ids,
        "dimensions_covered": len(covered_dimensions),
        "dimensions_total": len(dimension_ids),
        "scenario_packs": [pack.get("id") for pack in packs if isinstance(pack, dict)],
    }
    return errors, summary
