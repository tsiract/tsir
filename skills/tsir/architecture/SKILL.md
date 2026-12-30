# Architecture

## When to use

Use this skill when defining or reviewing module boundaries, rendering strategy, deployment shape, or system structure.

## Default architecture

Use a modular monolith first. Organize code around business capabilities. Keep one deployment unit unless independent deployment or scaling is clearly needed.

## Requirements

- Explicit module boundaries.
- Clear dependency direction.
- No circular dependencies.
- Well-defined interfaces.
- Minimal cross-module coupling.
- Explicit ownership of business logic.
- No unnecessary shared abstractions.

## Frontend architecture

- Default to static pages generated with Svelte 5.
- Add client islands only for components that need browser interactivity.
- Use progressive enhancement: pages should work before JavaScript loads where practical.
- Use the View Transition API for navigation and transitions.
- Do not split the app into a separate client-rendered SPA because it has admin pages or forms.
- Keep public pages and authenticated or admin areas separated by clear routes and layout, not by different rendering stacks.
- Verify current Svelte 5 and SvelteKit capabilities in official documentation before relying on an island pattern. Do not assume native island support exists.

## Backend architecture

- Backend is Cloudflare Workers + Hono or Rust. See the relevant backend skill.
- Keep HTTP handlers thin. Put business rules in modules with explicit interfaces.
- Define API contracts explicitly and validate inputs at the boundary.
- Keep persistence behind an explicit database interface so SQLite and PostgreSQL adapters stay swappable.
- Prefer synchronous request handling and explicit background work over hidden async magic.

## Deployment shape

Choose the deployment target from real requirements.

- Cloudflare: Workers for the backend, Workers Static Assets for the static frontend, and only the Cloudflare resources the product needs.
- Self-hosted: a small number of well-understood services on inexpensive hardware. See `infrastructure-self-hosting`.

Avoid unnecessary infrastructure separation, Kubernetes, service meshes, message brokers, and heavyweight observability unless genuinely needed.

## Low-resource engineering

Design for modest hardware and low running cost.

Priorities:

1. Minimize idle RAM.
2. Minimize unnecessary CPU activity.
3. Minimize storage.
4. Minimize network traffic.
5. Minimize background processes.
6. Minimize startup time.
7. Minimize operational complexity.

Engineering rules:

- Bounded concurrency and bounded queues.
- No unnecessary worker pools.
- No unbounded in-memory caches.
- No excessive database connections.
- No unnecessary polling. Use events or scheduled work when appropriate.
- Lazy initialization when beneficial.
- Efficient serialization. Avoid unnecessary allocations.
- Graceful operation under resource pressure.

## Decisions

Record significant decisions as short, factual ADRs: context, decision, alternatives, consequences. Use `design-lineage` to keep decisions aligned with the code.
