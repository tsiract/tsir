# Infrastructure: Self-Hosting

## When to use

Use this skill for self-hosted deployments.

## Rules

- Prefer simple Docker deployments, native processes, and a small number of well-understood services.
- Avoid Kubernetes, service meshes, message brokers, and heavyweight observability unless genuinely needed.
- Design for inexpensive hardware.
- Keep operational complexity low.
- Provide backup and restoration procedures.
- Provide health checks and graceful shutdown.
