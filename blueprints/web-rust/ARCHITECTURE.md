# Architecture: Web with Rust (axum, Tokio, SQLite)

## Request flow

1. Browser loads static HTML from `frontend/dist`. The axum fallback serves files with `tower-http`'s `ServeDir`; `/api/*` routes have priority.
2. Each page mounts only its own island (`frontend/src/entries/*.ts`).
3. Islands call `/api/*` with a Bearer token stored in `localStorage`. In local dev, Vite proxies `/api` to the API on port 8080.
4. axum handlers validate input, apply rules, and call the `BookingStore` trait through `spawn_blocking`.
5. `SqliteStore` runs SQL inside one mutex-protected connection.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `src/domain.rs` | Pure validation, slot generation, cancel rule. No I/O. |
| `src/app.rs` | HTTP routes, auth checks, status codes. No SQL. |
| `src/db/mod.rs` | `BookingStore` trait. |
| `src/db/sqlite.rs` | SQL implementation, migrations, seed and operator promotion. |
| `src/clock.rs` | `Clock` trait; production uses UTC now, tests move time. |

## Decisions

- **Svelte 5 + Vite multi-page, not SvelteKit.** TSIR needs static pages with small client islands. A Vite multi-page build produces one HTML file per page and ships only the island code for that page. This avoids claiming framework support for islands that does not exist.
- **View Transition API.** Cross-document navigation uses CSS `@view-transition { navigation: auto }`. In-page updates use `document.startViewTransition` via `withViewTransition`, with a fallback for reduced motion or unsupported browsers.
- **Progressive enhancement.** Pages have semantic HTML, headings, links, and a no-JS message. Forms require JavaScript for authenticated API calls. Static content is readable without JavaScript.
- **axum on Tokio.** Routing, JSON extraction, and shared state come from axum. Handlers are async. Blocking SQLite calls run on Tokio's blocking pool with a 16-permit semaphore so concurrent requests cannot exhaust worker threads with database work.
- **Trait boundary.** Routes and domain rules never import `rusqlite`. A PostgreSQL store implements the same trait and returns the same error types.
- **Atomic overlap check.** `create_booking_if_available` runs one `INSERT ... SELECT ... WHERE NOT EXISTS` statement. The overlap check and insert are atomic under SQLite's write lock, so concurrent requests cannot double-book a slot.
- **Argon2id password hashing.** Session tokens are random 244-bit values; only their SHA-256 hash is stored, with an expiry. Password hashes and tokens are never logged.
- **Migrations on startup.** `schema_migrations` records applied versions. Repeated starts and repeated seeds are idempotent (`INSERT OR IGNORE`).
- **SQLite first.** Schema uses `TEXT` UUID keys, ISO UTC timestamps, integer booleans, and explicit foreign keys. PostgreSQL changes are documented in the shared contract.

## Authorization

- Registration creates only `customer` accounts. Staff accounts come from seed data or an operator action.
- Staff: create/update services, assign their own services, confirm or decline pending bookings, view all bookings.
- Customers: create bookings, view and cancel their own bookings (only more than 24 hours before start).
- Availability and active service/staff lists are public.

## Failure handling

- Domain and validation errors use `AppError` and return `{ "error", "code" }` with the contract status code.
- Database failures return `500 INTERNAL_ERROR` without exposing SQL or connection details.
- Malformed JSON returns `400 VALIDATION_ERROR` with the same shape.
- The frontend surfaces API error messages and network failures in the UI.
