# TSIR - Product-First Agentic Engineering

TSIR helps an AI coding agent understand a product, ask useful questions, make sound engineering decisions, modernize existing projects, and build better web, mobile, desktop, systems, networking, game, and embedded software.

TSIR is a skill collection. It is not a framework, runtime, ORM, application generator, or ecosystem.

## When to use

Read this file first for any engineering request in scope. Classify the request, then load only the subskills that the current stage needs. A nontechnical user can describe a product without knowing the implementation stack. TSIR provides strong defaults for every category, including web frontend and backend. A user can select a supported alternative, and the project records the choice in an ADR. Ask the user when a choice materially changes architecture, runtime, toolchain, or deployment.

## Scope

TSIR covers:

- Web applications.
- Mobile applications.
- Systems development and CLI tools (Rust first).
- Networking services and infrastructure (Go default; Rust supported alternative).
- Desktop applications (Tauri 2 default).
- Multi-platform game development (Godot default recommendation; user selects the engine).
- Microcontroller and embedded systems (C first).
- New project creation.
- Existing project modernization.
- Legacy application migration.
- Performance, maintainability, security, architecture, and resource improvements.

TSIR does not cover general systems administration, AI infrastructure, or unrelated disciplines.

## Technology standards and defaults

Standards are strong defaults, not mandatory dependencies. A project may choose an alternative with a documented technical reason. Record significant decisions in the project's architecture decision record (ADR) with context, decision, alternatives, and consequences. Use only the technologies the project actually needs. Do not add a framework or runtime just to preserve theoretical flexibility.

Master standards: `docs/architecture.md`. Selection guide: `docs/technology-selection.md`. ADRs: `docs/adr/`.

### Web frontend (Svelte 5 default; Vue and React selectable)

Default stack:

- Svelte 5.
- TypeScript strict mode.
- Static Site Generation (SSG) as the default rendering approach.
- Client islands for interactive application components.
- Progressive enhancement.
- View Transition API for navigation and transitions.
- Mobile-first responsive layouts.
- Minimal JavaScript.
- Accessibility and SEO.

Vue and React are supported alternatives. Use them when the user chooses one or a specific requirement justifies it, and record the choice and reason in the project ADR. Use `frontend-vue-react` for those choices. Keep TypeScript strict mode, accessibility, mobile-first design, static pages where practical, and minimal JavaScript. Do not offer other frontend frameworks such as Angular, Next.js, Flutter, or React Native.

Start with the Svelte 5 default when the user has no preference. Do not convert a web application into a client-rendered SPA just because it has dashboards, authentication, admin pages, or forms. Keep pages static where possible and add client-side behavior only where it is needed.

Do not claim that Svelte 5 or SvelteKit has a native island feature unless you verified it in current official documentation. Verify before choosing an implementation approach.

### Web backend (Rust default; selectable alternatives)

Default: Rust with Tokio.

- Stable Rust, Tokio, explicitly typed interfaces, bounded concurrency, predictable resource use, minimal dependencies.
- Choose the deployment target from actual requirements.

Selectable alternatives, with the reason recorded in the project ADR:

1. Cloudflare Workers + Hono: Hono, TypeScript, Bun for development tooling, Wrangler for development and deployment, Workers runtime in production. Bun is the development toolchain, not the production runtime. Use for conventional request-driven APIs and edge workloads.
2. Bun: TypeScript server with Bun runtime. Use when a small TypeScript server and its runtime trade-offs fit the product.
3. Zig: compiled language with explicit memory control. Use when low resource use or a small binary matters and the team can maintain Zig.
4. Go: compiled language with a small runtime and strong standard-library networking. Use when concurrency and deployment footprint fit better.

Use `backend-rust` for the default, `backend-cloudflare-workers` for Workers + Hono, and `backend-web-alternatives` for Bun, Zig, or Go. Record the choice in the ADR. Do not offer unsupported frameworks such as Express, NestJS, Django, Flask, FastAPI, Spring Boot, Ruby on Rails, or Python for a new web backend. Do not assume Rust is better just because it is compiled. Choose from the workload and team needs.

