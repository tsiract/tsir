# Tauri 2 Desktop Development

## When to use

Use this skill for a desktop application that uses the official TSIR default: Tauri 2 with Rust and Svelte 5. Read `docs/adr/0003-tauri-2-desktop.md` and `docs/architecture.md` for the full decision record. Do not use this skill to add Tauri to a website; desktop apps are separate products.

## Stack and rules

- Tauri 2 backend: Rust for native integration, filesystem work, background tasks, application services, OS-specific behavior, and security-sensitive operations.
- Frontend: Svelte 5 with TypeScript strict mode.
- Styling: Tailwind CSS where appropriate.
- Communication: typed Tauri commands and events. Validate inputs and outputs at the IPC boundary.
- Packaging: native platform-specific bundles for Windows, macOS, and Linux.
- Keep business logic outside UI components.
- Apply least-privilege permissions through Tauri capabilities.
- Never expose unrestricted filesystem or shell access to the frontend.
- Avoid unnecessary plugins and native dependencies. Isolate platform-specific behavior behind adapters.
- Keep frontend and backend contracts synchronized. Use shared types or generated bindings where practical.
- Avoid unnecessary WebView communication and expensive serialization. Send identifiers or small payloads instead of large data blobs when practical.
- Electron is not the default. Select it only when a documented requirement cannot reasonably be satisfied by Tauri. Record the blocker in the ADR.

## Project structure

- Keep Rust domain and native services separate from Tauri command handlers.
- Keep Svelte components focused on presentation and interaction. Put reusable state and API clients outside components.
- Put IPC command definitions, input validation, and permission needs in one clear place.
- Keep platform-specific code behind a small adapter interface with explicit behavior per OS.
- Keep generated build output, signing keys, and local environment files out of version control.

## Security and resource rules

- Grant only the capabilities the application needs. Do not enable broad shell, filesystem, or network permissions for convenience.
- Treat the frontend as untrusted input to Rust commands. Validate every argument in Rust.
- Do not pass secrets to the frontend.
- Keep the Rust dependency tree and plugin set small.
- Avoid heavy background polling. Use events or scheduled work when needed.
- Avoid keeping large UI state alive in background windows.
- Measure startup time, idle RAM, bundle size, and UI responsiveness on each supported OS.

## Testing and checks

- Frontend type check, component tests, and build with Svelte 5 strict TypeScript.
- Rust format, clippy, unit tests, and command/integration tests.
- Test IPC validation, permission boundaries, error paths, and file access rules.
- Test all supported platforms when available: Windows, macOS, and Linux. Check window behavior, file dialogs, keyboard, focus, packaging, and permissions on each.
- State any platform that was not tested. Do not assume one OS proves another.
- `make check` must run the real frontend and Rust quality gates and a build check.

## Platform considerations

- Each OS uses a different system WebView. Verify rendering, CSS, JavaScript, and dialog behavior on each target.
- Minimum OS versions can change with native dependencies and WebView versions. Record them.
- Code signing, notarization, and installers need per-platform credentials and testing. Do not commit signing keys.
- Keep platform-specific features behind adapters and test both supported and unsupported paths.
- Do not promise Linux, macOS, or Windows support without building and testing the package.

## Build and deployment

- Use Tauri's official CLI and bundler for each target platform.
- Provide `make dev` (runs `make kill` first, then starts the Tauri development workflow), `make kill` (stops owned dev processes), and `make check`.
- Add packaging or release targets per platform. Document prerequisites such as Rust targets, system libraries, WebView dependencies, and signing setup.
- Keep auto-update use deliberate. Verify update signing, rollback behavior, and privacy impact before enabling it.

## Common mistakes

- Exposing broad filesystem or shell permissions to make development easier.
- Putting business logic in Svelte components or trusting frontend validation alone.
- Using Electron by default or adding Tauri to an ordinary website.
- Sending large datasets over IPC on every UI update.
- Testing only one OS and claiming cross-platform support.
- Adding plugins without reviewing permissions and maintenance cost.
- Forgetting to keep Rust and TypeScript IPC contracts aligned after changes.

## Official references

- Tauri 2 documentation: https://v2.tauri.app/
- Tauri security and capabilities: https://v2.tauri.app/security/
- Tauri plugins: https://v2.tauri.app/plugin/
- Svelte 5 documentation: https://svelte.dev/docs
- Rust documentation: https://doc.rust-lang.org/

Verify current Tauri 2, Svelte 5, and platform requirements at project start.
