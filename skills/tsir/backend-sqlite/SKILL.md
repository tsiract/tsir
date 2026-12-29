# Backend: SQLite

## When to use

Use this skill when SQLite is the selected database.

## Rules

- SQLite is the default database.
- Keep schema portable where practical.
- Use versioned migrations.
- Preserve UUIDs during any migration.
- Test queries against SQLite specifically.
- Do not assume PostgreSQL behavior.
- Keep connections and write concurrency bounded.
- Prefer simple, explicit SQL.
