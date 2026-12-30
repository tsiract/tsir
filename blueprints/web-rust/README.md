# Blueprint: Web with Rust (axum, Tokio, SQLite)

A complete appointment-booking reference app.

- Frontend: Svelte 5, TypeScript strict, Vite multi-page static pages, per-page client islands, View Transition API, mobile-first CSS.
- Backend: Rust with axum 0.8 on Tokio, serde, SQLite through rusqlite (bundled SQLite), Argon2 password hashing.
- Database: SQLite behind a `BookingStore` trait. A PostgreSQL implementation can replace `SqliteStore` without changing routes.
- Contract: `../shared/contracts/booking-api.md` and `openapi.yaml`. The API matches the Cloudflare blueprint.

## Layout

```text
frontend/                       Svelte 5 static pages and islands
  src/entries/                  Small entry files that mount only the page island
  src/lib/islands/              Svelte 5 islands (auth, booking, staff, ...)
  vite.config.ts                Multi-page build, /api proxy to 127.0.0.1:8080
backend/
  src/app.rs                    axum routes, authorization, response mapping
  src/domain.rs                 Pure validation, slots, and booking rules
  src/db/mod.rs                 BookingStore trait (persistence boundary)
  src/db/sqlite.rs              SQLite implementation, migrations runner, seed
  src/password.rs               Argon2 hashing, token and SHA-256 helpers
  src/main.rs                   API server (also serves frontend/dist)
  src/bin/seed.rs               Idempotent development seed
  migrations/0001_init.sql      Versioned SQLite migration
  tests/                        API integration and domain tests
scripts/dev.sh, kill.sh         Local process management
```

## Setup

Requirements: Bun (frontend tooling), Rust toolchain (cargo, rustfmt, clippy), and a C compiler (bundled SQLite compiles with `cc`).

```sh
make install
make check
make dev
```

`make dev` runs `make kill` first, builds frontend and backend, applies migrations and seed data, and starts:

- Rust API and static files: `http://127.0.0.1:8080`
- Vite dev server: `http://127.0.0.1:5173`

Seeded staff login: `staff@example.test` / `password123`. Register a customer in the UI to test booking.

Stop with `make kill`. It stops only the PIDs started by this project and their children.

## Commands

| Command | Purpose |
| --- | --- |
| `make install` | Install frontend dependencies and fetch Rust crates. |
| `make dev` | Stop old dev processes, then start the API and Vite. |
| `make kill` | Stop only this project's dev processes. |
| `make check` | Prettier check, Svelte/TS strict typecheck, Bun tests, Vite build; cargo fmt check, clippy (`-D warnings`), tests, build. |
| `make test` | Run frontend and backend tests only. |
| `make seed` | Apply migrations and seed the local database. |
| `make clean` | Stop processes and remove build output, local data, and `.dev`. |

## Environment

Copy `.env.example` values into your shell or process manager. The binary reads environment variables and does not load `.env` files itself.

- `DATABASE_PATH` (default `data/booking.sqlite` when run from `backend/`, set to `backend/data/booking.sqlite` by `make dev`)
- `HOST` (default `127.0.0.1`), `PORT` (default `8080`)
- `STATIC_DIR` (default `../frontend/dist`)
- `SESSION_TTL_HOURS` (default `168`)

`.gitignore` excludes `.env`, local databases, build output, and logs. Do not commit secrets. This app needs no API keys. Put deployment secrets such as TLS credentials or database URLs in the process environment or a secret manager.

## Database

- Migration history is tracked in `schema_migrations`. On startup the server applies `migrations/0001_init.sql` once.
- `backend/src/db/sqlite.rs` is the only file with SQL. Routes use the `BookingStore` trait.
- Booking creation uses one `INSERT ... SELECT ... WHERE NOT EXISTS` statement. The overlap check and insert are atomic, so parallel requests cannot double-book a slot (covered by a test).
- SQLite runs in WAL mode with foreign keys enabled.
- To move to PostgreSQL, implement `BookingStore` for PostgreSQL, reuse the migration utility in `../shared/migrations/sqlite-to-postgres/`, and verify before cutover. Type notes are in `../shared/contracts/booking-api.md`.

## Testing

`cargo test` covers auth and sessions, expired sessions, service and staff permissions, availability, booking rules, conflicts, status transitions, cancellation window, validation, parallel booking requests, and migration/seed persistence. Domain tests cover timestamp parsing, slot windows, busy ranges, and day bounds. `bun test` covers frontend validation helpers.

## Production notes

- Put the API behind a TLS-terminating reverse proxy or load balancer.
- Use `cargo build --release` and run `backend/target/release/booking-api` with explicit environment variables.
- Back up the SQLite file safely (use SQLite's backup or `.backup` while WAL is active).
- Do not seed the development staff account in production. Create staff accounts through an operator action (`SqliteStore::promote_to_staff`).
