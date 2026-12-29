# Backend: Projections

## When to use

Use this skill when building denormalized read models or search indexes.

## Rules

- main.db is authoritative.
- flat.db and search.db are derived data stores.
- Projections must be rebuildable from authoritative data.
- Use explicit projection definitions.
- Support incremental updates and full rebuilds.
- Make processing idempotent.
- Track projection version.
- Monitor consistency.
- Use bounded background execution.
- Shut down gracefully.

## Do not

- Do not treat derived stores as authoritative.
- Do not duplicate every table without a query advantage.
- Do not compromise transactional integrity for async processing.
