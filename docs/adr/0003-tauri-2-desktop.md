# ADR 0003: Tauri 2 Desktop Default with Rust and Svelte 5

- Status: Accepted
- Date: 2026-12-30
- Scope: desktop applications for Windows, macOS, and Linux

## Context

TSIR needs a desktop application standard that keeps native access safe, keeps resource use modest, and reuses the Svelte 5 frontend expertise already in TSIR. Desktop applications are separate products from websites and need packaging, permissions, IPC, and per-platform testing.

## Decision

Tauri 2 is the official default desktop application framework. The default stack is:

- Backend and native integration: Rust.
- Frontend: Svelte 5 with TypeScript strict mode.
- Styling: Tailwind CSS where appropriate.
- Communication: typed Tauri commands and events.
- Packaging: native platform-specific application bundles for Windows, macOS, and Linux.

Electron is not the default. It may be selected only when a documented requirement that Tauri cannot reasonably satisfy makes it necessary. Do not add Tauri to a website project.

## Architecture requirements

- Rust handles native system integration, filesystem operations, background tasks, application services, OS-specific functionality, and security-sensitive work.
- Svelte 5 handles the interface, components, layouts, UI state, and user interaction.
- Keep business logic outside UI components.
- Use typed and validated IPC contracts. Keep Rust and TypeScript types synchronized.
- Apply least-privilege permissions through Tauri capabilities.
- Never expose unrestricted filesystem or shell access to the frontend.
- Avoid unnecessary plugins and native dependencies.
- Isolate platform-specific behavior behind adapters.
- Avoid unnecessary WebView communication and expensive serialization.
- Test all supported platforms; do not assume identical behavior.

## Why Tauri 2

- Smaller default bundle and lower idle resource use than a full browser runtime.
- Rust backend gives memory-safe native integration and explicit permissions.
- Reuses Svelte 5 for UI and keeps one frontend stack across TSIR.
- Capability-based permission model limits what the frontend can call.
- Native installers and bundles for the major desktop platforms.

## When alternatives should be selected

- Electron may be selected only when a documented requirement cannot reasonably be met by Tauri, such as a needed WebView feature unavailable across target platforms, a mandated existing Electron ecosystem, or a platform integration blocker that Tauri cannot satisfy. Record the specific blocker and the cost.
- Another framework may be selected when a platform or product requirement clearly rules out Tauri.
- Do not select Electron only because it is familiar.
- This decision does not apply to websites, mobile apps, games, or firmware.

## Technical trade-offs

- Tauri uses each OS's system WebView. Rendering and feature behavior can differ across Windows, macOS, and Linux.
- Native dependencies, signing, notarization, and packaging require per-platform setup and credentials.
- Rust compilation adds build time compared with a pure JavaScript app.
- Tauri's IPC and permission model requires clear contract design; it is a benefit, not a place to expose broad access.

## Resource considerations

- Keep the Rust dependency tree and plugin set small.
- Avoid loading large data over IPC; pass identifiers or files where practical.
- Avoid keeping heavy UI state alive in background windows.
- Measure bundle size, startup time, and idle RAM on each supported OS.
- Avoid unnecessary background services or auto-update polling.

## Platform limitations

- Windows, macOS, and Linux are supported targets; test each one claimed by the project.
- WebView versions differ. Test CSS, focus, keyboard, file dialogs, and permissions on each OS.
- Code signing, notarization, and installers need platform-specific credentials and cannot be validated on another OS.
- System WebView may not support every browser feature. Verify before relying on one.

## Maintenance implications

- Keep Tauri, Rust, Svelte, and plugin versions pinned and updated with tests.
- Keep IPC command and event definitions in one place with generated or checked shared types where practical.
- Review capabilities whenever a plugin or command is added.
- Keep packaging and release instructions in the README and Makefile targets.
- Test upgrades on each supported OS before release.

## References

- Tauri 2 documentation: https://v2.tauri.app/
- Tauri security and capabilities: https://v2.tauri.app/security/
- Tauri plugins: https://v2.tauri.app/plugin/
- Svelte 5 documentation: https://svelte.dev/docs
- Rust documentation: https://doc.rust-lang.org/

Verify current Tauri 2, Svelte 5, and platform requirements at project start.
