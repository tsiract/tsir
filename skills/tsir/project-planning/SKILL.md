# Project Planning

## When to use

Use this skill for new projects of any category, existing project work, and task planning.

## Tasks

- Break work into small, reviewable tasks.
- Identify dependencies, risks, and non-goals.
- Define acceptance criteria for each task.
- Prefer the smallest plan that covers the real need.
- Get agreement before large implementation.
- Use a checkpoint file when the project uses one. Keep it current with phase, completed work, active work, decisions, known problems, and next steps.

## New project deliverables

Choose what the project needs, and establish these standards:

- `README.md` with purpose, category, architecture, setup, development, tests, build or export or flash, and known limitations.
- Technology declaration and architecture decision record (ADR) for significant choices. See `docs/architecture.md`, `docs/technology-selection.md`, and `docs/adr/README.md`.
- `.env.example` with required variable names and safe placeholders when configuration is needed.
- `.dev.vars.example` when Cloudflare Workers secrets are used.
- `.gitignore` covering `.env`, `.env.local`, `.dev.vars`, build output, local data, firmware images, engine caches, and dependencies.
- Versioned database migrations from the start for data-backed projects.
- Testing infrastructure for the selected language and platform.
- `Makefile` with meaningful `dev`, `kill`, and `check` targets. Do not create fake targets.
- Dependency and build configuration with strict typing where supported.
- Clear source organization with domain logic separate from platform, UI, hardware, or engine glue.
- Development and deployment instructions.
- A checkpoint file when appropriate.

Document only what exists. Do not install frameworks the project does not need.

## Technology selection

- Classify the project first. Use `docs/architecture.md` for defaults and `docs/technology-selection.md` for alternatives.
- Systems: Rust default.
- Networking: explicit Go default or Rust alternative in an ADR.
- Desktop: Tauri 2 default with Rust and Svelte 5; Electron needs a documented requirement.
- Games: the agent MUST research current engines and ask the user to confirm Godot or select another engine before initialization. Record the selected engine in an ADR.
- Embedded: establish target board, MCU, SDK, and toolchain before final language selection. C is the default; C++, Rust, and others remain selectable with reasons.
- Web and mobile keep their existing fixed TSIR boundaries.

## Project Makefile standards

Every project created with TSIR must have a `Makefile` with these commands when the concepts apply. Use meaningful category equivalents instead of fake targets.

### make dev

Start the complete local development environment. It must run `make kill` first to avoid stale processes and port conflicts. Start frontend and backend together. Bind development servers to localhost.

### make kill

Reliably stop processes and ports started by this project's development environment. Track project-owned process IDs and ports. Never kill unrelated system processes or applications.

### make check

Run the relevant quality gates:

- Type checking.
- Formatting verification.
- Linting.
- Tests.
- Build verification.
- Database migration validation where applicable.
- Other project-specific validation.

Keep startup and shutdown simple and reproducible. These commands must work for every selected component.

## Category-specific targets

- Systems and networking: `check` runs format, lint, tests, and build; add `build-release` or package targets. Local services bind to localhost.
- Desktop: `dev` starts the Tauri development workflow after `kill`; `check` runs frontend type check and tests, Rust format/lint/tests, and build checks; add packaging targets per OS.
- Games: `dev` runs `kill` then opens the editor or launches the debug build; `check` runs engine validation, tests, and a build or export check; add `export`, `run`, and `clean`.
- Embedded: `check` builds with warnings, runs host tests, checks size, and runs simulation if available; add `build`, `flash`, `size`, `clean`, and meaningful `dev`/`kill` for the debug workflow.
- Do not create targets that only echo success. Report missing tools or SDKs clearly.

## Existing projects

- Respect existing conventions where they are sound.
- Do not rewrite a working project without an approved reason. See `migration-and-rewriting`.
- Correct documentation so it matches the actual implementation.

## Checkpoint format

Keep it short and accurate:

- Current phase.
- Completed work with verification evidence.
- Active work.
- Decisions made.
- Known problems, blockers, and untested platforms or hardware.
- Next steps.
