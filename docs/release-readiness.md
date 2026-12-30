# Release Readiness Report

- Candidate version: `1.1.0-rc.1`
- Review date: 2026-12-30
- Repository: `tsiract/tsir`
- Status: **NOT READY FOR PUBLIC RELEASE**. Release candidate only. No tag and no GitHub release were created.
- Previous candidate: `1.0.0-rc.1` was never tagged or published. Phase 6 adds new capabilities, so the candidate version is now `1.1.0-rc.1` (MINOR). The `1.0.0-rc.1` release notes remain historical.
- Working tree state: Phase 6 changes are in the working tree on top of commit `58607cf` (web blueprints). They are not committed or pushed yet.

This report is based on actual test artifacts and commands, not implementation reports. The earlier phases are not fully complete.

## Release-readiness checklist

| Item | Status | Evidence |
| --- | --- | --- |
| Origin and worktree inspected | Verified | `origin/main` is at `58607cf`; Phase 4 commit `ee96e68`, Phase 5 commit `aca7c60`, and web blueprints commit `58607cf` are in history. Phase 6 edits are uncommitted. |
| Phase 2 deterministic acceptance checks | Verified | `make test` passes 16 skill-integrity checks, 327 Phase 6 standards checks, 218 scenario checks, 11 evaluator self-tests, 3 checker self-tests, and 15 installer checks. |
| Phase 6 standards and skills present | Verified | `docs/architecture.md`, selection/compatibility/game/embedded/development/project-creation/skills docs, five ADRs, and 12 new skills exist and are indexed. `make test-standards` passes. |
| Existing implementation audit | Verified (documentation and checks) | Audit recorded in `TASKS.md`: web blueprints comply; `make test-blueprints` reference mismatch and Phase 3 gaps are open actionable tasks; Phase 6 evaluation coverage is an open task. No working implementation was silently replaced. |
| Phase 6 platform, game, and hardware validation | Not verified | No desktop package, exported game, networking runtime test, or embedded firmware/hardware test was run. No reference implementation exists for these categories yet. |
| Product discovery works in actual agent sessions | Not verified | `tests/acceptance/results/agent-runs.md` records all 9 scenarios as NOT RUN. No agent CLI or model credentials were available. |
| Reference web blueprints tested | Verified | `web-cloudflare` and `web-rust` are committed under `blueprints/`, pass deterministic artifact checks, and pass local `make check`. CI has not run them yet. They stay outside the release archive allowlist. |
| Mobile reference blueprints | Not verified | `blueprints/mobile-ios` and `blueprints/mobile-android` are missing. Recorded baseline gaps `blueprint.mobile_ios`, `blueprint.mobile_android`; task `P6-AUDIT-02`. |
| Shared PostgreSQL migration utility | Not verified | `blueprints/shared/migrations/sqlite-to-postgres` is missing. Recorded baseline gap `blueprint.shared_postgres_migration`; task `P6-AUDIT-03`. |
| Legacy migration kits validated | Blocked | `skills/tsir/migration-kits` is missing. Recorded baseline gap `skills.migration_kits`; task `P6-AUDIT-04`. |
| Evaluation and regression system exists | Verified | 14 cases, 14 dimensions, 5 scenario packs, baseline report, and deterministic static evaluation pass. Phase 6 category cases are not added yet (`P6-AUDIT-05`). |
| Evaluation baseline is documented | Verified | `tests/evaluation/results/baseline.md` and `.json`; 18/22 static checks pass, 4 known baseline gaps, 0 unexpected failures; live status NOT RUN. |
| Installation on clean repositories | Verified | Deterministic installer tests and release tests cover auto Claude detection, explicit agent, clean install, update, and invalid target rejection. Tested on macOS; Linux is covered by the CI workflow definition but was not run here. |
| Makefile preserves unrelated skills | Verified | Installer and release tests check that another skill in `.claude/skills/other/` and `.agents/skills/other/` survives install, update, and uninstall. |
| Incomplete or invalid installation detection | Verified | `make verify-install` fails for missing `SKILL.md` and missing `VERSION`; install and uninstall warn and replace or remove only the TSIR-owned directory. |
| Version-pinned install, update, revert | Verified | `tests/release/test_release.py` installs from a temporary tagged Git repository, updates, reverts, and rejects a missing tag. |
| Commit verification hooks work | Verified | Commitlint `commit-msg` hook accepted earlier commits without `--no-verify`; Phase 6 changes are not committed yet. |
| Valid open-source license | Verified | Root `LICENSE` is the MIT License with the existing repository maintainer copyright. No third-party skill content was copied. |
| Public identity and scope documented | Verified | README and orchestrator describe web, mobile, desktop, systems, networking, game, and embedded scope with defaults and project-level alternatives. |
| Versioning policy and authoritative version | Verified | Root `VERSION` is `1.1.0-rc.1`; `docs/versioning.md`, `CHANGELOG.md`, release notes, and Makefile agree; `make check-version` passes. |
| Documentation links and required README sections | Verified | `make check-docs` passes. |
| Release archive and checksum | Verified | `make release-archive` builds a reproducible, allowlisted `dist/tsir-1.1.0-rc.1.tar.gz` and `.sha256`; `tests/release/test_release.py` checks archive contents and reproducibility. |
| Release archive excludes secrets and dev files | Verified | Archive allowlist excludes tests, evaluations, fixtures, transcripts, results, blueprints, workflows, local env files, and Cargo/node artifacts. Unit test checks the entries. |
| GitHub Actions validation workflow | Partially verified | `.github/workflows/validate.yml` is written and its commands pass locally. It was not executed on GitHub for Phase 6. |
| GitHub Actions release workflow | Partially verified | `.github/workflows/release.yml` validates tag against `VERSION`, runs checks, builds archive and checksum, refuses to replace a release, and publishes with the GitHub token. It was not executed because no tag or release was created. |
| Live evaluation workflow | Partially verified | `.github/workflows/live-eval.yml` is manual only and exits 2 without secrets. No live run was executed. |
| Actual Claude Code skill loading | Blocked | No `claude` CLI on the verification machine. Installer path is verified; discovery and instruction-following are not. |
| Actual Codex or general agent loading | Blocked | No `codex` CLI on the verification machine. `.agents/skills/` support differs by agent version and is not verified. |
| Live agent behavior and rubric scores | Blocked | `make eval-live` exits 2 with NOT RUN. No real agent transcripts exist. No reliability or score claim is possible. |
| No unresolved critical failures before publication | Blocked | Phase 3 gaps (mobile blueprints, shared PostgreSQL utility, migration kits), Phase 6 audit tasks (`P6-AUDIT-01` to `P6-AUDIT-06`), and missing live/platform/hardware evidence remain. |
| Release tag created | Blocked | Not created because release-readiness criteria did not pass. |
| GitHub release published | Blocked | Not published. `gh` is authenticated as `tsiract`, but publication is held because critical readiness items are unresolved and no tag exists. |

