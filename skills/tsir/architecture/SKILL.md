# Architecture

## When to use

Use this skill when defining or reviewing module boundaries, deployment shape, or system structure.

## Default architecture

Use a modular monolith first. Organize code around business capabilities. Keep one deployment unit unless independent deployment or scaling is clearly needed.

## Requirements

- Explicit module boundaries.
- Clear dependency direction.
- No circular dependencies.
- Well-defined interfaces.
- Minimal cross-module coupling.
- Explicit ownership of business logic.
- No unnecessary shared abstractions.

## Dockerized mindset

Design the application as a small, self-contained, production-ready unit.

- Minimal runtime dependencies.
- Multi-stage builds when useful.
- Minimal base images.
- Non-root execution.
- Explicit filesystem requirements.
- Configurable persistent volumes.
- Health checks.
- Graceful shutdown.
- Predictable startup.
- Reproducible builds.
- Clear environment configuration.

Prefer one application image with modular internal components. Separate containers only for real operational or isolation needs.

## Low-resource engineering

Design for inexpensive mini PCs and modest self-hosted hardware.

Avoid assuming large RAM, many CPUs, GPUs, expensive managed databases, Kubernetes, or multiple servers.

Priorities:

1. Minimize idle RAM.
2. Minimize unnecessary CPU activity.
3. Minimize storage.
4. Minimize network traffic.
5. Minimize background processes.
6. Minimize image size.
7. Minimize startup time.
8. Minimize operational complexity.

Engineering rules:

- Bounded concurrency.
- No unnecessary worker pools.
- No unbounded in-memory caches.
- No excessive database connections.
- No unnecessary polling.
- Event-driven execution when appropriate.
- Lazy initialization when beneficial.
- Efficient serialization.
- Avoid unnecessary allocations.
- Support ARM64 and x86_64 when practical.
- Graceful operation under resource pressure.
- Avoid Kubernetes, service meshes, message brokers, and heavyweight observability unless genuinely needed.

## Decisions

Explain significant decisions with concise ADRs. Keep them short and factual.
