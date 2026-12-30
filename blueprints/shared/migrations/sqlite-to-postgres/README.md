# Shared: SQLite-to-PostgreSQL Migration Utility

A small, typed, transactional data migration utility for the TSIR booking contract. It moves rows from the SQLite schema used by the web blueprints into the PostgreSQL schema in `schema.sql`, then verifies the result before commit.

It does not change application code, replace the database adapter, or cut over traffic. Use it with a planned backup, a maintenance window, and explicit approval.

## Type mapping

| SQLite storage | PostgreSQL target | Conversion |
| --- | --- | --- |
| `TEXT` UUID keys, names, emails, hashes, roles, status, notes | `TEXT` | Kept as-is; UUID primary keys avoid sequence rewrites. |
| `INTEGER` duration, price, counts | `INTEGER` | Must be an integer. |
| `INTEGER` `active` in `services` and `staff` | `BOOLEAN` | `1` becomes `true`; `0` becomes `false`; other values fail. |
| ISO UTC `TEXT` timestamps ending in `Z` | `TIMESTAMPTZ` | Parsed as UTC and normalized to ISO UTC. Offsets other than `Z` fail to avoid timezone ambiguity. |

The PostgreSQL schema uses `BOOLEAN` for `active`. The contract allows `BOOLEAN` or `SMALLINT`; this utility documents and verifies the `BOOLEAN` mapping. Update the PostgreSQL adapter to return `active` as a boolean when it reads this schema.

## Files

```text
migrate.ts                 CLI and library: read, convert, insert, verify
schema.sql                 PostgreSQL target tables and indexes
migrate.test.ts            Bun unit tests and PostgreSQL integration tests
scripts/run-integration.sh Start a temporary local PostgreSQL cluster and run tests
Makefile                   check, test, unit-test, integration-test, clean
```

## Safety model

- **Refuses non-empty targets.** If any target table already has rows, the utility stops before writing. It never truncates, deletes, or overwrites rows.
- **One transaction.** Schema creation, locks, inserts, and verification run in one PostgreSQL transaction. Any error rolls back all changes.
- **Table locks.** Target tables are locked in `ACCESS EXCLUSIVE` mode inside the transaction before the empty check and inserts.
- **Explicit conversion errors.** Unknown types, invalid booleans, malformed timestamps, missing columns, or missing SQLite tables fail with a clear error. No value is silently dropped.
- **Full verification.** Before commit, it compares row counts and canonical column values for every table against the converted SQLite source. It fails on any difference.
- **Dry run.** `--dry-run` validates the SQLite source and checks target emptiness without applying schema or inserting data.

The utility covers only the six booking tables in `TABLES`. It does not migrate triggers, views, sequences, or extra application tables. Add and review explicit mappings before using it on a different schema.

## Usage

Requirements: Bun (with built-in `bun:sqlite` and `Bun.SQL`) and PostgreSQL 16+ for the target.

```sh
bun migrate.ts --sqlite /path/to/booking.sqlite \
  --postgres 'postgres://user:password@host:5432/booking?sslmode=require' \
  --dry-run

bun migrate.ts --sqlite /path/to/booking.sqlite \
  --postgres 'postgres://user:password@host:5432/booking?sslmode=require'
```

Do not paste production credentials into shell history on shared machines. Use environment variables or a secret manager to build the connection string. Example with a placeholder:

```sh
export PG_URL="postgres://app_user:${PG_PASSWORD:?set PG_PASSWORD}@db.example.test:5432/booking?sslmode=require"
bun migrate.ts --sqlite ./data/booking.sqlite --postgres "$PG_URL" --dry-run
```

Options:

- `--sqlite <path>`: source SQLite database. Read-only; the source file is not modified.
- `--postgres <url>`: target PostgreSQL connection URL.
- `--dry-run`: validate and report planned row counts; make no writes.
- `--no-verify`: skip full row verification before commit. Not recommended; use only for diagnosis.
- `--help`: print usage.

The normal run prints copied table counts and exits nonzero on any error.

## Runbook

1. **Back up the SQLite source.**
   ```sh
   sqlite3 ./data/booking.sqlite ".backup './data/booking.pre-migration.sqlite'"
   ```
   Confirm the backup exists and opens.
2. **Back up the PostgreSQL target** if it contains shared data (it must be empty for these tables, but run `pg_dump` as part of your normal change process).
3. **Stop writes** to the SQLite-backed application, or accept a read-only window. This avoids rows changing after the read.
4. **Run the dry run** with `--dry-run`. Confirm table counts and the empty-target result.
5. **Run the migration** without `--dry-run`. It applies `schema.sql`, inserts all rows, verifies counts and data, and commits. If any step fails, the transaction rolls back.
6. **Confirm PostgreSQL data** directly:
   ```sh
   psql "$PG_URL" -c 'SELECT COUNT(*) FROM users;'
   psql "$PG_URL" -c 'SELECT COUNT(*) FROM appointments;'
   ```
7. **Switch the application database adapter** to PostgreSQL behind configuration. Verify auth, services, availability, booking creation, booking status changes, and cancellation against PostgreSQL.
8. **Keep the SQLite database unchanged** until the new deployment is proven.

## Rollback and recovery

- **Failure before commit:** the transaction rolls back. The target tables remain as they were (empty for a fresh migration). Fix the source error and run again. The SQLite source is untouched.
- **Failure after commit, before traffic switch:** keep traffic on the SQLite deployment. Investigate the PostgreSQL data, and rerun after resetting only the target tables through an approved database procedure. The utility itself does not delete target rows.
- **Rollback after traffic switch:** stop writes to PostgreSQL, switch the adapter configuration back to SQLite, and keep the pre-migration SQLite backup. Do not write to PostgreSQL and SQLite at the same time. If PostgreSQL took new writes after cutover, those writes are not in SQLite; reconcile them explicitly before reverting.
- **Forward recovery:** if SQLite changed after migration and you must retry, restore or prepare an empty target through an approved process, rerun the dry run, then rerun the migration. Never truncate a live database as part of an automated retry.

Test any rollback procedure on a copy before production. Do not claim migration success without the verification pass and a real PostgreSQL check.

## Testing

```sh
make check
```

`make check` runs unit tests for conversion and schema parsing. When `initdb`, `pg_ctl`, and `createdb` exist, it starts a temporary local PostgreSQL cluster on a free loopback port, creates a temporary database, runs integration tests, and stops and deletes the cluster. It also tests:

- Dry run writes nothing.
- All six tables migrate with `BOOLEAN` and `TIMESTAMPTZ` mappings.
- Non-empty targets are refused and existing rows remain.
- An invalid source row rolls back schema and rows.
- Verification detects changed target data.

If PostgreSQL server binaries are missing, `make check` runs unit tests and prints a clear `SKIP` line for integration tests. It does not report skipped integration tests as passing.

## Limitations

- Requires the exact booking tables and columns in `TABLES`; a different schema needs a reviewed mapping.
- No support for partial table migration, triggers, views, or sequences.
- Verification compares all rows and columns in memory; very large data sets need a streaming or batched version.
- The temporary integration cluster uses trust authentication on loopback only for tests. Never use that configuration for real data.
