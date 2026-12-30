# Development and Testing Standards

These standards apply to every TSIR project: web, mobile, systems, networking, desktop, games, and embedded. Category skills add specific rules and platforms; they must not contradict this document.

## Engineering rules

- Understand the product and constraints first.
- Classify the project category and record technology choices.
- Use strict typing where the language supports it. For TypeScript, strict mode is required. For Rust and Go, use explicit types and handle errors. For C, use explicit integer widths, prototypes, and compiler warnings.
- Validate external input at system boundaries. Treat files, network data, IPC data, hardware readings, and user input as untrusted until validated.
- Prefer simple modules with explicit interfaces.
- Keep dependencies minimal and justified. Do not add a framework for a small need.
- No fake production implementations, mocks in production paths, or silent fallbacks.
- No unnecessary abstractions, speculative extension points, or dead code.
- Keep secrets out of the repository and logs. Provide example environment files with safe placeholders.
- Preserve working implementations unless a real defect or approved migration requires change.
- Document only what exists and what was actually verified.

## Project structure expectations

- Keep one clear project root with a README, architecture documentation or ADR, and a `Makefile`.
- Separate domain logic from platform, framework, UI, hardware, or engine glue.
- Keep generated files, build output, dependencies, databases, firmware images, and logs out of version control.
- Keep test layout predictable and describe how to run it.
- Keep configuration explicit. Do not hide required settings in implicit defaults.

## Makefile standards

Every project has a `Makefile` with at least `make dev`, `make kill`, and `make check` when the concepts apply.

- `make dev` runs `make kill` first, then starts the development workflow. Development servers bind to localhost.
- `make kill` stops only processes and ports owned by the project. Track process IDs or use a reliable process-owned stop rule. Never kill unrelated processes.
- `make check` runs the relevant real quality gates: type checks, formatting, lint, tests, build, migration validation, export checks, size checks, or hardware host tests where applicable.
- Repeated `make dev` must not leave stale processes or port conflicts.
- For standalone games with no dev server, `make dev` can run `make kill` and then open the editor or launch the local debug build. `make kill` stops owned editor/game processes. `make check` runs engine validation, tests, and a build/export check.
- For firmware with no dev server, `make dev` can build, flash, and start the declared debug flow; `make kill` stops owned debug or simulator processes and releases owned resources; `make check` builds with warnings treated seriously, runs host tests, checks size, and runs simulation where supported.
- Provide meaningful build, test, flash, export, run, size, or clean targets when the category needs them. Do not create fake targets that only echo success.

## Testing standards

- Unit tests for pure logic, parsing, validation, and state transitions.
- Integration tests for persistence, APIs, IPC, protocol handling, and hardware abstraction boundaries.
- End-to-end checks for critical user flows where the platform supports them.
- Real database tests where database behavior matters. Do not replace database behavior with mocks in integration checks.
- Test API, IPC, and frontend/backend contracts at their boundary.
- Mocks are acceptable only in isolated unit tests and must be clearly labeled as test doubles.
- Keep tests deterministic and fast where practical. Do not weaken assertions to make checks pass.
- Include resource tests where the category requires them: memory, binary size, concurrency limits, shutdown, startup time, frame performance, firmware size, or power-related behavior.
- Test on each claimed platform or hardware target. State what was not tested.
- Do not claim completion from generated code, a passing compile alone, or documentation.

## Resource optimization

- Measure before optimizing. Do not claim a speedup or memory saving without a measurement.
- Bound queues, buffers, thread pools, and connection counts.
- Avoid unbounded caches and background tasks.
- Avoid unnecessary allocations, copies, cloning, serialization, and polling.
- Prefer lazy initialization where it helps startup and idle cost.
- Consider startup time, idle RAM, CPU use, binary or bundle size, storage, and power for embedded devices.
- Keep dependency and runtime overhead proportional to the product need.
- For games, measure runtime memory and frame behavior separately from editor memory and export size.
- For embedded, track flash and RAM use against hard limits and avoid avoidable heap allocation.

## Cross-platform validation

- Declare supported platforms in the README or ADR.
- Use native build and packaging tools for each claimed platform.
- Keep OS-specific and hardware-specific code behind adapters.
- Test IPC permissions, file access, and shell boundaries on desktop.
- Test exported builds, not only editor play mode, for games.
- Test actual hardware for firmware behavior. Simulators cover logic only.
- Record toolchain and platform versions with validation evidence.
- If a platform or device is unavailable, state it was not tested. Do not imply support.

## Documentation and decisions

- Every significant technology choice gets a project ADR.
- The project README covers purpose, architecture, setup, development, tests, deployment or flashing, and known limitations.
- Update `TASKS.md` when a project tracks work, or use the repository task inventory when TSIR itself is being changed.
- Update `.checkpoint.md` when the project uses a checkpoint. The checkpoint records phase, completed work, active work, decisions, blockers, and next action.
- Keep documentation aligned with the code. Remove stale claims.

## Commit and review discipline

- Keep each change focused on one purpose.
- Explain why in the commit message. Follow the project's commit rules.
- Do not mix unrelated refactors with behavior changes.
- Do not commit generated build output, secrets, or local environment files.
- Report verification honestly in reviews and completion messages.
