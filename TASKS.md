# TSIR Task Inventory

This file is the task inventory for work on the TSIR repository itself. `.checkpoint.md` is the authoritative interruption and recovery record. Keep both current. A task is complete only after a real check passes.

## Phase 6: Cross-Platform Systems, Desktop, Networking, Game Development, and Embedded Systems

Status: documentation, skills, deterministic checks, and existing implementation audit complete. Not committed or pushed. No live agent validation and no hardware/game/desktop/networking runtime validation in this phase.

### Completed in Phase 6

- [x] Add master architecture standards in `docs/architecture.md`.
- [x] Add technology selection guide in `docs/technology-selection.md`.
- [x] Add platform compatibility rules in `docs/platform-compatibility.md`.
- [x] Add game engine comparison and selection record in `docs/game-engine-comparison.md`.
- [x] Add embedded development and hardware compatibility guide in `docs/embedded-development.md`.
- [x] Add development and testing standards in `docs/development-standards.md`.
- [x] Add project creation guidelines in `docs/project-creation.md`.
- [x] Add agent skill documentation in `docs/agent-skills.md`.
- [x] Add ADR index and five Phase 6 ADRs in `docs/adr/`:
  - [x] 0001 Rust-first systems development.
  - [x] 0002 Go versus Rust networking.
  - [x] 0003 Tauri 2 desktop default.
  - [x] 0004 Godot default and explicit user engine selection.
  - [x] 0005 C-first embedded development.
- [x] Create 12 Phase 6 skills in `skills/tsir/` (source for `.agents/skills/tsir/` and `.claude/skills/tsir/` installs): `rust-systems`, `go-networking`, `rust-networking`, `tauri-desktop`, `game-engine-selection`, `godot-game-development`, `bevy-game-development`, `unity-game-development`, `unreal-game-development`, `defold-game-development`, `embedded-c-development`, `embedded-platform-selection`.
- [x] Update orchestrator `skills/tsir/SKILL.md`, README, shared principles/checklists, and existing architecture, product-discovery, project-planning, core-engineering, backend-rust, frontend-svelte5, testing, and verify skills.
- [x] Add deterministic Phase 6 checks in `tests/acceptance/checks/test_phase6_standards.py` and `make test-standards`.
- [x] Audit existing implementations and record findings below.
- [x] Update `.checkpoint.md`.

### Existing implementation audit (2026-12-30)

Audit scope: tracked repository files, `blueprints/web-cloudflare`, `blueprints/web-rust`, skills, acceptance tests, evaluation tests, and repository documentation. No Go, desktop, game, or embedded implementation exists in this repository at audit time.

| Area | Finding | Classification | Disposition |
| --- | --- | --- | --- |
| `blueprints/web-rust` | Rust stable backend with Tokio/Axum, explicit adapter boundary, real tests, and `Makefile` with `dev`, `kill`, `check`. | Compliant with Rust systems direction and existing web backend Rust option. | No rewrite. Keep as web Rust reference. |
| `blueprints/web-cloudflare` | Hono + TypeScript on Workers with Svelte 5, tests, and `Makefile` with `dev`, `kill`, `check`. | Compliant with existing fixed web boundaries. | No rewrite. |
| Root web/mobile skill boundaries | Existing web backend remains Workers + Hono or Rust; mobile remains PWA or native Swift/Kotlin. | Preserved. Phase 6 adds separate categories; Go is not a third web backend. | Documented in `docs/architecture.md` and orchestrator. |
| Main skill and README scope | Previously stated desktop apps were not covered and lacked systems/networking/game/embedded standards. | Contradiction with Phase 6. | Fixed in this phase; deterministic checks assert the new scope. |
| `blueprints/README.md` and root `Makefile` | README references `make test-blueprints`, but root `Makefile` has no `test-blueprints` target. | Actual documentation/command mismatch. | Open task `P6-AUDIT-01`. |
| `blueprints/README.md` index | Lists `mobile-ios`, `mobile-android`, and shared SQLite-to-PostgreSQL utility that do not exist. | Actual missing implementation; known Phase 3 gaps and evaluation baseline exceptions. | Open tasks `P6-AUDIT-02` and `P6-AUDIT-03`. |
| Evaluation static checks | Expects `skills/tsir/migration-kits/...` which do not exist; known accepted baseline gap `skills.migration_kits`. | Actual missing Phase 3 capability; baseline exception hides it from unexpected failures. | Open task `P6-AUDIT-04`. |
| Phase 4 evaluation system | Cases and unsupported-technology patterns are web/mobile scoped; `UNSUPPORTED_BACKEND` includes `golang`. No Phase 6 cases exist. | Coverage gap, not a current false failure because evaluated cases are web/mobile. Risk: future networking transcripts could be flagged for valid Go choices. | Open task `P6-AUDIT-05`. |
| Existing `backend-rust` skill | Describes Rust as web Backend Option B. | Not a conflict; scope is web backend. | Updated to point to `rust-systems` and `rust-networking` for other categories. |
| Reference projects for new categories | No desktop, game, networking, systems CLI, or embedded reference implementation exists. | Phase 6 does not require new blueprints, but live validation of these standards is absent. | Recorded as limitation and open follow-up `P6-AUDIT-06`. |
| Skill source/install path | No repository `.agents/skills/` tree exists; installer installs `skills/tsir/` into `.agents/skills/tsir/` or `.claude/skills/tsir/`. | Not a violation. Avoid duplicate source trees. | Documented in `docs/agent-skills.md` and `docs/maintenance.md`. |

