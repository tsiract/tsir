# Architecture: Mobile Android (Kotlin, Jetpack Compose)

## Request flow

1. `MainActivity` creates a `DataStoreTokenStore` and a `BookingApi` with a token provider.
2. User actions call `BookingApi` inside a coroutine.
3. `BookingApi` reads the current token, sends JSON with the JDK `HttpClient`, and decodes the shared contract response with kotlinx.serialization.
4. Non-2xx responses throw `ApiException` with status, code, and message.
5. Compose renders services and bookings, or shows explicit error text.
6. After login, register, or restore, the token is encrypted with the Android Keystore and stored in DataStore.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `core/.../Models.kt` | Contract models, envelopes, request bodies, and `ApiException`. |
| `core/.../BookingApi.kt` | HTTP boundary, bearer header, JSON encoding/decoding, error mapping. No Android imports. |
| `core/.../BookingRules.kt` | Pure validation, slot generation, status and cancel rules. No I/O. |
| `core/.../TokenStore.kt` | Token persistence interface and in-memory implementation for tests. |
| `app/.../DataStoreTokenStore.kt` | App-private encrypted token persistence. |
| `app/.../KeystoreCipher.kt` | AES-GCM encryption with an Android Keystore key. |
| `app/.../MainActivity.kt` | Compose UI. No SQL and no direct HTTP calls. |

## Decisions

- **JVM core module.** Business rules, API client, and models are pure Kotlin on the JVM. They are unit tested with JUnit 5 and a local JDK `HttpServer` without Android.
- **Separate app module.** Compose, DataStore, and Keystore code stay in `:app`. The app module is included only when an Android SDK is configured. This keeps core tests runnable on machines without the SDK while leaving a complete Android app module in the repository.
- **Shared contract, native UI.** The client mirrors the web API contract. The Android UI does not need to match iOS or the PWA.
- **Keystore plus DataStore.** Tokens are encrypted with AES-GCM using a non-exportable Keystore key, then stored in DataStore. The Keystore protects key material; DataStore stores only ciphertext and IV.
- **JDK HttpClient.** One HTTP dependency available on the JVM; no extra client library. Timeouts are explicit.
- **kotlinx.serialization.** Typed contract models, no reflection, and explicit null omission for PATCH bodies.
- **UTC rules.** `Instant` and `ZoneOffset.UTC` keep slots and cancel checks aligned with the server contract.

## Authorization

- The app sends the bearer token for authenticated endpoints.
- Registration creates customer accounts only. Staff accounts are created by seeded data or an operator action.
- The contract and `BookingRules` limit customer cancellation to more than 24 hours before `startsAt`.
- Staff status changes are confirmed or declined by the API; the app still exposes the shared status update call.

## Failure handling

- API errors show the server message and code.
- Transport errors show a plain message.
- Expired or missing tokens produce a 401 API error; the user signs in again.
- Logout clears the local token even if the server call fails.
- Unreadable encrypted data is deleted; the app never returns a fake token.
- No silent fallback returns fake services, slots, or bookings.
