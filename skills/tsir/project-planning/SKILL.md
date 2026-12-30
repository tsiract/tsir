# Project Planning

## When to use

Use this skill for new projects, existing project work, and task planning.

## Tasks

- Break work into small, reviewable tasks.
- Identify dependencies, risks, and non-goals.
- Define acceptance criteria for each task.
- Prefer the smallest plan that covers the real need.
- Get agreement before large implementation.
- Use a checkpoint file when the project uses one. Keep it current with phase, completed work, active work, decisions, known problems, and next steps.

## New project deliverables

Choose what the project needs, and establish these standards:

- `README.md` with purpose, setup, development, and deployment.
- Architecture documentation and short decision records.
- `.env.example` with required variable names and safe placeholders.
- `.dev.vars.example` when Cloudflare Workers secrets are used.
- `.gitignore` covering `.env`, `.env.local`, `.dev.vars`, and build output.
- Versioned database migrations from the start.
- Testing infrastructure.
- `Makefile`.
- Dependency and build configuration with strict typing.
- Clear source organization.
- Development and deployment instructions.
- A checkpoint file when appropriate.

Document only what exists.

## Project Makefile standards

Every project created with TSIR must have a `Makefile` with these commands:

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

Keep startup and shutdown simple and reproducible. These commands must work for both frontend and backend.

## Existing projects

- Respect existing conventions where they are sound.
- Do not rewrite a working project without an approved reason. See `migration-and-rewriting`.
- Correct documentation so it matches the actual implementation.

## Checkpoint format

Keep it short:

- Current phase.
- Completed work.
- Active work.
- Decisions made.
- Known problems and risks.
- Next steps.