### Open audit and follow-up tasks

#### P6-AUDIT-01: Fix `test-blueprints` reference mismatch

- Problem: `blueprints/README.md` tells users to run `make test-blueprints`, but the root `Makefile` does not define it. The documented command fails.
- Expected outcome: Add a real `test-blueprints` target that runs each applicable blueprint check, skips only when its toolchain is missing, and prints a clear SKIP line without reporting skipped work as passing. Alternatively, update every reference to the actual commands if a root target is not intended. Prefer adding the target because the blueprint README already promises it.
- Dependencies: `blueprints/web-cloudflare` and `blueprints/web-rust` Makefiles; optional `bun`, `cargo`, and local dev tooling.
- Migration risks: Low. Keep the existing blueprint checks unchanged. Do not hide failures behind `|| true`. Avoid running a blueprint's smoke test if it leaves ports or processes behind; verify `make kill` cleanup after a failure.
- Verification: Run the new target on a machine with both toolchains and on a machine missing at least one toolchain; confirm pass/skip/fail reporting is honest.

#### P6-AUDIT-02: Add missing mobile reference blueprints

- Problem: `blueprints/README.md` indexes `mobile-ios/` and `mobile-android/`, but neither directory exists. Evaluation baseline gaps `blueprint.mobile_ios` and `blueprint.mobile_android` are accepted exceptions.
- Expected outcome: Add complete, tested mobile reference blueprints that implement the shared booking contract, or remove them from the index only if the product scope changes. Prefer adding the blueprints. Keep Swift, SwiftUI, XCTest, Kotlin, Compose, and the documented platform boundaries.
- Dependencies: Phase 3 blueprint completion; macOS/Xcode for iOS checks; Android SDK/Gradle for Android app checks; shared API contracts.
- Migration risks: Low for existing web blueprints. New mobile code must not change shared contract behavior without updating all clients and tests.
- Verification: Run real Swift/Kotlin checks where toolchains exist; close the baseline exceptions only after artifacts and checks pass.

#### P6-AUDIT-03: Add shared SQLite-to-PostgreSQL migration utility

- Problem: `blueprints/README.md` indexes `shared/migrations/sqlite-to-postgres` and documents migration verification, but the utility is missing. Evaluation baseline gap `blueprint.shared_postgres_migration` is accepted.
- Expected outcome: Add the shared migration utility and tests that move data from SQLite to PostgreSQL with explicit type handling, validation, rollback or recovery instructions, and no silent data loss. Keep the existing adapter boundary guidance.
- Dependencies: Phase 3 shared utilities; local PostgreSQL for real verification; existing SQLite schema and migrations.
- Migration risks: Medium/high if written incorrectly: data types, nullability, sequences, timestamps, and partial failures can corrupt data. Require backup, dry-run or validation, and rollback/recovery tests. Never run destructive migration commands without explicit authorization.
- Verification: Run against a real SQLite fixture and real PostgreSQL; compare row counts and key data; test duplicate/conflict and partial-failure behavior; close the baseline exception after passing.

#### P6-AUDIT-04: Resolve missing migration kits or baseline gap

- Problem: `tests/evaluation/evaluators/static_checks.py` expects five files under `skills/tsir/migration-kits/`, but the skill directory does not exist. This is accepted baseline gap `skills.migration_kits`.
- Expected outcome: Add the five migration-kit skills, indexed in the main skill index with `## When to use`, or deliberately change the evaluation expectation and baseline if migration kits are no longer part of the planned capability. Prefer implementing the reusable kits, then regenerate the evaluation baseline.
- Dependencies: Phase 3 migration scope; existing `migration-and-rewriting` skill; evaluation baseline update process.
- Migration risks: Medium. Adding skills affects installer counts, archive contents, skill integrity tests, static evaluation, and baseline comparison. Adding duplicate guidance can conflict with `migration-and-rewriting`; keep kit guidance focused and reference shared rules.
- Verification: Run `make test`, `make eval-report`, and `make check-docs`; regenerate baseline with review; confirm no unexpected failures.

