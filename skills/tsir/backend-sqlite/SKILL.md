# Backend: SQLite

## When to use

Use this skill when SQLite is the selected database, which is the default for new projects.

## Rules

- SQLite is the default starting database for new projects.
- Define an explicit persistence interface so PostgreSQL can be added through configuration later.
- Keep the schema PostgreSQL-compatible where practical.
- Use versioned migrations from the first schema.
- Preserve UUIDs during any migration.
- Test queries against SQLite specifically.
- Do not assume PostgreSQL behavior (for example, type coercion, case sensitivity, or concurrent writers).
- Keep connections and write concurrency bounded.
- Enable and verify foreign key enforcement.
- Choose a safe journal mode and verify it in production deployment (WAL for most local/server workloads, and confirm how the chosen host handles SQLite files).
- Note that on Cloudflare Workers, D1 provides the SQLite storage layer. Verify current D1 limits and behavior before relying on them.
- Prefer simple, explicit SQL.
- Evaluate SQLite FTS5 or R-Tree before adding another datastore for search or geo needs.

## Testing

- Run migrations and query tests against real SQLite.
- Test concurrent writes for critical flows.
- Verify backup and restore for the deployment target.
