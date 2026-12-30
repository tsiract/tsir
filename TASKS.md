# TSIR Task Inventory

This file is the task inventory for work on the TSIR repository itself. `.checkpoint.md` is the authoritative interruption and recovery record. Keep both current. A task is complete only after a real check passes.

## Web Choices, HOWTO, and Sample Blueprints (2026-12-30)

Status: complete and verified locally; not committed or pushed yet.

### Completed

- [x] Changed web choices: Svelte 5 frontend default with Vue and React selectable; Rust backend default with Cloudflare Workers + Hono, Bun, Zig, and Go selectable. Updated README, `docs/architecture.md`, `docs/technology-selection.md`, `docs/project-creation.md`, `docs/agent-skills.md`, `docs/maintenance.md`, orchestrator and skills, shared principles and checklists, and migration kits.
- [x] Added skills `frontend-vue-react` and `backend-web-alternatives`, indexed in `skills/tsir/SKILL.md` and `docs/agent-skills.md`.
- [x] Updated evaluation and acceptance rules: Vue, React, Bun, Zig, and Go are accepted for web; Express, NestJS, Django, Flask, FastAPI, Python, Angular, Next.js, Flutter, and React Native remain unsupported.
- [x] Added `HOWTO.md` with install, update, uninstall, verification, and usage examples, including "Understand this {tsir-url} then create an Uber-like mobile app". Moved detailed install steps from README to HOWTO.
- [x] Added `scripts/check_docs.py` and release allowlist support for `HOWTO.md`.
- [x] Added generated sample blueprints `blueprints/desktop-tauri-svelte/` and `blueprints/game-godot/`, each with a README disclaimer. Added sample disclaimers to the Android app and embedded core READMEs.
- [x] Added static checks `blueprint.desktop_tauri_sample` and `blueprint.game_godot_sample`; static checks now total 27.
- [x] Updated scenario definitions and evaluator unit tests so asking about a supported frontend choice and selecting Go, Bun, Zig, React, or Vue for web are not treated as unsupported.

### Verification

- `make test`: exit 0. Skill integrity 21/21, scenario checks 212/212, evaluator 11/11, checker 3/3, installer 15/15, evaluation unit tests 76, release tests 4/4, version check.
- `make check-docs`: exit 0. 46 relative links checked in 101 markdown files.
- `make check-version`: exit 0 for `1.1.0-rc.1`.
- `make eval-report`: exit 0. Static 27/27, 0 accepted baseline gaps, 0 unexpected failures; cases=16; live NOT RUN; no baseline differences.
- `make test-blueprints`: exit 0. 6 passed, 2 partial, 0 skipped, 0 failed. Desktop and game samples are not included because they are not toolchain-validated.

### Limits

- Desktop and game samples are generated only. They were not built, packaged, opened, run, or exported with the real toolchain.
- No live agent run, real platform test, or embedded hardware test was performed.
- Changes are uncommitted and not pushed.

## Phase 3: Reference Blueprints, Shared Migration Utility, and Migration Kits

Status: complete and verified locally on 2026-12-30. Phase 6 commit `744fbb4`, the Phase 3 completion commit, `P6-AUDIT-05`, and the Phase 6 systems/networking/embedded reference blueprints are committed on `main` and pushed to `origin/main`.

### Completed in Phase 3 completion

- [x] Add `make test-blueprints` at the repository root via `scripts/test-blueprints.sh`. It runs each blueprint check, prints `SKIP` when a required toolchain is missing, and prints `PARTIAL` when some checks are skipped. It never reports skipped work as a full pass.
- [x] Add native iOS blueprint `blueprints/mobile-ios/` with Swift 6, SwiftUI app shell, `BookingKit` API client, Keychain token storage, URLSession, and a self-contained Swift test executable.
- [x] Add native Android blueprint `blueprints/mobile-android/` with a Kotlin `:core` JVM module, JDK `HttpClient` API client, kotlinx.serialization models, JUnit 5 tests, Jetpack Compose app sources, DataStore token store, and Keystore AES-GCM encryption.
- [x] Add shared SQLite-to-PostgreSQL migration utility `blueprints/shared/migrations/sqlite-to-postgres/` with `schema.sql`, `migrate.ts`, Bun tests, a temporary PostgreSQL test runner, and a README runbook covering backup, dry run, verification, rollback, and forward recovery.
- [x] Add five migration-kit skills under `skills/tsir/migration-kits/`: `legacy-discovery`, `frontend-modernization`, `backend-modernization`, `database-migration`, and `incremental-migration`.
- [x] Index the migration kits in `skills/tsir/SKILL.md`, `README.md`, and `docs/agent-skills.md`.
- [x] Remove all four Phase 3 baseline exceptions from `tests/evaluation/rubrics/thresholds.json`, fix the static check path test to accept required directories, update the unit test, and regenerate the evaluation baseline.
- [x] Update `CHANGELOG.md`, `docs/releases/v1.1.0-rc.1.md`, `docs/release-readiness.md`, blueprint index, TASKS, and checkpoint.
- [x] Rebuild the local candidate archive with 60 allowlisted files.