## What is verified

- Deterministic test suite: `make test` passes with Phase 6 standards checks included.
- Deterministic evaluation: `make eval-report` static report remains the documented baseline with 4 accepted gaps and 0 unexpected failures; live NOT RUN.
- Installer and release workflow tests: version-pinned install, update, revert, safe uninstall, unrelated skill preservation, incomplete install detection, archive reproducibility, checksum, and allowlist.
- Documentation, links, and version checks pass for `1.1.0-rc.1`.
- Phase 6 audit is recorded in `TASKS.md`; `.checkpoint.md` records current state and next action.
- MIT license is present.

## Verification record (local, 2026-12-30)

| Command or check | Result |
| --- | --- |
| `make test` | Exit 0. 16 skill-integrity checks, 327 Phase 6 standards checks, 218 scenario checks, 11 evaluator self-tests, 3 checker self-tests, 15 installer checks, 50 evaluation unit tests, 4 release tests, and version check pass. |
| `make check-docs` | Exit 0. Documentation links and required README sections pass (`PASS checked 18 relative documentation link(s) in 93 markdown file(s)` after Phase 6). |
| `make check-version` | Exit 0. `VERSION`, `CHANGELOG.md`, release notes, Makefile, and `docs/versioning.md` agree on `1.1.0-rc.1`. |
| `make eval-report` | Exit 0. Static PASS: 18/22 checks passed, 4 accepted baseline gaps, 0 unexpected failures. Live: NOT RUN. Regression: COMPARED, 4 unchanged baseline limitations. |
| `make eval-live` with no adapter | Exit 2. LIVE EVALUATION NOT RUN. No run marked as passed. |
| `blueprints/web-cloudflare` `make check` | Exit 0 earlier in Phase 5; unchanged in Phase 6. Local check; blueprint committed under `blueprints/`. |
| `blueprints/web-rust` `make check` | Exit 0 earlier in Phase 5; unchanged in Phase 6. Local check; blueprint committed under `blueprints/`. |
| `make release-archive` | Built `dist/tsir-1.1.0-rc.1.tar.gz` with 55 files and checksum `4ddc2b0e38833fc12592f804e2cef187f1967c20ae53854b2373d3397565bf85`. Reproducibility covered by `tests/release/test_release.py`. |
| YAML workflow syntax | `.github/workflows/*.yml` and `.github/ISSUE_TEMPLATE/config.yml` parse with Ruby YAML. They were not run on GitHub. |
| Installer shell and Python syntax | `sh -n` and `py_compile` pass for release scripts and tests. |
| GitHub authentication | `gh auth status` shows login as `tsiract`. No tag and no release were created. |

