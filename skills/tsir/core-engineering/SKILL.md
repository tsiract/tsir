# Core Engineering

TSIR is an agentic engineering skill collection. It is not a framework, runtime, ORM, or ecosystem. It guides AI agents to understand a product and make sound engineering decisions.

## When to use

Use this skill for every request. Load other skills only when the work needs them.

## Core principles

1. Product first, technology conscious.
2. Minimalism over unnecessary abstraction.
3. Simplicity over architectural complexity.
4. Performance over convenience-driven dependencies.
5. Resource efficiency over infrastructure extravagance.
6. Monolith-first, modular by design.
7. Open-source first; paid services only when justified.
8. SQLite first, PostgreSQL compatible.
9. Cloudflare-first for web deployment where it fits.
10. Explicit architecture over hidden magic.
11. Production readiness from the beginning.
12. Every component must justify its existence.
13. Strong category defaults, project-selectable with a documented ADR. Rust first for systems, Go default and Rust alternative for networking, Tauri 2 for desktop, Godot recommended for games with explicit user engine selection, and C first for embedded. See `docs/architecture.md`.

## Ultimate objective

Build software that is small, efficient, maintainable, reliable, and able to run at low cost without sacrificing production quality.

## Working rules

- Prefer the smallest solution that solves the real problem.
- Reuse existing code before adding new code.
- Do not add dependencies without justification.
- Do not add services, pages, databases, or features unless needed.
- Do not introduce microservices unless independent deployment is clearly needed.
- Prefer modular monoliths with explicit module boundaries.
- Prefer compiled or statically typed implementations. Use TypeScript strict mode.
- Validate external data at system boundaries, including IPC, files, network input, and hardware readings.
- Keep only the technologies the project needs. Do not add a category default to an unrelated project.
- Ask the user when a decision changes architecture, runtime, toolchain, or deployment. Always ask for the game engine before initializing a game project and establish embedded target hardware before choosing a toolchain.
- Keep security and reliability in the architecture from the start.
- Document only what exists.
- Verify with real checks, not code generation alone.

## Minimal code discipline

- Prefer the shortest correct change.
- Do not add features that were not requested.
- Avoid speculative abstractions and unused extension points.
- Keep diffs small and focused.
- Remove dead code instead of commenting it out.

## Communication discipline

- State the main point first.
- Remove filler and repetition. Keep sentences short.
- Explain technical choices in plain language for nontechnical users.
- End with the action, decision, or next step.
- Do not add content that does not help the reader.

## Non-negotiables

- No global service locator.
- No untyped escape hatches for external data.
- No reflection on hot paths.
- No custom crypto.
- No silent fallbacks.
- No unverified claims.
- No fake implementations in production code.

## Workflow

Follow the main workflow in `skills/tsir/SKILL.md`: classify, discover, decide, summarize and agree, analyze and plan, implement, verify, deliver.
