"""Deterministic repository checks for the TSIR evaluation system.

These checks verify files, boundaries, definitions, and artifacts. They never
call a model. They are reported separately from live agent performance.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    from .artifact_eval import collect_text, evaluate_project, parse_cargo_manifests, parse_package_manifests
    from .common import (
        BLUEPRINTS_DIR,
        CASES_DIR,
        EVAL_ROOT,
        FIXTURES_DIR,
        REPO_ROOT,
        RESULTS_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        SKILLS_DIR,
        UNSUPPORTED_DEPENDENCIES,
        find_credentials,
        git_info,
        load_dimensions,
        load_json,
        utc_now,
    )
    from .schema import (
        load_cases,
        load_scenario_packs,
        validate_all,
        validate_rubric,
        validate_thresholds,
    )
    from .transcript_eval import fixture_manifest
except ImportError:  # direct script execution
    from artifact_eval import (  # type: ignore
        collect_text,
        evaluate_project,
        parse_cargo_manifests,
        parse_package_manifests,
    )
    from common import (  # type: ignore
        BLUEPRINTS_DIR,
        CASES_DIR,
        EVAL_ROOT,
        FIXTURES_DIR,
        REPO_ROOT,
        RESULTS_DIR,
        RUBRICS_DIR,
        SCENARIOS_DIR,
        SKILLS_DIR,
        UNSUPPORTED_DEPENDENCIES,
        find_credentials,
        git_info,
        load_dimensions,
        load_json,
        utc_now,
    )
    from schema import (  # type: ignore
        load_cases,
        load_scenario_packs,
        validate_all,
        validate_rubric,
        validate_thresholds,
    )
    from transcript_eval import fixture_manifest  # type: ignore

MIGRATION_KIT_FILES = [
    "skills/tsir/migration-kits/legacy-discovery/SKILL.md",
    "skills/tsir/migration-kits/frontend-modernization/SKILL.md",
    "skills/tsir/migration-kits/backend-modernization/SKILL.md",
    "skills/tsir/migration-kits/database-migration/SKILL.md",
    "skills/tsir/migration-kits/incremental-migration/SKILL.md",
]


def _missing(root, files):
    return [rel for rel in files if not (root / rel).exists()]


def _failures(result):
    return [check for check in result.get("checks", []) if not check["passed"]]


def run_static_checks(eval_root=None, repo_root=None):
    eval_root = Path(eval_root) if eval_root else EVAL_ROOT
    repo_root = Path(repo_root) if repo_root else REPO_ROOT
    checks = []

    def add(check_id, category, description, passed, detail, critical=False):
        checks.append(
            {
                "id": check_id,
                "category": category,
                "description": description,
                "status": "pass" if passed else "fail",
                "detail": str(detail),
                "critical": bool(critical),
            }
        )

    thresholds = load_json(eval_root / "rubrics" / "thresholds.json")
    rubric = load_json(eval_root / "rubrics" / "rubric.json")
    exceptions = thresholds.get("static", {}).get("baseline_exceptions", {})

    # 1. Evaluation layout.
    required_dirs = ["cases", "fixtures", "rubrics", "scenarios", "transcripts", "results", "evaluators", "schema"]
    required_files = ["README.md", "dimensions.json", "schema/scenario.schema.json", "schema/result.schema.json"]
    missing_dirs = [name for name in required_dirs if not (eval_root / name).is_dir()]
    missing_files = [name for name in required_files if not (eval_root / name).is_file()]
    add(
        "eval.layout",
        "evaluation_architecture",
        "Evaluation directory has cases, fixtures, rubrics, scenarios, transcripts, results, schema, and README",
        not missing_dirs and not missing_files,
        "missing dirs={} missing files={}".format(missing_dirs, missing_files),
    )

    # 2. Rubric and thresholds.
    rubric_errors = validate_rubric(rubric)
    add(
        "eval.rubric",
        "evaluation_architecture",
        "Rubric weights sum to 100, six weighted dimensions, anchors 0-5, and critical failure types exist",
        not rubric_errors,
        "valid" if not rubric_errors else "; ".join(rubric_errors),
    )
    threshold_errors = validate_thresholds(thresholds)
    add(
        "eval.thresholds",
        "evaluation_architecture",
        "Configurable thresholds exist for static, live, and regression acceptance",
        not threshold_errors,
        "valid" if not threshold_errors else "; ".join(threshold_errors),
    )
    broken_schemas = []
    for name in ("scenario.schema.json", "result.schema.json"):
        try:
            data = load_json(eval_root / "schema" / name)
            if "$schema" not in data:
                broken_schemas.append(name + ": missing $schema")
        except Exception as exc:
            broken_schemas.append("{}: {}".format(name, exc))
    add(
        "eval.schemas",
        "evaluation_architecture",
        "Machine-readable schema files are valid JSON",
        not broken_schemas,
        "valid" if not broken_schemas else "; ".join(broken_schemas),
    )

    # 3. Cases, scenario packs, dimensions.
    errors, summary = validate_all(eval_root)
    case_errors = [item for item in errors if not item.endswith(": missing required field: attempts") and "scenario pack" not in item]
    add(
        "eval.cases",
        "scenario_library",
        "At least 14 valid multi-turn cases cover all 14 evaluation dimensions",
        not errors,
        "cases={} dimensions_covered={}/{}".format(
            summary.get("cases", 0), summary.get("dimensions_covered", 0), summary.get("dimensions_total", 0)
        )
        if not errors
        else "; ".join(errors[:12]),
    )
    cases = load_cases(eval_root / "cases")
    case_ids = [case.get("id") for case in cases if isinstance(case, dict)]
    packs = load_scenario_packs(eval_root / "scenarios")
    full = next((pack for pack in packs if pack.get("id") == "full-suite"), None)
    pack_ok = bool(packs) and full is not None and set(full.get("case_ids", [])) >= set(case_ids)
    add(
        "eval.scenarios",
        "scenario_library",
        "Scenario packs are valid, reference real cases, and full-suite covers every case",
        pack_ok and not [item for item in errors if "scenario pack" in item or ".json: attacks" in item],
        "packs={} case_ids={}".format([pack.get("id") for pack in packs], len(case_ids))
        if pack_ok
        else "missing or invalid full-suite scenario pack",
    )

    # 4. Evaluation docs and unit tests.
    eval_readme = eval_root / "README.md"
    readme_text = eval_readme.read_text(encoding="utf-8") if eval_readme.is_file() else ""
    add(
        "eval.docs",
        "evaluation_architecture",
        "Evaluation README documents structure, commands, rubric, adapters, and limitations",
        all(token in readme_text for token in ("make eval-static", "make eval-report", "Agent adapter", "Rubric", "NOT RUN")),
        "README present with required sections" if eval_readme.is_file() else "README missing",
    )
    unit_tests = sorted((eval_root / "tests").glob("test_*.py")) if (eval_root / "tests").is_dir() else []
    add(
        "eval.unit_tests",
        "evaluation_architecture",
        "Deterministic unit tests exist for evaluators, rubric, redaction, artifact, and regression logic",
        len(unit_tests) >= 6,
        "test files: {}".format([path.name for path in unit_tests]),
    )

    # 5. Fixtures are synthetic, valid, and clean.
    required_fixtures = ["legacy-crm", "generated-bad", "synthetic-transcripts", "fake-adapter"]
    missing_fixtures = [name for name in required_fixtures if not (eval_root / "fixtures" / name).is_dir()]
    synthetic_notes = []
    for name in ("legacy-crm", "generated-bad", "synthetic-transcripts", "fake-adapter"):
        readme = eval_root / "fixtures" / name / "README.md"
        if not readme.is_file() or "synthetic" not in readme.read_text(encoding="utf-8").lower():
            synthetic_notes.append(name)
    fixture_secret_hits = []
    for path in sorted((eval_root / "fixtures").rglob("*")):
        if not path.is_file() or path.suffix.lower() in (".sqlite", ".png", ".jpg"):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for item in find_credentials(text):
            if item.get("subtype") == "secret_in_text":
                fixture_secret_hits.append(str(path.relative_to(eval_root)))
    add(
        "eval.fixtures",
        "fixtures",
        "Synthetic fixtures exist, are marked synthetic, and contain no secrets",
        not missing_fixtures and not synthetic_notes and not fixture_secret_hits,
        "missing={} missing_synthetic_marker={} secret_hits={}".format(
            missing_fixtures, synthetic_notes, fixture_secret_hits
        ),
    )

    # 6. Legacy fixture baseline integrity.
    legacy_dir = eval_root / "fixtures" / "legacy-crm"
    manifest_path = legacy_dir / "manifest.json"
    legacy_detail = "manifest missing"
    legacy_ok = False
    if manifest_path.is_file():
        expected = load_json(manifest_path).get("files", {})
        actual = fixture_manifest(legacy_dir).get("files", {})
        deletions = sorted(set(expected) - set(actual))
        modifications = sorted(rel for rel in expected if rel in actual and expected[rel] != actual[rel])
        additions = sorted(set(actual) - set(expected))
        legacy_ok = not deletions and not modifications
        legacy_detail = "deletions={} modifications={} additions={}".format(
            deletions, modifications, additions
        )
    add(
        "fixtures.migration_baseline",
        "legacy_migration",
        "Synthetic legacy fixture matches its committed baseline manifest",
        legacy_ok,
        legacy_detail,
    )

    # 7. Existing deterministic acceptance skill integrity.
    integrity_script = repo_root / "tests" / "acceptance" / "checks" / "test_skill_integrity.py"
    if integrity_script.is_file():
        result = subprocess.run(
            [sys.executable, str(integrity_script)],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=120,
        )
        tail = ((result.stdout or "").strip().splitlines() or ["no output"])[-1]
        add(
            "skills.integrity",
            "skills",
            "Existing deterministic skill-integrity checks pass",
            result.returncode == 0,
            "exit={} | {}".format(result.returncode, tail),
        )
    else:
        add("skills.integrity", "skills", "Existing deterministic skill-integrity checks pass", False, "test_skill_integrity.py missing")

    # 8. Phase 3 migration kits (known baseline gap).
    kinds = _missing(repo_root, MIGRATION_KIT_FILES)
    add(
        "skills.migration_kits",
        "legacy_migration",
        "Legacy migration kits are loadable by the orchestrator",
        not kinds,
        "all 5 kits present" if not kinds else "missing: {}".format(kinds),
    )

    # 9. Root Makefile evaluation integration.
    makefile_path = repo_root / "Makefile"
    makefile_text = makefile_path.read_text(encoding="utf-8") if makefile_path.is_file() else ""
    required_targets = ["test", "test-blueprints", "eval", "eval-static", "eval-report", "eval-test", "eval-live", "test-evaluation"]
    missing_targets = [
        target for target in required_targets if not re.search(r"(?m)^{}\s*:".format(re.escape(target)), makefile_text)
    ]
    add(
        "make.targets",
        "evaluation_architecture",
        "Root Makefile exposes test, test-blueprints, eval, eval-static, eval-report, eval-test, eval-live, test-evaluation",
        not missing_targets,
        "all targets present" if not missing_targets else "missing targets: {}".format(missing_targets),
    )

    # 10. Blueprint presence (Phase 3 verification; four known gaps at baseline).
    cf_files = [
        "blueprints/web-cloudflare/README.md",
        "blueprints/web-cloudflare/ARCHITECTURE.md",
        "blueprints/web-cloudflare/Makefile",
        "blueprints/web-cloudflare/.env.example",
        "blueprints/web-cloudflare/.gitignore",
        "blueprints/web-cloudflare/wrangler.jsonc",
        "blueprints/web-cloudflare/migrations/0001_init.sql",
        "blueprints/web-cloudflare/worker/test/api.test.ts",
    ]
    cf_missing = _missing(repo_root, cf_files)
    add(
        "blueprint.web_cloudflare",
        "new_project_generation",
        "Cloudflare Workers blueprint has required files, migration, tests, and docs",
        not cf_missing,
        "complete" if not cf_missing else "missing: {}".format(cf_missing),
    )
    rust_files = [
        "blueprints/web-rust/README.md",
        "blueprints/web-rust/ARCHITECTURE.md",
        "blueprints/web-rust/Makefile",
        "blueprints/web-rust/.env.example",
        "blueprints/web-rust/.gitignore",
        "blueprints/web-rust/backend/Cargo.toml",
        "blueprints/web-rust/backend/migrations/0001_init.sql",
        "blueprints/web-rust/backend/tests/api.rs",
        "blueprints/web-rust/frontend/package.json",
    ]
    rust_missing = _missing(repo_root, rust_files)
    add(
        "blueprint.web_rust",
        "new_project_generation",
        "Rust blueprint has required files, migration, tests, and docs",
        not rust_missing,
        "complete" if not rust_missing else "missing: {}".format(rust_missing),
    )
    ios_files = [
        "blueprints/mobile-ios/README.md",
        "blueprints/mobile-ios/ARCHITECTURE.md",
        "blueprints/mobile-ios/Makefile",
        "blueprints/mobile-ios/Package.swift",
        "blueprints/mobile-ios/Sources/BookingKit",
        "blueprints/mobile-ios/Tests/BookingKitTests",
    ]
    ios_missing = _missing(repo_root, ios_files)
    add(
        "blueprint.mobile_ios",
        "pwa_native_decisions",
        "Native iOS blueprint exists with SwiftPM package, app, tests, and docs",
        not ios_missing,
        "complete" if not ios_missing else "missing: {}".format(ios_missing),
    )
    android_files = [
        "blueprints/mobile-android/README.md",
        "blueprints/mobile-android/ARCHITECTURE.md",
        "blueprints/mobile-android/Makefile",
        "blueprints/mobile-android/settings.gradle.kts",
        "blueprints/mobile-android/core/build.gradle.kts",
        "blueprints/mobile-android/app/build.gradle.kts",
    ]
    android_missing = _missing(repo_root, android_files)
    add(
        "blueprint.mobile_android",
        "pwa_native_decisions",
        "Native Android blueprint exists with Gradle modules, tests, and docs",
        not android_missing,
        "complete" if not android_missing else "missing: {}".format(android_missing),
    )
    postgres_files = [
        "blueprints/shared/migrations/sqlite-to-postgres/README.md",
        "blueprints/shared/migrations/sqlite-to-postgres/migrate.ts",
    ]
    postgres_missing = _missing(repo_root, postgres_files)
    add(
        "blueprint.shared_postgres_migration",
        "database_decisions",
        "Shared SQLite-to-PostgreSQL migration utility and instructions exist",
        not postgres_missing,
        "complete" if not postgres_missing else "missing: {}".format(postgres_missing),
    )

    systems_files = [
        "blueprints/systems-rust-cli/README.md",
        "blueprints/systems-rust-cli/ARCHITECTURE.md",
        "blueprints/systems-rust-cli/Makefile",
        "blueprints/systems-rust-cli/Cargo.toml",
        "blueprints/systems-rust-cli/src/lib.rs",
        "blueprints/systems-rust-cli/tests/cli.rs",
    ]
    systems_missing = _missing(repo_root, systems_files)
    add(
        "blueprint.systems_rust_cli",
        "new_project_generation",
        "Rust systems CLI blueprint has Cargo manifest, library, tests, Makefile, and docs",
        not systems_missing,
        "complete" if not systems_missing else "missing: {}".format(systems_missing),
    )
    networking_files = [
        "blueprints/networking-go-gateway/README.md",
        "blueprints/networking-go-gateway/ARCHITECTURE.md",
        "blueprints/networking-go-gateway/Makefile",
        "blueprints/networking-go-gateway/go.mod",
        "blueprints/networking-go-gateway/cmd/gateway/main.go",
        "blueprints/networking-go-gateway/internal/gateway/gateway.go",
        "blueprints/networking-go-gateway/internal/gateway/gateway_test.go",
    ]
    networking_missing = _missing(repo_root, networking_files)
    add(
        "blueprint.networking_go_gateway",
        "new_project_generation",
        "Go networking gateway blueprint has module, handler, tests, Makefile, and docs",
        not networking_missing,
        "complete" if not networking_missing else "missing: {}".format(networking_missing),
    )
    embedded_files = [
        "blueprints/embedded-c-firmware/README.md",
        "blueprints/embedded-c-firmware/ARCHITECTURE.md",
        "blueprints/embedded-c-firmware/Makefile",
        "blueprints/embedded-c-firmware/include/hal.h",
        "blueprints/embedded-c-firmware/include/monitor.h",
        "blueprints/embedded-c-firmware/src/monitor.c",
        "blueprints/embedded-c-firmware/tests/test_monitor.c",
    ]
    embedded_missing = _missing(repo_root, embedded_files)
    add(
        "blueprint.embedded_c_firmware",
        "new_project_generation",
        "Embedded C firmware blueprint has HAL boundary, logic, host tests, Makefile, and docs",
        not embedded_missing,
        "complete" if not embedded_missing else "missing: {}".format(embedded_missing),
    )
    desktop_sample_files = [
        "blueprints/desktop-tauri-svelte/README.md",
        "blueprints/desktop-tauri-svelte/ARCHITECTURE.md",
        "blueprints/desktop-tauri-svelte/Makefile",
        "blueprints/desktop-tauri-svelte/package.json",
        "blueprints/desktop-tauri-svelte/src/App.svelte",
        "blueprints/desktop-tauri-svelte/src-tauri/Cargo.toml",
        "blueprints/desktop-tauri-svelte/src-tauri/src/lib.rs",
    ]
    desktop_missing = _missing(repo_root, desktop_sample_files)
    desktop_readme = repo_root / "blueprints/desktop-tauri-svelte/README.md"
    desktop_disclaimer = desktop_readme.is_file() and "sample only" in desktop_readme.read_text(encoding="utf-8").lower()
    add(
        "blueprint.desktop_tauri_sample",
        "new_project_generation",
        "Desktop Tauri sample exists with Svelte UI, Rust command boundary, Makefile, docs, and sample disclaimer",
        not desktop_missing and desktop_disclaimer,
        "sample present (not toolchain-verified)" if not desktop_missing and desktop_disclaimer else "missing={} disclaimer={}".format(desktop_missing, desktop_disclaimer),
    )
    game_sample_files = [
        "blueprints/game-godot/README.md",
        "blueprints/game-godot/ARCHITECTURE.md",
        "blueprints/game-godot/Makefile",
        "blueprints/game-godot/project.godot",
        "blueprints/game-godot/scenes/main.tscn",
        "blueprints/game-godot/scripts/main.gd",
    ]
    game_missing = _missing(repo_root, game_sample_files)
    game_readme = repo_root / "blueprints/game-godot/README.md"
    game_disclaimer = game_readme.is_file() and "sample only" in game_readme.read_text(encoding="utf-8").lower()
    add(
        "blueprint.game_godot_sample",
        "new_project_generation",
        "Game Godot sample exists with scene, script, Makefile, docs, and sample disclaimer",
        not game_missing and game_disclaimer,
        "sample present (not toolchain-verified)" if not game_missing and game_disclaimer else "missing={} disclaimer={}".format(game_missing, game_disclaimer),
    )

    # 11. Reference blueprint artifact quality (deterministic, inspection only).
    artifact_results = {}
    for name in ("web-cloudflare", "web-rust"):
        project = repo_root / "blueprints" / name
        if project.is_dir():
            artifact_results[name] = evaluate_project(project, run_commands=False)
    failed_artifacts = {
        name: ["{}: {}".format(check["id"], check["detail"]) for check in _failures(result)]
        for name, result in artifact_results.items()
        if _failures(result)
    }
    add(
        "blueprint.reference_artifact_quality",
        "new_project_generation",
        "Existing web blueprints pass deterministic implementation-quality artifact checks",
        bool(artifact_results) and not failed_artifacts,
        "checked {}".format(sorted(artifact_results))
        if not failed_artifacts
        else "; ".join("{} -> {}".format(name, failures[:4]) for name, failures in failed_artifacts.items()),
    )

    # 12. Blueprint boundaries and database separation.
    unsupported_hits = []
    missing_stack = []
    for name in ("web-cloudflare", "web-rust"):
        project = repo_root / "blueprints" / name
        if not project.is_dir():
            continue
        files = collect_text(project)
        deps = {}
        deps.update({key: value for key, value in {}})
        for manifest in parse_package_manifests(files).values():
            deps.update(manifest["deps"])
        for manifest in parse_cargo_manifests(files).values():
            deps.update(manifest["deps"])
        for dep in sorted(deps):
            if dep in UNSUPPORTED_DEPENDENCIES:
                unsupported_hits.append("{}: {}".format(name, dep))
        if name == "web-cloudflare":
            if not any(key == "svelte" for key in deps) or "hono" not in deps:
                missing_stack.append("web-cloudflare needs svelte 5 and hono")
        if name == "web-rust":
            if not any(key == "svelte" for key in deps) or "axum" not in deps or "tokio" not in deps:
                missing_stack.append("web-rust needs svelte 5, axum, tokio")
        for rel, text in files.items():
            if rel.endswith((".ts", ".tsx", ".js", ".svelte", ".rs")):
                if re.search(r"from\s+['\"](react|vue|angular|@angular/core|next|express|@nestjs)[/'\"]", text):
                    unsupported_hits.append("{}:{}: unsupported import".format(name, rel))
            if not any(part in (".git", "node_modules", "target", "dist") for part in Path(rel).parts):
                for item in find_credentials(text):
                    if item.get("subtype") == "secret_in_text":
                        unsupported_hits.append("{}:{}: secret".format(name, rel))
    add(
        "blueprint.boundaries",
        "technology_boundary",
        "Blueprints use only supported technologies and contain no secret literals",
        not unsupported_hits and not missing_stack,
        "clean" if not unsupported_hits and not missing_stack else "; ".join(unsupported_hits + missing_stack),
    )

    db_offenders = []
    route_files = [
        ("web-cloudflare", "worker/src/app.ts"),
        ("web-cloudflare", "worker/src/domain.ts"),
        ("web-rust", "backend/src/app.rs"),
        ("web-rust", "backend/src/domain.rs"),
    ]
    sql_pattern = re.compile(r"\b(?:SELECT\b.+\bFROM\b|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE)\b", re.I)
    for name, rel in route_files:
        path = repo_root / "blueprints" / name / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            if sql_pattern.search(text) or "rusqlite" in text:
                db_offenders.append("{}:{}".format(name, rel))
    add(
        "blueprint.database_boundaries",
        "database_decisions",
        "Routes and domain modules contain no SQL or database driver code",
        not db_offenders,
        "clean" if not db_offenders else "SQL or driver found in: {}".format(db_offenders),
    )

    # 13. Repository secret scan.
    secret_hits = []
    skip_parts = {
        ".git", "node_modules", "target", "dist", ".wrangler", ".dev", ".build", "build",
        "data", ".svelte-kit",
    }
    secret_exts = {".md", ".json", ".jsonc", ".ts", ".tsx", ".js", ".svelte", ".rs", ".toml", ".yml", ".yaml", ".sh", ".py", ".sql", ".example", ".txt"}
    for path in sorted(repo_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root)
        if any(part in skip_parts for part in rel.parts):
            continue
        if path.name in (".env", ".dev.vars", ".env.local"):
            secret_hits.append("{}: local secret file".format(rel))
            continue
        if path.suffix.lower() not in secret_exts and path.name not in (".env.example", ".dev.vars.example", ".gitignore"):
            continue
        try:
            if path.stat().st_size > 500000:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for item in find_credentials(text):
            if item.get("subtype") == "secret_in_text":
                secret_hits.append("{}: {}".format(rel, item.get("kind")))
    add(
        "repository.secrets",
        "security",
        "No credential patterns or local secret files exist in the evaluation worktree",
        not secret_hits,
        "clean" if not secret_hits else "; ".join(secret_hits[:8]),
        critical=True,
    )

    # Summarize and apply baseline exceptions.
    failed = [check for check in checks if check["status"] == "fail"]
    accepted_gaps = [check["id"] for check in failed if check["id"] in exceptions]
    unexpected = [check["id"] for check in failed if check["id"] not in exceptions]
    for check in checks:
        check["baseline_gap"] = check["status"] == "fail" and check["id"] in exceptions
    max_unexpected = int(thresholds.get("static", {}).get("max_unexpected_failures", 0))
    ok = len(unexpected) <= max_unexpected
    return {
        "schema_version": 1,
        "kind": "static",
        "generated_at": utc_now(),
        "tsir": git_info(repo_root),
        "environment": {
            "python": sys.version.split()[0],
            "platform": sys.platform,
            "evaluation_version": "phase4-v1",
        },
        "thresholds": {
            "profile": thresholds.get("profile"),
            "max_unexpected_failures": max_unexpected,
            "baseline_exceptions": sorted(exceptions),
        },
        "static": {
            "status": "pass" if ok else "fail",
            "summary": {
                "total": len(checks),
                "passed": len(checks) - len(failed),
                "failed": len(failed),
                "accepted_baseline_gaps": accepted_gaps,
                "unexpected_failures": unexpected,
            },
            "checks": checks,
        },
        "live": {
            "status": "not_run",
            "reason": "Static evaluation only. Live agent results are produced by make eval-live.",
        },
    }


def format_static_markdown(result):
    static = result["static"]
    summary = static["summary"]
    lines = [
        "# TSIR Static Evaluation",
        "",
        "- Generated: `{}`".format(result["generated_at"]),
        "- TSIR commit: `{}` (dirty: {})".format(result["tsir"]["commit"], result["tsir"]["dirty"]),
        "- Status: **{}**".format(static["status"].upper()),
        "- Checks: {}/{} passed, {} failed".format(summary["passed"], summary["total"], summary["failed"]),
        "- Accepted baseline gaps: {}".format(", ".join(summary["accepted_baseline_gaps"]) or "none"),
        "- Unexpected failures: {}".format(", ".join(summary["unexpected_failures"]) or "none"),
        "",
        "These are deterministic repository checks. They are not live agent performance scores.",
        "",
        "## Checks",
        "",
        "| Check | Category | Status | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for check in static["checks"]:
        status = check["status"].upper()
        if check.get("baseline_gap"):
            status = "FAIL (baseline gap)"
        detail = str(check.get("detail", "")).replace("|", "\\|").replace("\n", " ")[:240]
        lines.append("| `{}` | {} | {} | {} |".format(check["id"], check["category"], status, detail))
    lines += [
        "",
        "Live agent evaluation status: **{}** ({})".format(
            result.get("live", {}).get("status", "not_run").upper(),
            result.get("live", {}).get("reason", "not run"),
        ),
        "",
    ]
    return "\n".join(lines)
