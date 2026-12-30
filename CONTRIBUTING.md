# Contributing to TSIR

TSIR is an agentic engineering skill system. Changes must keep the skills product-first, agent-oriented, modular, and within the supported technology boundaries.

## Before you change a skill

1. Read `skills/tsir/SKILL.md` and the affected subskill.
2. State the behavior problem or capability gap.
3. Make the smallest instruction change that fixes it.
4. Update reference docs if behavior or commands change.
5. Add or update an evaluation case or acceptance scenario.
6. Update `CHANGELOG.md` under `[Unreleased]` for user-visible changes.

See `docs/maintenance.md` for the full change loop.

## Local checks

Run these before you open a pull request:

```sh
make test
make check-docs
make check-version
make eval-report
```

`make test` and `make eval-report` do not call a model and cost nothing beyond local compute. Live evaluations are optional and need an agent adapter plus a judge:

```sh
make eval-live SCENARIO=quick-smoke
```

Live runs can cost model credits. Do not include API keys, credentials, real user data, or private conversations in commits, fixtures, or transcripts.

## Boundaries

- Do not turn TSIR into a framework, SDK, runtime, hosted platform, or conventional project generator.
- Do not add unsupported frontend or backend frameworks.
- Do not add a subskill without a real capability need and a clear loading condition.
- Do not copy third-party skill content or reference material unless its license permits it and attribution is included.

## Commits

The repository uses conventional commits through the local `commit-msg` hook. Rules are in `commitlint.config.mjs`: lowercase type and scope, required scope, header up to 100 characters, and no period at the end.

Example: `fix(product-discovery): avoid repeating geography questions`

Do not bypass the hook with `--no-verify`.

## Pull requests

Use `.github/pull_request_template.md`. Describe what changed, why, which skills and tests changed, what you verified, and what you did not verify. Read the actual evaluation transcript before you claim a live improvement.

## Maintainer contact

The repository maintainer is Daison Carino, `hello@daisoncarino.com`. Use GitHub issues for normal bugs and feature requests. Report security issues as described in `SECURITY.md`.
