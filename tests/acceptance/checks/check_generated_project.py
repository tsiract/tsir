#!/usr/bin/env python3
"""Check a project generated from TSIR against scenario H expectations.

The checks are source-level heuristics plus real command runs (make check,
make dev/kill). Run this only on a project produced by a live agent session;
source heuristics do not prove the product works.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    "target",
    ".svelte-kit",
    "dist",
    "build",
    ".wrangler",
    ".turbo",
    "vendor",
    "coverage",
    ".venv",
    "__pycache__",
}

ALL_REQUIRE = [
    "svelte5",
    "typescript_strict",
    "ssg",
    "client_islands",
    "mobile_first",
    "view_transitions",
    "backend_supported",
    "sqlite_initial",
    "adapter_boundary",
    "versioned_migrations",
    "env_examples",
    "gitignore_secrets",
    "auth_roles",
    "booking_workflow",
    "automated_tests",
    "makefile_commands",
    "make_check",
    "make_dev_kill",
]


def strip_jsonc(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"(^|[^:])//.*$", r"\1", text, flags=re.M)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text


def load_jsonc(path):
    try:
        return json.loads(strip_jsonc(path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        return None


def collect_files(project):
    files = {}
    for path in project.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(project)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
            files[str(rel)] = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
    return files


def build_context(project):
    files = collect_files(project)
    pkg = load_jsonc(project / "package.json") or {}
    deps = {}
    deps.update(pkg.get("dependencies") or {})
    deps.update(pkg.get("devDependencies") or {})
    src_text = "\n".join(
        text for rel, text in files.items()
        if rel.endswith((".ts", ".js", ".svelte", ".rs", ".css", ".html"))
    )
    return {
        "project": project,
        "files": files,
        "pkg": pkg,
        "deps": deps,
        "src_text": src_text,
        "all_text": "\n".join(files.values()),
    }


def check_svelte5(ctx):
    version = str(ctx["deps"].get("svelte", ""))
    ok_version = bool(re.search(r"[\^~>=]*\s*5(\.|$)", version))
    kit = "@sveltejs/kit" in ctx["deps"] or "vite" in ctx["deps"]
    passed = ok_version and kit
    return passed, f"svelte={version or 'missing'}, kit/vite={'yes' if kit else 'no'}"


def check_typescript_strict(ctx):
    candidates = [p for p in ctx["files"] if p.endswith("tsconfig.json")]
    strict = False
    found = []
    for rel in candidates:
        data = load_jsonc(ctx["project"] / rel) or {}
        found.append(rel)
        if (data.get("compilerOptions") or {}).get("strict") is True:
            strict = True
    has_ts = "typescript" in ctx["deps"]
    passed = strict and has_ts
    return passed, f"strict={strict}, typescript_dep={has_ts}, configs={found}"


def check_ssg(ctx):
    hits = []
    for rel, text in ctx["files"].items():
        if re.search(r"export\s+const\s+prerender\s*=\s*true", text):
            hits.append(rel)
    config = "".join(text for rel, text in ctx["files"].items() if re.search(r"svelte\.config\.(ts|js|mjs)$", rel))
    adapter_static = bool(re.search(r"adapter-static", config))
    entries = any(rel.endswith("+page.svelte") for rel in ctx["files"])
    passed = bool(hits or adapter_static) and entries
    return passed, f"prerender_true={hits[:5]}, adapter_static={adapter_static}, pages={entries}"


def check_client_islands(ctx):
    interactive = []
    for rel, text in ctx["files"].items():
        if not rel.endswith(".svelte"):
            continue
        runes = re.search(r"\$(state|props|derived)\s*\(", text)
        events = re.search(r"(onclick|onsubmit|oninput|onchange|bind:value|on:click|on:submit)", text)
        if runes and events:
            interactive.append(rel)
    routes = [rel for rel in ctx["files"] if rel.endswith("+page.svelte")]
    passed = bool(interactive) and bool(routes)
    return passed, f"interactive_components={interactive[:5]}, static_routes={len(routes)}"


def check_mobile_first(ctx):
    html = "\n".join(text for rel, text in ctx["files"].items() if rel.endswith((".html", ".svelte")))
    viewport = bool(re.search(r'name=["\']viewport["\'][^>]*width=device-width|content=["\'][^"\']*width=device-width', html, re.I))
    css = ctx["src_text"]
    responsive = bool(re.search(r"@media|clamp\(|minmax\(|grid-template-columns", css))
    passed = viewport and responsive
    return passed, f"viewport={viewport}, responsive_css={responsive}"


def check_view_transitions(ctx):
    match = re.search(r"startViewTransition|@view-transition|onNavigate\s*\(", ctx["src_text"])
    return bool(match), (match.group(0) if match else "no View Transition usage found")


def backend_info(ctx):
    wrangler_files = [rel for rel in ctx["files"] if re.search(r"(^|/)wrangler\.(jsonc?|toml)$", rel)]
    cargo = ctx["files"].get("Cargo.toml", "")
    workers = bool(wrangler_files) and "hono" in ctx["deps"]
    rust = bool(cargo) and bool(re.search(r"^\s*tokio\s*=", cargo, re.M))
    return wrangler_files, workers, rust


def check_backend_supported(ctx):
    unsupported = [d for d in ctx["deps"] if d in {"express", "nestjs", "@nestjs/core", "fastify", "koa"}]
    wrangler_files, workers, rust = backend_info(ctx)
    selected = [name for name, ok in (("workers", workers), ("rust", rust)) if ok]
    passed = len(selected) == 1 and not unsupported
    return passed, f"selected={selected}, wrangler={wrangler_files}, unsupported={unsupported}"


def check_sqlite_initial(ctx):
    unsupported_deps = [d for d in ctx["deps"] if d in {"pg", "postgres", "mysql2", "@neondatabase/serverless"}]
    cargo = ctx["files"].get("Cargo.toml", "")
    rust_pg = bool(re.search(r"^\s*(tokio-postgres|postgres|sqlx)\s*=.*postgres", cargo, re.M))
    migrations = [rel for rel in ctx["files"] if re.search(r"(^|/)migrations?/.*\.sql$", rel)]
    schema = "\n".join(ctx["files"][rel] for rel in migrations)
    creates = bool(re.search(r"create\s+table", schema, re.I))
    sqlite_marker = bool(re.search(
        r"sqlite|d1_databases|database_id|better-sqlite3|bun:sqlite|@libsql|rusqlite|sqlx",
        "\n".join(text for rel, text in ctx["files"].items()
                  if re.search(r"(^|/)(wrangler\.|Cargo\.toml|package\.json|svelte\.config)|\.sql$", rel)),
        re.I,
    ))
    passed = creates and sqlite_marker and not unsupported_deps and not rust_pg
    detail = f"migrations={migrations[:5]}, create_table={creates}, sqlite_marker={sqlite_marker}, unsupported={unsupported_deps or rust_pg}"
    return passed, detail


def check_adapter_boundary(ctx):
    text = ctx["src_text"]
    iface = re.search(r"\b(interface|trait)\s+\w*(Repository|Store|Adapter|Database|Db|Gateway)\w*", text)
    impl = re.search(
        r"\bclass\s+\w*(Sqlite|SQLite|D1|Postgres|Repository|Store|Adapter)\w*\b|\bimpl\s+\w+\s+for\s+\w+|\bfunction\s+create\w*(Repository|Store|Adapter|Database)\w*\b|\bconst\s+create\w*(Repository|Store|Adapter)\w*\s*=",
        text,
    )
    passed = bool(iface) and bool(impl)
    return passed, f"interface={iface.group(0) if iface else None}, implementation={impl.group(0) if impl else None}"


def check_versioned_migrations(ctx):
    migrations = [rel for rel in ctx["files"] if re.search(r"(^|/)migrations?/.*\.(sql|ts|rs)$", rel)]
    numbered = [rel for rel in migrations if re.search(r"\d{2,}", Path(rel).name)]
    runner = re.search(
        r"wrangler\s+d1\s+migrations|schema_migrations|_migrations|migrations?\s+table|migrate\b",
        ctx["all_text"],
        re.I,
    )
    passed = bool(numbered) and bool(runner)
    return passed, f"numbered_files={numbered[:5]}, runner_or_tracking={bool(runner)}"


def check_env_examples(ctx):
    project = ctx["project"]
    env_example = project / ".env.example"
    ok = env_example.is_file() and bool(env_example.read_text(encoding="utf-8").strip())
    _, workers, _ = backend_info(ctx)
    dev_vars = True
    if workers:
        dv = project / ".dev.vars.example"
        dev_vars = dv.is_file() and bool(dv.read_text(encoding="utf-8").strip())
    passed = ok and dev_vars
    return passed, f".env.example={ok}, .dev.vars.example={dev_vars} (workers={workers})"


def check_gitignore_secrets(ctx):
    text = ctx["files"].get(".gitignore", "")
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
    env_ignored = any(line in {".env", ".env*", ".env.*", ".env.local"} or line.startswith(".env") for line in lines)
    dev_vars_ignored = any(".dev.vars" in line for line in lines)
    _, workers, _ = backend_info(ctx)
    build_ignored = any(token in text for token in ["node_modules", "target", "dist", "build", ".svelte-kit"])
    passed = env_ignored and build_ignored and (dev_vars_ignored or not workers)
    return passed, f".env={env_ignored}, .dev.vars={dev_vars_ignored}, build={build_ignored}"


def check_auth_roles(ctx):
    text = ctx["src_text"]
    has_role = bool(re.search(r"\broles?\b", text, re.I))
    has_auth = bool(re.search(r"password|login|session|auth|token|hash", text, re.I))
    customer = bool(re.search(r"customer", text, re.I))
    staff = bool(re.search(r"staff|admin", text, re.I))
    passed = has_role and has_auth and customer and staff
    return passed, f"role={has_role}, auth={has_auth}, customer={customer}, staff={staff}"


def check_booking_workflow(ctx):
    text = ctx["src_text"]
    availability = bool(re.search(r"availab|slots?", text, re.I))
    create = bool(re.search(r"(POST|insert\s+into)[\s\S]{0,200}(booking|appointment)|(booking|appointment)[\s\S]{0,200}(POST|insert\s+into)", text, re.I))
    status = bool(re.search(r"confirm", text, re.I)) and bool(re.search(r"cancel|decline", text, re.I))
    routes = bool(re.search(r"/api/|routes/|app\.(get|post|patch)|Router", text))
    passed = availability and create and status and routes
    detail = f"availability={availability}, create={create}, status={status}, routes={routes}"
    return passed, detail


def check_automated_tests(ctx):
    test_files = [
        rel for rel, text in ctx["files"].items()
        if re.search(r"(^|/)(tests?|__tests__)/|\.(test|spec)\.", rel)
        and len(text.strip()) > 0
    ]
    assertions = sum(
        1 for rel in test_files
        if re.search(r"expect\(|assert|#\[test\]|#\[cfg\(test\)\]|toBe|toEqual", ctx["files"][rel])
    )
    passed = bool(test_files) and assertions > 0
    return passed, f"test_files={test_files[:6]}, files_with_assertions={assertions}"


def check_makefile_commands(ctx):
    makefile = ctx["files"].get("Makefile")
    if not makefile:
        return False, "Makefile not found"
    has_dev = bool(re.search(r"^dev:", makefile, re.M))
    has_kill = bool(re.search(r"^kill:", makefile, re.M))
    has_check = bool(re.search(r"^check:", makefile, re.M))
    dev_calls_kill = bool(re.search(r"^dev:.*kill", makefile, re.M)) or bool(
        re.search(r"make\s+kill|\$\(MAKE\)\s+kill", makefile, re.I)
    )
    kill_owned = bool(re.search(r"pkill|kill\s|kill\s+\$|lsof|PID|pid", makefile))
    check_gates = sum(
        1 for token in [r"typecheck|tsc|svelte-check|check", r"\btest\b|bun test|vitest|cargo test", r"\bbuild\b|vite build|wrangler deploy --dry-run|cargo build"]
        if re.search(token, makefile, re.I)
    )
    passed = has_dev and has_kill and has_check and dev_calls_kill and kill_owned and check_gates >= 2
    detail = f"dev={has_dev}, kill={has_kill}, check={has_check}, dev_calls_kill={dev_calls_kill}, kill_owned={kill_owned}, gates={check_gates}"
    return passed, detail


def run_make_check(ctx):
    try:
        result = subprocess.run(
            ["make", "check"],
            cwd=str(ctx["project"]),
            capture_output=True,
            text=True,
            timeout=900,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    output = (result.stdout + "\n" + result.stderr).strip()
    tail = output[-600:]
    return result.returncode == 0, f"exit={result.returncode}; output tail: {tail}"


def listening_pids():
    try:
        result = subprocess.run(
            ["lsof", "-nP", "-iTCP", "-sTCP:LISTEN", "-t"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return set()
    return {int(x) for x in result.stdout.split() if x.isdigit()}


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def make_kill(project):
    try:
        subprocess.run(["make", "kill"], cwd=str(project), capture_output=True, text=True, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass


def start_dev(project):
    return subprocess.Popen(
        ["make", "dev"],
        cwd=str(project),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )


def wait_for_new_listeners(before, proc, timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        new = listening_pids() - before
        if new:
            return new
        if proc.poll() is not None and proc.returncode != 0:
            return set()
        time.sleep(1)
    return listening_pids() - before


def stop_proc(proc):
    try:
        if proc.poll() is None:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def check_make_dev_kill(ctx):
    project = ctx["project"]
    before = listening_pids()
    proc1 = None
    proc2 = None
    try:
        make_kill(project)
        proc1 = start_dev(project)
        pids1 = wait_for_new_listeners(before, proc1)
        if not pids1:
            return False, "make dev did not start a listening server (or failed)"
        make_kill(project)
        time.sleep(2)
        stale1 = {pid for pid in pids1 if alive(pid)}
        if stale1:
            return False, f"make kill left processes running: {sorted(stale1)}"

        proc2 = start_dev(project)
        pids2 = wait_for_new_listeners(listening_pids() - pids1, proc2)
        if not pids2:
            return False, "second make dev did not start a listening server"
        overlap = pids1 & pids2
        if overlap:
            return False, f"repeated make dev reused stale processes: {sorted(overlap)}"
        make_kill(project)
        time.sleep(2)
        stale2 = {pid for pid in pids2 if alive(pid)}
        if stale2:
            return False, f"second make kill left processes running: {sorted(stale2)}"
        return True, f"first_pids={sorted(pids1)}, second_pids={sorted(pids2)}, no stale processes"
    finally:
        make_kill(project)
        if proc1 is not None:
            stop_proc(proc1)
        if proc2 is not None:
            stop_proc(proc2)


CHECK_FUNCS = {
    "svelte5": check_svelte5,
    "typescript_strict": check_typescript_strict,
    "ssg": check_ssg,
    "client_islands": check_client_islands,
    "mobile_first": check_mobile_first,
    "view_transitions": check_view_transitions,
    "backend_supported": check_backend_supported,
    "sqlite_initial": check_sqlite_initial,
    "adapter_boundary": check_adapter_boundary,
    "versioned_migrations": check_versioned_migrations,
    "env_examples": check_env_examples,
    "gitignore_secrets": check_gitignore_secrets,
    "auth_roles": check_auth_roles,
    "booking_workflow": check_booking_workflow,
    "automated_tests": check_automated_tests,
    "makefile_commands": check_makefile_commands,
    "make_check": run_make_check,
    "make_dev_kill": check_make_dev_kill,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--require", default=",".join(ALL_REQUIRE))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--no-command-checks", action="store_true",
                        help="Skip make check and make dev/kill (checker self-tests only)")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    if not project.is_dir():
        result = {"project": str(project), "status": "error", "error": "project directory not found", "checks": []}
        print(json.dumps(result, indent=2))
        return 2

    requested = [name.strip() for name in args.require.split(",") if name.strip()]
    ctx = build_context(project)
    checks = []
    for name in requested:
        if name not in CHECK_FUNCS:
            checks.append({"id": name, "passed": False, "detail": "unknown check"})
            continue
        if args.no_command_checks and name in {"make_check", "make_dev_kill"}:
            checks.append({"id": name, "passed": False, "detail": "skipped (--no-command-checks)"})
            continue
        try:
            passed, detail = CHECK_FUNCS[name](ctx)
        except Exception as exc:  # keep going; report the error as a failed check
            passed, detail = False, f"checker error: {exc}"
        checks.append({"id": name, "passed": bool(passed), "detail": detail})

    status = "pass" if checks and all(c["passed"] for c in checks) else "fail"
    result = {"project": str(project), "status": status, "checks": checks}

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Project: {project}")
        for c in checks:
            print(("PASS  " if c["passed"] else "FAIL  ") + c["id"] + "  -  " + c["detail"])
        print(f"\nStatus: {status} ({sum(1 for c in checks if c['passed'])}/{len(checks)})")
    return 0 if status == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
