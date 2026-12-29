# Backend: Database

## When to use

Use this skill for database design and data access.

## Core rule

SQLite is the mandatory starting database for new projects. PostgreSQL is the second supported adapter and must be switchable through configuration.

## Adapter architecture

Support two adapters:

1. SQLite (default).
2. PostgreSQL.

The application must not be tightly coupled to either implementation. Define database-specific implementations behind explicit repository or persistence interfaces. Avoid a generic ORM abstraction only to support multiple databases. Keep database-specific behavior explicit where needed.

## Migration from day one

Every project must have migration infrastructure immediately:

- Versioned migrations.
- Reproducible execution.
- Migration history tracking.
- Schema compatibility checks.
- Rollback or forward-recovery strategies.
- Database initialization.
- Seed data separated from production migrations.

Support migrating operational data from SQLite to PostgreSQL. Account for UUID preservation, data types, indexes, constraints, unique values, timestamps and time zones, JSON, binary data, transaction boundaries, data integrity, and interrupted recovery.

Never assume identical SQL works across SQLite and PostgreSQL.

## Three-database architecture

Use three logically separated SQLite databases when justified.

### main.db: canonical records

- Authoritative source of truth.
- Business records and canonical entities.
- Transactional operations and data integrity.
- UUIDv7 primary keys for application entities.
- Simple single-table queries read directly from main.db.
- All authoritative writes go through this database.

### flat.db: denormalized read models

- Read optimization only.
- Flatten data from multiple canonical tables into optimized read structures.
- Avoid unnecessary joins at query time.
- Explicit projection definitions.
- Support incremental updates and full rebuilds.
- Never treat as authoritative.
- Only add when there is a meaningful query advantage.

### search.db: specialized search and indexing

- Optional. Do not initialize if not needed.
- Full-text search, geospatial search, ranking, specialized filtering, search-oriented indexes.
- Evaluate SQLite FTS5, R-Tree, extensions, and specialized engines based on requirements.
- Do not automatically introduce Elasticsearch or another heavyweight service.

## Asynchronous synchronization

main.db, flat.db, and search.db must support asynchronous projection updates.

Account for:

- Reliable change tracking.
- Transactional outbox or equivalent.
- Idempotent processing.
- Event ordering where required.
- Retry mechanisms.
- Failed-event recovery.
- Projection versioning.
- Full projection rebuilds.
- Consistency monitoring.
- Graceful shutdown.
- Bounded background execution.

main.db is authoritative. flat.db and search.db are derived. If a derived database is corrupted, rebuild it from authoritative data. Do not compromise transactional integrity for async processing.
