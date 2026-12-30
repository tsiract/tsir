# Backend: Migrations

## When to use

Use this skill when creating or changing database schemas, or when planning a SQLite-to-PostgreSQL migration.

## Schema migrations

- Versioned migrations.
- Reproducible execution.
- Migration history tracking.
- Schema compatibility checks.
- Rollback or forward-recovery strategy.
- Database initialization.
- Seed data separated from production migrations.
- Keep migrations small and ordered.
- Do not mix data fixes with schema changes unless necessary.
- Test migrations against the actual selected database. Test both SQLite and PostgreSQL when both are supported.

## SQLite to PostgreSQL migration

When a project moves to PostgreSQL, plan and verify it:

1. Document the target schema and compatibility differences (types, booleans, JSON, timestamps and time zones, binary data, case sensitivity, auto-increment behavior, and transaction semantics).
2. Provide a repeatable migration script that moves schema and data.
3. Preserve identifiers such as UUIDs, along with unique values and constraints.
4. Account for sequences, indexes, constraints, and foreign keys.
5. Verify row counts, checksums or sampled data, and referential integrity after the move.
6. Define the cutover plan, downtime expectation, and rollback or forward-recovery path.
7. Keep the adapter switch behind configuration, not scattered code edits.

## Rules

- Never assume identical SQL works on both databases.
- Never edit an applied production migration. Add a new one.
- Test interrupted migration recovery.
- Verify data integrity before switching traffic.
- Do not claim migration success without verification against the target database.
