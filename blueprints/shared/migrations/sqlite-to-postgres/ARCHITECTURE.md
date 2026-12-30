# Architecture: SQLite-to-PostgreSQL Migration Utility

## Flow

1. `migrate()` opens the SQLite file read-only with `bun:sqlite` and reads the six contract tables in foreign-key order.
2. `convertRows()` validates and converts each value by explicit column type.
3. For a dry run, it checks existing target tables and counts, then returns planned counts without writes.
4. For a real run, it starts a PostgreSQL transaction, applies `schema.sql` with `CREATE TABLE IF NOT EXISTS`, locks the six target tables, and refuses non-empty tables.
5. It inserts all rows with parameterized `INSERT` statements in the same transaction.
6. `verifyMigration()` reads every target row and compares row counts and canonical values with the converted source.
7. Commit happens only after verification succeeds. Any error rolls back the transaction and closes the client.

## Boundaries

| File | Responsibility |
| --- | --- |
| `migrate.ts` | CLI, SQLite read, conversion, transaction, target checks, verification. |
| `schema.sql` | PostgreSQL target DDL for the booking contract. |
| `migrate.test.ts` | Unit tests and PostgreSQL integration tests. |
| `scripts/run-integration.sh` | Disposable local PostgreSQL cluster for tests. |

No application code, HTTP route, or UI is part of this utility. Database adapter switching stays in the target application.

## Decisions

- **No external database driver.** Uses Bun built-ins (`bun:sqlite` and `Bun.SQL`) so the utility has no package dependency tree.
- **Explicit table and column registry.** `TABLES` is the allowlist for identifiers, ordering, key columns, and types. It prevents SQL injection from dynamic table names and makes unsupported schemas fail clearly.
- **Refuse non-empty target.** Prevents accidental duplicate rows, overwrites, or silent data loss. No truncate option exists.
- **Transaction and locks.** DDL and DML are one transaction; `ACCESS EXCLUSIVE` table locks close the gap between the empty check and inserts.
- **BOOLEAN and TIMESTAMPTZ.** SQLite integer booleans become real booleans and UTC text timestamps become timestamptz. The contract allows these mappings when documented.
- **Canonical verification.** Timestamps compare as instants, booleans as 0/1, integers as numbers, and text exactly. Rows compare sorted by primary key.
- **No production cutover automation.** The utility moves data only. Traffic switch, adapter configuration, backups, and rollback stay explicit operator actions.
