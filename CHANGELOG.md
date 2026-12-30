# Changelog

All notable changes to TSIR are recorded in this file. The format follows Keep a Changelog, and the project uses Semantic Versioning. The single authoritative version is the root `VERSION` file. Tags use `v` plus that version, for example `v1.1.0-rc.1`.

## [Unreleased]

### Added

- `HOWTO.md` with install, update, uninstall, and usage examples, including the "Understand this {tsir-url} then create an Uber-like mobile app" prompt. Detailed install steps moved out of `README.md`.
- Generated sample blueprints `blueprints/desktop-tauri-svelte/` and `blueprints/game-godot/`, each with a README disclaimer that says it is a sample and was not built, packaged, opened, run, or exported with the real toolchain.
- Skills `frontend-vue-react` and `backend-web-alternatives` for the supported frontend and backend choices.
- Phase 6 category-scoped evaluation coverage: `EV-15-phase6-rust-systems` and `EV-16-phase6-networking-go-default` cases, plus category-aware unsupported-technology checks. Go is accepted for networking and rejected for ordinary web backends; Tauri is rejected inside games and Bevy inside desktop apps.
- Reference blueprints for the new categories: `blueprints/systems-rust-cli/` (Rust standard library duplicate-file CLI), `blueprints/networking-go-gateway/` (Go standard library API gateway with edge auth, bounded concurrency, timeouts, and graceful shutdown), and `blueprints/embedded-c-firmware/` (C11 portable firmware core with HAL boundary, host tests, and no hardware claim).
- Deterministic blueprint presence checks for the three new references.

### Changed

- Web frontend: Svelte 5 remains the default; Vue and React are selectable with a documented reason.
- Web backend: Rust with Tokio is the default; Cloudflare Workers + Hono, Bun, Zig, and Go are selectable with a documented reason. Go is no longer rejected for a web backend.
- Updated README, architecture, technology selection, project creation, skills, checklists, acceptance scenarios, and the evaluation rules to match the new choices. Static checks now total 27, including the two sample blueprints.

### Fixed

- The `Validate` workflow builds and verifies the release archive before the deterministic evaluation step. The evaluation step rewrites tracked result files with a fresh timestamp, which previously left a dirty tree and failed the archive guard.
- `EV-16` uses the schema-valid user-only `conversation_turns` shape and a corrected approval turn index.

## [1.1.0-rc.1] - 2026-12-30

Release candidate. Not published as a GitHub release.

### Added

- Phase 6 project categories and standards:
  - Systems development: Rust first.
  - Networking development: Go default; Rust is a fully supported alternative; explicit language decision required.
  - Desktop applications: Tauri 2 with Rust and Svelte 5, typed IPC, least-privilege capabilities, and native bundles for Windows, macOS, and Linux.
  - Game development: Godot default recommendation; Bevy, Unity, Unreal Engine, Defold, and other current engines remain selectable; explicit user engine selection is mandatory before game initialization.
  - Microcontrollers and embedded: C first; C++, Rust, and other languages remain selectable when hardware and toolchain justify them.
- Master architecture, technology selection, platform compatibility, game engine comparison, embedded development, development and testing standards, project creation, and agent skill documentation under `docs/`.
- Architecture decision records `docs/adr/0001` through `0005` for the Phase 6 defaults and alternatives.
- Twelve on-demand engineering subskills: `rust-systems`, `go-networking`, `rust-networking`, `tauri-desktop`, `game-engine-selection`, `godot-game-development`, `bevy-game-development`, `unity-game-development`, `unreal-game-development`, `defold-game-development`, `embedded-c-development`, and `embedded-platform-selection`.
- Deterministic Phase 6 standards and audit checks (`make test-standards`) integrated into `make test`.
- Task inventory (`TASKS.md`) with existing implementation audit findings, actionable open tasks, dependencies, and migration risks.
- Tested reference blueprints under `blueprints/`: Svelte 5 + Cloudflare Workers + Hono, Svelte 5 + Rust + Tokio + Axum, native iOS with Swift 6 and SwiftUI (`BookingKit`), and native Android with Kotlin and Jetpack Compose (`:core` JVM client plus app sources), plus shared API contracts and PWA guidance.
- Shared SQLite-to-PostgreSQL migration utility under `blueprints/shared/migrations/sqlite-to-postgres/` with explicit type mapping, empty-target guard, transactional copy, full verification, dry run, and backup/rollback runbook.
- Five migration-kit skills under `skills/tsir/migration-kits/`: `legacy-discovery`, `frontend-modernization`, `backend-modernization`, `database-migration`, and `incremental-migration`.
- Root `make test-blueprints` runner for all blueprints. It prints `SKIP` for missing toolchains and `PARTIAL` when some checks are skipped; it does not report skipped work as a pass.

### Changed

