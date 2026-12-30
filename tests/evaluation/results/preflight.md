{
  "checked_at": "2026-12-30",
  "origin_main": "cd64e7f39945c4d6a6bb68b67c740c9383ea81b8",
  "head_at_preflight": "cd64e7f39945c4d6a6bb68b67c740c9383ea81b8",
  "summary": "Phase 2 deterministic acceptance checks pass. Phase 3 is partial and uncommitted: web-cloudflare and web-rust blueprints and shared contracts exist and pass artifact checks; mobile-ios, mobile-android, sqlite-to-postgres utility, migration kits, and make test-blueprints are absent. Phase 4 adds the evaluation system and records those four gaps as baseline exceptions.",
  "verified": [
    "Existing acceptance suite `make test` passes deterministic skill, scenario, evaluator, checker, and installer checks.",
    "blueprints/web-cloudflare and blueprints/web-rust pass deterministic artifact checks (structure, Makefile targets, Svelte 5, TypeScript strict, SSG islands, supported backend, database boundary, migrations, API contract, auth, env management, tests, build config, deployment config, docs, no secrets, kill safety).",
    "Phase 2 live acceptance scenarios were NOT RUN in tests/acceptance/results/agent-runs.md because no agent CLI or model credentials were available."
  ],
  "missing_or_blocked": [
    "blueprints/mobile-ios",
    "blueprints/mobile-android",
    "blueprints/shared/migrations/sqlite-to-postgres",
    "skills/tsir/migration-kits",
    "no claude or codex CLI and no model API credentials on this machine: live agent evaluation is NOT RUN"
  ],
  "baseline_exceptions": [
    "blueprint.mobile_ios",
    "blueprint.mobile_android",
    "blueprint.shared_postgres_migration",
    "skills.migration_kits"
  ]
}
