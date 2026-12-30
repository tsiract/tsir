# Changelog

All notable changes to TSIR are recorded in this file. The format follows Keep a Changelog, and the project uses Semantic Versioning. The single authoritative version is the root `VERSION` file. Tags use `v` plus that version, for example `v1.0.0-rc.1`.

## [Unreleased]

### Added

- Tested web reference blueprints under `blueprints/`: Svelte 5 + Cloudflare Workers + Hono, and Svelte 5 + Rust + Tokio + Axum, plus shared API contracts and PWA guidance.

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
- Phase 3 is incomplete: `blueprints/mobile-ios`, `blueprints/mobile-android`, the shared SQLite-to-PostgreSQL utility, and the migration kits are not present. The web blueprints exist only in the local working tree and are not part of this release candidate.

[Unreleased]: https://github.com/tsiract/tsir/compare/v1.0.0-rc.1...HEAD
[1.0.0-rc.1]: https://github.com/tsiract/tsir/tree/v1.0.0-rc.1
