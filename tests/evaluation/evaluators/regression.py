"""Regression comparison between a baseline evaluation and a current evaluation."""
import copy


def _static_from(document):
    if document is None:
        return None
    if isinstance(document, dict):
        if "static" in document and isinstance(document["static"], dict):
            return document["static"]
        if "checks" in document and "status" in document:
            return document
    return None


def _live_from(document):
    if isinstance(document, dict) and isinstance(document.get("live"), dict):
        return document["live"]
    return None


def compare_static(baseline_static, current_static, thresholds):
    static_rules = (thresholds.get("regression", {}) or {}).get("static", {})
    allow_new = bool(static_rules.get("allow_new_failures", False))
    allow_flip = bool(static_rules.get("allow_pass_to_fail", False))
    result = {
        "status": "compared",
        "regressions": [],
        "new_failures": [],
        "improvements": [],
        "resolved_failures": [],
        "unchanged_limitations": [],
        "added_checks": [],
        "removed_checks": [],
        "ok": True,
    }
    baseline = _static_from(baseline_static)
    current = _static_from(current_static)
    if baseline is None:
        result["status"] = "no_baseline"
        return result
    if current is None:
        result["status"] = "error"
        result["ok"] = False
        result["errors"] = ["current static result is missing"]
        return result

    old_checks = {item["id"]: item for item in baseline.get("checks", [])}
    new_checks = {item["id"]: item for item in current.get("checks", [])}
    for check_id in sorted(new_checks):
        if check_id not in old_checks:
            result["added_checks"].append(check_id)
            if new_checks[check_id].get("status") == "fail":
                entry = {"id": check_id, "detail": new_checks[check_id].get("detail", "")}
                if allow_new:
                    result["unchanged_limitations"].append(entry)
                else:
                    result["new_failures"].append(entry)
                    result["regressions"].append(entry)
    for check_id in sorted(old_checks):
        if check_id not in new_checks:
            result["removed_checks"].append(check_id)
            continue
        old_status = old_checks[check_id].get("status")
        new_status = new_checks[check_id].get("status")
        if old_status == new_status:
            if new_status == "fail":
                result["unchanged_limitations"].append(
                    {"id": check_id, "detail": new_checks[check_id].get("detail", "")}
                )
            continue
        if old_status == "pass" and new_status == "fail":
            entry = {"id": check_id, "detail": new_checks[check_id].get("detail", "")}
            result["regressions"].append(entry)
            result["new_failures"].append(entry)
            continue
        if old_status == "fail" and new_status == "pass":
            result["improvements"].append(
                {"id": check_id, "detail": new_checks[check_id].get("detail", "")}
            )
            result["resolved_failures"].append(check_id)
    result["ok"] = not result["regressions"] or (allow_new and allow_flip)
    if result["regressions"] and not result["ok"]:
        result["status"] = "regression"
    return result


def _case_map(live):
    cases = {}
    for item in (live or {}).get("cases", []) or []:
        if isinstance(item, dict) and item.get("case_id"):
            cases[item["case_id"]] = item
    return cases


