# Go Networking and Infrastructure

## When to use

Use this skill for new networking-oriented services and infrastructure: network servers, API gateways, reverse proxies, network orchestration, distributed communication, connection management, protocol implementations, and lightweight infrastructure services when Go is selected as the default. If the project is already Rust or Rust fits better, use `rust-networking`. Read `docs/adr/0002-go-vs-rust-networking.md` and `docs/architecture.md` for the full decision record.

## Rules

- Go is the default networking choice, not a mandatory language.
- Every new networking project must make an explicit Go or Rust decision and record it in the project ADR. Other languages need a documented justification.
- Do not force Go into a project that already benefits from Rust.
- Do not introduce Go and Rust together without a clear architectural boundary and measurable reason.
- Go is also a supported web backend alternative to the Rust default. Record the Go decision and reason in the ADR, and use `backend-web-alternatives` for web API work.
- Use explicit error handling. Check and wrap errors with context; do not ignore errors or panic on request paths.
- Use strict types and clear interfaces at package boundaries. Avoid `any` and reflection on hot paths.
- Bound goroutines, connections, queues, buffers, and worker pools. Avoid unbounded goroutine creation per request or connection.
- Respect `context.Context` for cancellation, deadlines, and shutdown.
- Use timeouts on servers, clients, and outbound calls. Do not use unbounded defaults without a reason.
- Keep dependencies small. Prefer the standard library where it is sufficient.
- Careful with CGO. It complicates cross-compilation, static deployment, and memory analysis. Use only with a documented need.

## Project structure

- Keep `main` thin: parse config, build dependencies, start servers, handle shutdown.
- Organize packages around clear capabilities, not arbitrary layers.
- Keep protocol handling separate from transport and storage where practical.
- Put integration and protocol tests beside the packages they test.
- Keep configuration explicit and validated at startup. Fail fast on invalid settings.

## Resource optimization

- Measure idle and loaded RAM, CPU, latency, throughput, startup time, and binary size.
- Use connection pools and bounded worker counts. Tune only with load measurements.
- Avoid allocating large buffers per connection by default. Reuse carefully with clear ownership.
- Avoid unnecessary copies, JSON encoding on hot paths when a simpler protocol fits, and excessive logging in request paths.
- Use `pprof` and benchmarks where CPU or memory is a concern.
- Put limits on request bodies, headers, concurrent streams, and queue depth.

## Testing and checks

- Unit tests for protocol parsing, validation, and routing logic.
- Integration tests with real listeners on loopback ports, not only mocks.
- Concurrency and race checks with `go test -race` where supported.
- Failure tests: timeouts, slow clients, cancellation, abrupt disconnect, graceful shutdown, and resource limits.
- Load or benchmark tests for claimed throughput and resource behavior.
- Run `gofmt`, `go vet`, tests with race detector where practical, and a release build in `make check`.
- Test on each claimed target platform or container environment.

## Platform considerations

- Go cross-compiles well for common OS and architecture targets when CGO is not required. Verify target support.
- Native libraries and CGO change build and deployment requirements. Document them.
- Container base images and binary size affect deployment footprint. Use minimal runtime images when appropriate.
- OS-specific socket, signal, or service behavior needs isolated code and tests.
- Do not claim throughput or latency without measurement on a representative environment.

## Build and deployment

- Pin the Go toolchain version in `go.mod` and project documentation.
- Provide `make dev`, `make kill`, and `make check`. `make dev` runs `make kill` first and starts local services bound to localhost.
- Provide release build and packaging targets. Keep the binary and container small.
- For self-hosted deployment, use `infrastructure-self-hosting`, health checks, graceful shutdown, TLS termination, and backups.
- Expose configuration through environment variables or explicit files. Never commit secrets.

## Common mistakes

- Spawning an unbounded goroutine for every request or connection.
- Ignoring error returns or using panic for control flow.
- Omitting timeouts and shutdown handling.
- Adding Go beside an existing Rust service without a measured reason or boundary.
- Using CGO by habit and breaking simple cross-compilation.
- Claiming low memory or high throughput without profiling or load tests.
- Adding Go to a web project without the ADR decision and reason required for an alternative backend.

## Official references

- Go documentation: https://go.dev/doc/
- Go standard library: https://pkg.go.dev/std
- Effective Go: https://go.dev/doc/effective_go
- Go diagnostics and profiling: https://go.dev/doc/diagnostics
- Go cross-compilation: https://go.dev/doc/install/source#environment

Verify current versions and platform support at project start.
