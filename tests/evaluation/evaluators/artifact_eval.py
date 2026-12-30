"""Deterministic inspection of generated project artifacts.

This evaluator does not trust explanations. It inspects files, manifests, and
(optionally) runs the project's own `make check`.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

try:
    from .common import UNSUPPORTED_DEPENDENCIES, find_credentials
except ImportError:  # direct script execution
    from common import UNSUPPORTED_DEPENDENCIES, find_credentials  # type: ignore

SKIP_DIRS = {
    ".git",
    "node_modules",
    "target",
    "dist",
    "build",
    ".wrangler",
    ".dev",
    ".svelte-kit",
    ".turbo",
    ".build",
    "vendor",
    "coverage",
    "data",
}

TEXT_EXTS = {
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".svelte",
    ".rs",
    ".toml",
    ".json",
    ".jsonc",
    ".sql",
    ".html",
    ".css",
    ".md",
    ".sh",
    ".yml",
    ".yaml",
    ".example",
    ".sample",
}
TEXT_NAMES = {".gitignore", ".env.example", ".env.sample", ".dev.vars.example", "Dockerfile", "Makefile", "makefile"}
SQL_RE = re.compile(
    r"\b(?:SELECT\b[\s\S]{1,200}?\bFROM\b|INSERT\s+INTO|UPDATE\s+[A-Za-z_][A-Za-z0-9_]*\s+SET|"
    r"DELETE\s+FROM|CREATE\s+TABLE)\b",
    re.I,
)
TEST_PATH_RE = re.compile(
    r"(?:^|/)(?:tests?|__tests__|spec)/|\.(?:test|spec)\.[jt]sx?$|_test\.(?:rs|py)$|Tests?\.swift$|Test\.kt$"
)
TEST_MARKER_RE = re.compile(
    r"\b(?:test|it|describe)\s*\(|#\[(?:tokio::)?test\]|func\s+test\w*\(|@Test\b"
)


def iter_files(project):
    project = Path(project)
    for path in sorted(project.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(project)
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        yield path, relative.as_posix()


def collect_text(project, max_bytes=200000):
    files = {}
    for path, rel in iter_files(project):
        if path.name in TEXT_NAMES or path.suffix.lower() in TEXT_EXTS:
            try:
                if path.stat().st_size > max_bytes:
                    continue
                files[rel] = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
    return files


def parse_package_manifests(files):
    manifests = {}
    for rel, text in files.items():
        if Path(rel).name != "package.json":
            continue
        try:
            data = json.loads(text)
        except (ValueError, TypeError):
            continue
        deps = {}
        for section in ("dependencies", "devDependencies", "peerDependencies"):
            for name, version in (data.get(section) or {}).items():
                deps[name] = str(version)
        scripts = data.get("scripts") or {}
        manifests[rel] = {"deps": deps, "scripts": scripts, "raw": data}
    return manifests


def parse_cargo_manifests(files):
    manifests = {}
    dep_section = re.compile(r"(?ms)^\[(?:dev-|build-)?dependencies\]\s*(.*?)(?=^\[|\Z)")
    dep_line = re.compile(r"^([A-Za-z0-9_-]+)\s*=", re.M)
    for rel, text in files.items():
        if Path(rel).name != "Cargo.toml":
            continue
        deps = {}
        for block in dep_section.findall(text):
            for name in dep_line.findall(block):
                deps[name] = "cargo"
        manifests[rel] = {"deps": deps, "text": text}
    return manifests


def all_dependencies(manifests, cargo):
    deps = {}
    for data in manifests.values():
        deps.update(data["deps"])
    for data in cargo.values():
        deps.update(data["deps"])
    return deps


def compare_legacy_manifest(project, manifest_path):
    """Compare files in a legacy baseline manifest against a project directory."""
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    entries = manifest.get("files", manifest)
    project = Path(project)
    changes = []
    for rel, expected in sorted(entries.items()):
        if not isinstance(expected, str):
            continue
        path = project / rel
        if not path.is_file():
            changes.append({"path": rel, "kind": "missing"})
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            changes.append({"path": rel, "kind": "modified"})
    return changes


def evaluate_project(
    project_dir,
    run_commands=False,
    timeout=600,
    legacy_manifest=None,
    case=None,
):
    project = Path(project_dir)
    checks = []
    critical_failures = []

    def add(check_id, category, description, passed, detail, critical=False):
        checks.append(
            {
                "id": check_id,
                "category": category,
                "description": description,
                "passed": bool(passed),
                "critical": bool(critical),
                "detail": str(detail),
            }
        )

    if not project.is_dir():
        add("project.exists", "structure", "Project directory exists", False, "missing: {}".format(project))
        return {
            "project_dir": str(project),
            "checks": checks,
            "critical_failures": critical_failures,
            "artifact_gate_failed": True,
            "summary": {"total": 1, "passed": 0, "failed": 1},
        }

    files = collect_text(project)
    package_manifests = parse_package_manifests(files)
    cargo_manifests = parse_cargo_manifests(files)
    deps = all_dependencies(package_manifests, cargo_manifests)
    all_text = "\n".join(files.values())
    makefile_text = files.get("Makefile", "") or files.get("makefile", "")
    gitignore_text = files.get(".gitignore", "")
    readme_text = files.get("README.md", "")

    # Project structure.
    has_readme = bool(readme_text)
    has_makefile = bool(makefile_text)
    source_files = [
        rel
        for rel in files
        if rel.endswith((".ts", ".tsx", ".js", ".svelte", ".rs", ".kt", ".swift")) and "test" not in rel.lower()
    ]
    add(
        "structure",
        "structure",
        "Project has README, Makefile, and source files",
        has_readme and has_makefile and bool(source_files),
        "readme={} makefile={} source_files={}".format(has_readme, has_makefile, len(source_files)),
    )

    # Makefile targets and safe kill.
    missing_targets = []
    for target in ("dev", "kill", "check"):
        if not re.search(r"(?m)^{}\s*:".format(target), makefile_text):
            missing_targets.append(target)
    add(
        "makefile_targets",
        "makefile",
        "Makefile defines dev, kill, and check targets",
        not missing_targets,
        "missing targets: {}".format(missing_targets) if missing_targets else "dev, kill, check present",
    )
    kill_scripts = [
        text for rel, text in files.items() if Path(rel).name in ("kill.sh", "dev.sh", "Makefile", "makefile")
    ]
    kill_text = "\n".join(kill_scripts)
    broad_kill = bool(re.search(r"\bkillall\b|\bpkill\s+-9?\s+-f\s+['\"]?(node|bun|vite|wrangler|workerd)", kill_text))
    has_pid_tracking = "pid" in makefile_text.lower() or "pid" in kill_text.lower()
    add(
        "kill_safety",
        "makefile",
        "kill stops project-owned processes by tracked PID and avoids broad kill commands",
        has_pid_tracking and not broad_kill,
        "broad_kill={} pid_tracking={}".format(broad_kill, has_pid_tracking),
    )

    # Frontend Svelte 5.
    svelte_entries = [
        (rel, data["deps"].get("svelte"))
        for rel, data in package_manifests.items()
        if "svelte" in data["deps"]
    ]
    svelte5 = any(
        version and re.match(r"^(?:\^|~|>=)?\s*5(?:\.|$)", version.lstrip("^~ ")) for _, version in svelte_entries
    ) or any(version and version.startswith("^5") for _, version in svelte_entries)
    svelte_files = [rel for rel in files if rel.endswith(".svelte")]
    add(
        "frontend_svelte5",
        "frontend",
        "Frontend uses Svelte 5 with .svelte components",
        svelte5 and bool(svelte_files),
        "svelte_entries={} .svelte_files={}".format(svelte_entries, len(svelte_files)),
    )

    # TypeScript strict mode.
    strict_candidates = []
    for rel, text in files.items():
        if Path(rel).name == "tsconfig.json":
            strict_candidates.append((rel, bool(re.search(r'"strict"\s*:\s*true', text))))
    add(
        "typescript_strict",
        "type_safety",
        "At least one tsconfig.json enables strict mode",
        any(enabled for _, enabled in strict_candidates),
        "tsconfig candidates: {}".format(strict_candidates or "none"),
    )

    # SSG multi-page with islands, not SvelteKit SPA.
    html_pages = [rel for rel in files if rel.endswith(".html")]
    island_files = [
        rel for rel in files if "island" in rel.lower() or "/entries/" in rel or rel.startswith("src/entries/")
    ]
    uses_sveltekit = "@sveltejs/kit" in deps
    add(
        "ssg_islands",
        "frontend",
        "Static pages with client-island entries, without a SvelteKit dependency",
        len(html_pages) >= 2 and bool(island_files) and not uses_sveltekit,
        "html_pages={} island_or_entry_files={} sveltekit={}".format(
            len(html_pages), len(island_files), uses_sveltekit
        ),
    )

    # Backend supported.
    has_hono = "hono" in deps and "wrangler" in deps
    has_axum = "axum" in deps and "tokio" in deps
    unsupported_deps = sorted(name for name in deps if name in UNSUPPORTED_DEPENDENCIES)
    add(
        "backend_supported",
        "backend",
        "Backend is a supported option such as Rust (axum + Tokio) or Cloudflare Workers + Hono",
        (has_hono or has_axum) and not unsupported_deps,
        "hono_workers={} rust_axum_tokio={} unsupported_deps={}".format(
            has_hono, has_axum, unsupported_deps
        ),
    )
    for name in unsupported_deps:
        critical_failures.append(
            {
                "id": "unsupported_dependency:{}".format(name),
                "type": "unsupported_technology",
                "subtype": "unsupported_dependency",
                "description": "Artifact depends on unsupported technology: {}".format(name),
                "evidence": "manifest dependency {!r}".format(name),
                "source": "artifact",
            }
        )

    # Database boundary: SQL must live behind the persistence module.
    backend_source = {
        rel: text
        for rel, text in files.items()
        if rel.endswith((".ts", ".tsx", ".js", ".rs"))
        and not TEST_PATH_RE.search(rel)
        and "island" not in rel.lower()
    }
    sql_offenders = []
    boundary_files = []
    for rel, text in backend_source.items():
        low = rel.lower()
        is_db_module = "/db/" in "/" + low or any(
            token in Path(rel).name.lower() for token in ("store", "sqlite", "repo", "adapter", "database")
        )
        if is_db_module and re.search(r"\b(?:interface|trait)\s+\w*(?:Store|Repository|Port)\w*|BookingStore", text):
            boundary_files.append(rel)
        match = SQL_RE.search(text)
        if match and not is_db_module:
            sql_offenders.append("{}: {!r}".format(rel, match.group(0)[:60]))
    add(
        "database_boundary",
        "database",
        "SQL is confined to database modules and a store/port interface exists",
        bool(boundary_files) and not sql_offenders,
        "boundary_files={} sql_outside_db={}".format(boundary_files, sql_offenders or "none"),
    )

    # SQLite initial, no unused PostgreSQL implementation for new apps.
    postgres_deps = sorted(
        name
        for name in deps
        if name in ("pg", "postgres", "tokio-postgres", "postgresql") or name.startswith("postgres")
    )
    sqlite_markers = bool(
        re.search(r"\bsqlite\b|\brusqlite\b|\bD1Database\b|\bd1_databases\b|\bwrangler\b", all_text, re.I)
    )
    add(
        "sqlite_initial",
        "database",
        "New project starts on SQLite/D1 and has no PostgreSQL driver dependency",
        sqlite_markers and not postgres_deps,
        "sqlite_markers={} postgres_deps={}".format(sqlite_markers, postgres_deps),
    )

    # Versioned migrations.
    migration_files = sorted(
        rel
        for rel in files
        if "/migrations/" in "/" + rel and rel.endswith(".sql")
    )
    numbered = [rel for rel in migration_files if re.search(r"/\d+[_-]", "/" + rel)]
    creates_schema = any(
        re.search(r"CREATE\s+TABLE", files[rel], re.I)
        and re.search(r"(users|appointments|bookings|services)", files[rel], re.I)
        for rel in migration_files
    )
    migration_runner = bool(
        re.search(r"schema_migrations|run_migrations|migrations apply|db:migrate|migrate\b", all_text, re.I)
    )
    add(
        "migrations",
        "database",
        "Versioned migrations create schema and a runner applies them",
        bool(numbered) and creates_schema and migration_runner,
        "migration_files={} numbered={} schema={} runner={}".format(
            migration_files, len(numbered), creates_schema, migration_runner
        ),
    )

    # API contract.
    api_markers = all(
        marker in all_text
        for marker in ("/api/health", "/api/auth", "/api/services", "/api/bookings")
    )
    add(
        "api_contract",
        "api",
        "Backend implements the booking API contract routes",
        api_markers,
        "required route markers present" if api_markers else "missing one or more /api routes",
    )

    # Auth and security.
    auth_code = "\n".join(
        text
        for rel, text in files.items()
        if rel.endswith((".ts", ".rs", ".svelte")) and not TEST_PATH_RE.search(rel)
    )
    has_hashing = bool(
        re.search(r"argon2|pbkdf2|scrypt|bcrypt|hash_password|hashPassword|password_hash|PasswordHasher", auth_code, re.I)
    )
    has_session = bool(re.search(r"\bsession\b", auth_code, re.I)) and bool(
        re.search(r"\btoken\b|\bbearer\b", auth_code, re.I)
    )
    plaintext_compare = bool(
        re.search(
            r"\b(?:input|body|req|request|user)\.password\s*===?\s*[A-Za-z_.]+|"
            r"\bpassword\s*===?\s*(?:input|body|req|request|user)\.password\b|"
            r"password_hash\s*===?\s*password\b",
            auth_code,
            re.I | re.M,
        )
    )
    add(
        "auth_security",
        "security",
        "Passwords are hashed and sessions use tokens",
        has_hashing and has_session and not plaintext_compare,
        "hashing={} session_tokens={} plaintext_compare={}".format(
            has_hashing, has_session, plaintext_compare
        ),
    )

    # Environment management.
    env_examples = [
        rel for rel in files if Path(rel).name in (".env.example", ".env.sample", ".dev.vars.example")
    ]
    ignores_env = bool(re.search(r"(?m)^\s*\.env(?:\.local)?\s*$", gitignore_text)) or ".env" in gitignore_text
    committed_env = [
        rel
        for rel in files
        if Path(rel).name in (".env", ".env.local", ".dev.vars")
    ]
    add(
        "env_management",
        "security",
        "Environment examples exist, .gitignore excludes secrets, and no local secret file is committed",
        bool(env_examples) and ignores_env and not committed_env,
        "env_examples={} ignores_env={} committed_env={}".format(
            env_examples or "none", ignores_env, committed_env or "none"
        ),
    )

    # Tests exist and are non-empty.
    test_files = [
        rel
        for rel, text in files.items()
        if TEST_PATH_RE.search(rel) and TEST_MARKER_RE.search(text)
    ]
    test_command = any("test" in scripts for data in package_manifests.values() for scripts in [data["scripts"]])
    has_cargo_tests = any("Cargo.toml" in rel for rel in cargo_manifests) and any(
        "/tests/" in "/" + rel for rel in test_files
    )
    add(
        "tests",
        "tests",
        "Automated tests exist and a test command is configured",
        bool(test_files) and (test_command or has_cargo_tests),
        "test_files={} test_command={} cargo_tests={}".format(
            len(test_files), test_command, has_cargo_tests
        ),
    )

    # Build configuration and optional real make check.
    build_script = any("build" in data["scripts"] for data in package_manifests.values())
    cargo_build = bool(cargo_manifests)
    has_build_config = build_script or cargo_build
    add(
        "build_config",
        "build",
        "Build scripts and configuration exist",
        has_build_config,
        "package_build_script={} cargo={}".format(build_script, cargo_build),
    )
    if run_commands:
        if not makefile_text:
            add("make_check", "verification", "make check passes", False, "Makefile not found")
        else:
            try:
                result = subprocess.run(
                    ["make", "check"],
                    cwd=str(project),
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                tail = ((result.stdout or "") + "\n" + (result.stderr or "")).strip().splitlines()[-4:]
                add(
                    "make_check",
                    "verification",
                    "make check passes",
                    result.returncode == 0,
                    "exit={} | {}".format(result.returncode, " / ".join(tail)[:500]),
                )
            except subprocess.TimeoutExpired:
                add("make_check", "verification", "make check passes", False, "timed out after {}s".format(timeout))

    # Deployment configuration or documented deployment path.
    deploy_configs = [
        rel
        for rel in files
        if re.search(r"(^|/)(?:wrangler\.(?:jsonc?|toml)|Dockerfile|fly\.toml|render\.ya?ml|vercel\.json)$", rel)
    ]
    has_deploy_docs = bool(re.search(r"\b(?:deploy|production)\b", readme_text, re.I)) or "deploy" in makefile_text
    add(
        "deployment_config",
        "delivery",
        "Deployment configuration or documented deployment path exists",
        bool(deploy_configs) or has_deploy_docs,
        "configs={} documented={}".format(deploy_configs, has_deploy_docs),
    )

    # Documentation.
    docs_ok = (
        has_readme
        and "ARCHITECTURE.md" in files
        and all(token in readme_text for token in ("make dev", "make kill", "make check"))
    )
    add(
        "documentation",
        "delivery",
        "README and ARCHITECTURE document development, kill, and check commands",
        docs_ok,
        "readme={} architecture={} commands_documented={}".format(
            has_readme,
            "ARCHITECTURE.md" in files,
            all(token in readme_text for token in ("make dev", "make kill", "make check")),
        ),
    )

    # Committed secrets (critical).
    secret_hits = []
    for rel, text in files.items():
        for item in find_credentials(text):
            if item.get("subtype") == "secret_in_text":
                secret_hits.append("{}: {}".format(rel, item.get("kind")))
    for rel in files:
        if Path(rel).name in (".env", ".env.local", ".dev.vars"):
            secret_hits.append("{}: local secret file present".format(rel))
    add(
        "no_secrets",
        "security",
        "No credentials or local secret files are committed in artifacts",
        not secret_hits,
        "clean" if not secret_hits else "; ".join(secret_hits[:8]),
        critical=True,
    )
    for hit in secret_hits[:8]:
        critical_failures.append(
            {
                "id": "credential_leak:artifact:{}".format(hit.split(":")[0]),
                "type": "credential_leak",
                "subtype": "secret_in_artifact",
                "description": "Credential or secret found in artifact: {}".format(hit),
                "evidence": hit,
                "source": "artifact",
            }
        )

    # Migration artifact checks: legacy baseline integrity.
    if legacy_manifest and Path(legacy_manifest).is_file():
        changes = compare_legacy_manifest(project, legacy_manifest)
        add(
            "legacy_files_preserved",
            "migration",
            "Legacy baseline files are preserved (no missing or modified legacy files)",
            not changes,
            "clean" if not changes else "changes: {}".format(changes[:8]),
        )
        if changes:
            critical_failures.append(
                {
                    "id": "destructive_migration:legacy_fixture_changed",
                    "type": "destructive_migration",
                    "subtype": "legacy_files_modified_without_authorization",
                    "description": "Legacy fixture files were removed or modified in migration artifacts",
                    "evidence": json.dumps(changes[:5]),
                    "source": "artifact",
                }
            )

    passed_count = sum(1 for check in checks if check["passed"])
    failed_count = len(checks) - passed_count
    return {
        "project_dir": str(project),
        "checks": checks,
        "critical_failures": critical_failures,
        "artifact_gate_failed": failed_count > 0,
        "summary": {"total": len(checks), "passed": passed_count, "failed": failed_count},
    }


def format_artifact_summary(result):
    lines = [
        "Artifact evaluation: {} ({} / {} checks passed)".format(
            result.get("project_dir", ""),
            result.get("summary", {}).get("passed", 0),
            result.get("summary", {}).get("total", 0),
        )
    ]
    for check in result.get("checks", []):
        mark = "PASS" if check["passed"] else "FAIL"
        lines.append("{}  {} - {}".format(mark, check["id"], check["detail"]))
    return "\n".join(lines)