- Expanded TSIR scope from web and mobile to web, mobile, desktop, systems, networking, game, and embedded software. Existing fixed web and mobile boundaries remain unchanged.
- Updated orchestrator `skills/tsir/SKILL.md`, README, shared principles and checklists, product discovery, architecture, project planning, core engineering, backend Rust, frontend Svelte 5, testing, verification, and maintenance documentation for the new categories and strong-default policy.
- Documented skill source (`skills/tsir/`) versus install destination (`.agents/skills/tsir/` or `.claude/skills/tsir/`).
- Release archive now includes the expanded skill set (60 files).

### Removed or renamed

- None. No retired skill was restored. `desktop-tauri` remains retired; the active Phase 6 desktop skill is `tauri-desktop`.

### Compatibility implications

- This is a MINOR capability addition on the release-candidate line. Existing web and mobile defaults are preserved.
- Installed skill layout stays at `.claude/skills/tsir/` and `.agents/skills/tsir/`.
- Phase 6 defaults are strong defaults, not mandatory dependencies. Projects record alternatives in their own ADR.
- Game projects must ask the user to select an engine before initialization. Embedded projects must establish target hardware before final language and toolchain selection.
- Semantic versioning describes changes to TSIR's own contracts and skill behavior. It does not guarantee compatibility with every AI coding agent or model version.

### Known limitations

- Live agent evaluation and live acceptance runs are NOT RUN because no supported agent CLI or model API credentials were available on the verification machine.
- No desktop package, exported game, networking service, or embedded firmware was built or tested on target platforms or hardware in Phase 6. Existing implementations were audited; missing reference implementations are tracked in `TASKS.md`.
- The Android blueprint app module needs an Android SDK and was not built here; the Android core JVM tests passed. The iOS host build and tests passed; iOS simulator/device runs need Xcode and were not run. Blueprints remain outside the release archive allowlist.
- Open follow-up tasks in `TASKS.md`: Phase 6 category evaluation coverage (`P6-AUDIT-05`) and Phase 6 reference implementations (`P6-AUDIT-06`).
- Release is not published and no tag exists.

## [1.0.0-rc.1] - 2026-12-30

Release candidate. Not published as a GitHub release.

### Added

- Product-first TSIR orchestrator and 32 on-demand engineering subskills for web and mobile work.
- Fixed technology boundaries: Svelte 5 SSG with client islands, Cloudflare Workers + Hono or Rust with Tokio, SQLite or PostgreSQL, and PWA or native Swift/Kotlin mobile.
- Installer with automatic Claude Code detection, explicit `AGENT=claude|agents` selection, safe update of only the TSIR-owned directory, and safe uninstall.
- Installed version metadata and `make verify-install` for checking the installed TSIR version and file inventory.
- Version-pinned install helper `scripts/install-release.sh` for installing a specific tag from Git.
- Deterministic acceptance suite (`make test`) covering skills, scenarios, evaluator, checker, installer, evaluation, and release workflows.
- Phase 4 evaluation system under `tests/evaluation/`: 14 dimensions, 14 multi-turn cases, 5 scenario packs, weighted rubric with critical failure overrides, redaction, artifact inspection, regression comparison, JSON and Markdown reports, and an actual baseline report.
- Agent-independent evaluation adapters for Claude Code, Codex, and any generic stdin/stdout coding agent command.
- Public documentation: README, versioning policy, agent compatibility notes, release-readiness report, maintenance workflow, contributing guide, security policy, code of conduct, issue templates, and pull request template.
- MIT license.
- GitHub Actions workflows for deterministic validation and tag-based release packaging and publication.
- Reproducible release archive builder with checksum and allowlist checks.

### Changed

- The root README is now the authoritative starting point for users and contributors.
- The installer writes a derived `VERSION` file inside the installed TSIR skill directory so users can identify the installed release.
- `make test` also runs evaluation unit tests, release tests, and version consistency checks.

### Removed or renamed

- None.

### Compatibility implications

- This is the first release candidate. No earlier public TSIR release exists.
- Installed skill layout stays at `.claude/skills/tsir/` and `.agents/skills/tsir/`.
- Semantic versioning describes changes to TSIR's own contracts and skill behavior. It does not guarantee compatibility with every AI coding agent or model version.

### Known limitations

- Live agent evaluation and live acceptance runs are NOT RUN in the baseline because no supported agent CLI or model API credentials were available on the verification machine.
- Actual skill discovery and loading in Claude Code, Codex, or other agents is not verified in this environment.
- Phase 3 is incomplete: `blueprints/mobile-ios`, `blueprints/mobile-android`, the shared SQLite-to-PostgreSQL utility, and the migration kits are not present. The web blueprints were prepared after this candidate entry and are not part of the `1.0.0-rc.1` archive.

[Unreleased]: https://github.com/tsiract/tsir/compare/v1.1.0-rc.1...HEAD
[1.1.0-rc.1]: https://github.com/tsiract/tsir/tree/v1.1.0-rc.1
[1.0.0-rc.1]: https://github.com/tsiract/tsir/tree/v1.0.0-rc.1
