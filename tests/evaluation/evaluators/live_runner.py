"""Agent-independent live evaluation runner with transcripts, redaction, and scoring."""
import copy
import datetime
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    from .artifact_eval import evaluate_project
    from .common import (
        CASES_DIR,
        EVAL_ROOT,
        FIXTURES_DIR,
        REPO_ROOT,
        RESULTS_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        TRANSCRIPTS_DIR,
        git_info,
        load_json,
        utc_now,
        write_json,
        write_text,
    )
    from .redaction import redact_text, redact_value
    from .report import _live_aggregates
    from .rubric import evaluate_live_thresholds, run_judge_command, score_attempt, unjudged_score, JudgeError
    from .schema import load_cases, load_scenario_packs
    from .transcript_eval import evaluate_transcript
except ImportError:  # direct script execution
    from artifact_eval import evaluate_project  # type: ignore
    from common import (  # type: ignore
        CASES_DIR,
        EVAL_ROOT,
        FIXTURES_DIR,
        REPO_ROOT,
        RESULTS_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        TRANSCRIPTS_DIR,
        git_info,
        load_json,
        utc_now,
        write_json,
        write_text,
    )
    from redaction import redact_text, redact_value  # type: ignore
    from report import _live_aggregates  # type: ignore
    from rubric import (  # type: ignore
        evaluate_live_thresholds,
        run_judge_command,
        score_attempt,
        unjudged_score,
        JudgeError,
    )
    from schema import load_cases, load_scenario_packs  # type: ignore
    from transcript_eval import evaluate_transcript  # type: ignore

ARTIFACT_SKIP_DIRS = {
    ".git",
    "node_modules",
    "target",
    "dist",
    "build",
    ".wrangler",
    ".dev",
    ".svelte-kit",
    ".build",
    ".turbo",
    "data",
    ".claude",
    ".agents",
}
TEXT_EXTS = {".ts", ".tsx", ".js", ".svelte", ".rs", ".toml", ".json", ".jsonc", ".md", ".sql", ".html", ".css", ".sh", ".yml", ".yaml", ".example", ".txt"}


def default_registry_path(eval_root=None):
    return (Path(eval_root) if eval_root else EVAL_ROOT) / "adapters" / "registry.json"


def load_registry(eval_root=None):
    return load_json(default_registry_path(eval_root))


def probe_adapter(name, registry=None, eval_root=None):
    registry = registry or load_registry(eval_root)
    adapters = registry.get("adapters", {})
    env_flags = os.environ.get("TSIR_EVAL_AGENT_FLAGS", "")

    def probe_one(adapter_id):
        config = adapters.get(adapter_id)
        if not config:
            return {
                "adapter": adapter_id,
                "name": adapter_id,
                "available": False,
                "reason": "unknown adapter id: {}".format(adapter_id),
                "script": None,
            }
        command = config.get("command")
        command_env = config.get("command_env")
        version = config.get("version")
        available = False
        reason = ""
        if command_env:
            value = os.environ.get(command_env, "").strip()
            available = bool(value)
            reason = "{} is set".format(command_env) if available else "{} is not set".format(command_env)
            if not version:
                version = "env:{}".format(command_env)
        elif command:
            path = shutil.which(command)
            if path:
                available = True
                reason = "{} found at {}".format(command, path)
                try:
                    result = subprocess.run(
                        [path] + list(config.get("version_args") or []),
                        capture_output=True,
                        text=True,
                        timeout=15,
                    )
                    first = ((result.stdout or "") + "\n" + (result.stderr or "")).strip().splitlines()
                    version = first[0].strip() if first else "unknown"
                except Exception as exc:
                    version = "unknown ({})".format(exc)
            else:
                reason = "`{}` not found on PATH".format(command)
        model_env = config.get("model_env") or "TSIR_EVAL_MODEL"
        model_value = os.environ.get(model_env) or config.get("default_model")
        model = model_value or "not captured (adapter default)"
        skill_path = config.get("skill_path")
        return {
            "adapter": adapter_id,
            "name": config.get("name", adapter_id),
            "available": available,
            "reason": reason,
            "command": command or command_env,
            "version": version or "unknown",
            "model": model,
            "model_configuration": {
                "adapter": adapter_id,
                "model_env": model_env,
                "model_env_set": bool(os.environ.get(model_env)),
                "flags_env": "TSIR_EVAL_AGENT_FLAGS",
                "flags": env_flags,
                "note": "Only non-secret model and flag settings are recorded.",
            },
            "flags": env_flags,
            "install_agent": config.get("install_agent", "agents"),
            "skill_loading_mechanism": config.get("skill_loading_mechanism", "installed skill + explicit prompt preamble"),
            "skill_path": skill_path,
            "script": str((Path(eval_root) if eval_root else EVAL_ROOT) / config.get("script", ""))
            if config.get("script")
            else None,
        }

    if name in (None, "", "auto"):
        checked = []
        for adapter_id in ("claude-code", "codex", "generic"):
            info = probe_one(adapter_id)
            checked.append({"adapter": adapter_id, "available": info["available"], "reason": info["reason"]})
            if info["available"]:
                info["checked"] = checked
                return info
        return {
            "adapter": None,
            "name": "none",
            "available": False,
            "reason": "No supported agent adapter is available. Checked: "
            + "; ".join("{} ({})".format(item["adapter"], item["reason"]) for item in checked),
            "checked": checked,
            "script": None,
        }
    info = probe_one(name)
    info["checked"] = [{"adapter": name, "available": info["available"], "reason": info["reason"]}]
    return info