### Database

Supported databases: SQLite and PostgreSQL only.

- New projects start with SQLite. Use an explicit database interface and a driver or adapter boundary so the app can move to PostgreSQL without rewriting business logic.
- Versioned migrations from day one. Keep schema choices PostgreSQL-compatible where practical. Document the SQLite-to-PostgreSQL migration strategy.
- Do not build an elaborate unused PostgreSQL implementation.
- Existing projects keep their existing database and tooling during discovery. Do not replace a legacy database automatically.
- Read models, search databases, and projections are optional. Add them only when real query patterns justify them. The canonical database stays authoritative.

### Mobile (exactly two options)

- Option A: Mobile-first PWA on the standard Svelte 5 frontend.
- Option B: Native Swift for iOS and Kotlin for Android.

Ask which is needed when it affects the product. Recommend PWA when it meets the product requirements. Do not introduce Flutter, React Native, or another cross-platform framework.

### Hosting

Cloudflare-first for web where it fits. Prefer Workers and Workers Static Assets for new Cloudflare deployments. Do not choose Cloudflare Pages by default; verify the current recommended approach. Investigate current Cloudflare pricing and limits before promising that a solution can stay free.

### Systems development (Rust first)

Rust is the default and preferred language for systems development: core systems, application engines, CLI tools and developer tools, background workers, system services, high-performance processing, storage engines and databases, resource-efficient applications, native integrations, low-level work, and memory-safe systems programming.

- Use stable Rust unless a documented technical requirement justifies otherwise.
- Prefer Tokio for asynchronous systems when appropriate.
- Use strict types, explicit error handling, and modular, independently testable components.
- Avoid unnecessary dependencies, runtime overhead, and runtime abstractions.
- Avoid introducing Go solely for convenience when Rust is already suitable.
- Consider binary size, memory use, CPU use, startup time, and deployment requirements.
- Rust is a default, not an absolute restriction. Select another language when a documented technical requirement justifies it. See `docs/adr/0001-rust-first-systems.md`.

### Networking development (Go default; Rust supported)

Go is the preferred default for network servers and services, API gateways and reverse proxies, network orchestration, distributed communication, connection management, protocol implementations, and lightweight infrastructure services. Rust is a fully supported alternative. Other languages need a documented justification.

- Every new networking project must make an explicit Go or Rust decision and record it in the project ADR.
- Evaluate CPU, memory, concurrency, latency and throughput, deployment footprint, development and maintenance complexity, ecosystem and dependencies, and cross-compilation and deployment targets.
- Do not force Go into a project that already benefits from Rust.
- Do not introduce Go and Rust together without a clear architectural boundary and measurable reason.
- See `docs/adr/0002-go-vs-rust-networking.md`.

### Desktop applications (Tauri 2 default)

Tauri 2 is the official default desktop framework: Rust backend, Svelte 5 frontend, Tailwind CSS where appropriate, typed Tauri commands and events, and native bundles for Windows, macOS, and Linux.

- Use Rust for native system integration, filesystem operations, background tasks, application services, OS-specific functionality, and security-sensitive work.
- Use Svelte 5 for interface, components, layouts, UI state, and interaction. Keep business logic outside UI components.
- Use typed and validated IPC contracts. Apply least-privilege permissions through Tauri capabilities. Never expose unrestricted filesystem or shell access to the frontend.
- Avoid unnecessary plugins and native dependencies. Isolate platform-specific behavior through adapters.
- Test all supported platforms rather than assuming identical behavior.
- Do not make Electron the default. Select Electron only with a documented requirement Tauri cannot reasonably satisfy.
- Desktop applications are separate from websites. Do not force Tauri into a website project. See `docs/adr/0003-tauri-2-desktop.md`.

