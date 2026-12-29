# Backend: PostgreSQL

## When to use

Use this skill when PostgreSQL is the selected database.

## Rules

- PostgreSQL is the second adapter, selected by configuration.
- Business logic must not depend on PostgreSQL-specific behavior unless explicitly documented.
- Use versioned migrations.
- Test migrations against PostgreSQL specifically.
- Account for type differences, transaction behavior, and concurrency.
- Keep connection pools bounded.
- Do not assume SQLite behavior.
