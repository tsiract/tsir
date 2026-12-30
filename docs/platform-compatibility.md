# Platform Compatibility

This document records supported platforms, platform limits, and what validation means for each TSIR project category.

## Support matrix

| Category | Primary targets | Other supported targets | Validation requirement |
| --- | --- | --- | --- |
| Web | Modern desktop and mobile browsers | Cloudflare Workers runtime for backend | Browser checks on key sizes where practical; build and type checks in `make check` |
| Mobile PWA | iOS Safari, Android Chrome | Modern desktop browsers | Install, offline, update, and browser tests on real devices where practical |
| Native mobile | iOS with Swift | Android with Kotlin | Build and test per platform; declare unbuilt platforms |
| Systems (Rust) | Linux | macOS, Windows, containers, other targets when justified | Build and test on claimed targets; check resource use and shutdown |
| Networking (Go or Rust) | Linux servers and containers | macOS and Windows for development or edge deployment when required | Load test, resource measurement, graceful shutdown, cross-compile checks |
| Desktop (Tauri 2) | Windows, macOS, Linux | Only platforms explicitly declared | Test each supported OS: IPC permissions, file access, window behavior, packaging |
| Games (selected engine) | Target platforms declared by project | Web export, consoles, mobile only when engine and license support them | Export and run on each target; test input, performance, packaging, and memory |
| Embedded (C first) | Exact target board and MCU | Simulator or host tests for logic only | Build firmware, run host tests, flash and test on real hardware where required |

## Platform rules

- A claimed platform must be tested or explicitly marked unverified. Do not infer one platform's behavior from another.
- Keep OS-specific, hardware-specific, and WebView-specific code behind adapters.
- Use platform-native build and packaging tools. Do not hide platform errors behind scripts that always succeed.
- Record platform versions, SDK versions, and toolchain versions with test results.
- If a platform has no available test environment, state that limitation in the project README and ADR.

## Desktop platform notes

- Tauri 2 supports Windows, macOS, and Linux. System WebView versions differ. Test CSS, JavaScript features, file dialogs, and IPC on each OS.
- Use Tauri capability files to grant only the permissions the UI needs. Do not expose shell or broad filesystem permissions.
- Code signing, installers, notarization, and auto-update need platform-specific credentials and testing. Do not commit signing keys.
- Native dependencies can raise minimum OS versions. Record the minimum versions.

## Game platform notes

- Engine export templates and platform modules must be installed for each target. A missing export template is a build blocker, not a pass.
- Web exports and console exports may have different feature and licensing limits. Check current engine and platform terms.
- Test exported builds, not only editor play mode. Runtime memory and frame behavior can differ.
- A small export file does not prove low RAM or CPU consumption at runtime. Measure separately.

## Embedded platform notes

- MCU families differ in compiler, startup code, linker scripts, SDK, boot flow, debug probe, and peripheral support. Do not reuse one family's instructions blindly for another.
- Common ecosystems include ESP32, STM32, RP2040/RP2350, AVR/ATmega, ARM Cortex-M, and RISC-V microcontrollers. Always use the exact vendor SDK and board documentation.
- GPIO and peripheral behavior must be verified on the actual board. Simulators cover logic only.
- Power loss, flash wear, watchdog behavior, and brown-out behavior need hardware testing when the product depends on them.

## Cross-platform CI and local checks

- Keep deterministic checks runnable locally. Use `make check` for project quality gates.
- Use GitHub Actions or another CI only for platforms that are actually available there. State when a platform job is absent.
- Do not mark a platform as supported based only on a workflow file that has never run.
- Live model evaluations and hardware tests remain separate from deterministic checks because they need special environments or credentials.
