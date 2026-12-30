# Architecture: Networking Gateway with Go

## Request flow

1. `cmd/gateway/main.go` reads explicit environment variables, builds the handler, and starts an `http.Server` with fixed timeouts.
2. `Handler.ServeHTTP` sends `/healthz` to a local health response and `/api/*` to the proxy path.
3. The proxy path checks the edge bearer token, takes one slot from a fixed-size semaphore, reads the request body up to the limit, and forwards the request to the configured upstream.
4. The upstream response is copied back with a response size limit.
5. On `SIGINT` or `SIGTERM`, `server.Shutdown` stops accepting connections and waits for in-flight requests, up to 10 seconds.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `cmd/gateway/main.go` | Process config, listener, server timeouts, signal handling. |
| `internal/gateway` | HTTP behavior, auth, limits, proxying. No process startup. |

## Decisions

- **Go with the standard library.** The gateway needs routing, proxying, timeouts, and concurrency limits. `net/http` covers these without dependencies, which keeps the build small and cross-compilation easy.
- **Go chosen explicitly for networking.** This is a networking service, so Go is the TSIR default. Rust is the supported alternative. The decision belongs in the project ADR when this blueprint is adapted.
- **Bounded concurrency with fail-fast.** A semaphore limits in-flight proxied requests. Saturation returns `503` immediately instead of building an unbounded queue. The limit and timeout are configurable in code and documented in the README.
- **Deadlines everywhere.** The HTTP client has a timeout, the server sets header, read, write, and idle timeouts, and shutdown has a deadline.
- **Limits at the edge.** Request bodies, response bodies, and header bytes are capped before work grows.
- **Constant-time token compare.** Edge auth uses `crypto/subtle` and returns `401` without leaking why the token failed.
- **No CGO.** Pure Go keeps static deployment and cross-compilation simple.

## Not included

- No database, persistence, service discovery, or TLS termination. Put a TLS-terminating proxy or load balancer in front in production.
- No retry logic. Retries need idempotency rules per upstream endpoint.
- No load or latency benchmark. No performance claim is recorded.
- No container image or production deployment was tested.
