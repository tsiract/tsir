# Architecture

## When to use

Use this skill when defining or reviewing module boundaries, rendering strategy, deployment shape, category boundaries, or system structure for any TSIR project category.

## Default architecture

Use a modular monolith first. Organize code around business capabilities. Keep one deployment unit unless independent deployment or scaling is clearly needed.

## Project categories and default technologies

TSIR defaults are strong defaults, not rigid requirements. A project selects an alternative only with a documented technical reason in its ADR. Use only the technologies the project needs.

| Category | Default | Alternatives |
| --- | --- | --- |
| Systems | Rust | Justified alternatives |
| Networking | Go | Rust or justified alternatives |
| Desktop | Tauri 2 (Rust + Svelte 5) | Electron or justified alternatives |
| Games | Godot recommendation; user must select | Bevy, Unity, Unreal Engine, Defold, other relevant current engines |
| Embedded | C | C++, Rust, others when justified |
| Web | Frontend: Svelte 5 default. Backend: Rust default. SQLite/PostgreSQL. | Frontend: Vue or React when the user chooses. Backend: Cloudflare Workers + Hono, Bun, Zig, or Go with a reason. |
| Mobile | Mobile-first PWA, native Swift, native Kotlin | Fixed within TSIR mobile scope |

Full rules: `docs/architecture.md`, `docs/technology-selection.md`, and `docs/adr/`. Do not mix category defaults: no Tauri in websites or games, no Bevy in ordinary desktop apps.

## Systems architecture

- Rust first: stable Rust, explicit errors, strict types, modular testable components, bounded concurrency, minimal dependencies.
- Use Tokio when async I/O or concurrency justifies it; keep simple CLI tools synchronous.
- Isolate OS-specific and native code behind adapters. Keep domain logic free of I/O.

## Networking architecture

- Go is the default; Rust is a fully supported alternative. Record the explicit Go/Rust decision in an ADR with workload trade-offs.
- Do not force Go into an existing Rust project or mix Go and Rust without a clear boundary and measurable reason.
- Bound connections, queues, and concurrency. Handle timeouts, backpressure, cancellation, and graceful shutdown.

## Desktop architecture

- Default to Tauri 2: Rust for native services, filesystem, background work, OS integration, and security-sensitive operations; Svelte 5 for UI and UI state.
- Keep business logic outside UI components. Use typed, validated IPC commands and events.
- Apply least-privilege Tauri capabilities. Never expose unrestricted filesystem or shell access to the frontend.
- Isolate platform-specific behavior. Test Windows, macOS, and Linux when claimed. Electron needs a documented Tauri blocker.

## Game architecture

- Research current engines and ask the user to confirm Godot or select an alternative before initializing a game project. Record the engine in the ADR.
- Keep gameplay independent from general systems architecture. Do not add Tauri to games or Bevy to ordinary desktop apps.
- Use the engine's renderer, physics, ECS, audio, UI, and networking where suitable. Do not build custom replacements without a measured need.

## Embedded architecture

- Establish exact board, MCU, memory, peripherals, power, toolchain, SDK, and debug/flash needs before choosing the language. C is the default; C++, Rust, and others need reasons.
- Isolate board-specific code from reusable logic. Bound memory and buffers. Avoid unnecessary heap allocation.
- Handle interrupts safely; do not block in handlers. Do not assume an OS, filesystem, or async runtime exists.
- Test on real hardware; a simulator is not hardware validation.

## Requirements

- Explicit module boundaries.
- Clear dependency direction.
- No circular dependencies.
- Well-defined interfaces.
- Minimal cross-module coupling.
- Explicit ownership of business logic.
- No unnecessary shared abstractions.

## Frontend architecture

- Default to static pages generated with Svelte 5. Vue and React are selectable when the user chooses them.
- For Vue or React, keep static pages where practical, TypeScript strict mode, accessibility, and minimal client JavaScript. Record the choice in the ADR.
- Add client islands only for components that need browser interactivity.
- Use progressive enhancement: pages should work before JavaScript loads where practical.
- Use the View Transition API for navigation and transitions.
- Do not split the app into a separate client-rendered SPA because it has admin pages or forms.
- Keep public pages and authenticated or admin areas separated by clear routes and layout, not by different rendering stacks.
- Verify current Svelte 5 and SvelteKit capabilities in official documentation before relying on an island pattern. Do not assume native island support exists.

## Backend architecture

- Web backend default is Rust with Tokio. Alternatives are Cloudflare Workers + Hono, Bun, Zig, and Go, with the reason recorded in the ADR. See the relevant backend skill.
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
