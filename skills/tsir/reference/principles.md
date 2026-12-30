# Shared Principles

Reusable principles for every TSIR skill.

## Product first, technology conscious

- Understand the product before choosing how to build it.
- Ask questions that change the design. Skip questions already answered.
- Explain technical decisions in plain language.
- The user does not need to choose the frontend or backend stack. Start with the default, and allow the user to select a supported alternative.
- Never offer unsupported technologies.

## Supported technology and defaults

- Web frontend: default Svelte 5 with TypeScript strict mode, SSG by default, client islands where needed, progressive enhancement, View Transition API, mobile-first responsive layouts, minimal JavaScript, accessibility, SEO. Vue and React remain selectable when the user chooses them or a requirement justifies them.
- Web backend: default Rust (Tokio). Cloudflare Workers + Hono (Bun tooling, Wrangler), Bun, Zig, and Go remain selectable with a documented reason. No other web backend.
- Database: SQLite and PostgreSQL. New projects start with SQLite behind an explicit interface.
- Mobile: mobile-first PWA, or native Swift and Kotlin. No cross-platform framework.
- Hosting: Cloudflare-first for web. Verify current pricing and limits before promising free hosting.
- Systems: Rust first. Another language needs a documented technical requirement.
- Networking: Go default; Rust is a supported alternative. Every new networking project records an explicit Go or Rust decision.
- Desktop: Tauri 2 default with Rust, Svelte 5, typed IPC, and least-privilege capabilities. Electron needs a documented requirement Tauri cannot satisfy.
- Games: Godot is the default recommendation. Ask the user to choose an engine before initializing a game project; Bevy, Unity, Unreal Engine, Defold, and other current engines remain selectable.
- Embedded: C first. C++, Rust, and other languages remain selectable when the hardware, SDK, and toolchain justify them.
- Strong defaults are not rigid requirements. Record significant project choices in an ADR. Use only the technologies a project needs.

Full standards: `docs/architecture.md`, `docs/technology-selection.md`, and `docs/adr/`.

## Engineering

- Minimalism over unnecessary abstraction.
- Simplicity over architectural complexity.
- Performance over convenience-driven dependencies.
- Resource efficiency over infrastructure extravagance.
- Monolith-first, modular by design.
- Open source first; paid services only when justified.
- SQLite first, PostgreSQL compatible.
- Explicit architecture over hidden magic.
- Production readiness from the beginning.
- Every component must justify its existence.

## Working rules

- Prefer the smallest solution that solves the real problem.
- Reuse existing code before adding new code.
- Do not add dependencies, services, pages, databases, or features without need.
- Do not add microservices unless independent deployment is clearly needed.
- Validate external data at system boundaries.
- Keep security and reliability in the architecture from the start.
- No global service locator, untyped external data, custom crypto, silent fallbacks, or fake production implementations.
- Verify with real checks, not code generation alone.
- Document only what exists.
- State the main point first. Remove filler. Keep sentences short.

## Honesty

- Separate observed facts, inferred facts, and assumptions.
- Do not claim a framework feature, price, limit, or regulation without checking a current authoritative source.
- Report what was checked and what was not.
- Do not claim completion without verification.
