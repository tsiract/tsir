# Infrastructure: Self-Hosting

## When to use

Use this skill when deploying a backend to a server or container instead of Cloudflare. This is most common for Rust backends or when a product needs a persistent process or local database file.

## Principles

- Prefer simple deployments: a native process or one small container, with a small number of well-understood services.
- Avoid Kubernetes, service meshes, message brokers, and heavyweight observability unless genuinely needed.
- Design for inexpensive hardware.
- Keep operational complexity low.
- Provide backup and restoration procedures.
- Provide health checks and graceful shutdown.

## Container guidelines

- One application image with modular internal components.
- Separate containers only for real operational or isolation needs.
- Multi-stage builds when useful.
- Minimal base images.
- Run as a non-root user.
- Declare filesystem needs and persistent volumes explicitly.
- Handle config through environment variables.
- Predictable startup and graceful shutdown.
- Reproducible builds.
- Keep image size small.

## Non-container deployment

- Run a single service under a process manager with restart and logging.
- Keep the database file or database service on backed-up storage.
- Restrict network exposure. Terminate TLS at a reverse proxy or the platform.
- Track processes and ports owned by the project in the project Makefile.

## Secrets and configuration

- Keep secrets in server environment files or a secret manager, never in the repository.
- Provide example files with placeholders.
- Use least-privilege credentials for deployment.
