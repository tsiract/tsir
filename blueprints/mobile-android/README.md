# Blueprint: Mobile Android (Kotlin, Jetpack Compose)

A native Android appointment-booking reference app that uses the shared booking contract.

> **Partial platform sample.** The `:core` JVM module is tested. The Compose app is generated source only: no Android SDK is available on the verification machine, so no APK was built or run on a device or emulator. Treat the app module as a sample until it builds and runs with the Android SDK.

- UI: Kotlin and Jetpack Compose. `MainActivity` has login, register, restore session, service list, and booking cancellation actions.
- Core client: `:core` JVM module with kotlinx.serialization models, a JDK `HttpClient` API client for every contract endpoint, validation, slot generation, booking rules, and an API error mapper.
- Token storage: `DataStoreTokenStore` keeps an encrypted token in app-private DataStore. `KeystoreCipher` encrypts it with an AES-GCM key held in the Android Keystore.
- Contract: `../shared/contracts/booking-api.md` and `openapi.yaml`. The API matches the Cloudflare and Rust web blueprints.

## Layout

```text
settings.gradle.kts                 Root settings; includes :core always and :app when an Android SDK is set
build.gradle.kts                    Plugin versions
core/                               JVM core module
  build.gradle.kts                  Kotlin JVM, kotlinx.serialization, JUnit 5
  src/main/kotlin/test/tsir/booking/Models.kt
  src/main/kotlin/test/tsir/booking/BookingApi.kt
  src/main/kotlin/test/tsir/booking/BookingRules.kt
  src/main/kotlin/test/tsir/booking/TokenStore.kt
  src/test/kotlin/test/tsir/booking/BookingCoreTest.kt
app/                                Android Compose app module (needs Android SDK)
  build.gradle.kts
  src/main/AndroidManifest.xml
  src/debug/AndroidManifest.xml     Cleartext HTTP for local development only
  src/main/kotlin/test/tsir/booking/android/MainActivity.kt
  src/main/kotlin/test/tsir/booking/android/DataStoreTokenStore.kt
  src/main/kotlin/test/tsir/booking/android/KeystoreCipher.kt
Makefile                            check, core-test, app-build, dev, kill, clean
```

## Setup

Requirements: JDK 17 or newer and Gradle. The Android app module also needs Android Studio or the Android SDK with `ANDROID_HOME` or `ANDROID_SDK_ROOT` set (or `local.properties`). The `:app` module is included only when an Android SDK is configured, so `:core` tests run without the SDK.

```sh
make check
make core-test
make app-build   # needs Android SDK
```

The verification machine has a JDK and Gradle, but no Android SDK. `make check` runs `:core:test` and prints a clear `SKIP` line for the app build. Do not claim the Android APK was built or run here without a real SDK/device run.

## Commands

| Command | Purpose |
| --- | --- |
| `make check` | Run `:core:test`; run `:app:assembleDebug` when the Android SDK is present. |
| `make core-test` | Run the `:core` JUnit 5 tests. |
| `make app-build` | Build the debug APK. Requires Android SDK. |
| `make dev` | Build, install, and launch on a connected device or emulator. |
| `make kill` | Force-stop the app on a connected device with `adb`. |
| `make clean` | Remove Gradle build output. |

## Environment and secrets

- No secret is stored in the repository; `.env`, `.env.local`, and `local.properties` are ignored.
- `MainActivity` sets `baseUrl` in code. Change it for your environment, or move it to a build config field before deployment.
- `DataStoreTokenStore` encrypts the session token with a Keystore key before writing to DataStore.
- The token is never logged. On unreadable ciphertext, the saved token is deleted and the user signs in again.
- The debug manifest allows cleartext HTTP only for local development, for example `adb reverse tcp:8080 tcp:8080` with API URL `http://127.0.0.1:8080`. Release builds do not allow cleartext.

## Error and network handling

- `BookingApi` maps non-2xx responses to `ApiException(status, code, message)` using the shared `{ "error", "code" }` shape.
- The JDK `HttpClient` uses connect and request timeouts.
- `MainActivity` shows explicit error messages for API and transport failures.
- No silent fallback returns fake services, slots, or bookings.

## Testing

`make core-test` runs JUnit 5 tests that cover:

- Name, email, password, service duration, price, and notes validation.
- Staff and customer status transitions.
- The 24-hour cancel window and future start-time check.
- UTC slot generation from 09:00 to 17:00 in 30-minute steps, overlap exclusion, and service-fit exclusion.
- API client requests with a local JDK `HttpServer`: bearer header, path, method, JSON decoding, API error mapping, and 204 logout.
- In-memory token storage behavior.

The Android app module compiles UI and Keystore/DataStore wrappers only when the Android SDK is available. Device and emulator tests are required before claiming the app works on Android.

## Deploying

- Create a release keystore and configure signing in `app/build.gradle.kts`.
- Use HTTPS only in release builds.
- Do not ship the development staff credentials. Create staff accounts through seeded production setup or an operator action.
- Build with `./gradlew :app:assembleRelease` once a Gradle wrapper is generated, or use `gradle :app:assembleRelease`.
- Test on an emulator and a real device before release.
