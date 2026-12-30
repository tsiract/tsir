# Rust Networking

## When to use

Use this skill when a networking project selects Rust as its language or when comparing Go and Rust before making the networking technology decision. Read `go-networking` for the Go default. Full decision record: `docs/adr/0002-go-vs-rust-networking.md` and `docs/architecture.md`.

## Selection rules

- Go is the default networking choice. Rust is a fully supported alternative.
- Choose Rust when it fits better: an existing Rust codebase, strict memory or latency requirements, low-level protocol work, measured resource constraints, or a Rust ecosystem dependency that would otherwise add another runtime.
- Choose Go when the project is new and simple maintenance, fast iteration, and the Go ecosystem fit the workload.
- Do not force Go into a Rust project. Do not run Go and Rust together without a clear architectural boundary and measurable reason.
- Other languages need a documented technical justification.
- Record the decision in the project ADR with CPU, memory, concurrency, latency, throughput, footprint, maintenance, ecosystem, and cross-compilation trade-offs.

## Rules

- Use stable Rust unless a documented requirement justifies otherwise.
- Prefer Tokio for async network services when it fits. Do not add async runtime complexity to a small blocking tool.
- Use strict types and explicit error handling. Do not unwrap or ignore errors on request, socket, or input paths.
- Bound connections, tasks, channels, buffers, and queues. Add backpressure.
- Use timeouts for connect, read, write, and shutdown. Handle graceful shutdown and cancellation explicitly.
- Keep dependencies minimal. Verify maintenance, license, and transitive weight before adding crates.
- Avoid unnecessary copies, allocations, string conversions, and serialization on network hot paths.
- Treat all network input as untrusted. Enforce size limits and validate protocol messages.
- Use TLS through maintained libraries. Do not implement cryptography yourself.

## Project structure

- Separate protocol logic from transport, server wiring, configuration, and storage.
- Keep `main` thin and put testable service logic in modules or crates.
- Put protocol codecs and state machines in independently testable units.
- Keep configuration explicit and validated at startup.
- Use integration tests with real loopback sockets or test servers.

## Resource optimization

- Measure idle and loaded RAM, CPU, latency, throughput, startup time, and binary or container size.
- Use bounded channels and worker pools. Avoid spawning a task per message without limits.
- Do not hold locks across await points. Avoid blocking the async runtime with synchronous I/O or CPU-heavy work.
- Prefer streaming or buffered I/O over loading whole payloads when protocol limits allow.
- Remove unused dependencies and disable unneeded crate features.
- Profile before optimizing and record the result.

## Testing and checks

- Unit tests for framing, parsing, validation, and state transitions.
- Integration tests for connection lifecycle, timeouts, partial reads, disconnects, and graceful shutdown.
- Load or benchmark tests for claimed throughput, latency, and resource use.
- Failure tests: malformed frames, oversized input, slow peers, cancellation, and resource limits.
- Run `cargo fmt --check`, `cargo clippy`, `cargo test`, and a release build in `make check`.
- Test on each claimed deployment target or container environment.

## Platform considerations

- Cross-compilation needs target toolchains and linkers. Verify support before promising deployment.
- OS socket behavior, signals, and service management differ. Isolate platform-specific code.
- Static linking and container base images affect footprint. Measure actual image and binary size.
- Verify TLS and OS requirements for the target environment.

## Build and deployment

- Pin the Rust toolchain and document any target-specific build steps.
- Provide `make dev`, `make kill`, and `make check`. Local development binds to localhost.
- Provide release and container build targets where relevant.
- Use `infrastructure-self-hosting` for server or container deployment.
- Provide health checks, structured logs, metrics where needed, graceful shutdown, and backups for persistent state.

## Common mistakes

- Selecting Rust only because it is perceived as faster, without a measurement or concrete requirement.
- Adding Go and Rust together without a boundary or reason.
- Spawning an unbounded task per connection or message.
- Blocking the async runtime or holding locks across await points.
- Ignoring backpressure, timeouts, and shutdown behavior.
- Treating Rust networking as permission to use Rust as a third ordinary web backend outside the existing web boundary.

## Official references

- Rust: https://doc.rust-lang.org/
- Tokio: https://tokio.rs/
- Tokio tutorial: https://tokio.rs/tokio/tutorial
- Rust platform support: https://doc.rust-lang.org/rustc/platform-support.html

Verify current versions and target support at project start.
