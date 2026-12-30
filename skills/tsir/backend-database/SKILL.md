# Backend: Database

## When to use

Use this skill for database design, persistence interfaces, database selection, and schema strategy.

## Supported databases

TSIR supports SQLite and PostgreSQL only.

## New projects

SQLite is the mandatory starting database.

Design the persistence layer so the application can move to PostgreSQL through a database-driver or adapter configuration without rewriting business logic.

Requirements:

- Versioned migrations from the beginning.
- Explicit database interfaces (repositories or persistence ports).
- SQLite implementation first.
- PostgreSQL-compatible schema decisions where practical.
- No unnecessarily complicated generic ORM abstraction.
- A documented SQLite-to-PostgreSQL migration strategy.
- A repeatable migration script when PostgreSQL migration is introduced.
- Data integrity and migration verification.
- Preserve UUIDs and other application identifiers.
- Test database-specific behavior against the actual selected database.

Do not build an elaborate unused PostgreSQL implementation for theoretical future compatibility. Keep the adapter boundary clean and add the PostgreSQL adapter when the migration is planned.

## Adapter boundary

- Define persistence interfaces around business needs, not around SQL dialects.
- Keep database-specific code explicit where types, transactions, or concurrency differ.
- Do not leak SQLite or PostgreSQL quirks into business logic without documenting them.
- Never assume the same SQL works on both databases.

## Existing projects

- Respect the existing database and its tooling during discovery.
- Do not automatically replace a legacy database because new projects start with SQLite.
- If database modernization is requested, analyze the existing data model, constraints, migration needs, compatibility, and data volume first.
- Approved target databases remain SQLite and PostgreSQL.

## Optional projections

Read models, denormalized projections, and search stores are optional.

- Add them only when real query patterns and product requirements justify them.
- Do not impose multiple databases, denormalization, search databases, or asynchronous projections on every application.
- The canonical database stays authoritative.
- Derived read models must be rebuildable and recoverable.
- See `backend-projections` when a projection is justified.

## Tables and identifiers

- Use stable, explicit primary keys. UUIDv7 is a good default for application entities.
- Define foreign keys and constraints explicitly.
- Store timestamps in UTC with an explicit format.
- Keep seed data separate from production migrations.
