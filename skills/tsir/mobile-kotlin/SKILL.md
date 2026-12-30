# Mobile: Kotlin

## When to use

Use this skill for native Android application work.

## Rules

- Prefer Kotlin and native Android APIs.
- Prioritize efficient lifecycle management, low memory use, and battery efficiency.
- Keep dependencies minimal.
- Reuse backend API contracts and business rules where practical.
- Do not force identical UI with the iOS app.
- Ask which native capabilities matter: hardware access, background execution, offline behavior, platform notifications, and Play Store distribution.
- Handle network loss, retries, and token expiry explicitly.
- Store credentials in platform-secure storage.
- Validate and type API responses at the boundary.
- Verify changes with a build and the relevant tests.
- Do not introduce Flutter, React Native, or another cross-platform framework.
