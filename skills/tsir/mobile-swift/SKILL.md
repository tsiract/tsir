# Mobile: Swift

## When to use

Use this skill for native iOS application work.

## Rules

- Prefer Swift and native Apple frameworks.
- Prioritize native performance, low memory use, battery efficiency, and native user experience.
- Keep dependencies minimal.
- Reuse backend API contracts and business rules where practical.
- Do not force identical UI with the Android app.
- Ask which native capabilities matter: hardware access, background execution, offline behavior, platform notifications, and App Store distribution.
- Handle network loss, retries, and token expiry explicitly.
- Store credentials in platform-secure storage.
- Validate and type API responses at the boundary.
- Verify changes with a build and the relevant tests.
- Do not introduce Flutter, React Native, or another cross-platform framework.