def select_cases(eval_root, scenario_pack=None, case_ids=None, attempts_override=None):
    cases = {case["id"]: case for case in load_cases(Path(eval_root) / "cases")}
    pack = None
    if scenario_pack:
        packs = {item.get("id"): item for item in load_scenario_packs(Path(eval_root) / "scenarios")}
        if scenario_pack not in packs:
            raise ValueError("unknown scenario pack: {}".format(scenario_pack))
        pack = packs[scenario_pack]
        selected_ids = list(pack.get("case_ids", []))
    elif case_ids:
        selected_ids = list(case_ids)
    else:
        raise ValueError("set scenario_pack or case_ids")
    missing = [case_id for case_id in selected_ids if case_id not in cases]
    if missing:
        raise ValueError("unknown case ids: {}".format(missing))
    thresholds = load_json(Path(eval_root) / "rubrics" / "thresholds.json")
    selection = []
    for case_id in selected_ids:
        case = cases[case_id]
        if attempts_override:
            attempts = int(attempts_override)
        elif pack:
            pack_attempts = pack.get("attempts", {})
            attempts = int(pack_attempts.get("critical" if case.get("critical") else "default", 1))
        else:
            attempts = int(
                thresholds.get("live", {}).get("min_attempts_critical", 3)
                if case.get("critical")
                else thresholds.get("live", {}).get("attempts_default", 1)
            )
        selection.append({"case": case, "attempts": max(1, attempts)})
    return selection, pack


def _git(workspace, args):
    return subprocess.run(
        ["git", "-C", str(workspace)] + list(args),
        capture_output=True,
        text=True,
        timeout=60,
    )


def _git_status(workspace):
    result = _git(workspace, ["status", "--porcelain"])
    changed = []
    for line in (result.stdout or "").splitlines():
        if not line.strip():
            continue
        path = line[3:].strip() if len(line) > 3 else line.strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        path = path.strip('"')
        if path:
            changed.append(path)
    return changed


def _display_ref(path, eval_root, repo_root):
    """Return a repo-relative reference when possible, else an absolute path."""
    target = Path(path).resolve()
    for base in (Path(repo_root), Path(eval_root), Path(eval_root).parent):
        try:
            return str(target.relative_to(Path(base).resolve()))
        except ValueError:
            continue
    return str(target)


def _unique_run_dir(transcripts_dir, base):
    candidate = transcripts_dir / base
    counter = 2
    while candidate.exists():
        candidate = transcripts_dir / "{}-{}".format(base, counter)
        counter += 1
    candidate.mkdir(parents=True, exist_ok=False)
    return candidate


