# TSIR Architecture and Technology Standards

This is the master architecture document for TSIR. It defines the supported project categories, the default technologies, when alternatives are allowed, and the boundaries that agents must keep.

TSIR is an agentic engineering skill system. It is not a framework, runtime, SDK, hosted platform, or conventional project generator. The standards in this document are strong defaults, not a rigid framework. A project may select an alternative when its technical requirements justify it. Record every significant selection in an architecture decision record (ADR) in that project.

- Document owner: TSIR maintainer
- Review date: 2026-12-30
- Version: Phase 6 standards. Candidate release `1.1.0-rc.1`.
- Authoritative skill entry point: `skills/tsir/SKILL.md`

## 1. Default technology matrix

| Project category | Default | Alternatives allowed | Decision record |
| --- | --- | --- | --- |
| Systems development | Rust | Other languages with documented technical justification | `docs/adr/0001-rust-first-systems.md` |
| Networking | Go | Rust, or other languages with documented justification | `docs/adr/0002-go-vs-rust-networking.md` |
| Desktop applications | Tauri 2 | Electron or another framework with documented requirement | `docs/adr/0003-tauri-2-desktop.md` |
| Desktop frontend | Svelte 5 | As required by the selected desktop framework | `docs/adr/0003-tauri-2-desktop.md` |
| Game development | Godot | Bevy, Unity, Unreal Engine, Defold, other current engines | `docs/adr/0004-godot-default-game-engine.md` |
| Microcontrollers and embedded | C | C++, Rust, or other language justified by hardware and SDK | `docs/adr/0005-c-first-embedded.md` |
| Web frontend | Svelte 5, TypeScript strict, SSG, client islands, View Transition API | Vue or React when the user chooses them or a requirement justifies them | Existing frontend standards |
| Web backend | Rust with Tokio | Cloudflare Workers + Hono, Bun, Zig, or Go with a documented reason | Existing backend standards |
| Databases | SQLite for new projects; PostgreSQL when required | Both are supported; keep an adapter boundary | Existing database standards |
| Mobile | Mobile-first PWA, native Swift, native Kotlin | None of the cross-platform frameworks outside scope | Existing mobile standards |
| Hosting | Cloudflare-first where it fits | Self-hosted Rust or container when requirements justify it | Existing hosting standards |

A project must include only the technologies it actually needs. Do not install or scaffold multiple frameworks just to preserve theoretical flexibility. Do not add a category's default to a project from another category. For example, do not add Tauri to a website or a game, and do not add a Go service to a Rust project without a clear boundary and reason.

## 2. Common rules for every category

- Classify the project category first.
- Understand the product before choosing implementation details.
- Ask the user when a choice changes architecture, runtime, toolchain, deployment, or cost.
- Do not ask unnecessary questions when an established default fits and the user has already approved it.
- Declare all selected technologies in the project README, architecture document, or ADR.
- Keep one purpose per module. Keep hardware, platform, engine, and operating-system code behind explicit boundaries.
- Use strict typing where the language supports it. Use explicit error handling.
- Avoid unnecessary dependencies, abstractions, background processes, and runtime overhead.
- Every project has a `Makefile`. It needs `make dev`, `make kill`, and `make check` when those concepts apply. For firmware or standalone games, use meaningful equivalents for build, run or export, test, flash or inspect, and cleanup. Do not create fake targets.
- Test real behavior. Do not claim platform or hardware validation that did not happen.
- Record decisions with context, decision, alternatives, and consequences. See `docs/adr/README.md`.

## 3. Web and mobile (existing TSIR scope)

### Frontend

Default stack:

- Svelte 5.
- TypeScript strict mode.
- Static Site Generation (SSG) by default.
- Client islands for interactive application components.
- Progressive enhancement.
- View Transition API for navigation and transitions.
- Mobile-first responsive layouts, minimal JavaScript, accessibility, and SEO.

Vue and React are supported alternatives. Use them when the user chooses one or when a specific requirement justifies it, and record the choice and reason in the project ADR. Keep the same TypeScript strict mode, accessibility, progressive enhancement, mobile-first design, and minimal-JavaScript expectations. Do not add other frontend frameworks such as Angular, Next.js, Flutter, or React Native.

### Web backend

Default: **Rust with Tokio**.

