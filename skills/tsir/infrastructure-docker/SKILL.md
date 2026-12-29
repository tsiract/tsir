# Infrastructure: Docker

## When to use

Use this skill for containerized deployment.

## Rules

- Think of the app as a small, self-contained, production-ready image.
- Minimal runtime dependencies.
- Multi-stage builds when appropriate.
- Minimal base images.
- Non-root execution.
- Explicit filesystem requirements.
- Configurable persistent volumes.
- Health checks.
- Graceful shutdown.
- Predictable startup.
- Reproducible builds.
- Clear environment configuration.
- Prefer one application image with modular internal components.
- Separate containers only for real operational or isolation needs.