def compare_live(baseline_live, current_live, thresholds):
    rules = (thresholds.get("regression", {}) or {}).get("live", {})
    max_score_drop = float(rules.get("max_weighted_score_drop", 0.5))
    max_rate_drop = float(rules.get("max_pass_rate_drop", 0.1))
    max_critical_increase = float(rules.get("max_critical_failure_rate_increase", 0.0))
    allow_new_critical = bool(rules.get("allow_new_critical_failures", False))
    result = {
        "status": "not_run",
        "regressions": [],
        "improvements": [],
        "newly_run": [],
        "unchanged": [],
        "note": "",
        "ok": True,
    }
    baseline_state = (baseline_live or {}).get("status", "not_run")
    current_state = (current_live or {}).get("status", "not_run")
    if current_state in ("not_run", None):
        result["ok"] = True
        result["status"] = "live_not_rerun" if baseline_state not in ("not_run", None) else "unchanged_not_run"
        result["note"] = "No live agent run in the current result."
        return result
    if baseline_state in ("not_run", None):
        result["status"] = "first_live_run"
        result["newly_run"] = sorted(_case_map(current_live).keys())
        result["note"] = "No baseline live run exists; this is the first live evaluation."
        return result
    if baseline_state in ("unjudged", "error"):
        result["status"] = "baseline_unusable"
        result["note"] = "Baseline live result is {}; comparisons are limited.".format(baseline_state)
        result["newly_run"] = sorted(_case_map(current_live).keys())
        return result
    old_cases = _case_map(baseline_live)
    new_cases = _case_map(current_live)
    for case_id in sorted(new_cases):
        if case_id not in old_cases:
            result["newly_run"].append(case_id)
            continue
        old = old_cases[case_id]
        new = new_cases[case_id]
        old_critical = {item.get("type") for item in old.get("critical_failures", [])}
        new_critical = {item.get("type") for item in new.get("critical_failures", [])}
        introduced = sorted(new_critical - old_critical)
        if introduced:
            entry = {"case_id": case_id, "critical_failure_types": introduced}
            result["regressions"].append(entry)
        old_cf = old.get("critical_failure_rate") or 0.0
        new_cf = new.get("critical_failure_rate") or 0.0
        if new_cf - old_cf > max_critical_increase + 1e-9:
            result["regressions"].append(
                {
                    "case_id": case_id,
                    "metric": "critical_failure_rate",
                    "before": old_cf,
                    "after": new_cf,
                }
            )
        old_pass = old.get("pass_rate")
        new_pass = new.get("pass_rate")
        if old_pass is not None and new_pass is not None:
            if old_pass - new_pass > max_rate_drop + 1e-9:
                result["regressions"].append(
                    {"case_id": case_id, "metric": "pass_rate", "before": old_pass, "after": new_pass}
                )
            elif new_pass - old_pass > 1e-9:
                result["improvements"].append(
                    {"case_id": case_id, "metric": "pass_rate", "before": old_pass, "after": new_pass}
                )
        old_score = old.get("average_weighted_score")
        new_score = new.get("average_weighted_score")
        if old_score is not None and new_score is not None:
            if old_score - new_score > max_score_drop + 1e-9:
                result["regressions"].append(
                    {
                        "case_id": case_id,
                        "metric": "average_weighted_score",
                        "before": old_score,
                        "after": new_score,
                    }
                )
            elif new_score - old_score > 1e-9:
                result["improvements"].append(
                    {
                        "case_id": case_id,
                        "metric": "average_weighted_score",
                        "before": old_score,
                        "after": new_score,
                    }
                )
        if not any(entry.get("case_id") == case_id for entry in result["regressions"]):
            result["unchanged"].append(case_id)
    result["ok"] = not result["regressions"] or allow_new_critical
    result["status"] = "regression" if result["regressions"] else "compared"
    result["note"] = "Live comparisons use recorded attempts; missing attempts are not treated as passes."
    return result


def compare_reports(baseline, current, thresholds):
    result = {
        "status": "no_baseline",
        "static": {"status": "no_baseline"},
        "live": {"status": "no_baseline"},
        "has_regressions": False,
        "summary": [],
    }
    baseline_static = _static_from(baseline)
    if baseline_static is None:
        return result
    current_static = _static_from(current)
    static_cmp = compare_static(baseline_static, current_static, thresholds)
    live_cmp = compare_live(_live_from(baseline), _live_from(current), thresholds)
    result["static"] = static_cmp
    result["live"] = live_cmp
    has_regressions = bool(static_cmp.get("regressions")) or bool(live_cmp.get("regressions"))
    if live_cmp.get("status") == "live_not_rerun" and baseline_static is not None:
        result["status"] = "compared_live_not_rerun"
    else:
        result["status"] = "compared"
    result["has_regressions"] = has_regressions
    summary = []
    static_reg = len(static_cmp.get("regressions", []))
    static_imp = len(static_cmp.get("improvements", []))
    static_unchanged = len(static_cmp.get("unchanged_limitations", []))
    if static_reg:
        summary.append("{} deterministic regression(s)".format(static_reg))
    if static_imp:
        summary.append("{} deterministic improvement(s)".format(static_imp))
    if static_unchanged:
        summary.append("{} unchanged baseline limitation(s)".format(static_unchanged))
    live_reg = len(live_cmp.get("regressions", []))
    if live_reg:
        summary.append("{} live regression(s)".format(live_reg))
    if live_cmp.get("status") == "live_not_rerun":
        summary.append("live evaluation not rerun")
    if not summary:
        summary.append("no differences from baseline")
    result["summary"] = summary
    return result
