# Project Creation Guidelines

Use this process for every new project and for significant new components in an existing project.

## 1. Classify the project

Identify the main category:

- Web application or web service.
- Mobile application.
- Systems application or CLI.
- Networking service or infrastructure.
- Desktop application.
- Game.
- Embedded or microcontroller firmware.
- A combination with clear boundaries between components.

Do not apply one category's default stack to another category. Record a mixed project's boundaries and reasons.

## 2. Discover requirements

Apply `product-discovery` and category skills.

- Understand users, core actions, data, business rules, and constraints.
- Identify target platforms or hardware.
- Identify resource limits: device memory, CPU, power, network, hosting budget, desktop OS versions, or game frame and hardware targets.
- Ask only questions that change the design.

Category-specific mandatory steps:

- **Web**: default frontend is Svelte 5, with Vue or React selectable if the user chooses; default backend is Rust with Tokio, with Cloudflare Workers + Hono, Bun, Zig, or Go selectable with a reason; database starts with SQLite unless existing data requires otherwise; mobile delivery is PWA, native, or both; ask whether desktop packaging is needed, but do not add Tauri to a website.
- **Desktop**: confirm this is a desktop application, not a website. Default to Tauri 2 + Rust + Svelte 5. Ask which Windows, macOS, and Linux versions are required when they affect packaging or native features.
- **Networking**: make an explicit Go or Rust decision. Go is the default; Rust is fully supported. Evaluate CPU, memory, concurrency, latency, throughput, footprint, maintenance, ecosystem, and cross-compilation. Record the decision in an ADR.
- **Game**: before project initialization, the agent MUST research currently relevant engines and ask the user to confirm Godot or choose another engine. Present candidates and trade-offs from `docs/game-engine-comparison.md`. Do not initialize the project or install an engine before the user answers. Do not ask again after the user has selected an engine for that project.
- **Embedded**: establish target hardware before choosing the final language, SDK, and toolchain. Get board/MCU, architecture, RAM, flash, clocks, power, peripherals, debug/flash method, and SDK preference. Default language is C; C++, Rust, or other languages remain selectable when justified.
- **Systems**: default to Rust. Confirm any requirement that would justify another language.

## 3. Decide and record

Write the project technology declaration in the README or architecture document:

- Project category.
- Systems or backend language.
- Networking language, if applicable.
- Frontend framework, if applicable.
- Desktop framework, if applicable.
- Game engine, if applicable.
- Embedded language and SDK, if applicable.
- Target platforms or hardware.
- Resource constraints.
- Reason for each selection.

Create ADRs for material decisions, especially game engine, language alternative to a default, networking Go/Rust choice, Electron instead of Tauri, embedded language/SDK, and hosting or data decisions that constrain the architecture.

Do not install unused frameworks. Do not add a default technology just because it exists in the matrix.

## 4. Summarize and get agreement

Present a short summary in plain language:

- Product and problem.
- Project category and selected technologies.
- Target platforms or hardware.
- Main resource constraints.
- Core architecture and boundaries.
- First-release scope and non-goals.
- Risks and open decisions, including what is not yet tested.

Get agreement on significant decisions before large implementation.

## 5. Create the project skeleton

Minimum deliverables where applicable:

- `README.md` with purpose, architecture, setup, development, tests, build/export/flash, and limitations.
- `ARCHITECTURE.md` or ADRs.
- `Makefile` with `dev`, `kill`, `check`, and category targets.
- `.gitignore` covering build output, local data, secrets, firmware images, engine caches, and dependencies.
- `.env.example` and `.dev.vars.example` when configuration or secrets are needed.
- Versioned database migrations for web or data-backed projects.
- Test infrastructure for the selected language.
- Dependency and build configuration with strict typing.
- Clear source layout with domain logic separate from platform, UI, hardware, or engine glue.

Category Makefile targets:

- Web: `make dev` starts backend and frontend on localhost after `make kill`; `make check` runs type check, format, lint, tests, build, and migration validation. Use the selected frontend and backend commands.
- Systems/CLI: `make dev` builds and runs the local binary or starts local services after `make kill`; `make kill` stops owned processes; `make check` runs format, clippy or lint, tests, and build. Add release/package targets when needed.
- Networking: similar to systems, plus load or integration checks where practical; provide a clear way to run multiple local nodes or clients if needed.
- Desktop: `make dev` runs `make kill` then starts the Tauri development workflow; `make kill` stops owned dev processes; `make check` runs frontend type check, Rust format/clippy/tests, frontend tests, and build checks. Add package targets per OS.
- Game: use the engine's real integration. `make dev` runs `make kill` then opens the editor or launches the debug build; `make check` runs engine validation, tests, and a build/export check; add export and clean targets.
- Embedded: `make check` builds with warnings enabled, runs host tests, checks size, and runs simulation if available; add `build`, `flash`, `size`, `clean`, and a meaningful `dev` and `kill` for the debug workflow.

Do not create fake targets to satisfy naming. Explain any category-specific equivalent in the README.

## 6. Implement and verify

- Follow the selected category skill and the shared engineering rules.
- Run the real checks in `make check` and any platform-specific validation.
- Test on every claimed platform or hardware target when available. Record what was not tested.
- Update tasks and checkpoint documents as work progresses.
- Do not claim completion until checks pass and remaining gaps are stated.
