# Shared Principles

Reusable principles for every TSIR skill.

## Product first, technology conscious

- Understand the product before choosing how to build it.
- Ask questions that change the design. Skip questions already answered.
- Explain technical decisions in plain language.
- The user does not need to choose the frontend stack.
- Never offer unsupported technologies.

## Supported technology

- Frontend: Svelte 5, TypeScript strict mode, SSG by default, client islands where needed, progressive enhancement, View Transition API, mobile-first responsive layouts, minimal JavaScript, accessibility, SEO.
- Backend: Cloudflare Workers + Hono (Bun tooling, Wrangler) or Rust (Tokio). No other backend.
- Database: SQLite and PostgreSQL. New projects start with SQLite behind an explicit interface.
- Mobile: mobile-first PWA, or native Swift and Kotlin. No cross-platform framework.
- Hosting: Cloudflare-first. Verify current pricing and limits before promising free hosting.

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
