# TSIR Blueprints

Blueprints are small, complete, tested reference implementations. They show an agent how to apply TSIR's architecture to a real product.

Blueprints are not templates to copy without thought. They are references. Inspect the chosen blueprint, keep what the product needs, and adapt or remove the rest.

## Blueprint index

| Blueprint | Path | Backend | Frontend / UI | Verified with |
| --- | --- | --- | --- | --- |
| Web: Cloudflare Workers | `web-cloudflare/` | Hono + TypeScript on Workers, D1 (SQLite), Bun tooling, Wrangler | Svelte 5, TS strict, Vite multi-page SSG, client islands | `make test-blueprints` (format, typecheck, tests, build) |
| Web: Rust | `web-rust/` | Rust stable, Tokio, Axum, SQLite via rusqlite, adapter boundary | Svelte 5, TS strict, Vite multi-page SSG, client islands | `make test-blueprints` (Rust fmt, clippy, tests, build; frontend typecheck, tests, build) |
| Mobile: iOS | `mobile-ios/` | API contract client (`BookingKit`) | Swift 6, SwiftUI, Keychain token storage, URLSession | `make test-blueprints` (Swift build, `BookingKitTests` executable) |
| Mobile: Android | `mobile-android/` | API contract client (`core` JVM module) | Kotlin, Jetpack Compose app sources, DataStore/Keystore wrappers | `make test-blueprints` (Gradle `:core:test`; app build needs Android SDK) |
| Systems: Rust CLI | `systems-rust-cli/` | Rust standard library CLI: duplicate file finder, fixed-size streaming hash, dry-run default | - | `make test-blueprints` (`cargo fmt`, clippy, tests, release build) |
| Networking: Go gateway | `networking-go-gateway/` | Go standard library API gateway: edge auth, bounded concurrency, timeouts, body limits, graceful shutdown | - | `make test-blueprints` (`gofmt`, `go vet`, `go test -race`, build) |
| Embedded: C core | `embedded-c-firmware/` | C11 firmware core with a HAL boundary, bounded storage, hysteresis, watchdog, host tests | - | `make test-blueprints` (strict host build, host tests, size; hardware check prints SKIP) |
| Desktop: Tauri sample | `desktop-tauri-svelte/` | Tauri 2, Rust command boundary, typed IPC, least-privilege capabilities | Svelte 5, TypeScript strict | **Sample only.** Not built or tested with a desktop toolchain |
| Game: Godot sample | `game-godot/` | Godot 4 sample scene and GDScript; user engine selection still required | Godot scene and GDScript | **Sample only.** Not opened, run, or exported with Godot |
| Shared | `shared/` | API contract (OpenAPI), PWA guidance, SQLite-to-PostgreSQL migration utility | - | `make test-blueprints` (Bun tests against a temporary PostgreSQL cluster) |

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

Every application blueprint has:

- `README.md` with setup, development, testing, and deployment.
- `ARCHITECTURE.md` with boundaries and decisions.
- `.env.example` and `.dev.vars.example` where applicable.
- `.gitignore` that keeps secrets untracked.
- `Makefile` with `make dev`, `make kill`, and `make check` (games or firmware use meaningful equivalents).
- Versioned migrations.
- Automated tests.
- No real credentials, no empty stubs, and no fake production implementations.

Shared utilities under `shared/` have a `README.md`, `ARCHITECTURE.md`, and a `Makefile` with real test and check targets.

## Running the checks

From the repository root:

```sh
make test-blueprints   # build and test all blueprints that this machine can build
make test              # deterministic acceptance checks (skills, installer, scenarios)
```

`make test-blueprints` skips a blueprint only when its platform toolchain is missing, and prints a clear SKIP line. If some checks ran and some were skipped, it prints PARTIAL and does not report the blueprint as a full pass.

The iOS host build and tests are verified with the Swift 6 toolchain. iOS simulator/device runs need Xcode. The Android core tests run on the JVM; the Compose app build needs an Android SDK and reports SKIP without it. These platform gaps are not claimed as validated until they run on the real platform.

The systems Rust CLI and the Go networking gateway run their real host checks. No cross-platform build, container package, or load test is claimed for them. The embedded C core is a portable firmware reference with host-simulated tests; no target board, MCU SDK, flashing tool, or hardware test exists yet, so `make check` prints `SKIP hardware` and hardware validation is NOT RUN.

The desktop and game blueprints are generated samples. Each README starts with a disclaimer. They show the expected structure, boundaries, Makefile targets, and supported technology choices, but they are not built, packaged, opened, run, or exported here. Desktop and game toolchains were not available. Do not treat them as verified references or as evidence that those platforms work.

`make test-blueprints` does not include the desktop or game samples because they are not toolchain-validated. It runs only the blueprints with real host checks or honest SKIP lines for missing tools.
