# Blueprint: Mobile iOS (Swift 6, SwiftUI, SwiftPM)

A native iOS appointment-booking reference app that uses the shared booking contract.

- UI: Swift 6 and SwiftUI. The `BookingApp` executable is a small app shell with login, register, services, and booking actions.
- Core client: `BookingKit` SwiftPM library with typed Codable models, URLSession-based `BookingClient`, contract validation, slot generation, booking rules, and an API error mapper.
- Token storage: `KeychainTokenStore` uses the Keychain through the Security framework. Tests use `InMemoryTokenStore`.
- Contract: `../shared/contracts/booking-api.md` and `openapi.yaml`. The API matches the Cloudflare and Rust web blueprints.

## Layout

```text
Package.swift                       SwiftPM package (iOS 17+, macOS 14+ for host verification)
Sources/BookingKit/Models.swift     Contract models and envelopes
Sources/BookingKit/BookingClient.swift  URLSession API client for all contract endpoints
Sources/BookingKit/Validation.swift Contract validation, slot generation, status and cancel rules
Sources/BookingKit/TokenStore.swift Keychain and in-memory token stores
Sources/BookingApp/BookingApp.swift SwiftUI app shell and view model
Tests/BookingKitTests/              Self-contained Swift test executable for rules, validation, client, and token store
Makefile                            build, test, check, dev, kill, clean
```

## Setup

Requirements: macOS with Swift 6 (Xcode or Swift toolchain). The SwiftUI executable runs on the host for preview, and the package declares iOS 17 and macOS 14 targets. The test target is a self-contained Swift executable, so `swift run BookingKitTests` works with Command Line Tools and does not require XCTest or full Xcode.

```sh
make build
make test
make check
```

The host app reads `BOOKING_API_URL` (default `http://127.0.0.1:8080`). Start either web blueprint API first, or run a deployed API with the same contract.

On iOS, open `Package.swift` in Xcode, choose the `BookingApp` target and a simulator or device, and run it. Signing and simulator execution need Xcode; this repository does not claim simulator validation on the verification machine.

## Commands

| Command | Purpose |
| --- | --- |
| `make build` | Build `BookingKit` and the `BookingApp` app target. |
| `make test` | Run `BookingKitTests`. |
| `make check` | Build and test. |
| `make dev` | Stop nothing, then start the host SwiftUI app in the background with a PID file. |
| `make kill` | Stop only the PID recorded by `make dev`. |
| `make clean` | Stop the app and remove build output. |

## Environment and secrets

- No secret is stored in the repository. `.env` and `.env.local` are ignored.
- The API base URL is read from `BOOKING_API_URL`.
- Session tokens are stored in the Keychain with `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`. Tokens are never written to logs or files.
- On logout, the local token is removed even when the API call fails or the token has expired.

## Error and network handling

- Non-2xx responses map to `BookingClientError.api(status:code:message:)` using the shared `{ "error", "code" }` shape.
- Transport failures map to `BookingClientError.transport`; the UI shows a plain message.
- Requests use short timeouts (15 seconds for a request, 30 seconds for a resource).
- The client does not hide failed requests or return placeholder data.

## Testing

`make test` (`swift run BookingKitTests`) covers:

- Name, email, password, service duration, price, and notes validation.
- Staff and customer status transitions.
- The 24-hour customer cancel window and future start-time check.
- UTC slot generation from 09:00 to 17:00 in 30-minute steps, overlap exclusion, and service-fit exclusion.
- Bearer token header, request path, method, response decoding, API error mapping, and 204 logout.
- In-memory token storage behavior.

Keychain access is implemented with the Security framework. The tests avoid mutating the developer Keychain by using the in-memory store.

## Deploying

- Release builds use your Apple Developer team and provisioning profile in Xcode.
- Set the API base URL for the release environment in the app configuration or scheme.
- Use App Transport Security defaults and HTTPS in production.
- Do not ship the development staff credentials. Create staff accounts through seeded production setup or an operator action.
- Verify on a real device or simulator before claiming an iOS build works.
