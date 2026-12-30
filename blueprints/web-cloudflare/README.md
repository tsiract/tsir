# Blueprint: Web on Cloudflare Workers

A complete appointment-booking reference app.

- Frontend: Svelte 5, TypeScript strict, Vite multi-page static pages, per-page client islands, View Transition API, mobile-first CSS.
- Backend: Hono on Cloudflare Workers, TypeScript strict, Bun for tooling and tests, Wrangler for local dev and deploy.
- Database: SQLite through Cloudflare D1, behind a `BookingStore` port. The same port has a `bun:sqlite` implementation for tests. A PostgreSQL adapter can implement the same port later.
- Contract: `../shared/contracts/booking-api.md` and `openapi.yaml`.

## Layout

```text
index.html, login.html, ...   Static HTML pages (one Vite entry each)
src/entries/                  Small entry files that mount only the page island
src/lib/islands/              Svelte 5 interactive islands (auth, booking, staff, ...)
src/lib/api.ts                Typed API client shared by islands
worker/src/app.ts             Hono routes and authorization
worker/src/domain.ts          Pure validation, slots, and booking rules
worker/src/db/ports.ts        Persistence boundary
worker/src/db/sql-store.ts    SQL implementation of the boundary
worker/src/db/d1.ts           Cloudflare D1 adapter
worker/test/                  Bun tests (API, domain, auth, password)
migrations/0001_init.sql      Versioned D1/SQLite migration
db/seed.sql                   Development seed (password: password123)
scripts/dev.sh, kill.sh       Local process management
```

## Setup

Requirements: Bun, Node.js 20+ (Wrangler's local proxy needs Node's fetch dispatcher), and optionally a Cloudflare account for deployment.

```sh
make install
make check
make dev
```

`make dev` runs `make kill` first, applies local D1 migrations and seed data, builds the frontend, and starts:

- Worker API and static assets: `http://127.0.0.1:8787`
- Vite dev server: `http://127.0.0.1:5173`

Seeded staff login: `staff@example.test` / `password123`. Register a customer in the UI to test booking.

Stop with `make kill`. It stops only the PIDs started by this project and their children.

## Commands

| Command        | Purpose                                                            |
| -------------- | ------------------------------------------------------------------ |
| `make install` | Install dependencies with Bun.                                     |
| `make dev`     | Stop old dev processes, then start Worker + Vite.                  |
| `make kill`    | Stop only this project's dev processes.                            |
| `make check`   | Prettier check, Svelte/TS strict typecheck, Bun tests, Vite build. |
| `make seed`    | Apply local migrations and seed data.                              |
| `make deploy`  | Deploy with Wrangler. Needs Cloudflare credentials.                |

## Environment and secrets

- `.env.example` lists optional frontend and session settings.
- `.dev.vars.example` lists local Worker variables. Copy it to `.dev.vars` when you need local secrets.
- `.gitignore` ignores `.env`, `.env.local`, `.dev.vars`, build output, and Wrangler state.
- Local developer login: `wrangler login` (or `node node_modules/wrangler/bin/wrangler.js login`).
- CI/CD: pass a least-privilege `CLOUDFLARE_API_TOKEN` through the environment. Never commit tokens or ask for production secrets in chat.
- Never put server secrets in `VITE_` variables.

## Deploying

1. Create a D1 database and put its ID in `wrangler.jsonc` (`d1_databases[0].database_id`).
2. Apply migrations remotely: `node node_modules/wrangler/bin/wrangler.js d1 migrations apply booking-db --remote`.
3. `make deploy`.
4. Do not seed the development staff account in production. Create staff accounts through an operator action.

## Testing

`bun test` covers:

- Registration, duplicate email, login, logout, expired sessions.
- Staff role checks, service management, staff service assignment.
- Availability slot generation and busy-range exclusion.
- Booking creation, overlap conflict, back-to-back slots.
- Customer/staff permissions, confirmation, decline, cancellation window, history.
- Validation errors and password hashing.

Tests use the real SQL migration with an in-memory SQLite database through the same `BookingStore` interface.

## Database and PostgreSQL path

SQLite is the initial database (D1). All SQL lives in `worker/src/db/sql-store.ts`; routes and business rules do not contain engine-specific SQL. To move to PostgreSQL, add an adapter implementing `BookingStore`, run the shared migration utility in `../shared/migrations/sqlite-to-postgres/`, and verify before cutover. Type notes are in `../shared/contracts/booking-api.md`.