- Stable Rust, explicit interfaces, bounded concurrency, predictable resource use, minimal dependencies.
- Choose the deployment target from actual requirements.

Selectable alternatives, with the reason recorded in the project ADR:

1. **Cloudflare Workers + Hono**: TypeScript, Bun development tooling, Wrangler local development and deployment, Workers runtime in production. Use for conventional request-driven APIs and edge workloads.
2. **Bun**: TypeScript server with Bun runtime. Use when the team wants a small TypeScript server and accepts the Bun runtime and deployment trade-offs.
3. **Zig**: compiled systems language with explicit memory control. Use when low resource use or a small binary matters and the team can maintain Zig.
4. **Go**: compiled language with a small runtime and strong standard-library networking. Use when its concurrency model and deployment footprint fit better.

Do not introduce unsupported frameworks such as Express, NestJS, Django, Flask, FastAPI, Spring Boot, Ruby on Rails, or Python for a new web backend without a documented architecture revision. Do not add multiple web backends to one project without a clear boundary and measurable reason. Do not assume Rust is better only because it is compiled; choose from the workload and team needs.

### Databases

- SQLite and PostgreSQL only.
- New projects start with SQLite behind an explicit adapter or port boundary and use versioned migrations from day one.
- Existing projects keep their existing database and tooling during discovery. Do not replace it automatically.
- Plan SQLite-to-PostgreSQL migration with backup, validation, and rollback.

### Mobile

- Mobile-first PWA on the selected web frontend, with Svelte 5 by default.
- Native Swift for iOS and native Kotlin for Android when native hardware, background execution, deep platform integration, or store distribution requires it.
- Do not introduce cross-platform mobile frameworks outside the supported scope.

### Hosting

Cloudflare-first for new web deployments where it fits: Workers, Workers Static Assets, D1, R2, KV. Prefer Workers and Static Assets over Cloudflare Pages by default; verify the current recommended approach. Verify current pricing and limits before promising free hosting. Use `infrastructure-self-hosting` for justified self-hosted or container deployments.

## 4. Systems development: Rust first

Rust is the default and preferred language for systems development:

- Core systems and application engines.
- CLI applications and developer tools.
- Background workers and system services.
- High-performance processing.
- Storage engines and database systems.
- Resource-efficient applications.
- Native integrations and low-level functionality.
- Memory-safe systems programming.

Requirements:

- Use stable Rust unless a documented technical requirement justifies otherwise.
- Prefer Tokio for asynchronous systems when it fits the workload and resource limits.
- Use strict types and explicit error handling. Do not unwrap or ignore errors on request or input paths.
- Prefer modular, independently testable components.
- Avoid unnecessary dependencies, trait hierarchies, and runtime abstractions.
- Avoid introducing Go only because it is convenient when Rust is already suitable.
- Consider binary size, memory use, CPU use, startup time, and deployment requirements.
- Keep I/O, domain logic, and platform integration separate. Bound queues and concurrency. Handle shutdown and cancellation cleanly.

Rust is a default, not an absolute restriction. Another language is allowed when a documented technical requirement makes it more appropriate. Record the reason in the project ADR.

## 5. Networking development: Go or Rust

Go is the default for networking-oriented services and infrastructure:

- Network servers and services.
- API gateways and reverse proxies.
- Network orchestration.
- Distributed communication services.
- Connection management.
- Protocol implementations.
- Lightweight infrastructure services.

Rust is a fully supported alternative. Every new networking project must make an explicit technology decision:

- Go: default networking choice.
- Rust: supported alternative; choose when it fits better.
- Other languages: allowed only with a documented justification.

Rules:

- Do not force Go into a project that already benefits from Rust.
- Do not introduce Go and Rust together without a clear architectural boundary and a measurable reason.
- Do not force the Go default when the project is already a Rust codebase and a separate Go service adds operational cost without a measured gain.
- Evaluate CPU use, memory use, concurrency needs, latency and throughput, deployment footprint, development and maintenance complexity, existing ecosystem and dependencies, and cross-compilation and deployment targets.
- Record the selected language and the main trade-off in the project ADR.

See `docs/adr/0002-go-vs-rust-networking.md` and skills `go-networking` and `rust-networking`.

## 6. Desktop applications: Tauri 2 default

Tauri 2 is the official default desktop application framework. Recommended stack:

