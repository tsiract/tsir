# Migration Kit: Database Migration

## When to use

Use this kit when a modernization or rewrite must move data or schema between databases, especially SQLite to PostgreSQL, or when preserving an existing database during an incremental rewrite. It is a focused companion to `migration-and-rewriting`, `backend-migrations`, and `backend-postgres`.

## Rules

- Keep the existing database during discovery and planning. Do not replace it automatically.
- Move to SQLite or PostgreSQL only with an explicit plan, backup, validation, and rollback or forward-recovery path.
- Keep schema changes versioned and ordered. Do not edit an applied migration.
- Use an adapter boundary so business logic does not embed engine-specific SQL.
- Preserve identifiers, unique values, constraints, and referential integrity.
- Never run destructive migration commands without explicit authorization.

## Plan before moving data

Document:

1. Source engine, schema, row counts per table, foreign keys, indexes, and triggers.
2. Target schema with explicit type mapping: booleans, timestamps and time zones, integers, text, binary data, and defaults.
3. Migration order that respects foreign keys.
4. Cutover plan, allowed downtime, and who approves it.
5. Backup location and restore test.
6. Verification queries and acceptance criteria.
7. Rollback procedure, including what happens to writes made after cutover.
8. Recovery path if migration fails midway.

## Execution checklist

- Take a real backup and confirm it opens.
- Stop writes or use a consistent read window.
- Run a dry run and compare planned row counts with source counts.
- Run the migration against a real target database in a transaction where possible.
- Verify row counts, key data, nulls, timestamps, booleans, and foreign keys.
- Test the application against the new database behind configuration.
- Switch traffic only after verification. Keep the source database unchanged until proven.
- Do not delete source data or drop target tables as an automatic rollback step.

## SQLite to PostgreSQL notes

- UUID text primary keys stay text; no sequence rewrite is needed.
- Integer booleans map to boolean or smallint, and the mapping must be documented consistently in the adapter.
- ISO UTC text timestamps map to `TIMESTAMPTZ`; compare instants, not raw strings.
- Test PostgreSQL-specific behavior against real PostgreSQL, not an in-memory substitute.
- A shared migration utility for the booking contract lives in `blueprints/shared/migrations/sqlite-to-postgres/`. Inspect it and adapt only after reviewing its schema and safety rules.

## Verification and reporting

Report source and target row counts, verification results, what was preserved, what changed, cutover status, and rollback readiness. Do not claim success without a real migration run and verification against the target database.