### Resolved audit tasks (Phase 6 audit, 2026-12-30)

| Task | Previous finding | Resolution | Verification |
| --- | --- | --- | --- |
| `P6-AUDIT-01` | `blueprints/README.md` referenced `make test-blueprints`, but the root `Makefile` had no target. | Added root target and `scripts/test-blueprints.sh`. | `make test-blueprints`: 4 passed, 1 partial, 0 skipped, 0 failed. Android app check prints clear `SKIP` without SDK and is not reported as a full pass. |
| `P6-AUDIT-02` | `blueprints/mobile-ios/` and `blueprints/mobile-android/` were indexed but missing; baseline gaps hid them. | Added both blueprints with shared contract clients, tests, docs, Makefiles, and platform token storage wrappers. | iOS: `make check` passed build and 46/46 `BookingKit` checks with Swift 6. Android: Gradle `:core:test` `BUILD SUCCESSFUL`. App build skipped without Android SDK. |
| `P6-AUDIT-03` | `blueprints/shared/migrations/sqlite-to-postgres/` was indexed but missing. | Added utility, PostgreSQL schema, tests, and runbook with explicit type mapping, empty-target guard, transaction, full verification, and rollback guidance. | `make check`: 8 pass, 0 fail, including 5 integration tests against a temporary PostgreSQL 16 cluster. |
| `P6-AUDIT-04` | Five expected migration-kit skills were missing and hidden by a baseline exception. | Added the five kits and removed the baseline exception. | `skills.migration_kits` static check PASS; skill integrity 16/16; static evaluation 22/22. |

## Phase 6: Cross-Platform Systems, Desktop, Networking, Game Development, and Embedded Systems

Status: Phase 6 documentation, skills, deterministic checks, and existing implementation audit are complete and pushed in commit `744fbb4`. No live agent validation and no hardware/game/desktop/networking runtime validation in this phase.

### Completed in Phase 6

- [x] Master architecture standards in `docs/architecture.md`.
- [x] Technology selection guide in `docs/technology-selection.md`.
- [x] Platform compatibility rules in `docs/platform-compatibility.md`.
- [x] Game engine comparison and selection record in `docs/game-engine-comparison.md`.
- [x] Embedded development and hardware compatibility guide in `docs/embedded-development.md`.
- [x] Development and testing standards in `docs/development-standards.md`.
- [x] Project creation guidelines in `docs/project-creation.md`.
- [x] Agent skill documentation in `docs/agent-skills.md`.
- [x] ADR index and five ADRs in `docs/adr/`: Rust-first systems, Go versus Rust networking, Tauri 2 desktop, Godot default with user engine selection, and C-first embedded.
- [x] Twelve Phase 6 skills in `skills/tsir/`: `rust-systems`, `go-networking`, `rust-networking`, `tauri-desktop`, `game-engine-selection`, `godot-game-development`, `bevy-game-development`, `unity-game-development`, `unreal-game-development`, `defold-game-development`, `embedded-c-development`, `embedded-platform-selection`.
- [x] Deterministic Phase 6 checks in `tests/acceptance/checks/test_phase6_standards.py` and `make test-standards`.
- [x] Existing implementation audit recorded below and in `.checkpoint.md`.

### Existing implementation audit (2026-12-30)

Audit scope: tracked repository files, `blueprints/web-cloudflare`, `blueprints/web-rust`, the new Phase 3 mobile and shared artifacts, skills, acceptance tests, evaluation tests, and repository documentation. No Go, desktop, game, or embedded implementation exists in this repository at audit time.