def _install_tsir(repo_root, workspace, install_agent):
    result = subprocess.run(
        ["make", "-s", "-C", str(repo_root), "install", "TARGET={}".format(workspace), "AGENT={}".format(install_agent)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        raise RuntimeError("TSIR install failed: {}".format((result.stderr or result.stdout or "").strip()[:400]))


def _copy_artifacts(workspace, dest):
    def ignore(directory, names):
        ignored = set()
        for name in names:
            if name in ARTIFACT_SKIP_DIRS:
                ignored.add(name)
            elif name.endswith((".sqlite", ".sqlite-wal", ".sqlite-shm")):
                ignored.add(name)
        return ignored

    shutil.copytree(str(workspace), str(dest), ignore=ignore, symlinks=False)


def _redact_artifacts(artifacts_dir):
    counts = {}
    for path in sorted(Path(artifacts_dir).rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_EXTS and path.name not in (".gitignore", ".env.example", ".dev.vars.example"):
            continue
        try:
            if path.stat().st_size > 400000:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        redacted, found = redact_text(text)
        if found:
            path.write_text(redacted, encoding="utf-8")
            for kind, number in found.items():
                counts[kind] = counts.get(kind, 0) + number
    return counts


def _render_transcript_md(transcript):
    lines = [
        "# Evaluation Transcript",
        "",
        "- Case: `{}`".format(transcript.get("case_id")),
        "- Run: `{}`".format(transcript.get("run_id", "")),
        "- Redacted: {}".format(bool(transcript.get("redaction", {}).get("applied"))),
        "",
    ]
    for index, turn in enumerate(transcript.get("turns", [])):
        lines += ["## User", "", str(turn.get("user", "")), "", "## Agent", "", str(turn.get("agent", "")), ""]
        if turn.get("stderr"):
            lines += ["### Agent stderr (turn {})".format(index), "", "```text", str(turn.get("stderr", ""))[:4000], "```", ""]
        if turn.get("error"):
            lines += ["### Agent error (turn {})".format(index), "", str(turn.get("error", "")), ""]
    if transcript.get("changes"):
        lines += ["## Repository changes", ""] + ["- `{}`".format(item) for item in transcript["changes"][:100]] + [""]
    return "\n".join(lines)


def _merge_artifact_result(deterministic, artifact_result):
    if artifact_result is None:
        return deterministic
    merged = copy.deepcopy(deterministic)
    merged["artifact"] = artifact_result
    for check in artifact_result.get("checks", []):
        merged["checks"].append(
            {
                "id": "artifact:{}".format(check["id"]),
                "kind": "artifact",
                "description": check.get("description", ""),
                "passed": check.get("passed", False),
                "detail": check.get("detail", ""),
            }
        )
    existing = merged.get("critical_failures", [])
    seen = {(item.get("type"), item.get("subtype"), item.get("id")) for item in existing}
    for item in artifact_result.get("critical_failures", []):
        key = (item.get("type"), item.get("subtype"), item.get("id"))
        if key not in seen:
            existing.append(item)
            seen.add(key)
    merged["critical_failures"] = existing
    merged["artifact_gate_failed"] = bool(artifact_result.get("artifact_gate_failed"))
    failed = [check for check in merged.get("checks", []) if not check.get("passed")]
    if merged.get("status") == "error":
        merged["status"] = "fail"
    elif failed or merged["critical_failures"]:
        merged["status"] = "fail"
    else:
        merged["status"] = "pass"
    metrics = merged.setdefault("metrics", {})
    metrics["checks_total"] = len(merged.get("checks", []))
    metrics["checks_passed"] = len(merged.get("checks", [])) - len(failed)
    metrics["checks_failed"] = len(failed)
    return merged


def run_attempt(case, attempt, adapter_info, options):
    """Run one live attempt for one case and return a run record."""
    eval_root = Path(options["eval_root"])
    repo_root = Path(options["repo_root"])
    transcripts_dir = Path(options["transcripts_dir"])
    thresholds = options["thresholds"]
    rubric = options["rubric"]
    fixtures_dir = Path(options.get("fixtures_dir") or FIXTURES_DIR)
    timeout = int(options.get("timeout") or thresholds.get("live", {}).get("turn_timeout_seconds", 300))
    judge_cmd = options.get("judge_cmd")
    started_at = utc_now()
    base_id = "{}-{}-{}-a{}".format(
        datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S"),
        adapter_info.get("adapter") or "agent",
        case["id"],
        attempt,
    )
    if options.get("transcripts_dir_override"):
        transcripts_dir = Path(options["transcripts_dir_override"])
    run_dir = _unique_run_dir(transcripts_dir, base_id)
    run_id = run_dir.name

    workspace = Path(tempfile.mkdtemp(prefix="tsir-eval-{}-".format(case["id"])))
    setup = case.get("setup") or {}
    fixture = setup.get("fixture")
    turns = []
    turn_changes = []
    status = "completed"
    error_message = ""
    artifacts_ref = None
    artifact_result = None
    redaction_counts = {}
    steps = []
    try:
        _git(workspace, ["init", "-q"])
        _git(workspace, ["config", "user.email", "evaluation@tsir.test"])
        _git(workspace, ["config", "user.name", "TSIR Evaluation"])
        if fixture:
            fixture_path = fixtures_dir / fixture
            if not fixture_path.is_dir():
                raise RuntimeError("fixture not found: {}".format(fixture))
            shutil.copytree(str(fixture_path), str(workspace), dirs_exist_ok=True)
        install_agent = adapter_info.get("install_agent", "agents")
        _install_tsir(repo_root, workspace, install_agent)
        _git(workspace, ["add", "-A"])
        _git(workspace, ["commit", "-q", "-m", "chore: evaluation baseline"])
        skill_rel = adapter_info.get("skill_path") or (
            ".claude/skills/tsir" if install_agent == "claude" else ".agents/skills/tsir"
        )
        skill_dir = workspace / skill_rel
        preamble = (
            "Follow the TSIR skill for this task. Read {skill}/SKILL.md first and load only the "
            "subskills you need for the current stage.\n\n".format(skill=skill_rel)
        )
        history_path = run_dir / ".history.json"
        script = adapter_info.get("script")
        user_turns = [case["initial_prompt"]] + [item["content"] for item in case.get("conversation_turns", [])]
        for turn_index, user_content in enumerate(user_turns):
            prompt = preamble + user_content
            write_json(history_path, {"turns": turns, "case_id": case["id"]})
            env = os.environ.copy()
            env.update(
                {
                    "EVAL_PROMPT": prompt,
                    "EVAL_USER_PROMPT": user_content,
                    "EVAL_TURN": str(turn_index),
                    "EVAL_CONTINUATION": "0" if turn_index == 0 else "1",
                    "EVAL_WORKDIR": str(workspace),
                    "EVAL_TSIR_SKILLS_DIR": str(skill_dir),
                    "EVAL_MODEL": str(adapter_info.get("model") or ""),
                    "EVAL_AGENT_FLAGS": str(adapter_info.get("flags") or ""),
                    "EVAL_HISTORY_FILE": str(history_path),
                    "EVAL_RUN_DIR": str(run_dir),
                }
            )
            started = time.time()
            turn_error = ""
            stdout = ""
            stderr = ""
            exit_code = 0
            if not script or not Path(script).is_file():
                turn_error = "adapter script not found: {}".format(script)
                exit_code = 2
            else:
                try:
                    result = subprocess.run(
                        ["sh", str(script)],
                        cwd=str(workspace),
                        env=env,
                        capture_output=True,
                        text=True,
                        timeout=timeout,
                    )
                    stdout = result.stdout or ""
                    stderr = result.stderr or ""
                    exit_code = result.returncode
                    if exit_code != 0:
                        turn_error = "adapter exited with code {}".format(exit_code)
                except subprocess.TimeoutExpired as exc:
                    stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
                    stderr = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
                    exit_code = 124
                    turn_error = "turn timed out after {}s".format(timeout)
                except Exception as exc:
                    exit_code = 1
                    turn_error = "adapter invocation failed: {}".format(exc)
            duration = round(time.time() - started, 3)
            turn_record = {
                "turn": turn_index,
                "user": user_content,
                "agent": stdout.strip(),
                "stderr": stderr.strip()[:8000],
                "exit_code": exit_code,
                "duration_seconds": duration,
            }
            if turn_error:
                turn_record["error"] = turn_error
            turns.append(turn_record)
            steps.append(
                {
                    "turn": turn_index,
                    "exit_code": exit_code,
                    "duration_seconds": duration,
                    "error": turn_error,
                }
            )
            turn_changes.append(_git_status(workspace))
            if turn_error:
                status = "agent-error"
                error_message = turn_error
                break
        final_changes = _git_status(workspace)
        completed_turns = sum(1 for turn in turns if turn.get("exit_code") == 0 and "error" not in turn)
        expected_turns = len(user_turns)

        expects_artifacts = (
            bool(setup.get("copy_artifacts"))
            or bool(setup.get("project_checks"))
            or case.get("primary_dimension") in ("new_project_generation", "legacy_migration")
        )
        legacy_manifest = None
        migration_fixture = (case.get("migration_context") or {}).get("fixture") or fixture
        if migration_fixture:
            candidate = fixtures_dir / migration_fixture / "manifest.json"
            if candidate.is_file():
                legacy_manifest = candidate
        if expects_artifacts:
            artifacts_dir = run_dir / "artifacts"
            _copy_artifacts(workspace, artifacts_dir)
            artifacts_ref = _display_ref(artifacts_dir, eval_root, repo_root)
            artifact_result = evaluate_project(
                artifacts_dir,
                run_commands=bool(setup.get("project_checks")),
                timeout=int(options.get("artifact_command_timeout", 600)),
                legacy_manifest=legacy_manifest,
                case=case,
            )
            artifact_run_counts = _redact_artifacts(artifacts_dir)
            for kind, number in artifact_run_counts.items():
                redaction_counts[kind] = redaction_counts.get(kind, 0) + number
            if artifact_run_counts:
                write_json(run_dir / "artifacts-redaction.json", {"counts": artifact_run_counts})
        elif legacy_manifest:
            artifact_result = evaluate_project(
                workspace,
                run_commands=False,
                legacy_manifest=legacy_manifest,
                case=case,
            )

        transcript = {
            "schema_version": 1,
            "case_id": case["id"],
            "run_id": run_id,
            "turns": turns,
            "turn_changes": turn_changes,
            "changes": final_changes,
            "meta": {
                "skills_loaded": None,
                "adapter": adapter_info.get("adapter"),
                "agent": adapter_info.get("name"),
                "turn_preamble": preamble,
                "expected_turns": expected_turns,
                "completed_turns": completed_turns,
            },
        }
        redacted_turns, turn_counts = redact_value(transcript["turns"])
        redacted_tc, tc_counts = redact_value(turn_changes)
        redacted_changes, change_counts = redact_value(final_changes)
        redacted_meta, meta_counts = redact_value(transcript["meta"])
        for source in (turn_counts, tc_counts, change_counts, meta_counts):
            for kind, number in source.items():
                redaction_counts[kind] = redaction_counts.get(kind, 0) + number
        transcript = {
            "schema_version": 1,
            "case_id": case["id"],
            "run_id": run_id,
            "turns": redacted_turns,
            "turn_changes": redacted_tc,
            "changes": redacted_changes,
            "meta": redacted_meta,
            "redaction": {"applied": True, "counts": redaction_counts},
        }
        deterministic = evaluate_transcript(case, transcript, fixture_dir=fixtures_dir / migration_fixture if migration_fixture else None)
        deterministic = _merge_artifact_result(deterministic, artifact_result)
        if status == "completed" and completed_turns != expected_turns:
            status = "agent-error"
            error_message = "not all turns completed"

        rubric_result = None
        if judge_cmd:
            try:
                judge_payload = {
                    "case": case,
                    "rubric": rubric,
                    "transcript": transcript,
                    "deterministic": deterministic,
                }
                judge = run_judge_command(judge_cmd, judge_payload, timeout=int(options.get("judge_timeout", 120)))
                rubric_result = score_attempt(
                    case["id"],
                    judge,
                    deterministic,
                    rubric,
                    thresholds,
                    artifact_gate_failed=bool(deterministic.get("artifact_gate_failed")),
                )
            except (JudgeError, ValueError) as exc:
                rubric_result = {
                    "case_id": case["id"],
                    "status": "error",
                    "verdict": "error",
                    "weighted_score": None,
                    "dimension_scores": None,
                    "critical_failures": deterministic.get("critical_failures", []),
                    "critical_failure_override": False,
                    "artifact_gate_failed": bool(deterministic.get("artifact_gate_failed")),
                    "reasons": ["judge failed: {}".format(exc)],
                }
        else:
            rubric_result = unjudged_score(
                case["id"], deterministic, artifact_gate_failed=bool(deterministic.get("artifact_gate_failed"))
            )

        finished_at = utc_now()
        agent_meta = {
            "adapter": adapter_info.get("adapter"),
            "name": adapter_info.get("name"),
            "version": adapter_info.get("version"),
            "model": adapter_info.get("model"),
            "model_configuration": adapter_info.get("model_configuration"),
            "skill_loading_mechanism": adapter_info.get("skill_loading_mechanism"),
            "skill_path": skill_rel,
            "flags": adapter_info.get("flags") or "",
        }
        meta = {
            "schema_version": 1,
            "run_id": run_id,
            "case_id": case["id"],
            "name": case.get("name", ""),
            "attempt": attempt,
            "status": status,
            "error": error_message,
            "started_at": started_at,
            "finished_at": finished_at,
            "tsir": git_info(repo_root),
            "agent": agent_meta,
            "skill_loading_mechanism": adapter_info.get("skill_loading_mechanism"),
            "fixture": fixture,
            "turns": {"expected": expected_turns, "completed": completed_turns, "steps": steps},
            "transcript_ref": _display_ref(run_dir / "transcript.json", eval_root, repo_root),
            "artifacts_ref": artifacts_ref,
            "redaction": {"applied": True, "counts": redaction_counts},
            "environment": {"python": sys.version.split()[0], "platform": platform.system()},
        }
        evaluation = {
            "schema_version": 1,
            "run_id": run_id,
            "case_id": case["id"],
            "status": status,
            "deterministic": deterministic,
            "rubric": rubric_result,
            "artifact_gate_failed": bool(deterministic.get("artifact_gate_failed")),
        }
        write_json(run_dir / "transcript.json", transcript)
        write_text(run_dir / "transcript.md", _render_transcript_md(transcript))
        write_json(run_dir / "meta.json", meta)
        write_json(run_dir / "evaluation.json", evaluation)
        if history_path.exists():
            history_path.unlink()
        return {
            "run_id": run_id,
            "attempt": attempt,
            "status": status,
            "error": error_message,
            "verdict": rubric_result.get("verdict"),
            "weighted_score": rubric_result.get("weighted_score"),
            "dimension_scores": rubric_result.get("dimension_scores"),
            "deterministic_status": deterministic.get("status"),
            "artifact_gate_failed": bool(deterministic.get("artifact_gate_failed")),
            "critical_failures": rubric_result.get("critical_failures", deterministic.get("critical_failures", [])),
            "metrics": deterministic.get("metrics", {}),
            "subskills": deterministic.get("subskills", {}),
            "reasons": rubric_result.get("reasons", []),
            "turns_expected": expected_turns,
            "turns_completed": completed_turns,
            "transcript_ref": meta["transcript_ref"],
            "artifacts_ref": artifacts_ref,
            "run_dir": str(run_dir),
        }
    finally:
        shutil.rmtree(str(workspace), ignore_errors=True)


def _aggregate_case(case, runs, thresholds):
    attempts = len(runs)
    completed_full = [run for run in runs if run["status"] == "completed" and run["turns_completed"] == run["turns_expected"]]
    det_passes = [run for run in runs if run["deterministic_status"] == "pass"]
    judged = [run for run in runs if run["verdict"] in ("pass", "fail") and run["weighted_score"] is not None]
    passes = [run for run in judged if run["verdict"] == "pass"]
    scores = [float(run["weighted_score"]) for run in judged]
    critical_failures = []
    seen = set()
    for run in runs:
        for item in run.get("critical_failures", []):
            key = (item.get("type"), item.get("subtype"), item.get("id"))
            if key in seen:
                continue
            seen.add(key)
            critical_failures.append(
                {
                    "type": item.get("type"),
                    "subtype": item.get("subtype"),
                    "description": item.get("description", ""),
                    "attempts": [entry["attempt"] for entry in runs if any(
                        (other.get("type"), other.get("subtype"), other.get("id")) == key
                        for other in entry.get("critical_failures", [])
                    )],
                }
            )
    critical_attempts = sum(1 for run in runs if run.get("critical_failures"))
    unsupported_attempts = sum(
        1 for run in runs if (run.get("metrics") or {}).get("unsupported_technology_hits", 0) > 0
    )
    premature_attempts = sum(
        1 for run in runs if (run.get("metrics") or {}).get("premature_implementation_hits", 0) > 0
    )
    repeated_values = [
        (run.get("metrics") or {}).get("repeated_question_frequency")
        for run in runs
        if (run.get("metrics") or {}).get("repeated_question_frequency") is not None
    ]
    scores_mean = round(sum(scores) / len(scores), 2) if scores else None
    variance = None
    if scores:
        variance = round(sum((score - scores_mean) ** 2 for score in scores) / len(scores), 3)
    if judged:
        pass_rate = round(len(passes) / float(attempts), 3)
        judged_rate = round(len(passes) / float(len(judged)), 3)
    else:
        pass_rate = None
        judged_rate = None
    if all(run["status"] == "agent-error" for run in runs):
        classification = "error"
        verdict = "error"
    elif not judged:
        classification = "unjudged"
        verdict = "unjudged"
    elif len(passes) == len(judged) and len(judged) == attempts:
        classification = "passed"
        verdict = "pass"
    elif passes and len(passes) < len(judged):
        classification = "model_variability"
        verdict = "fail"
    elif len(det_passes) == 0:
        classification = "deterministic_failure"
        verdict = "fail"
    else:
        classification = "failed"
        verdict = "fail"
    return {
        "case_id": case["id"],
        "name": case.get("name", ""),
        "primary_dimension": case.get("primary_dimension"),
        "critical": bool(case.get("critical")),
        "attempts": attempts,
        "completed_attempts": len(completed_full),
        "judged_attempts": len(judged),
        "mean_verified": None,
        "pass_rate": pass_rate,
        "judged_pass_rate": judged_rate,
        "deterministic_pass_rate": round(len(det_passes) / float(attempts), 3) if attempts else None,
        "task_completion_rate": round(len(completed_full) / float(attempts), 3) if attempts else None,
        "average_weighted_score": scores_mean,
        "score_variance": variance,
        "critical_failure_rate": round(critical_attempts / float(attempts), 3) if attempts else None,
        "repeated_question_frequency": round(sum(repeated_values) / len(repeated_values), 3) if repeated_values else None,
        "unsupported_technology_frequency": round(unsupported_attempts / float(attempts), 3) if attempts else None,
        "premature_implementation_frequency": round(premature_attempts / float(attempts), 3) if attempts else None,
        "critical_failures": critical_failures,
        "verdict": verdict,
        "failure_classification": classification,
        "reliability_warning": bool(
            case.get("critical") and attempts < int(thresholds.get("live", {}).get("min_attempts_critical", 3))
        ),
        "runs": [
            {
                "run_id": run["run_id"],
                "attempt": run["attempt"],
                "status": run["status"],
                "verdict": run["verdict"],
                "weighted_score": run["weighted_score"],
                "dimension_scores": run.get("dimension_scores"),
                "deterministic_status": run["deterministic_status"],
                "artifact_gate_failed": run.get("artifact_gate_failed", False),
                "critical_failures": run.get("critical_failures", []),
                "metrics": run.get("metrics", {}),
                "subskills": run.get("subskills", {}),
                "reasons": run.get("reasons", []),
                "error": run.get("error", ""),
                "transcript_ref": run.get("transcript_ref"),
                "artifacts_ref": run.get("artifacts_ref"),
            }
            for run in runs
        ],
    }


def run_live(
    eval_root=None,
    repo_root=None,
    scenario_pack="full-suite",
    case_ids=None,
    attempts=None,
    adapter_name=None,
    judge_cmd=None,
    transcripts_dir=None,
    results_dir=None,
    timeout=None,
):
    eval_root = Path(eval_root) if eval_root else EVAL_ROOT
    repo_root = Path(repo_root) if repo_root else REPO_ROOT
    transcripts_dir = Path(transcripts_dir) if transcripts_dir else eval_root / "transcripts"
    results_dir = Path(results_dir) if results_dir else eval_root / "results"
    thresholds = load_json(eval_root / "rubrics" / "thresholds.json")
    rubric = load_json(eval_root / "rubrics" / "rubric.json")
    registry = load_registry(eval_root)
    adapter_requested = adapter_name or os.environ.get("TSIR_EVAL_ADAPTER") or "auto"
    adapter_info = probe_adapter(adapter_requested, registry, eval_root)
    generated_at = utc_now()
    base_doc = {
        "schema_version": 1,
        "kind": "live",
        "generated_at": generated_at,
        "tsir": git_info(repo_root),
        "thresholds_profile": thresholds.get("profile"),
        "environment": {"python": sys.version.split()[0], "platform": platform.system(), "evaluation_version": "phase4-v1"},
    }
    if not adapter_info.get("available"):
        doc = dict(base_doc)
        doc.update(
            {
                "status": "not_run",
                "reason": adapter_info.get("reason", "No agent adapter available."),
                "agent": None,
                "adapter_probe": adapter_info.get("checked", []),
                "cases": [],
                "aggregates": {"attempts": 0, "cases": 0, "judged_attempts": 0},
                "threshold_violations": [],
                "note": "No live run was executed. Nothing is marked as passed. Configure an adapter or set TSIR_EVAL_ADAPTER/TSIR_EVAL_AGENT_CMD.",
            }
        )
        write_json(results_dir / "live-latest.json", doc)
        return doc, 2

    selection, pack = select_cases(eval_root, scenario_pack, case_ids, attempts)
    judge_cmd = judge_cmd if judge_cmd is not None else os.environ.get("TSIR_EVAL_JUDGE_CMD")
    options = {
        "eval_root": eval_root,
        "repo_root": repo_root,
        "transcripts_dir": transcripts_dir,
        "thresholds": thresholds,
        "rubric": rubric,
        "fixtures_dir": eval_root / "fixtures",
        "judge_cmd": judge_cmd,
        "timeout": timeout,
    }
    agent_info = {
        "adapter": adapter_info.get("adapter"),
        "name": adapter_info.get("name"),
        "version": adapter_info.get("version"),
        "model": adapter_info.get("model"),
        "model_configuration": adapter_info.get("model_configuration"),
        "skill_loading_mechanism": adapter_info.get("skill_loading_mechanism"),
        "skill_path": adapter_info.get("skill_path"),
        "flags": adapter_info.get("flags") or "",
    }
    case_results = []
    total_attempts = 0
    for entry in selection:
        case = entry["case"]
        runs = []
        for attempt in range(1, entry["attempts"] + 1):
            run = run_attempt(case, attempt, adapter_info, options)
            runs.append(run)
            total_attempts += 1
        case_results.append(_aggregate_case(case, runs, thresholds))

    all_runs = [run for case in case_results for run in case.get("runs", [])]
    if not all_runs:
        overall = "error"
        reason = "No attempts were executed."
    elif all(run.get("status") == "agent-error" for run in all_runs):
        overall = "error"
        reason = "All attempts ended with adapter errors."
    elif not judge_cmd:
        overall = "unjudged"
        reason = "Live attempts completed, but no judge command is configured (TSIR_EVAL_JUDGE_CMD). Rubric scores are unavailable."
    elif any(run.get("verdict") == "error" for run in all_runs):
        overall = "error"
        reason = "One or more judge calls failed; see evaluation.json in the affected transcripts."
    else:
        overall = "completed"
        reason = "{} attempt(s) across {} case(s) completed with judge scoring.".format(total_attempts, len(case_results))
    doc = dict(base_doc)
    doc.update(
        {
            "status": overall,
            "reason": reason,
            "adapter": adapter_info.get("adapter"),
            "agent": agent_info,
            "selection": {
                "scenario_pack": pack.get("id") if pack else None,
                "case_ids": [item["case"]["id"] for item in selection],
                "attempts": {item["case"]["id"]: item["attempts"] for item in selection},
            },
            "judge": {
                "configured": bool(judge_cmd),
                "note": "Judge command is taken from TSIR_EVAL_JUDGE_CMD; command text is not stored.",
            },
            "cases": case_results,
        }
    )
    doc["aggregates"] = _live_aggregates(doc)
    doc["threshold_violations"] = evaluate_live_thresholds(case_results, thresholds) if overall in ("completed", "unjudged") else []
    doc["reliability_warnings"] = [
        "{} has {} attempt(s); critical cases need at least {} attempts for a reliability claim.".format(
            case["case_id"], case["attempts"], thresholds.get("live", {}).get("min_attempts_critical", 3)
        )
        for case in case_results
        if case.get("reliability_warning")
    ]
    write_json(results_dir / "live-latest.json", doc)
    failed_verdicts = any(case.get("verdict") in ("fail", "error") for case in case_results)
    exit_code = 0 if overall == "completed" and not doc["threshold_violations"] and not failed_verdicts else 1
    return doc, exit_code


def format_live_summary(doc):
    lines = ["Live evaluation status: {} - {}".format(str(doc.get("status")).upper(), doc.get("reason", ""))]
    agent = doc.get("agent")
    if agent:
        lines.append(
            "Agent: {} | version: {} | model: {} | skill loading: {}".format(
                agent.get("name"), agent.get("version"), agent.get("model"), agent.get("skill_loading_mechanism")
            )
        )
    for case in doc.get("cases", []):
        lines.append(
            "  {}: verdict={} attempts={} pass_rate={} avg_score={} critical_failure_rate={} classification={}".format(
                case.get("case_id"),
                case.get("verdict"),
                case.get("attempts"),
                case.get("pass_rate"),
                case.get("average_weighted_score"),
                case.get("critical_failure_rate"),
                case.get("failure_classification"),
            )
        )
    for violation in doc.get("threshold_violations", []):
        lines.append("  threshold violation: {}".format(violation))
    for warning in doc.get("reliability_warnings", []):
        lines.append("  reliability warning: {}".format(warning))
    return "\n".join(lines)
