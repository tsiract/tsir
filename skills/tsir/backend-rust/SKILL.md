# Backend: Rust

## When to use

Use this skill for the default web backend: Rust with Tokio. It fits sustained computation, intensive processing, strict resource control, and ordinary request-driven web APIs when the team can maintain Rust. For general systems software, CLI tools, workers, storage engines, or native Rust, use `rust-systems`; for networking services selecting Rust, use `rust-networking`. For supported alternatives, use `backend-cloudflare-workers` or `backend-web-alternatives`.

## Stack

- Stable Rust.
- Tokio for asynchronous execution.
- Explicitly typed interfaces.
- Bounded concurrency.
- Predictable resource consumption.
- Minimal dependencies.
- Deployment target chosen from actual requirements.

Verify any framework or library before use. Do not add a web framework, database library, or serialization library without a clear need.

## Principles

- Avoid unnecessary runtime allocations.
- Avoid excessive cloning and copying.
- Use bounded concurrency and bounded queues.
- Use structured cancellation and graceful shutdown.
- Avoid unbounded background tasks.
- Prefer predictable memory usage.
- Minimize idle resource consumption.
- Implement explicit error handling. Do not unwrap or ignore errors on request paths.
- Avoid unnecessary abstractions and trait hierarchies.

## Organization

Organize Rust services as a modular monolith unless independent deployment or scaling is genuinely necessary. Do not introduce microservices simply because a project has multiple modules.

- Keep HTTP handlers thin.
- Put business rules in modules with explicit interfaces.
- Keep persistence behind an explicit database interface that works with SQLite or PostgreSQL.
- Validate input at boundaries with explicit types.

## API contracts

- Define request and response types explicitly.
- Validate inputs and return clear error responses.
- Keep contracts shared with the selected web frontend (Svelte 5 by default, or Vue or React) and native mobile apps where practical.
- Keep compatibility in mind during migrations. See `migration-and-rewriting`.

## Deployment

Choose the deployment target from requirements. For self-hosted servers or containers, use `infrastructure-self-hosting`.

- Provide health checks and graceful shutdown.
- Keep the binary and container small.
- Document required environment variables and secrets handling.
- Configure backups for persistent data.
