# Backend: Projections

## When to use

Use this skill only when actual query patterns or product requirements justify denormalized read models or search indexes.

## Rules

- The canonical database is authoritative.
- Derived read models and search stores are rebuildable from canonical data.
- Add a projection only for a demonstrated query advantage. Do not duplicate every table by default.
- Use explicit projection definitions.
- Support incremental updates and full rebuilds.
- Make processing idempotent and ordered where required.
- Track projection version.
- Monitor consistency between canonical data and derived data.
- Use bounded background execution.
- Use a transactional outbox or equivalent reliable change tracking when asynchronous updates are needed.
- Support failed-event recovery and retries.
- Shut down gracefully.
- Do not compromise transactional integrity for async processing.

## Common justified cases

- Flattening multi-table reads for a hot page or report.
- Full-text or ranked search.
- Geospatial queries.
- Aggregations that are too expensive to compute per request.

When SQLite is the database, evaluate SQLite FTS5 and R-Tree before adding another database or engine.

## Do not

- Do not treat derived stores as authoritative.
- Do not add a search database or projection without a measured need.
- Do not introduce Elasticsearch or another heavyweight service automatically.
