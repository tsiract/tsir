# Project Planning

## When to use

Use this skill for new or existing projects.

## Initial project requirements

Every new project should include:

- README.md.
- Architecture documentation.
- Environment configuration example.
- Database migration infrastructure.
- Testing infrastructure.
- Makefile.
- .gitignore.
- Dependency and build configuration.
- Clear module organization.

Required Makefile commands:

- make dev
- make kill
- make check

## make dev

Start the complete local development environment. It must run make kill first to avoid port conflicts and stale processes.

## make kill

Reliably stop processes and services started by the development environment.

## make check

Run deterministic quality gates: type checking, linting, formatting verification, tests, build verification, and database migration validation where applicable.

## Tasks

Create actionable, prioritized, traceable tasks. Use a checkpoint file when the project uses one. Keep it updated with current phase, completed work, active work, decisions, known problems, and next steps.