- Backend and native integration: Rust.
- User interface: Svelte 5.
- Styling: Tailwind CSS where appropriate.
- Communication: typed Tauri commands and events.
- Packaging: native platform-specific bundles.

Supported desktop platforms: Windows, macOS, and Linux. Support level for a project must be declared and tested on each claimed platform.

Architecture requirements:

- Use Rust for native system integration, filesystem operations, background tasks, application services, OS-specific functionality, and security-sensitive operations.
- Use Svelte 5 for interface, components, layouts, UI state, and user interaction.
- Keep business logic outside UI components.
- Use typed and validated IPC contracts. Keep frontend and backend types synchronized.
- Apply least-privilege permissions through Tauri capabilities.
- Never expose unrestricted filesystem or shell access to the frontend.
- Avoid unnecessary plugins and native dependencies. Isolate platform-specific behavior behind adapters.
- Avoid unnecessary WebView communication and expensive serialization.
- Test all supported platforms; do not assume identical behavior.

Do not make Electron the default. Electron may be selected only when a project has a documented requirement that Tauri cannot reasonably satisfy. Desktop applications stay separate from ordinary web applications. Do not force Tauri into a website project.

See `docs/adr/0003-tauri-2-desktop.md` and skill `tauri-desktop`.

## 7. Multi-platform game development: Godot default, explicit user selection

Godot is the official default recommendation for new game projects. It is open-source with a permissive license, has a mature visual editor, supports 2D and 3D, offers cross-platform development and export, gives independent developers a practical workflow, does not require Rust as the primary game language, and balances features, usability, and resource use.

Godot is a default, not a mandatory choice. Before initializing a new game project, the agent MUST ask the user which engine they want to use. At minimum consider:

1. Godot: default recommendation.
2. Bevy: Rust-native game development.
3. Unity: mature ecosystem and broad commercial game development.
4. Unreal Engine: advanced 3D development and high-fidelity rendering.
5. Defold: lightweight option, particularly for 2D games.
6. Other relevant, actively maintained engines found during current research.

Do not limit the choices to a permanent fixed list. Research the current game engine landscape when starting a new game project. Identify newer or increasingly relevant engines that may fit the requested game.

The agent must:

1. Understand the game type and core loop.
2. Identify target platforms and hardware constraints.
3. Determine whether the game is 2D, 3D, or a specialized category.
4. Research currently relevant engines.
5. Compare the most appropriate candidates with the criteria in `docs/game-engine-comparison.md`.
6. Recommend Godot by default when no special requirement suggests otherwise.
7. Ask the user to confirm Godot or select an alternative.
8. Record the selected engine and reason in the project architecture documentation.

Do not silently select an engine. Do not ask again after the user has selected an engine for that project. Engine selection is project-specific: a user may choose Godot for one game and Bevy, Unity, Unreal, Defold, or another engine for a different game.

Engine evaluation must separate:

- Runtime RAM and CPU consumption.
- Editor RAM and CPU consumption.
- Build and compilation requirements.
- Exported application size.
- Actual development experience.
- Hardware requirements.
- Platform-specific limitations.
- Licensing and distribution restrictions.

Do not confuse a small exported binary with low runtime RAM use. Do not rely only on vendor claims. Use reproducible benchmarks where possible. If comparable benchmarks are missing, state the missing measurements; do not invent figures.

Game architecture boundaries:

- Do not automatically introduce Tauri into games.
- Do not automatically introduce Bevy into ordinary desktop applications.
- Do not force Rust into engines that use another primary language.
- Do not force Godot into projects that need another engine's specific capabilities.
- Keep game architecture independent from general-purpose systems architecture.
- Do not build custom renderers, physics engines, ECS implementations, or networking layers when the selected engine provides suitable functionality.

See `docs/adr/0004-godot-default-game-engine.md` and the engine skills listed in `docs/agent-skills.md`.

## 8. Microcontrollers and embedded systems: C first

C is the default and preferred language for microcontroller and embedded systems development:

- Microcontroller firmware, bare-metal development, bootloaders, and hardware initialization.
- Hardware drivers, peripheral interfaces, GPIO, and interrupts.
- Sensor and actuator integrations, low-level device communication.
- RTOS-based firmware.
- Resource-constrained embedded applications.

Language selection:

