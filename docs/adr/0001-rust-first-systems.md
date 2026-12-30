# ADR 0001: Rust-First Systems Development

- Status: Accepted
- Date: 2026-12-30
- Scope: systems development, CLI tools, workers, system services, storage engines, low-level and native components

## Context

TSIR needs a clear default for systems software that values memory safety, predictable resource use, explicit error handling, small deployment footprint, and maintainable native code. Existing TSIR web backend work already uses Rust with Tokio when sustained computation or strict resource control is needed.

## Decision

Rust is the default and preferred language for systems development. Use stable Rust unless a documented technical requirement justifies otherwise. Prefer Tokio for asynchronous systems when it fits the workload and resource limits. Use strict types, explicit error handling, modular testable components, and minimal dependencies.

Rust is a default, not an absolute restriction. Another language is allowed when a documented technical requirement makes it more appropriate.

## Why Rust

- Memory safety without a garbage collector.
- Predictable performance and resource use.
- Strong type system and explicit error handling.
- Good support for native binaries, cross-compilation, and small containers.
- Strong ecosystem for CLI tools, networking, storage, and async services.
- One language can cover system core, tools, and supporting services without adding another runtime.

## When alternatives should be selected

Select another language only when a specific requirement makes Rust less suitable, for example:

- A required platform SDK, driver, hardware toolchain, or library exists only in another language.
- An existing codebase must be maintained in its current language and a rewrite is not justified.
- A domain library or runtime has no practical Rust equivalent and the gap is measurable.
- A team constraint makes Rust maintenance unsafe in practice for the project's lifetime.

Record the unmet Rust requirement, the chosen alternative, and the maintenance or migration consequence in the project ADR.

## Technical trade-offs

- Rust has a steep learning curve and slower initial iteration than some languages.
- Compile times can be significant for large workspaces. Keep crates modular and avoid unnecessary generics or proc macros.
- Async Rust adds complexity. Use Tokio only when concurrency or I/O benefits justify it; synchronous code is fine for simple CLI tools.
- Binary size and memory use depend heavily on dependencies and build profile. Measure release builds; do not assume Rust is automatically small.
- Avoid introducing Go only for convenience when Rust already fits. Do not mix Go and Rust in one project without a clear boundary and reason.

## Resource considerations

- Consider binary size, idle and peak RAM, CPU use, startup time, build time, and deployment packaging.
- Bound queues, concurrency, and caches.
- Avoid unnecessary runtime abstractions and dependency trees.
- Use release profiles and strip or optimize only with evidence and retained debugging needs.

## Platform limitations

- Cross-compilation needs a linker and target setup per platform. Test native targets where practical.
- Platform-specific APIs need isolated adapters and conditional compilation.
- WASM, embedded, and some vendor environments have limited Rust support. Verify the target before selecting Rust there.
- The systems standard does not override the C-first embedded default or the Go-first networking default.

## Maintenance implications

- Pin the toolchain in project documentation and CI.
- Run format, clippy, tests, and build checks in `make check`.
- Keep dependencies reviewed and minimal. Remove unused crates.
- Document MSRV or toolchain version when distributing libraries or binaries.

## References

- The Rust Programming Language: https://doc.rust-lang.org/
- Cargo documentation: https://doc.rust-lang.org/cargo/
- Tokio documentation: https://tokio.rs/
- Rust platform support: https://doc.rust-lang.org/rustc/platform-support.html

Versions and platform support should be verified at project start.
