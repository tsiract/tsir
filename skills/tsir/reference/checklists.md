# Shared Checklists

Use only the checklist that matches the current work.

## Product discovery checklist

- [ ] Project category is clear: web, mobile, systems, networking, desktop, game, embedded, or a justified combination.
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
- [ ] Web frontend choice is clear: Svelte 5 default or user-selected Vue or React.
- [ ] Web backend was selected from Rust (default), Cloudflare Workers + Hono, Bun, Zig, or Go with a reason, where applicable.
- [ ] Database strategy is decided: SQLite first, existing database kept, or migration planned, where applicable.
- [ ] Networking language decision is explicit: Go default or Rust alternative, recorded in an ADR.
- [ ] Desktop app is separate from a website; Tauri 2 default or a documented alternative is selected.
- [ ] Game project: current engines were researched and the user explicitly selected the engine before initialization.
- [ ] Embedded project: target board, MCU, architecture, memory, peripherals, power, debug/flash method, SDK, and toolchain are known.
- [ ] Resource constraints and target platforms or hardware are clear.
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

- [ ] `README.md` with purpose, category, setup, development, tests, build/export/flash, and limitations.
- [ ] Architecture documentation and decision records, including technology declaration.
- [ ] `.env.example` and `.dev.vars.example` where applicable.
- [ ] `.gitignore` covering `.env`, `.env.local`, `.dev.vars`, build output, local data, firmware images, engine caches, and dependencies.
- [ ] Versioned database migrations where applicable.
- [ ] Testing infrastructure for the selected language and platform.
- [ ] `Makefile` with meaningful `make dev`, `make kill`, `make check` and category targets.
- [ ] Dependency and build configuration with strict typing where supported.
- [ ] Clear source organization with domain logic separate from platform, UI, hardware, or engine glue.
- [ ] Development and deployment, export, or flashing instructions.
- [ ] Checkpoint file when the project uses one.

## Project Makefile checklist

- [ ] `make dev` runs `make kill` first, then starts the full local environment or the meaningful category development workflow.
- [ ] `make kill` stops only processes and ports or resources owned by this project.
- [ ] `make check` runs type check where applicable, format check, lint, tests, build, migration validation, export checks, or size checks where applicable.
- [ ] Commands work for every selected component.
- [ ] Repeated `make dev` does not leave stale processes or port conflicts.
- [ ] No fake targets that only echo success. Category equivalents are documented.
- [ ] Embedded projects have real build, test, flash, size, and clean targets where applicable.
- [ ] Game projects have real run, export, test, and clean targets where supported by the engine.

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

- [ ] Type check passed where applicable.
- [ ] Format and lint checks passed.
- [ ] Tests passed.
- [ ] Build, packet/export, or firmware size check passed.
- [ ] Database migrations validated against the selected database.
- [ ] Security checks completed as applicable.
- [ ] Performance and resource claims backed by measurement.
- [ ] Claimed platforms, packaged desktop OS targets, exported game builds, or hardware targets tested and reported.
- [ ] Deployment or flashing configuration checked.
- [ ] Report states what was checked, what failed, and what was not checked.

## Skill maintenance checklist

- [ ] `skills/tsir/SKILL.md` lists every active subskill.
- [ ] Every listed subskill folder and `SKILL.md` exists and has `## When to use`.
- [ ] Every referenced document exists.
- [ ] No removed skill is referenced.
- [ ] No conflicting technology rules remain between skills, docs, and ADRs.
- [ ] No unsupported web backend, frontend, or mobile framework is recommended. Supported web frontends are Svelte 5, Vue, and React; supported web backends are Rust, Cloudflare Workers + Hono, Bun, Zig, and Go.
- [ ] Game skills stay engine-specific; embedded skills stay hardware-aware.
- [ ] Shared rules live in `reference/` or `docs/architecture.md` instead of being repeated.
- [ ] `make test` and `make check-docs` pass.
