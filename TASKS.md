# TSIR Task Inventory

This file is the task inventory for work on the TSIR repository itself. `.checkpoint.md` is the authoritative interruption and recovery record. Keep both current. A task is complete only after a real check passes.

## Phase 3: Reference Blueprints, Shared Migration Utility, and Migration Kits

Status: complete in the working tree and verified locally on 2026-12-30. Phase 6 commit `744fbb4` is pushed to `origin/main`; the Phase 3 completion commit follows this inventory.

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
| Phase 4 evaluation system | Cases and unsupported-technology patterns are web/mobile scoped; `UNSUPPORTED_BACKEND` includes `golang`. No Phase 6 cases exist. | Coverage gap, not a current false failure because evaluated cases are web/mobile. Risk: future networking transcripts could be flagged for valid Go choices. | Open task `P6-AUDIT-05`. |
| Existing `backend-rust` skill | Describes Rust as web Backend Option B. | Not a conflict; scope is web backend. | Updated to point to `rust-systems` and `rust-networking` for other categories. |
| Reference projects for new categories | No desktop, game, networking, systems CLI, or embedded reference implementation exists. | Phase 6 does not require new blueprints, but live validation of these standards is absent. | Recorded as limitation and open follow-up `P6-AUDIT-06`. |
| Skill source/install path | No repository `.agents/skills/` tree exists; installer installs `skills/tsir/` into `.agents/skills/tsir/` or `.claude/skills/tsir/`. | Not a violation. Avoid duplicate source trees. | Documented in `docs/agent-skills.md` and `docs/maintenance.md`. |

### Open audit and follow-up tasks

#### P6-AUDIT-05: Add Phase 6 category-scoped evaluation cases

- Problem: The Phase 4 evaluation system covers web and mobile scenarios. Its unsupported-technology checks are web-scoped and include `golang` in unsupported backend terms. A future networking scenario that correctly recommends Go would be flagged unless the checks are scoped by project category.
- Expected outcome: Add multi-turn evaluation cases or deterministic acceptance scenarios for Rust systems choice, Go default versus Rust networking choice, desktop Tauri 2 versus Electron justification, mandatory game engine user selection (Godot default, alternatives Bevy/Unity/Unreal/Defold/current engines), and embedded hardware-first C/C++/Rust/toolchain selection. Make unsupported-technology checks category-aware so Go is allowed for networking but still not a third ordinary web backend, Tauri is rejected inside a website or game, and Bevy is rejected inside an ordinary desktop app. Include rules against inventing benchmarks and against claiming hardware/platform validation without evidence.
- Dependencies: Phase 4 evaluation schema, evaluator patterns, rubric files, fixtures or synthetic transcripts, baseline comparison.
- Migration risks: Medium. Broadening patterns can create false positives or hide real web boundary violations. Keep existing web and mobile cases unchanged; add new dimensions or category-scoped patterns carefully; regenerate baseline only after reviewing differences.
- Verification: Unit tests for evaluator patterns (including a Go networking recommendation that passes and a Go web-backend recommendation that fails), deterministic scenario validation, `make test`, `make eval-report`; live runs when an agent adapter is available.

#### P6-AUDIT-06: Add reference implementations for Phase 6 categories (follow-up, not a current violation)

- Problem: The repository now has tested web and native mobile reference blueprints, but no reference project for Rust systems/CLI, Go or Rust networking, Tauri desktop, a game engine, or embedded C. Live validation of the new standards is therefore absent.
- Expected outcome: Add small, complete, tested reference projects or acceptance fixtures for the categories that will be promoted, starting with a minimal Rust systems CLI and a Go networking service. Desktop, game, and embedded references need real platform/hardware validation and must not be faked.
- Dependencies: Toolchains (Rust, Go, Tauri OS dependencies, selected game engine, MCU SDK/cross-compiler, hardware for embedded); CI platform availability; release archive allowlist decision if blueprints remain excluded.
- Migration risks: Low to existing code. Risk of fake validation is high if hardware or platform CI is missing; do not claim support that was not run. Keep examples small and avoid introducing frameworks the standards do not require.
- Verification: Run each project's real `make check` on claimed platforms or hardware; record missing platforms/toolchains honestly. Add deterministic checks that the reference project structure and Makefile targets exist, without claiming runtime validation.

### Remaining gaps and unverified behavior

- Live agent sessions, live acceptance runs, and live rubric scoring are NOT RUN. No agent CLI or model credentials were available.
- iOS simulator/device runs were NOT RUN. The iOS host Swift build and tests passed with Command Line Tools; simulator run needs Xcode.
- Android app build and device/emulator runs were NOT RUN. The core JVM tests passed; the Compose app build needs an Android SDK.
- No desktop package, exported game, networking service under load, or embedded firmware/hardware test was run.
- Phase 4 evaluation still has no Phase 6 category cases (`P6-AUDIT-05`).
- No Phase 6 reference implementations exist (`P6-AUDIT-06`).
- Release is NOT READY and unpublished. No tag or GitHub release exists.

### Verification evidence (local, 2026-12-30)

- `make test`: exit 0. 16/16 skill-integrity checks, 327/327 Phase 6 standards checks, 218/218 scenario checks, 11/11 evaluator self-tests, 3/3 checker self-tests, 15 installer checks, 50 evaluation unit tests, 4 release tests, version check.
- `make check-docs`: exit 0. 38 relative links in 98 Markdown files; required README sections present.
- `make check-version`: exit 0 for `1.1.0-rc.1`.
- `make eval-report`: exit 0. Static 22/22, 0 accepted baseline gaps, 0 unexpected failures; live NOT RUN; regression compared with no differences.
- `make test-blueprints`: exit 0. 4 passed (`web-cloudflare`, `web-rust`, `mobile-ios`, `sqlite-to-postgres`), 1 partial (`mobile-android`: core tests passed, app build skipped without Android SDK), 0 skipped, 0 failed.
- `blueprints/mobile-ios` `make check`: Swift build complete; 46/46 `BookingKit` checks passed.
- `blueprints/mobile-android` `make core-test`: Gradle `:core:test` `BUILD SUCCESSFUL`.
- `blueprints/shared/migrations/sqlite-to-postgres` `make check`: 8 pass, 0 fail, including 5 integration tests against a temporary PostgreSQL 16 cluster.
- `make release-archive` (`--allow-dirty` while uncommitted): built `dist/tsir-1.1.0-rc.1.tar.gz` with 60 files and SHA-256 `0b52cf99ab1696fef0988cefbef76df72030dc930ce5f946e1663db217dc5bb7`.
- Python compile, shell syntax, and workflow YAML parse checks pass locally. No live agent or target platform/hardware test was performed.

### Next action

Phase 3 gaps are closed. Review and commit the Phase 3 completion changes when requested. Remaining work is `P6-AUDIT-05`, `P6-AUDIT-06`, live agent runs, and real platform/hardware validation. Do not create a release tag or publish a release until the blockers in `docs/release-readiness.md` are resolved.