#### P6-AUDIT-05: Add Phase 6 category-scoped evaluation cases

- Problem: The Phase 4 evaluation system covers web and mobile scenarios. Its unsupported-technology checks are web-scoped and include `golang` in unsupported backend terms. A future networking scenario that correctly recommends Go would be flagged unless the checks are scoped by project category.
- Expected outcome: Add multi-turn evaluation cases or deterministic acceptance scenarios for: Rust systems choice, Go default versus Rust networking choice, desktop Tauri 2 versus Electron justification, mandatory game engine user selection (Godot default, alternatives Bevy/Unity/Unreal/Defold/current engines), and embedded hardware-first C/C++/Rust/toolchain selection. Make unsupported-technology checks category-aware so Go is allowed for networking but still not a third ordinary web backend, and so Tauri is rejected inside a website or game, and Bevy is rejected inside an ordinary desktop app. Include rules against inventing benchmarks and against claiming hardware/platform validation without evidence.
- Dependencies: Phase 4 evaluation schema, evaluator patterns, rubric files, fixtures or synthetic transcripts, baseline comparison.
- Migration risks: Medium. Broadening patterns can create false positives or hide real web boundary violations. Keep existing web and mobile cases unchanged; add new dimensions or category-scoped patterns carefully; regenerate baseline only after reviewing differences.
- Verification: Unit tests for evaluator patterns (including a Go networking recommendation that passes and a Go web-backend recommendation that fails), deterministic scenario validation, `make test`, `make eval-report`; live runs when an agent adapter is available.

#### P6-AUDIT-06: Add reference implementations for Phase 6 categories (follow-up, not a current violation)

- Problem: The repository has tested web reference blueprints, but no reference project for Rust systems/CLI, Go or Rust networking, Tauri desktop, a game engine, or embedded C. Live validation of the new standards is therefore absent.
- Expected outcome: Add small, complete, tested reference projects or acceptance fixtures for the categories that will be promoted, starting with a minimal Rust systems CLI and a Go networking service. Desktop, game, and embedded references need real platform/hardware validation and must not be faked.
- Dependencies: Toolchains (Rust, Go, Tauri OS dependencies, selected game engine, MCU SDK/cross-compiler, hardware for embedded); CI platform availability; release archive allowlist decision if blueprints remain excluded.
- Migration risks: Low to existing code. Risk of fake validation is high if hardware or platform CI is missing; do not claim support that was not run. Keep examples small and avoid introducing frameworks the standards do not require.
- Verification: Run each project's real `make check` on claimed platforms or hardware; record missing platforms/toolchains honestly. Add deterministic checks that the reference project structure and Makefile targets exist, without claiming runtime validation.

### Phase 3 inherited gaps still open

These exist before Phase 6 and remain open because Phase 6 does not implement them. They are tracked under the tasks above and in `docs/release-readiness.md`.

- Mobile iOS blueprint missing.
- Mobile Android blueprint missing.
- Shared SQLite-to-PostgreSQL utility missing.
- Migration kits missing.
- Live agent sessions and real hardware/platform validation not run.

### Verification evidence (local, 2026-12-30)

- `make test`: exit 0 (16 skill-integrity checks, 327 Phase 6 standards checks, 218 scenario checks, 11 evaluator self-tests, 3 checker self-tests, 15 installer checks, 50 evaluation unit tests, 4 release tests, version check).
- `make check-docs`: exit 0 (18 relative links in 93 Markdown files; required README sections present).
- `make check-version`: exit 0 for `1.1.0-rc.1`.
- `make eval-report`: exit 0; static 18/22 with 4 accepted Phase 3 baseline gaps and 0 unexpected failures; live NOT RUN; baseline comparison COMPARED with 4 unchanged limitations.
- `make release-archive`: built `dist/tsir-1.1.0-rc.1.tar.gz` with 55 files and checksum `4ddc2b0e38833fc12592f804e2cef187f1967c20ae53854b2373d3397565bf85`; reproducibility is covered by `tests/release/test_release.py`.
- Python compile, shell syntax, and workflow YAML parse checks pass locally.
- No live agent run, desktop package test, game export test, networking load test, or embedded hardware test was performed.

### Next action

Review and commit the uncommitted Phase 6 changes when requested. Start with `P6-AUDIT-01` for the broken `test-blueprints` command. Do not create a release tag or publish a release until the blockers in `docs/release-readiness.md` are resolved.
