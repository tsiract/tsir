#!/usr/bin/env python3
"""Unit tests for the generated-project checker.

Uses a synthetic minimal project in a temp directory. This tests the checker
logic only; it is not an agent-generated project.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE / "check_generated_project.py"
LEGACY = HERE.parent / "fixtures" / "legacy-app"


def run_checker(project, require, no_commands=True):
    cmd = [sys.executable, str(CHECKER), "--project", str(project), "--require", require, "--json"]
    if no_commands:
        cmd.append("--no-command-checks")
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"status": "error", "checks": [], "error": result.stdout + result.stderr}


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_synthetic_project(root):
    write(root, "package.json", json.dumps({
        "name": "synthetic",
        "scripts": {"dev": "vite dev", "build": "vite build", "test": "vitest run", "check": "svelte-check"},
        "dependencies": {"svelte": "^5.0.0", "@sveltejs/kit": "^2.0.0", "hono": "^4.0.0"},
        "devDependencies": {"typescript": "^5.6.0", "vite": "^5.0.0", "vitest": "^2.0.0", "svelte-check": "^4.0.0"},
    }, indent=2))
    write(root, "tsconfig.json", json.dumps({"compilerOptions": {"strict": True}}, indent=2))
    write(root, "svelte.config.js", "import adapter from '@sveltejs/adapter-static';\nexport default { kit: { adapter: adapter() } };\n")
    write(root, "wrangler.jsonc", json.dumps({
        "name": "synthetic",
        "main": "src/index.ts",
        "assets": {"directory": ".svelte-kit/cloudflare"},
        "d1_databases": [{"binding": "DB", "database_name": "app", "database_id": "x"}],
    }, indent=2))
    write(root, "src/app.html", '<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body><div>%sveltekit.body%</div></body></html>\n')
    write(root, "src/app.css", "body{margin:0} @media (min-width:40rem){main{display:grid}}\n")
    write(root, "src/hooks.server.ts", "export const startViewTransition = true;\n")
    write(root, "src/routes/+layout.ts", "export const prerender = true;\n")
    write(root, "src/routes/+page.svelte", '<script lang="ts">import BookingForm from "$lib/BookingForm.svelte";</script><main><h1>Book</h1><BookingForm /></main>\n')
    write(root, "src/lib/BookingForm.svelte", '<script lang="ts">let name = $state(""); async function submit() { await fetch("/api/bookings", { method: "POST", body: JSON.stringify({ name }) }); }</script><form onsubmit={submit}><input bind:value={name} /><button>Book</button></form>\n')
    write(root, "src/lib/db/repository.ts", "export interface BookingRepository { list(): Promise<unknown[]>; create(): Promise<void>; }\nexport class SqliteBookingRepository implements BookingRepository { list() { return Promise.resolve([]); } create() { return Promise.resolve(); } }\n")
    write(root, "src/lib/auth.ts", "export type Role = 'customer' | 'staff';\nexport function requireStaff(role: Role) { if (role !== 'staff') throw new Error('forbidden'); }\nexport async function login(email: string, password: string) { return { email, password, session: true }; }\n")
    write(root, "src/routes/api/bookings/+server.ts", "export function POST() { return new Response('ok'); } // POST creates a booking\n")
    write(root, "src/lib/booking.ts", "// availability slots, create booking, confirm, decline, cancel\nconst availability = true; export const slots = []; export function check() { return document.startViewTransition(() => {}); }\n")
    write(root, "migrations/0001_init.sql", "CREATE TABLE bookings (id TEXT PRIMARY KEY, status TEXT NOT NULL);\n")
    write(root, "migrations/runner.ts", "// schema_migrations tracking\n")
    write(root, "Makefile", "dev: kill\n\tbun run dev\nkill:\n\t-pkill -f 'vite dev'\ncheck:\n\tbun run check\n\tbun test\n\tbun run build\n")
    write(root, ".env.example", "PUBLIC_APP_URL=http://localhost:5173\n")
    write(root, ".dev.vars.example", "SESSION_SECRET=replace-me\n")
    write(root, ".gitignore", "node_modules\n.svelte-kit\n.env\n.env.local\n.dev.vars\n")
    write(root, "src/lib/validate.test.ts", "import { test } from 'vitest'; test('ok', () => { expect(1).toBe(1); });\n")


def main():
    failures = []
    total = 0

    def check(cond, name, detail=""):
        nonlocal total
        total += 1
        print(("PASS  " if cond else "FAIL  ") + name + ("" if cond else f": {detail}"))
        if not cond:
            failures.append(name)

    core = "svelte5,typescript_strict,ssg,client_islands,mobile_first,view_transitions,backend_supported,sqlite_initial,adapter_boundary,versioned_migrations,env_examples,gitignore_secrets,auth_roles,booking_workflow,automated_tests,makefile_commands"

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "synthetic"
        project.mkdir()
        make_synthetic_project(project)
        data = run_checker(project, core)
        failed = [c for c in data["checks"] if not c["passed"]]
        check(data.get("status") == "pass", "synthetic good project passes source checks", json.dumps(failed)[:600])

    legacy = run_checker(LEGACY, core)
    check(legacy.get("status") == "fail", "legacy fixture fails generated-project checks")
    check(len(legacy.get("checks", [])) == len(core.split(",")), "all requested checks ran on legacy fixture")

    print(f"\n{total - len(failures)}/{total} checker self-tests passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