| Area | Finding | Classification | Disposition |
| --- | --- | --- | --- |
| `blueprints/web-rust` | Rust stable backend with Tokio/Axum, explicit adapter boundary, real tests, and `Makefile` with `dev`, `kill`, `check`. | Compliant with Rust systems direction and existing web backend Rust option. | No rewrite. Keep as web Rust reference. |
| `blueprints/web-cloudflare` | Hono + TypeScript on Workers with Svelte 5, tests, and `Makefile` with `dev`, `kill`, `check`. | Compliant with existing fixed web boundaries. | No rewrite. |
| Root web/mobile skill boundaries | Existing web backend remains Workers + Hono or Rust; mobile remains PWA or native Swift/Kotlin. | Preserved. Phase 6 adds separate categories; Go is not a third web backend. | Documented in `docs/architecture.md` and orchestrator. |
| Main skill and README scope | Previously stated desktop apps were not covered and lacked systems/networking/game/embedded standards. | Contradiction with Phase 6. | Fixed in Phase 6; deterministic checks assert the new scope. |
| `blueprints/README.md` and root `Makefile` | README referenced `make test-blueprints`, but root `Makefile` had no target. | Documentation/command mismatch. | Fixed and closed as `P6-AUDIT-01`. |
| `blueprints/README.md` index | Listed `mobile-ios`, `mobile-android`, and shared SQLite-to-PostgreSQL utility that did not exist. | Missing Phase 3 implementation and accepted baseline gaps. | Implemented and verified; closed as `P6-AUDIT-02` and `P6-AUDIT-03`. |
| Evaluation static checks | Expected `skills/tsir/migration-kits/...` which did not exist; accepted baseline gap hid it. | Missing Phase 3 capability. | Implemented and closed as `P6-AUDIT-04`; no baseline exceptions remain. |
| Phase 4 evaluation system | Cases and unsupported-technology patterns were web/mobile scoped; `UNSUPPORTED_BACKEND` included `golang`. No Phase 6 cases existed. | Closed as `P6-AUDIT-05`. Added a category-scoped technology check, two Phase 6 cases, 13 new evaluator tests, and updated scenario packs and counts. | `make test`: 70/70 evaluation unit tests pass. `make eval-report`: static 22/22, 0 baseline gaps, 0 unexpected failures; cases=16. |
| Existing `backend-rust` skill | Describes Rust as web Backend Option B. | Not a conflict; scope is web backend. | Updated to point to `rust-systems` and `rust-networking` for other categories. |
| Reference projects for new categories | No desktop, game, networking, systems CLI, or embedded reference implementation existed. | Systems and networking references are added and pass real host checks. Embedded C core is added with host-simulated tests; hardware validation is NOT RUN. Desktop and game references are not added. | Partially closed under `P6-AUDIT-06`; hardware, desktop, and game validation remain open. |
| Skill source/install path | No repository `.agents/skills/` tree exists; installer installs `skills/tsir/` into `.agents/skills/tsir/` or `.claude/skills/tsir/`. | Not a violation. Avoid duplicate source trees. | Documented in `docs/agent-skills.md` and `docs/maintenance.md`. |

### Open audit and follow-up tasks

#### P6-AUDIT-05 (closed): Add Phase 6 category-scoped evaluation cases

- Resolution: Added `category` to every case, category-scoped unsupported-technology rules in `tests/evaluation/evaluators/common.py` and `transcript_eval.py`, cases `EV-15-phase6-rust-systems` and `EV-16-phase6-networking-go-default`, and `tests/evaluation/tests/test_category_scoped_eval.py`. Go passes for `networking`/`systems` and fails for `web` or no category; Tauri is rejected for `game` and Bevy for `desktop`.
- Verification: 71/71 evaluation unit tests pass; `make eval-report` static 25/25, cases=16, no baseline differences; live NOT RUN.
- Limit: Desktop, game, and embedded evaluation cases are not added yet; they need their own transcripts and a live agent run to be meaningful.

#### P6-AUDIT-06 (partially closed): Add reference implementations for Phase 6 categories

- Problem: The repository had tested web and native mobile reference blueprints, but no reference project for Rust systems/CLI, Go or Rust networking, Tauri desktop, a game engine, or embedded C.
- Resolution: Added `blueprints/systems-rust-cli/` (Rust standard library duplicate-file CLI with dry-run default and tests), `blueprints/networking-go-gateway/` (Go standard library API gateway with edge auth, bounded concurrency, timeouts, body limits, graceful shutdown, and loopback tests with the race detector), and `blueprints/embedded-c-firmware/` (C11 portable firmware core with HAL boundary, fixed storage, hysteresis, watchdog, strict host build, and host tests). Added deterministic presence checks `blueprint.systems_rust_cli`, `blueprint.networking_go_gateway`, and `blueprint.embedded_c_firmware`, and indexed all three in `blueprints/README.md` and `scripts/test-blueprints.sh`.
- Verification: `make test-blueprints` reports 6 passed, 2 partial, 0 skipped, 0 failed. New passes: `systems-rust-cli` (6 integration tests, clippy, release build) and `networking-go-gateway` (`go vet`, `go test -race`, build). `embedded-c-firmware` is partial because it prints `SKIP hardware` with no target board or MCU SDK configured; host tests pass, hardware build/flash/tests are NOT RUN.
- Remaining: Desktop (Tauri 2) and game (Godot/default engine selection) now exist as generated samples with README disclaimers, but they were not built or tested with real toolchains, and a real game project still needs an explicit user engine selection. Embedded hardware validation needs a selected board, vendor SDK, cross-compiler, and real device. No cross-platform build, container package, or load test was run for systems or networking.

