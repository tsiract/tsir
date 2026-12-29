# Monorepo project (generic stub)

## Languages
- TypeScript
- SQL
- Markdown
- JSON

## Database approach
- SQLite-first with PostgreSQL-compatible adapter.
- Three-database architecture: main.db (canonical), flat.db (denormalized read models, optional), search.db (specialized search/indexing, optional).
- Versioned migrations per database under packages/database/migrations/{main,flat,search}/.
- main.db is authoritative; flat.db and search.db are derived and rebuildable.

## File tree
```text
├── README.md
├── Makefile
├── package.json
├── bun.lock
├── tsconfig.base.json
├── .env.example
├── apps/
│   ├── web/
│   │   ├── package.json
│   │   ├── index.html
│   │   ├── src/
│   │   │   ├── main.ts
│   │   │   ├── App.svelte
│   │   │   └── lib/
│   │   ├── public/
│   │   └── vite.config.ts
│   ├── admin/
│   │   ├── package.json
│   │   └── src/
│   ├── api/
│   │   ├── package.json
│   │   └── src/
│   │       ├── index.ts
│   │       └── routes/
│   └── worker/
│       ├── package.json
│       └── src/
│           └── index.ts
├── packages/
│   ├── config/
│   │   ├── package.json
│   │   └── src/
│   │       └── index.ts
│   ├── types/
│   │   ├── package.json
│   │   └── src/
│   ├── utils/
│   │   ├── package.json
│   │   └── src/
│   ├── validation/
│   │   ├── package.json
│   │   └── src/
│   ├── logger/
│   │   ├── package.json
│   │   └── src/
│   ├── database/
│   │   ├── package.json
│   │   ├── src/
│   │   │   ├── client.ts
│   │   │   ├── schema.ts
│   │   │   └── migrations.ts
│   │   ├── migrations/
│   │   │   ├── main/
│   │   │   │   ├── 0001_init.sql
│   │   │   │   └── 0002_*.sql
│   │   │   ├── flat/
│   │   │   │   └── 0001_read_model.sql
│   │   │   └── search/
│   │   │       └── 0001_fts.sql
│   │   └── data/
│   │       ├── main.db
│   │       ├── flat.db
│   │       └── search.db
│   ├── auth/
│   │   ├── package.json
│   │   └── src/
│   ├── ui/
│   │   ├── package.json
│   │   └── src/
│   └── shared/
│       ├── package.json
│       └── src/
├── configs/
│   ├── app.json
│   ├── features.json
│   ├── permissions.json
│   └── environments/
│       ├── development.json
│       ├── staging.json
│       └── production.json
├── tooling/
│   ├── scripts/
│   │   ├── check.ts
│   │   ├── build.ts
│   │   └── clean.ts
│   └── generators/
│       ├── create-app.ts
│       └── create-package.ts
├── docs/
│   ├── README.md
│   ├── architecture.md
│   └── adr/
└── data/
    ├── main.db
    ├── flat.db
    └── search.db
```
```text
# Makefile targets
make dev   # kill + start dev
make kill  # stop project-owned processes
make build # bun run build
make test  # bun test
make check # bun run check
make clean # remove build artifacts
```
