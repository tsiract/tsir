# Release Readiness Report

- Candidate version: `1.0.0-rc.1`
- Review date: 2026-12-30
- Repository: `tsiract/tsir`
- Status: **NOT READY FOR PUBLIC RELEASE**. Release candidate only. No tag and no GitHub release were created.

This report is based on actual test artifacts and commands, not implementation reports. The earlier phases are not fully complete.

## Release-readiness checklist

| Item | Status | Evidence |
| --- | --- | --- |
| Origin and worktree inspected | Verified | `origin/main` was at `cd64e7f`; Phase 4 is committed at `ee96e68`; Phase 5 release preparation is committed at `aca7c60`; the web blueprints are now committed under `blueprints/`. |
| Phase 2 deterministic acceptance checks | Verified | `make test` passes 15 installer checks, skill integrity, scenario validation, evaluator, checker, and 50 evaluation unit tests. |
| Product discovery works in actual agent sessions | Not verified | `tests/acceptance/results/agent-runs.md` records all 9 scenarios as NOT RUN. No agent CLI or model credentials were available. |
| Reference web blueprints tested | Verified | `web-cloudflare` and `web-rust` are committed under `blueprints/`, pass deterministic artifact checks, and pass local `make check`. CI has not run them yet. They stay outside the release archive allowlist. |
| Mobile reference blueprints | Not verified | `blueprints/mobile-ios` and `blueprints/mobile-android` are missing. Recorded baseline gaps `blueprint.mobile_ios`, `blueprint.mobile_android`. |
| Shared PostgreSQL migration utility | Not verified | `blueprints/shared/migrations/sqlite-to-postgres` is missing. Recorded baseline gap `blueprint.shared_postgres_migration`. |
| Legacy migration kits validated | Blocked | `skills/tsir/migration-kits` is missing. Recorded baseline gap `skills.migration_kits`. |
| Evaluation and regression system exists | Verified | 14 cases, 14 dimensions, 5 scenario packs, baseline report, and deterministic static evaluation pass. |
| Evaluation baseline is documented | Verified | `tests/evaluation/results/baseline.md` and `.json`; 18/22 static checks pass, 4 known baseline gaps, 0 unexpected failures; live status NOT RUN. |
| Installation on clean repositories | Verified | Deterministic installer tests and release tests cover auto Claude detection, explicit agent, clean install, update, and invalid target rejection. Tested on macOS; Linux is covered by the CI workflow definition but was not run here. |
| Makefile preserves unrelated skills | Verified | Installer and release tests check that another skill in `.claude/skills/other/` and `.agents/skills/other/` survives install, update, and uninstall. |
| Incomplete or invalid installation detection | Verified | `make verify-install` fails for missing `SKILL.md` and missing `VERSION`; install and uninstall warn and replace or remove only the TSIR-owned directory. |
| Version-pinned install, update, revert | Verified | `tests/release/test_release.py` installs from a temporary tagged Git repository, updates, reverts, and rejects a missing tag. |
| Commit verification hooks work | Verified | Commitlint `commit-msg` hook accepted Phase 4 commit `ee96e68` without `--no-verify`; the Phase 5 commit uses the same hook. |
| Valid open-source license | Verified | Root `LICENSE` is the MIT License with the existing repository maintainer copyright. No third-party skill content was copied. |
| Public identity and scope documented | Verified | README states what TSIR is and is not, plus consistent frontend, backend, database, mobile, and hosting boundaries. |
| Versioning policy and authoritative version | Verified | Root `VERSION` is `1.0.0-rc.1`; `docs/versioning.md`, `CHANGELOG.md`, release notes, and Makefile agree; `make check-version` passes. |
| Documentation links and required README sections | Verified | `make check-docs` passes. |
| Release archive and checksum | Verified | `make release-archive` builds a reproducible, allowlisted `dist/tsir-1.0.0-rc.1.tar.gz` and `.sha256`; `tests/release/test_release.py` checks archive contents and reproducibility. |
| Release archive excludes secrets and dev files | Verified | Archive allowlist excludes tests, evaluations, fixtures, transcripts, results, blueprints, workflows, local env files, and Cargo/node artifacts. Unit test checks the entries. |
| GitHub Actions validation workflow | Partially verified | `.github/workflows/validate.yml` is written and its commands pass locally. It was not executed on GitHub in this environment. |
| GitHub Actions release workflow | Partially verified | `.github/workflows/release.yml` validates tag against `VERSION`, runs checks, builds archive and checksum, refuses to replace a release, and publishes with the GitHub token. It was not executed on GitHub because no tag or release was created. |
| Live evaluation workflow | Partially verified | `.github/workflows/live-eval.yml` is manual only and exits 2 without secrets. No live run was executed. |
| Actual Claude Code skill loading | Blocked | No `claude` CLI on the verification machine. Installer path is verified; discovery and instruction-following are not. |
| Actual Codex or general agent loading | Blocked | No `codex` CLI on the verification machine. `.agents/skills/` support differs by agent version and is not verified. |
| Live agent behavior and rubric scores | Blocked | `make eval-live` exits 2 with NOT RUN. No real agent transcripts exist. No reliability or score claim is possible. |
| No unresolved critical failures before publication | Blocked | Phase 3 gaps (mobile blueprints, shared PostgreSQL utility, migration kits) and missing live agent evidence remain. |
| Release tag created | Blocked | Not created because release-readiness criteria did not pass. |
| GitHub release published | Blocked | Not published. `gh` is authenticated as `tsiract`, but publication is held because critical readiness items are unresolved and no tag exists. |

