# Backend: Migrations

## When to use

Use this skill when creating or changing database schemas.

## Requirements

- Versioned migrations.
- Reproducible execution.
- Migration history tracking.
- Schema compatibility checks.
- Rollback or forward-recovery strategies.
- Database initialization.
- Seed data separated from production migrations.

## Rules

- Keep migrations small and ordered.
- Do not mix data fixes with schema changes unless necessary.
- Test migrations on both SQLite and PostgreSQL when both are supported.
- Preserve UUIDs and data integrity.
- Provide recovery steps for interrupted migrations.
- Never assume identical SQL across databases.