- C: default embedded and microcontroller language.
- C++: selectable when its abstractions and ecosystem give a meaningful advantage.
- Rust: selectable when the target hardware and toolchain support it and memory safety or maintainability justifies it.
- Other languages: allowed when justified by the hardware, SDK, and project requirements.

Do not force Rust into a project when the vendor SDK and ecosystem are primarily C. Do not force C when the target platform has a better-supported language or environment.

Before selecting a language, framework, or SDK, identify the microcontroller or processor model, architecture and instruction set, RAM and flash, clock speed and power constraints, supported toolchain, vendor SDK, peripheral requirements, communication protocols, RTOS or bare-metal needs, debugging and flashing capability, and target hardware availability. Do not assume all MCU families share the same toolchain, SDK, boot flow, or peripheral support.

Embedded engineering rules:

- Prefer the official vendor SDK when it gives the most reliable hardware support.
- Use the appropriate cross-compilation toolchain.
- Keep hardware-specific code isolated from application logic. Use a hardware abstraction layer only where it gives real portability.
- Use explicit memory management and bounded allocation. Avoid unnecessary heap allocation in constrained environments.
- Handle interrupts and concurrency safely. Use `volatile` and atomics appropriately.
- Do not block in interrupt handlers.
- Provide explicit error handling and recovery behavior. Include watchdog and fault-handling strategies where appropriate.
- Account for flash wear, power loss, and persistent storage limits.
- Test on actual hardware, not only simulators. Do not claim hardware validation without testing the target device.

Embedded projects must document target board and MCU, compiler and toolchain versions, SDK and framework versions, flash and RAM use, firmware image size, flashing and debugging instructions, and hardware test requirements. Provide reproducible commands to build firmware, run host-side tests, run hardware or simulator tests, flash the target, and inspect memory and image size.

Do not apply desktop or web architecture to firmware. Do not introduce Tokio or a general-purpose async runtime without confirming target support and resource suitability. Do not assume an operating system or dynamic allocation exists.

See `docs/adr/0005-c-first-embedded.md`, `docs/embedded-development.md`, and skills `embedded-c-development` and `embedded-platform-selection`.

## 9. Project technology declaration

Every new project must declare its technology choices in its README or `ARCHITECTURE.md`, and record significant decisions in an ADR. Include:

- Project category.
- Systems or backend language.
- Networking language, if applicable.
- Frontend framework, if applicable.
- Desktop framework, if applicable.
- Game engine, if applicable.
- Embedded language and SDK, if applicable.
- Target platforms or hardware.
- Resource constraints.
- Reason for selecting each technology.

Ask the user when a decision materially changes architecture, runtime, toolchain, or deployment. Always ask for game engine selection before game initialization. Always establish target hardware before final embedded toolchain selection. Do not ask redundant questions when a default fits and the user already approved it.

## 10. Cross-platform validation

- Test each claimed platform. Declare unverified platforms as unverified.
- Use native build and test commands in each platform's environment when practical.
- For games, test exported builds on each target platform and check runtime memory, frame behavior, input, and packaging.
- For desktop, test windows, file access, IPC permissions, updates, and packaging on each supported OS.
- For embedded, run host tests and on-target hardware tests. A simulator is not proof of hardware behavior.
- For networking and systems services, test resource use under load, graceful shutdown, concurrency bounds, and deployment packaging.
- Keep platform-specific code isolated and keep CI or local check instructions in the project `Makefile`.

## 11. Authoritative references

Use official documentation as the primary reference. Record version and access date in project ADRs when evaluating a specific technology.

- Svelte 5: https://svelte.dev/docs
- Tauri 2: https://v2.tauri.app/
- Rust: https://doc.rust-lang.org/
- Tokio: https://tokio.rs/
- Go: https://go.dev/doc/
- Godot: https://docs.godotengine.org/
- Bevy: https://bevyengine.org/learn/
- Unity: https://docs.unity3d.com/
- Unreal Engine: https://dev.epicgames.com/documentation/unreal-engine
- Defold: https://defold.com/manuals/
- Embedded C and vendor SDKs: use the official vendor SDK and compiler documentation for the selected MCU family. Examples include ESP-IDF, STM32Cube, Raspberry Pi Pico SDK, Microchip/AVR toolchains, ARM CMSIS/GCC, and RISC-V toolchains. Verify the current supported version for the exact board.

Technology APIs, pricing, licensing, and engine capabilities change. Verify current official sources before making a project decision.
