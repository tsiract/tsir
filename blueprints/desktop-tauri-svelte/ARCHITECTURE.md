# Architecture: Desktop Sample with Tauri 2 and Svelte 5

This is a generated reference sample. It was not built or tested on a desktop toolchain.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `src/App.svelte` | Interface, local UI state, and calls to typed IPC helpers. |
| `src/types.ts` | Shared request and response types for the UI. |
| `src-tauri/src/lib.rs` | Tauri command handlers and the app builder. |
| `src-tauri/capabilities/default.json` | Least-privilege window capability. |
| `src-tauri/src/main.rs` | Thin binary entry point. |

## Decisions

- **Tauri 2 with Rust and Svelte 5.** This follows the TSIR desktop default. The project ADR must record the choice when this sample is adapted.
- **Typed IPC.** The sample uses one typed command, `app_info`, as the pattern for UI-to-Rust calls. Validate all inputs in Rust and never trust the frontend.
- **Least privilege.** The default capability allows only the main window. Add only the permissions the product needs.
- **Business logic outside UI.** Put product rules in Rust or clear TypeScript modules, not inside Svelte components.
- **Separate from web.** A desktop app has its own packaging, update, and OS testing needs. Do not reuse this sample as a website blueprint.

## Not included

- No real product domain, database, updater, or installer configuration.
- No Windows, macOS, or Linux bundle or runtime test.
- No claim of validation. See the README disclaimer.