## What is verified

- Deterministic test suite: `make test` passes.
- Deterministic evaluation: `make eval-report` shows static PASS with 4 accepted baseline gaps and 0 unexpected failures; live NOT RUN; baseline comparison COMPARED with 4 unchanged limitations.
- Installer and release workflow tests: version-pinned install, update, revert, safe uninstall, unrelated skill preservation, incomplete install detection, archive reproducibility, checksum, and allowlist.
- Documentation and version checks pass.
- Commit hook passes with conventional commits.
- MIT license is present.

## Verification record (local, 2026-12-30)

| Command or check | Result |
| --- | --- |
| `make test` | Exit 0. 15 installer checks, 50 evaluation unit tests, 4 release tests, and version check pass. |
| `make check-docs` | Exit 0. 13 relative links checked in 66 Markdown files; all required README sections present. |
| `make check-version` | Exit 0. `VERSION`, `CHANGELOG.md`, release notes, Makefile, and `docs/versioning.md` agree on `1.0.0-rc.1`. |
| `make eval-report` | Exit 0. Static PASS: 18/22 checks passed, 4 accepted baseline gaps, 0 unexpected failures. Live: NOT RUN. Regression: COMPARED, 4 unchanged baseline limitations. |
| `make eval-live` with no adapter | Exit 2. LIVE EVALUATION NOT RUN. No run marked as passed. |
| `blueprints/web-cloudflare` `make check` | Exit 0. Local check; blueprint committed under `blueprints/`. |
| `blueprints/web-rust` `make check` | Exit 0. Local check; blueprint committed under `blueprints/`. |
| `make release-archive` | Built `dist/tsir-1.0.0-rc.1.tar.gz` with 43 files and checksum `0741d84156b7baeb6e3151a6f17cfbbd9fc843e235a3c32a2ed3f4317e824041`. Reproducibility covered by `tests/release/test_release.py`. |
| YAML workflow syntax | `.github/workflows/*.yml` and `.github/ISSUE_TEMPLATE/config.yml` parse with Ruby YAML. They were not run on GitHub. |
| Installer shell and Python syntax | `sh -n` and `py_compile` pass for release scripts and tests. |
| GitHub authentication | `gh auth status` shows login as `tsiract`. No tag and no release were created. |

## Release artifact

- Local candidate archive: `/Users/daisoncarino/Projects/tsir/dist/tsir-1.0.0-rc.1.tar.gz`
- Checksum file: `/Users/daisoncarino/Projects/tsir/dist/tsir-1.0.0-rc.1.tar.gz.sha256`
- SHA-256: `0741d84156b7baeb6e3151a6f17cfbbd9fc843e235a3c32a2ed3f4317e824041`
- Archive contents: 43 allowlisted files (installer, `VERSION`, `README.md`, `LICENSE`, `CHANGELOG.md`, versioning and compatibility docs, pinned install script, and all `skills/tsir/` files). It contains no tests, fixtures, transcripts, results, blueprints, workflows, local environment files, or build output.
- Publication: not published. No Git tag exists for this candidate.


## What remains before final publication

1. Add the missing mobile iOS blueprint, mobile Android blueprint, shared SQLite-to-PostgreSQL utility, and migration kits. Close the four baseline exceptions and regenerate the evaluation baseline.
2. Run real agent sessions in Claude Code and at least one `.agents` target. Record agent version, model, flags, transcript, and scoring in `tests/acceptance/results/agent-runs.md` and the Phase 4 evaluation results. Do not invent results.
3. Review `docs/release-readiness.md`, update the statuses with real evidence, and resolve any critical regression.
4. Test installation and updating on a clean Linux environment (GitHub Actions does this once pushed; local verification was macOS).
5. Run the release workflow on a tag only after the above pass. Verify the published release files and URL.

## Decision

Do not create a release tag and do not publish a GitHub release for `1.0.0-rc.1` now. The local release candidate archive is prepared for review and testing only. A final public release requires the unresolved critical items above to pass.
