# Core Engineering

TSIR is an agentic engineering skill. It is not a framework, runtime, ORM, or ecosystem. It guides AI agents to make sound engineering decisions.

## When to use

Use this skill for every project. Load other skills only when the project needs them.

## Core principles

1. Minimalism over unnecessary abstraction.
2. Simplicity over architectural complexity.
3. Performance over convenience-driven dependencies.
4. Resource efficiency over infrastructure extravagance.
5. Monolith-first, modular-by-design.
6. Open-source-first, paid services only when justified.
7. SQLite-first, PostgreSQL-compatible.
8. Cloudflare-first for frontend delivery.
9. Explicit architecture over hidden magic.
10. Production readiness from the beginning.
11. Zero unnecessary mental overhead.
12. Every component must justify its existence.

## Ultimate objective

Build software that is small, efficient, maintainable, reliable, and able to run on inexpensive hardware without sacrificing production quality.

## Working rules

- Prefer the smallest solution that solves the real problem.
- Do not add dependencies without justification.
- Do not add services, pages, databases, or features unless needed.
- Do not introduce microservices unless independent deployment is clearly needed.
- Prefer modular monoliths with explicit module boundaries.
- Prefer compiled, statically typed implementations.
- Validate external data at system boundaries.
- Keep security and reliability in the architecture from the start.
- Document only what exists.
- Verify with real checks, not code generation alone.

## Workflow

1. Discover: inspect repository, docs, tasks, Makefile, dependencies, tests, schemas, deployment.
2. Analyze: identify needs, problems, bottlenecks, removable dependencies, missing functionality, security, migration risks.
3. Architect: define modules, technology, database, APIs, data ownership, background work, deployment, testing.
4. Plan: create actionable tasks and checkpoint state.
5. Implement: small, testable increments.
6. Verify: run quality gates and real checks.
7. Deliver: update docs and tasks, summarize changes, tests, limitations, remaining work.

## Non-negotiables

- No global service locator.
- No untyped escape hatches for external data.
- No reflection on hot paths.
- No custom crypto.
- No silent fallbacks.
- No unverified claims.
- No fake implementations in production code.