### Remaining gaps and unverified behavior

- Live agent sessions, live acceptance runs, and live rubric scoring are NOT RUN. No agent CLI or model credentials were available.
- iOS simulator/device runs were NOT RUN. The iOS host Swift build and tests passed with Command Line Tools; simulator run needs Xcode.
- Android app build and device/emulator runs were NOT RUN. The core JVM tests passed; the Compose app build needs an Android SDK.
- No desktop package, exported game, networking service under load, or embedded firmware/hardware test was run.
- Phase 4 evaluation now has two Phase 6 category cases (`EV-15-phase6-rust-systems`, `EV-16-phase6-networking-go-default`) and category-scoped unsupported-technology checks (`P6-AUDIT-05` closed). Desktop, game, and embedded category cases are not yet added; they need their own transcripts and still need a live agent run to be meaningful.
- Phase 6 reference implementations are partial (`P6-AUDIT-06`): Rust systems CLI and Go networking gateway pass real host checks; embedded C core passes host-simulated tests but has no board, SDK, or hardware validation. Desktop and game samples exist with disclaimers but are not toolchain-validated.
- Release is NOT READY and unpublished. No tag or GitHub release exists.

### Verification evidence (local, 2026-12-30)

- `make test`: exit 0. 16/16 skill-integrity checks, 327/327 Phase 6 standards checks, 218/218 scenario checks, 11/11 evaluator self-tests, 3/3 checker self-tests, 15 installer checks, 71/71 evaluation unit tests, 4 release tests, version check.
- `make check-docs`: exit 0. Required README sections present and relative links resolve.
- `make check-version`: exit 0 for `1.1.0-rc.1`.
- `make eval-report`: exit 0. Static 25/25, 0 accepted baseline gaps, 0 unexpected failures; cases=16, all scenario packs cover 16 cases; live NOT RUN; regression compared with no differences. Baseline regenerated for the 16 cases and 25 static checks.
- `tests/evaluation/tests/test_category_scoped_eval.py`: 21 tests pass. Go passes for `networking` and `systems`, and is rejected for `web` or with no category. Bevy is rejected for `desktop`; Tauri is rejected for `game`.
- `make test-blueprints`: exit 0. 6 passed (`web-cloudflare`, `web-rust`, `mobile-ios`, `systems-rust-cli`, `networking-go-gateway`, `sqlite-to-postgres`), 2 partial (`mobile-android`: core tests passed, app build skipped without Android SDK; `embedded-c-firmware`: host build/tests passed, hardware skipped with no board/SDK), 0 skipped, 0 failed.
- `blueprints/systems-rust-cli` `make check`: exit 0. `cargo fmt --check`, clippy `-D warnings`, 6 integration tests, release build.
- `blueprints/networking-go-gateway` `make check`: exit 0. `gofmt`, `go vet`, `go test -race` (7 tests), build.
- `blueprints/mobile-ios` `make check`: Swift build complete; 46/46 `BookingKit` checks passed.
- `blueprints/mobile-android` `make core-test`: Gradle `:core:test` `BUILD SUCCESSFUL`.
- `blueprints/shared/migrations/sqlite-to-postgres` `make check`: 8 pass, 0 fail, including 5 integration tests against a temporary PostgreSQL 16 cluster.
- `make release-archive` (`--allow-dirty` while uncommitted): built `dist/tsir-1.1.0-rc.1.tar.gz` with 63 files and SHA-256 `0b1bc7d28c7133842bedf27c785d5ada2516c712b879cc9949fe4a141d69dd7c`.
- Python compile, shell syntax, and workflow YAML parse checks pass locally. No live agent or target platform/hardware test was performed.

### Next action

`P6-AUDIT-05` is closed. `P6-AUDIT-06` is partially closed: Rust systems CLI and Go networking gateway reference blueprints pass real host checks, the embedded C firmware core passes host-simulated tests with hardware validation explicitly NOT RUN, and desktop and game sample blueprints exist with disclaimers but are not toolchain-validated. Remaining work is real desktop/game toolchain validation, embedded hardware validation, live agent runs, and desktop/game/embedded evaluation cases. The web choice, HOWTO, and sample blueprint changes are verified locally and not committed yet. Do not create a release tag or publish a release until the blockers in `docs/release-readiness.md` are resolved.