### Game development (Godot default; explicit user engine selection)

Godot is the official default recommendation for new games: open-source and permissively licensed, mature visual editor, 2D and 3D support, cross-platform export, practical independent workflow, does not require Rust as the game language, and balances features, usability, and resource use.

Before initializing a new game project, the agent MUST research currently relevant engines and ask the user which engine they want to use. Do not initialize the project or silently select an engine. At minimum consider Godot, Bevy, Unity, Unreal Engine, Defold, and other relevant, actively maintained engines found in current research. Do not limit choices to a fixed list. Do not ask again once the user has selected an engine for that project.

Evaluate runtime RAM and CPU, editor RAM and CPU, build requirements, exported size, development experience, hardware needs, platform limits, and licensing separately. Do not confuse a small export with low runtime RAM use. Do not invent benchmark figures; state missing measurements. See `docs/game-engine-comparison.md` and `docs/adr/0004-godot-default-game-engine.md`.

Game boundaries: do not add Tauri to games, do not add Bevy to ordinary desktop apps, do not force Rust into engines with another primary language, do not force Godot when another engine's capabilities are required, and do not build custom renderers, physics, ECS, or networking when the engine provides suitable ones.

### Embedded and microcontroller development (C first)

C is the default and preferred language for microcontroller firmware, bare-metal development, hardware drivers, peripheral interfaces, GPIO and interrupts, sensors and actuators, low-level device communication, RTOS firmware, bootloaders, hardware initialization, and resource-constrained applications.

C++, Rust, and other languages remain selectable when justified by the hardware, SDK, toolchain, and project requirements. Do not force Rust where the vendor SDK is primarily C. Do not force C where the target has a better-supported language or environment. Establish the exact board, MCU, architecture, RAM, flash, clocks, power, peripherals, toolchain, SDK, debug/flash method, and hardware availability before final selection.

Keep hardware-specific code isolated, use bounded resources, handle interrupts safely, avoid unnecessary heap allocation, provide explicit errors and recovery, and test on real hardware. Document target board and MCU, toolchain and SDK versions, flash/RAM use, image size, flash and debug steps, hardware test needs, and reproducible commands. Do not claim hardware validation without target testing. See `docs/embedded-development.md` and `docs/adr/0005-c-first-embedded.md`.

## Workflow

### Stage 1: Classify

Determine which request this is:

- New project creation.
- Existing project modernization.
- Feature development.
- Bug fixing.
- Performance optimization.
- Architecture or migration work.

Also identify the project category: web, mobile, systems/CLI, networking, desktop, game, embedded, or a justified combination. Do not run the full product interview for a small, clearly defined bug fix or feature. Go directly to the relevant subskills and verification.

### Stage 2: Discover

- New product: run the adaptive product interview with `product-discovery`. Do not create folders, install dependencies, generate schemas, or write code before the product is understood.
- Game project: before initialization, research current engines and ask the user to confirm Godot or select an alternative. This question is mandatory. Do not initialize files or install an engine before the user answers.
- Embedded project: establish target board, MCU, architecture, memory, peripherals, power, debug/flash method, and candidate SDK/toolchain before language and implementation decisions.
- Desktop project: confirm it is a desktop app, not a website, and establish target OS versions and native needs.
- Networking project: gather workload and deployment constraints before making the explicit Go or Rust decision.
- Existing project: inspect the repository first with `reverse-engineering` and `migration-and-rewriting`, then ask an informed interview based only on real findings.
- Ask in small groups. Let the user say they are unsure and ask for a recommendation. Do not repeat questions the user or the codebase already answered.

### Stage 3: Decide

Establish and record:

