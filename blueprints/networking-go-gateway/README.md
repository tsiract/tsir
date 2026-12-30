# Blueprint: Networking Gateway with Go

A small, complete Go network service that routes `/api/*` traffic to one upstream and enforces edge concerns. It follows the TSIR networking default: Go, standard library only, explicit Go decision, bounded concurrency, timeouts, body limits, and graceful shutdown.

## Layout

```text
cmd/gateway/main.go            Thin main: config, listener, server timeouts, graceful shutdown
internal/gateway/gateway.go    Handler: health, edge auth, concurrency bound, proxy, limits
internal/gateway/gateway_test.go  Real loopback tests for auth, proxy, limits, timeout
Makefile                       install, dev, kill, check, build, test, clean
```

## Behavior

- `GET /healthz` returns `{"status":"ok"}` and needs no auth.
- `/api/*` forwards to `GATEWAY_UPSTREAM` with the `/api` prefix removed. For example, `GATEWAY_UPSTREAM=http://127.0.0.1:9000/v1` and `/api/orders` go to `/v1/orders`.
- When `GATEWAY_AUTH_TOKEN` is set, `/api/*` requires `Authorization: Bearer <token>`. The comparison uses constant-time comparison.
- At most 32 proxied requests run at once. A request that arrives when all slots are busy gets `503` with a JSON error.
- Upstream requests time out after 2 seconds and return `504` when the deadline is reached.
- Request bodies are capped at 1 MiB; larger requests get `413`.
- The HTTP server sets read-header, read, write, and idle timeouts. `SIGINT` or `SIGTERM` triggers graceful shutdown with a 10 second limit.
- Only `Content-Type`, `Accept`, and `X-Request-ID` headers are forwarded. The edge auth token is not forwarded.
- Error responses use a JSON body `{"error":"..."}`.

## Setup

Requirements: Go 1.22 or later.

```sh
make install
make check
make dev
```

`make dev` stops any earlier gateway from this project, builds `bin/gateway`, and starts it on `127.0.0.1:8080` with upstream `http://127.0.0.1:9000` (override `GATEWAY_UPSTREAM` and `GATEWAY_AUTH_TOKEN` in the environment). Stop it with `make kill`. `make kill` stops only the PID written by this project.

## Commands

| Command | Purpose |
| --- | --- |
| `make install` | Resolve Go modules (the project uses the standard library only). |
| `make dev` | Stop the old process, build, and start the gateway on loopback. |
| `make kill` | Stop the gateway started by `make dev`. |
| `make check` | `gofmt` check, `go vet`, `go test -race`, and build. |
| `make build` | Build `bin/gateway`. |
| `make test` | Run tests with the race detector. |
| `make clean` | Stop the gateway and remove `bin/` and `.dev/`. |

## Configuration

Copy values from `.env.example` into your shell or process manager. The binary reads environment variables only and does not load `.env` files.

- `GATEWAY_LISTEN` (default `127.0.0.1:8080`)
- `GATEWAY_UPSTREAM` (required)
- `GATEWAY_AUTH_TOKEN` (optional; empty disables edge auth)

`.gitignore` excludes local logs, the binary, and `.env`. Never commit real tokens.

## Verification and limits

`make check` runs unit and integration tests against real loopback HTTP servers, including the race detector. No throughput, latency, or memory claim is recorded because no load test was run. Container packaging and cross-platform builds were NOT RUN.
