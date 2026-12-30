# Rust Systems Development

## When to use

Use this skill for systems software, CLI tools, developer tools, background workers, system services, storage engines, low-level or native integrations, and other Rust-first projects. Use `backend-rust` for an ordinary web backend; use this skill for general systems development. Read `docs/adr/0001-rust-first-systems.md` and `docs/architecture.md` in the TSIR repository for the full decision record.

## Rules

- Rust is the default systems language. Use stable Rust unless a documented technical requirement justifies another channel.
- Another language is allowed when a real requirement requires it, such as an SDK, existing codebase, hardware toolchain, or library that Rust cannot reasonably match. Record the reason in the project ADR.
- Use strict types and explicit error handling. Do not unwrap, panic, or ignore errors on input, request, network, or filesystem paths.
- Prefer concrete modules and explicit interfaces over trait hierarchies, generics, macros, and runtime abstractions that add no measured value.
- Do not introduce Go just for convenience when Rust already fits. Do not mix Go and Rust without a clear boundary and reason.
- Prefer Tokio for asynchronous systems when concurrency or I/O benefits justify it. Synchronous code is fine for simple CLI tools and CPU-only jobs.
- Keep dependencies minimal and reviewed. Check maintenance, license, unsafe code, and transitive weight before adding a crate.
- Avoid unnecessary allocations, cloning, copying, string conversions, and serialization on hot paths.
- Bound queues, tasks, thread pools, channels, and caches. Avoid unbounded background work and unbounded memory growth.
- Use structured cancellation, graceful shutdown, and explicit timeouts.
- Keep unsafe limited, documented, and covered by tests. Do not use unsafe to hide a design problem.
- Use `#![forbid(unsafe_code)]` where practical for pure logic crates.
- Keep native and OS-specific code behind adapters and conditional compilation where practical.

## Project structure

- One clear workspace or crate boundary. Split crates only for real reuse, compile-time isolation, or platform boundaries.
- Keep domain logic independent of I/O, CLI parsing, config, and OS APIs.
- Separate `main` startup and wiring from testable library logic.
- Put integration tests under `tests/`, unit tests near modules where useful.
- Keep configuration explicit and documented. Do not hide required settings behind defaults.

## Resource optimization

- Consider binary size, idle and peak RAM, CPU use, startup time, build time, and deployment packaging.
- Build with release settings and measure. Do not assume Rust is automatically small or fast.
- Use bounded channels and backpressure. Avoid spawning a task per item without a limit.
- Avoid blocking the async runtime with CPU-heavy or synchronous I/O work; use a bounded blocking pool or separate worker only when measured.
- Remove unused dependencies and features. Avoid enabling broad crate features by default.
- Measure before optimizing and record the measurement.

## Testing and checks

- Unit tests for pure logic, parsing, errors, and state transitions.
- Integration tests for I/O, storage, protocols, and failure paths.
- Failure tests: malformed input, timeouts, cancellation, shutdown under load, resource limits.
- Run `cargo fmt --check`, `cargo clippy` with warnings treated seriously, `cargo test`, and a release build in `make check`.
- Test on each claimed target platform. State unverified targets.

## Platform considerations

- Cross-compilation needs a linker and target toolchain for each platform. Verify targets before promising support.
- macOS, Windows, and Linux differ in filesystem, signals, permissions, and service management. Isolate those differences.
- WebAssembly, embedded, and vendor-specific environments have limits. Verify target support before choosing Rust there.
- The Rust systems default does not override the C-first embedded default or the Go-default networking choice.

## Build and deployment

- Pin toolchain version and document MSRV when distributing libraries.
- Provide `make dev`, `make kill`, and `make check`. For a service, `make dev` starts local dependencies after `make kill` and binds to localhost.
- Provide a release build and packaging target where relevant.
- Use `infrastructure-self-hosting` for server or container deployment.
- Provide health checks, logs, and graceful shutdown for long-running services.

## Common mistakes

- Adding Tokio, a web framework, or many crates by default for a small CLI.
- Unwrapping errors on external input.
- Spawning unbounded tasks or cloning large data to avoid ownership design.
- Adding trait objects or generic layers with one implementation.
- Treating small binary size as proof of low runtime memory use.
- Introducing Go for one helper service inside an existing Rust system without a boundary or measurement.

## Official references

- Rust: https://doc.rust-lang.org/
- Cargo: https://doc.rust-lang.org/cargo/
- Tokio: https://tokio.rs/
- Clippy: https://doc.rust-lang.org/clippy/
- Platform support: https://doc.rust-lang.org/rustc/platform-support.html

Verify versions and target support at project start.
