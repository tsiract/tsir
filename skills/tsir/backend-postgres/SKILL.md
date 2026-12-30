# Backend: PostgreSQL

## When to use

Use this skill when PostgreSQL is the selected database for a new requirement or an existing project.

## Rules

- PostgreSQL is the second supported adapter, selected by configuration.
- Business logic must not depend on PostgreSQL-specific behavior unless explicitly documented.
- Use versioned migrations.
- Test migrations against PostgreSQL specifically.
- Account for type differences, transaction behavior, indexes, and concurrency.
- Keep connection pools bounded. On Cloudflare Workers, use a Workers-compatible connection method such as Hyperdrive and verify the current recommended approach.
- Do not assume SQLite behavior.
- Plan the migration from SQLite when it is introduced. See `backend-migrations`.
- Verify backup, restore, and failover expectations for the hosting target.
