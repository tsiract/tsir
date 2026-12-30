# Architecture: Web on Cloudflare Workers

## Request flow

1. Browser loads static HTML from the Vite build. The Worker serves assets through the `ASSETS` binding (`run_worker_first` sends requests to the Worker, which passes non-API paths to `env.ASSETS`).
2. Each page mounts only its own island (`src/entries/*.ts`).
3. Islands call `/api/*` with a Bearer token stored in `localStorage`.
4. Hono routes validate input, apply rules, and call the `BookingStore` port.
5. The D1 adapter runs SQL with `env.DB`.

## Boundaries

| Module                           | Responsibility                                         |
| -------------------------------- | ------------------------------------------------------ |
| `worker/src/domain.ts`           | Pure validation, slot generation, cancel rule. No I/O. |
| `worker/src/app.ts`              | HTTP routes, auth checks, status codes. No SQL.        |
| `worker/src/db/ports.ts`         | `BookingStore` persistence interface.                  |
| `worker/src/db/sql-store.ts`     | SQL implementation shared by adapters.                 |
| `worker/src/db/d1.ts`            | D1 executor wrapper.                                   |
| `worker/test/helpers/bun-sql.ts` | SQLite executor wrapper for tests.                     |

Business logic depends on the interface. PostgreSQL support means adding one adapter, not changing routes.

## Decisions

- **Svelte 5 + Vite multi-page, not SvelteKit.** TSIR needs static pages with small client islands. A Vite multi-page build produces one HTML file per page and ships only the island code for that page. This avoids claiming framework support for islands that does not exist.
- **View Transition API.** Cross-document navigation uses CSS `@view-transition { navigation: auto }`. In-page updates (slots, booking status, services) use `document.startViewTransition` via `withViewTransition`, with a fallback for reduced motion or unsupported browsers.
- **Progressive enhancement.** Pages have semantic HTML, headings, links, and a no-JS message. Forms require JavaScript for authenticated API calls. Static content is readable without JavaScript.
- **Hono on Workers.** Small routing layer with Web Standard `Request`/`Response`. The app is a factory (`createApp(store)`) so tests run without Wrangler.
- **PBKDF2-SHA256 with Web Crypto.** Works in Workers and in Bun tests with the same code. Opaque session tokens are stored hashed (`SHA-256`) with an expiry.
- **SQLite via D1 first.** Schema uses `TEXT` UUID keys, ISO UTC timestamps, integer booleans, and explicit foreign keys. Every applied schema change is a numbered migration under `migrations/`.
- **Atomic overlap check.** Booking creation uses one `INSERT ... SELECT ... WHERE NOT EXISTS` statement that checks overlapping `pending` or `confirmed` appointments and inserts in the same statement. One SQLite statement is atomic, so concurrent requests cannot double-book a slot. The same SQL runs on D1 and in tests.
- **Wrangler under Node.** Wrangler's local proxy fails under Bun 1.4 (`fetch()` ignores the undici dispatcher), so scripts run Wrangler with Node while Bun handles dependencies, tests, and Vite.

## Authorization

- Registration creates only `customer` accounts. Staff accounts come from seed data or an operator action.
- Staff: create/update services, assign their own services, confirm or decline pending bookings, view all bookings.
- Customers: create bookings, view and cancel their own bookings (only more than 24 hours before start).
- Availability and active service/staff lists are public.

## Failure handling

- Validation and domain errors use `HttpError` and return `{ "error", "code" }` with the contract status code.
- Unexpected errors return `500 INTERNAL_ERROR` and are logged; stack traces and secrets are not returned.
- The frontend surfaces API error messages and network failures in the UI.
