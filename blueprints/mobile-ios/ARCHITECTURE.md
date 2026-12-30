# Architecture: Mobile iOS (Swift 6, SwiftUI, SwiftPM)

## Request flow

1. `BookingApp` launches a SwiftUI view bound to `AppModel`.
2. `AppModel` calls `BookingClient` methods with a base URL from `BOOKING_API_URL`.
3. `BookingClient` reads the session token from `KeychainTokenStore`, adds `Authorization: Bearer <token>`, sends a JSON request with URLSession, and decodes the shared contract response.
4. Non-2xx responses become `BookingClientError.api` with the contract error code and message.
5. SwiftUI renders services and bookings, or shows explicit error text.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `Sources/BookingKit/Models.swift` | Codable contract models and response envelopes. No UI. |
| `Sources/BookingKit/BookingClient.swift` | HTTP transport boundary, auth header, error mapping. No UI or token persistence. |
| `Sources/BookingKit/Validation.swift` | Pure validation, slot generation, status and cancel rules. No I/O. |
| `Sources/BookingKit/TokenStore.swift` | Token persistence boundary; Keychain and in-memory implementations. |
| `Sources/BookingApp/BookingApp.swift` | SwiftUI views and view model. No SQL and no direct URLSession calls. |

## Decisions

- **Swift Package Manager.** `Package.swift` builds the `BookingKit` library, the `BookingApp` executable, and `BookingKitTests` without an Xcode project file. The package can still be opened in Xcode for iOS simulator and device runs.
- **Shared contract, native UI.** The client mirrors the web API contract. The iOS app does not require identical UI to Android or the PWA.
- **Keychain for tokens.** Tokens use `kSecClassGenericPassword` and `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`. Tokens are never printed or persisted in plain files.
- **Injectable transport.** `BookingClient` accepts a transport closure. Production uses URLSession; tests use a stub without network calls or `URLProtocol` global state.
- **UTC string timestamps.** The contract uses UTC ISO 8601 strings. `BookingRules` parses and formats them with UTC ISO 8601 formatters so slots stay aligned with the server.
- **Keychain failure is explicit.** `KeychainTokenStore` throws `TokenStoreError` for unexpected Security framework failures and returns `nil` only for `errSecItemNotFound`.
- **Self-contained test executable.** The test target is a Swift executable with explicit checks and a nonzero exit on failure. It runs with the Swift 6 command-line toolchain, which may have no XCTest or Swift Testing macro plugin without full Xcode. Xcode users can still run the package and app targets.
- **In-memory rule tests.** Validation, slots, transitions, and cancel rules are pure and do not need a simulator.

## Authorization

- The app sends the bearer token for authenticated endpoints.
- Registration creates customer accounts only. Staff accounts are created by seeded data or an operator action.
- Customer booking cancellation is limited to more than 24 hours before `startsAt` by the contract and `BookingRules`.
- Staff status changes are confirmed or declined by the API; the app still exposes the shared status update call.

## Failure handling

- API errors show the server message and code.
- Network failures show a transport error message.
- Expired or missing tokens produce a 401 API error; the user signs in again.
- Logout clears the local token even if the server call fails.
- No silent fallback returns fake services, slots, or bookings.
