# Backend: Rust

## When to use

Use this skill for backend and systems work.

## Primary stack

- Rust stable.
- Tokio for async execution.
- Verify any framework or library before use.
- Explicitly typed interfaces.
- Async-first architecture only when justified.
- Minimal dependency footprint.

## Principles

- Prefer compiled, statically typed implementations.
- Avoid unnecessary runtime allocations.
- Avoid excessive cloning and copying.
- Use bounded concurrency.
- Use structured cancellation and graceful shutdown.
- Avoid unbounded queues and background tasks.
- Prefer predictable memory usage.
- Minimize cold-start and idle resource consumption.
- Implement explicit error handling.
- Avoid unnecessary abstractions and trait hierarchies.

## Organization

Organize Rust services as a modular monolith unless independent deployment or scaling is genuinely necessary. Do not introduce microservices simply because a project has multiple modules.