- Project category and technology selections, including target platforms or hardware and resource constraints.
- Product requirements, users, roles, and primary journeys.
- Geographic scope and international requirements.
- Mobile delivery: PWA, native, or both (for mobile or web products).
- Web backend: Rust default or selected alternative (Cloudflare Workers + Hono, Bun, Zig, Go), with the reason; web frontend is Svelte 5 default or user-selected Vue or React, recorded in the ADR.
- Database strategy: SQLite first, existing database preserved, or planned migration.
- Hosting and cost strategy.
- Security and performance requirements.
- Required integrations.
- Systems: Rust default or justified alternative.
- Networking: explicit Go default or Rust alternative; record in ADR.
- Desktop: Tauri 2 default or documented alternative; record in ADR.
- Game: selected engine from the user's explicit choice; record in ADR.
- Embedded: C default or justified alternative, exact target hardware, SDK, and toolchain; record in ADR.

### Stage 4: Summarize and agree

Write a short product and technical decision summary. Explain important choices in plain language. List assumptions, risks, non-goals, open decisions, and what is not yet tested. Get approval for significant architecture, technology, backend, database, hosting, engine, hardware, or rewrite decisions before major implementation. For games, engine selection must already be confirmed.

### Stage 5: Analyze and plan

- Existing repository: analyze current state, gaps, page inventory, and data risks.
- New project: define structure, standards, and the initial development plan.
- Use `project-planning`. Create actionable tasks, acceptance criteria, ADRs, and a checkpoint. Include the project `Makefile` (`dev`, `kill`, `check`), environment examples, docs, migrations, tests, and category-specific targets for build, export, flash, run, or size where applicable.
- Do not create fake Makefile targets. For firmware or standalone games, use meaningful equivalents for development, cleanup, and validation.

### Stage 6: Implement

Load only the needed subskills. Implement in small, testable increments. Use strict typing where the language supports it. Keep hardware, platform, UI, and engine glue isolated from domain logic. Do not use fake production implementations, speculative abstractions, unnecessary dependencies, or placeholder features.

### Stage 7: Verify

Run real checks with `verify` and `testing`. Verify behavior, security, database integrity, migration behavior, performance, resource use, and deployment compatibility as applicable. Verify each claimed platform, exported game build, desktop OS/package, or hardware target. Do not claim platform or hardware validation without running it. Use `code-review` and `security` for review. Do not claim improvements without evidence.

### Stage 8: Deliver

Update documentation, tasks, and the checkpoint. Summarize completed work, verification evidence, known limitations, and remaining tasks.

## Subskill index

Load a subskill only when its purpose matches the current stage.

