# TSIR Blueprints

Blueprints are small, complete, tested reference implementations. They show an agent how to apply TSIR's architecture to a real product.

Blueprints are not templates to copy without thought. They are references. Inspect the chosen blueprint, keep what the product needs, and adapt or remove the rest.

## Blueprint index

| Blueprint | Path | Backend | Frontend / UI | Verified with |
| --- | --- | --- | --- | --- |
| Web: Cloudflare Workers | `web-cloudflare/` | Hono + TypeScript on Workers, D1 (SQLite), Bun tooling, Wrangler | Svelte 5, TS strict, Vite multi-page SSG, client islands | `make test-blueprints` (format, typecheck, tests, build, dev/kill smoke) |
| Web: Rust | `web-rust/` | Rust stable, Tokio, Axum, SQLite via rusqlite, adapter boundary | Svelte 5, TS strict, Vite multi-page SSG, client islands | `make test-blueprints` (Rust tests, frontend typecheck/tests/build, dev/kill smoke) |
| Mobile: iOS | `mobile-ios/` | API contract client (`BookingKit`) | Swift 6, SwiftUI, Keychain token storage, URLSession, XCTest | `swift build`, `swift test` |
| Mobile: Android | `mobile-android/` | API contract client (`core` JVM module) | Kotlin, Jetpack Compose app sources, DataStore/Keystore wrappers | Gradle `:core:test`; Android app needs Android SDK |
| Shared | `shared/` | API contract (OpenAPI), PWA guidance, SQLite-to-PostgreSQL migration utility | - | Migration utility verified against PostgreSQL |

## Shared domain

All blueprints implement the same small appointment-booking contract (`shared/contracts/`):

- Register and log in.
- Roles: customer and staff.
- Service management.
- Provider services and availability slots.
- Booking creation, staff confirmation or decline, customer cancellation.
- Booking history.
- Validation and explicit errors.
- Versioned migrations and a database adapter boundary.

The domain is deliberately small. It demonstrates patterns. It does not include payments, marketplaces, multi-timezone scheduling, or enterprise features.

## When an agent should use a blueprint

Use this order:

1. Complete product discovery (`product-discovery`) and get approval.
2. Choose the architecture (frontend, backend, database, hosting, mobile).
3. Pick the matching blueprint from the table.
4. Read the blueprint's `README.md` and `ARCHITECTURE.md`.
5. Copy the project structure into the target project, or use it as a reference.
6. Adapt it to the real requirements. Remove unused features and add needed ones.
7. Verify with the project's `make check`, tests, and build.

Do not use a blueprint to skip discovery or agreement. Do not keep payment, marketplace, or other features that were not requested. Do not treat a blueprint as a fixed generator template.

## Blueprint rules

Every blueprint has:

- `README.md` with setup, development, testing, and deployment.
- `ARCHITECTURE.md` with boundaries and decisions.
- `.env.example` and `.dev.vars.example` where applicable.
- `.gitignore` that keeps secrets untracked.
- `Makefile` with `make dev`, `make kill`, and `make check`.
- Versioned migrations.
- Automated tests.
- No real credentials, no empty stubs, and no fake production implementations.

## Running the checks

From the repository root:

```sh
make test-blueprints   # build and test all blueprints that this machine can build
make test              # deterministic acceptance checks (skills, installer, scenarios)
```

`make test-blueprints` skips a blueprint only when its platform toolchain is missing, and prints a clear SKIP line. It does not report a skipped blueprint as passing.
