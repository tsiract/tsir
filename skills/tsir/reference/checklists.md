# Shared Checklists

Use only the checklist that matches the current work.

## Product discovery checklist

- [ ] Product type and problem are clear.
- [ ] Intended users and primary journeys are clear.
- [ ] Roles and permissions are clear.
- [ ] Product-specific rules were asked (for example booking, payments, cancellation, or membership rules).
- [ ] Geographic market and country-specific requirements are clear.
- [ ] Integration and notification needs are clear.
- [ ] Initial release scope and non-goals are clear.
- [ ] Expected usage, peak traffic, and performance needs are clear.
- [ ] Mobile delivery was decided: PWA, native, or both, with a reason.
- [ ] Hosting budget and free-tier expectations are clear.
- [ ] Backend was selected from the two supported options with a reason.
- [ ] Database strategy is decided: SQLite first, existing database kept, or migration planned.
- [ ] Requirements summary and decisions were accepted by the user.

## Existing project inspection checklist

- [ ] Repository structure and documentation.
- [ ] Frontend, backend, frameworks, and dependencies.
- [ ] Database, schema, migrations, and data volumes.
- [ ] APIs and contracts.
- [ ] Authentication and authorization.
- [ ] Page inventory, navigation, and user workflows.
- [ ] Tests and quality gates.
- [ ] Deployment infrastructure and secrets handling.
- [ ] Security and performance issues.
- [ ] What works and what is broken.

## New project deliverables checklist

- [ ] `README.md`.
- [ ] Architecture documentation and decision records.
- [ ] `.env.example` and `.dev.vars.example` where applicable.
- [ ] `.gitignore` covering `.env`, `.env.local`, `.dev.vars`, and build output.
- [ ] Versioned database migrations.
- [ ] Testing infrastructure.
- [ ] `Makefile` with `make dev`, `make kill`, `make check`.
- [ ] Dependency and build configuration with strict typing.
- [ ] Clear source organization.
- [ ] Development and deployment instructions.
- [ ] Checkpoint file when the project uses one.

## Project Makefile checklist

- [ ] `make dev` runs `make kill` first, then starts the full local environment.
- [ ] `make kill` stops only processes and ports owned by this project.
- [ ] `make check` runs type check, format check, lint, tests, build, and migration validation where applicable.
- [ ] Commands work for both frontend and backend.
- [ ] Repeated `make dev` does not leave stale processes or port conflicts.

## Environment and secrets checklist

- [ ] `.env.example` lists required variables with safe placeholders.
- [ ] `.dev.vars.example` lists Worker secrets where applicable.
- [ ] Actual `.env`, `.env.local`, and `.dev.vars` files are untracked.
- [ ] No secret uses a public frontend environment variable.
- [ ] Local developer auth uses `wrangler login` when interactive.
- [ ] CI/CD uses environment-injected least-privilege tokens.
- [ ] Production secrets are never requested in chat or committed.

## Modernization checklist

- [ ] Existing behavior and contracts are documented before changes.
- [ ] Target architecture uses TSIR technology boundaries.
- [ ] Legacy page inventory maps to modernized pages.
- [ ] Routes, URLs, and API compatibility requirements are known.
- [ ] Data preservation and migration verification plan exists.
- [ ] Rollback or forward-recovery strategy exists.
- [ ] Incremental replacement is preferred when it lowers risk.
- [ ] Behavioral parity is verified before old code is removed.
- [ ] Downtime constraints are respected.

## Verification checklist

- [ ] Type check passed.
- [ ] Format and lint checks passed.
- [ ] Tests passed.
- [ ] Build passed.
- [ ] Database migrations validated against the selected database.
- [ ] Security checks completed as applicable.
- [ ] Performance claims backed by measurement.
- [ ] Deployment configuration checked.
- [ ] Report states what was checked and what was not.

## Skill maintenance checklist

- [ ] `skills/tsir/SKILL.md` lists every active subskill.
- [ ] Every listed subskill folder and `SKILL.md` exists.
- [ ] Every referenced document exists.
- [ ] No removed skill is referenced.
- [ ] No conflicting technology rules remain.
- [ ] No unsupported backend, frontend, or mobile framework is recommended.
- [ ] Shared rules live in `reference/` instead of being repeated.