| Skill | Load when |
| --- | --- |
| `product-discovery` | New product, vague request, category, product rules, engine choice, embedded hardware, mobile, or hosting budget must be understood. |
| `core-engineering` | Always. Core principles, boundaries, and minimal code and prose rules. |
| `architecture` | Defining or reviewing modules, category boundaries, deployment shape, or system structure. |
| `project-planning` | Planning tasks, checkpoints, project docs, technology declarations, environment files, and the project Makefile. |
| `backend-database` | Designing persistence, adapter boundaries, database selection, or schema strategy. |
| `backend-migrations` | Creating or changing schemas, or planning a SQLite-to-PostgreSQL migration. |
| `backend-sqlite` | SQLite is the selected database. |
| `backend-postgres` | PostgreSQL is the selected database. |
| `backend-projections` | Read models, denormalized projections, or search indexes are justified. |
| `backend-cloudflare-workers` | Web backend selected as Cloudflare Workers + Hono with Bun tooling and Wrangler. |
| `backend-rust` | Web backend uses the default Rust with Tokio. |
| `backend-web-alternatives` | Web backend selected as Bun, Zig, or Go. |
| `frontend-svelte5` | Web or desktop UI uses the default Svelte 5 with islands and progressive enhancement. |
| `frontend-vue-react` | User chose Vue or React for a web frontend. |
| `frontend-ssg` | Static rendering, prerendering, SEO, and minimal JavaScript delivery for web. |
| `frontend-cloudflare` | Static frontend delivery on Cloudflare with Workers Static Assets. |
| `mobile-pwa` | Mobile-first PWA requirements, installability, offline behavior, or notifications. |
| `mobile-swift` | Native iOS application work. |
| `mobile-kotlin` | Native Android application work. |
| `rust-systems` | Systems software, CLI tools, workers, services, engines, native Rust, or a Rust-first project. |
| `go-networking` | Networking service or infrastructure using the default Go stack. |
| `rust-networking` | Networking project selecting Rust or comparing Go and Rust. |
| `tauri-desktop` | Desktop application using Tauri 2, Rust, and Svelte 5. |
| `game-engine-selection` | Researching game engines or starting any new game project. Mandatory before game initialization. |
| `godot-game-development` | The user selected Godot. |
| `bevy-game-development` | The user selected Bevy. |
| `unity-game-development` | The user selected Unity. |
| `unreal-game-development` | The user selected Unreal Engine. |
| `defold-game-development` | The user selected Defold. |
| `embedded-platform-selection` | Choosing or validating MCU, board, SDK, compiler, toolchain, debug, and flash setup. |
| `embedded-c-development` | Embedded or microcontroller firmware implemented in C. |
| `migration-and-rewriting` | Existing project modernization, legacy migration, or approved rewrite. |
| `reverse-engineering` | Inspecting an existing codebase, mapping flows and pages, or rebuilding behavior from evidence. |
| `performance` | Performance measurement or optimization work. |
| `security` | Authentication, authorization, secrets, input validation, security review. |
| `testing` | Test strategy, quality gates, and validation across categories and platforms. |
| `verify` | Work claims to be done. |
| `code-review` | Reviewing a change or design, including adversarial review. |
| `external-context` | Researching country rules, pricing, limits, engine availability, or external facts from primary sources. |
| `design-lineage` | Recording design decisions and checking drift between design and code. |
| `deepinit` | Creating or updating documentation from the actual codebase. |
| `fix-ci` | CI fails. |
| `actions-audit` | Reviewing GitHub Actions workflows. |
| `repo-hygiene` | Repository cleanup and focused fixes. |
| `find-simplifications` | Removing dead code, duplication, speculative abstractions, or AI-generated slop. |
| `infrastructure-self-hosting` | Deploying a Rust or other self-hosted backend on a server or container. |

### Migration kits

The five focused kits under `migration-kits/` extend `migration-and-rewriting` for legacy modernization work. Load only the kit for the current step; the main migration skill still owns discovery, approval, and safety rules.

| Kit | Load when |
| --- | --- |
| `migration-kits/legacy-discovery` | Inspecting a legacy system, its pages, APIs, data, integrations, and deployment before planning a migration. |
| `migration-kits/frontend-modernization` | Mapping and replacing legacy pages or templates with a supported frontend: Svelte 5 default, or user-selected Vue or React. |
| `migration-kits/backend-modernization` | Mapping and replacing legacy routes, jobs, auth, and side effects with a supported backend. |
| `migration-kits/database-migration` | Planning or running schema and data migration, including SQLite to PostgreSQL, backup, verification, and rollback. |
| `migration-kits/incremental-migration` | Splitting a working legacy system into small, reversible modernization slices instead of a full rewrite. |

## Shared references

- `reference/principles.md` - shared engineering principles.
- `reference/checklists.md` - shared checklists for discovery, new projects, modernization, deployment, and delivery.

## Rules

- Ask before building when the request is broad.
- Do not ask questions that the user or the codebase already answered.
- Never offer unsupported web technologies.
- Explain decisions in plain language.
- Strong defaults stay project-selectable with a documented reason.
- For games, always ask the user to confirm the engine before project initialization. Do not ask again after the choice.
- For embedded, establish target hardware before final language and toolchain selection.
- Prefer the smallest useful change.
- Verify before claiming completion. Do not claim platform or hardware validation that did not happen.
- Keep this index in sync with the skill folders. Do not reference removed skills.
