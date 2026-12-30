# Backend: Bun, Zig, and Go for Web

## When to use

Use this skill when a web backend uses one of the supported alternatives to the default Rust with Tokio: Bun, Zig, or Go. Use `backend-cloudflare-workers` for Cloudflare Workers + Hono. Record the selected backend and reason in the project ADR. Keep the same API contract, security, database, testing, and verification rules as the Rust default.

## Stack choices

- **Bun**: TypeScript server on the Bun runtime. Use when a small TypeScript server and the Bun runtime fit the product and deployment. Do not describe Bun as the production runtime for Cloudflare Workers.
- **Zig**: compiled backend with explicit memory control. Use when low resource use or a small binary matters and the team can maintain Zig.
- **Go**: compiled backend with a small runtime and strong standard-library networking. Use when concurrency, simple deployment, or footprint fit better.

Do not use Express, NestJS, Django, Flask, FastAPI, Spring Boot, Ruby on Rails, or Python for a new web backend without an architecture revision.

## Architecture rules

- Keep HTTP handlers thin. Put business rules in modules with explicit interfaces.
- Define API contracts explicitly and validate inputs at the boundary.
- Keep persistence behind an explicit database interface so SQLite and PostgreSQL adapters remain swappable.
- Start new projects on SQLite with versioned migrations. Use PostgreSQL when requirements justify it.
- Bound connections, request bodies, queues, and concurrency. Set timeouts on servers and outbound calls.
- Handle shutdown and cancellation cleanly.
- Validate configuration at startup and fail fast on invalid settings.
- Return explicit error responses. Do not leak stack traces or secrets.
- Prefer synchronous request handling and explicit background work over hidden async magic.

## Project structure

Keep a modular monolith unless independent deployment is clearly needed.

- Keep process startup thin: read configuration, create dependencies, start the server, handle shutdown.
- Organize packages or modules by business capability, not arbitrary layers.
- Keep transport, domain logic, and persistence separate.
- Put tests beside the code they test.
- Provide `.env.example` when configuration is needed and ignore real `.env` files.

## Resource optimization

- Bound concurrency, buffers, caches, and background jobs.
- Use timeouts, body limits, and response limits at the edge.
- Avoid unnecessary dependencies and runtime frameworks. Prefer the standard library where it is sufficient.
- Measure idle and loaded memory, CPU, latency, and startup time before claiming savings.
- Keep build and deployment artifacts small. Avoid unnecessary containers or processes.
- Use connection pools and tune them only with measurements.

## Testing and checks

- Unit-test validation, routing, and domain rules.
- Use integration tests against real loopback listeners or a real local database where behavior matters.
- Test timeouts, body limits, cancellation, shutdown, and failure paths.
- For Go, run `go test -race` and `go vet`. For Bun, run type checks and tests. For Zig, run the project test step and a release build.
- Run format and lint checks, tests, and a build in `make check`.
- Do not claim performance, load, or cross-platform behavior without running a representative measurement or build.

## Platform considerations

- Verify the runtime and deployment target for the chosen language before promising support.
- Go and Zig cross-compilation depends on the target and CGO or native libraries. Verify target support and document requirements.
- Bun server deployment depends on the host. Check current runtime and hosting compatibility.
- Isolate OS-specific socket, signal, or service behavior behind adapters.
- Verify current versions, limits, and pricing from official documentation.

## Build and deployment

- Provide `make install`, `make dev`, `make kill`, and `make check`.
- `make dev` runs `make kill` first and binds local development to localhost.
- `make kill` stops only processes owned by this project.
- Document environment variables and secrets handling. Never commit real credentials.
- Provide a release build and a small deployment artifact.
- Add health checks and graceful shutdown for self-hosted deployments. Use `infrastructure-self-hosting` when needed.
- Pin the language or runtime version in project files and documentation.

## Common mistakes

- Choosing an alternative backend by habit without a recorded reason.
- Adding a second backend beside an existing service without a clear boundary.
- Unbounded concurrency, missing timeouts, or missing body limits.
- Ignoring errors or using panic for request-path control flow.
- Putting SQL or database drivers in handlers and domain modules.
- Claiming lower memory, higher throughput, or small binaries without measurement.
- Treating an alternative backend as permission to use an unsupported framework.

## Official references

- Bun documentation: https://bun.sh/docs
- Zig documentation: https://ziglang.org/documentation/master/
- Go documentation: https://go.dev/doc/
- Rust default backend skill: `backend-rust`
- Cloudflare Workers backend skill: `backend-cloudflare-workers`

Verify current versions, platform support, and limits at project start.