## Release artifact

- Local candidate archive: `/Users/daisoncarino/Projects/tsir/dist/tsir-1.1.0-rc.1.tar.gz`
- Checksum file: `/Users/daisoncarino/Projects/tsir/dist/tsir-1.1.0-rc.1.tar.gz.sha256`
- SHA-256: `4ddc2b0e38833fc12592f804e2cef187f1967c20ae53854b2373d3397565bf85`
- Archive contents: 55 allowlisted files (installer, `VERSION`, `README.md`, `LICENSE`, `CHANGELOG.md`, versioning and compatibility docs, pinned install script, and all `skills/tsir/` files, including 44 subskills and shared references). It contains no tests, fixtures, transcripts, results, blueprints, workflows, local environment files, or build output.
- Publication: not published. No Git tag exists for this candidate.

## What remains before final publication

1. Complete the open Phase 6 audit tasks in `TASKS.md`: fix `make test-blueprints`, add missing mobile blueprints and SQLite-to-PostgreSQL utility, resolve migration kits, add Phase 6 evaluation coverage, and add validated reference implementations where claimed.
2. Add the missing mobile iOS blueprint, mobile Android blueprint, shared SQLite-to-PostgreSQL utility, and migration kits. Close the four baseline exceptions and regenerate the evaluation baseline.
3. Run real agent sessions in Claude Code and at least one `.agents` target. Record agent version, model, flags, transcript, and scoring in `tests/acceptance/results/agent-runs.md` and the Phase 4 evaluation results. Do not invent results.
4. Test real desktop packages on each claimed OS, exported game builds on each claimed platform, networking services under load, and embedded firmware on actual hardware. Do not claim validation that did not happen.
5. Review `docs/release-readiness.md`, update the statuses with real evidence, and resolve any critical regression.
6. Test installation and updating on a clean Linux environment (GitHub Actions does this once pushed; local verification was macOS).
7. Run the release workflow on a tag only after the above pass. Verify the published release files and URL.

## Decision

Do not create a release tag and do not publish a GitHub release for `1.1.0-rc.1` now. The local release candidate archive is prepared for review and testing only. A final public release requires the unresolved critical items above to pass.
