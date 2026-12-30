# ADR 0002: Go Default for Networking; Rust as Supported Alternative

- Status: Accepted
- Date: 2026-12-30
- Scope: network servers and services, API gateways, reverse proxies, network orchestration, distributed communication, connection management, protocol implementations, lightweight infrastructure services

## Context

Networking projects need efficient concurrency, predictable deployment, protocol support, and reasonable development speed. TSIR supports both Go and Rust and needs an explicit, project-level choice instead of an implicit stack.

## Decision

Go is the preferred default for networking-oriented services and infrastructure. Rust is a fully supported alternative. Other languages are permitted only with a documented justification. Every new networking project must record an explicit Go or Rust decision in its ADR.

Go is the default networking choice. Rust is fully supported. A project may choose Rust when it fits better. Do not force Go into an existing Rust project that already meets its requirements.

## Why Go is the default

- Simple concurrency model for network services.
- Fast builds and straightforward deployment binaries.
- Mature standard library for HTTP, TLS, and networking.
- Broad protocol and cloud-native ecosystem.
- Lower learning curve for maintainers.
- Good cross-compilation for common server targets.

## Why Rust remains a supported alternative

- Strong memory and thread safety with predictable resource use.
- Fits projects already in Rust or with strict CPU, latency, or footprint requirements.
- Good for low-level protocol work, proxies, and systems components where Rust is already present.
- One language across a Rust systems codebase can reduce maintenance cost.

## Selection criteria

Evaluate and record:

- CPU consumption.
- Memory consumption.
- Concurrency requirements.
- Latency and throughput.
- Deployment footprint.
- Development and maintenance complexity.
- Existing ecosystem and dependencies.
- Cross-compilation and deployment targets.

Measure the actual workload when possible. Do not claim Go or Rust is faster, smaller, or cheaper without workload-specific evidence.

## When alternatives should be selected

- Choose Go when the project is new, the team values simple maintenance and fast delivery, the workload fits Go's concurrency and GC model, and no strict latency or memory constraint rules it out.
- Choose Rust when the project already uses Rust, when memory or latency requirements and existing libraries favor it, when the team has Rust expertise, or when a measured constraint makes Go unsuitable.
- Choose another language only when a technical requirement (existing ecosystem, platform SDK, interoperability, or team constraint) is documented.
- Do not introduce Go and Rust together without a clear architectural boundary and a measurable reason.

## Technical trade-offs

- Go has a garbage collector and can use more memory or show GC pauses for some workloads. Tune only with evidence.
- Rust has a steeper learning curve, longer compile times, and more complexity in async and generic code.
- Go's simplicity can hide allocation costs; Rust's control can hide runtime complexity. Measure both.
- Go binaries are generally easy to cross-compile; CGO or native dependencies change that. Rust cross-compilation needs target toolchains and linkers.

## Resource considerations

- Measure idle and loaded RAM, CPU use, throughput, latency, startup time, and binary or container size.
- Bound goroutines/tasks, connection pools, buffers, and queues.
- Avoid unnecessary proxies or sidecars.
- Consider deployment footprint and container image size.

## Platform limitations

- Verify target OS and CPU architecture support.
- Check protocol library maturity for the exact protocol, TLS requirements, and kernel features needed.
- Check whether native libraries or CGO are required; they complicate cross-compilation and static deployment.
- This ADR does not make Go a web backend option for ordinary TSIR web applications; the existing web backend boundary remains Cloudflare Workers + Hono or Rust.

## Maintenance implications

- Pin the Go or Rust toolchain version in project documentation.
- Keep dependencies minimal and reviewed.
- Add tests for protocol behavior, connection lifecycle, graceful shutdown, and resource limits.
- Document the ADR decision so future agents do not switch languages without a new decision.

## References

- Go documentation: https://go.dev/doc/
- Go standard library: https://pkg.go.dev/std
- Rust documentation: https://doc.rust-lang.org/
- Tokio documentation: https://tokio.rs/
- Go cross-compilation: https://go.dev/doc/install/source#environment
- Rust platform support: https://doc.rust-lang.org/rustc/platform-support.html

Verify current versions and platform support at project start.
