# Bevy Game Development

## When to use

Use this skill after the user selects Bevy as the game engine for a Rust-native game project. Do not use it to choose the engine; use `game-engine-selection` first. Read `docs/adr/0004-godot-default-game-engine.md` and `docs/game-engine-comparison.md` for the decision record.

## Rules

- Use stable Rust and a pinned Bevy version. Verify current Bevy release, Rust toolchain requirement, and feature flags before setup.
- Bevy is an ECS-first engine. Design around components, resources, systems, and schedules instead of fighting the ECS with object hierarchies.
- Keep gameplay data as components and resources with explicit types. Avoid global mutable state and hidden side effects between systems.
- Use system sets, run conditions, and explicit scheduling where order matters. Do not rely on accidental system order.
- Keep plugins focused. Split project code into plugins for real capabilities, not one plugin per tiny type.
- Avoid unnecessary dynamic dispatch, archetype churn, and per-frame allocations in hot systems.
- Use Bevy's built-in rendering, input, audio, UI, and asset systems when they fit. Do not add a second engine layer without a measured reason.
- Do not force Bevy into an ordinary desktop application. A desktop app default is Tauri 2 unless the user has a documented reason for Bevy.
- Keep game architecture separate from Tauri and general systems patterns.
- Do not build a custom renderer or physics layer when Bevy or a maintained plugin provides what the game needs.

## Project structure

- Keep `main.rs` thin: build the app, add plugins, and start.
- Organize modules by gameplay feature. Keep components, systems, and resources near the feature that owns them.
- Keep reusable plugins and pure logic independent from engine startup where practical.
- Keep assets organized and generated build output out of version control.
- Document required Bevy feature flags and optional plugins.

## Resource optimization

- Measure runtime RAM and CPU, build times, binary size, startup time, and load time on target hardware.
- Compile times are a major Bevy cost. Keep a bounded workspace, limit feature flags, and use dynamic linking or split crates only where they help the workflow.
- Avoid spawning entities every frame, unnecessary queries, excessive change detection triggers, and unbounded asset duplication.
- Profile with Bevy diagnostics and Rust profiling tools before optimizing.
- Do not assume a Bevy binary is small or fast by default; measure the actual build and scene.
- Test with release builds for performance claims.

## Testing and checks

- Unit test pure gameplay logic outside Bevy where practical.
- Use Bevy's app and ECS test patterns for systems, resources, and events.
- Test startup, scene transitions, input handling, save/load, and failure paths.
- Test exported builds on each claimed platform.
- `make check` runs `cargo fmt --check`, `cargo clippy`, tests, and a release build check.
- State platforms and performance conditions not tested.

## Platform considerations

- Verify Bevy's current platform support and any required system libraries per OS.
- Linux, macOS, and Windows builds have different toolchains, graphics backends, and packaging needs.
- Web, mobile, and console targets may need extra tooling or may not be fully supported by the current Bevy ecosystem. Verify before promising them.
- Test GPU and driver differences on target hardware.
- Record minimum rustc version and native dependencies.

## Build and deployment

- Pin the Rust toolchain and Bevy version in project documentation.
- Keep build profiles explicit. Use release optimization settings appropriate for development and distribution.
- Provide meaningful Makefile targets:
  - `make dev`: runs `make kill`, then runs the local debug build or dev tooling.
  - `make kill`: stops owned game processes. Never kill unrelated processes.
  - `make check`: runs format, clippy, tests, and a release build check.
  - Add `run`, `build-release`, `package`, and `clean` targets where supported.
- Package platform builds with the platform's normal native tools or a maintained Bevy packaging path. Document signing and distribution steps.
- Keep credentials and signing keys out of version control.

## Common mistakes

- Fighting the ECS with deep ownership hierarchies or global mutable state.
- Ignoring system ordering and change detection, causing subtle frame bugs.
- Adding many Bevy features or plugins without checking compile time, binary size, and runtime cost.
- Selecting Bevy for a simple desktop utility with no game or ECS need.
- Claiming mobile, web, or console support from the engine's reputation without checking current support.
- Testing only debug builds and claiming performance.
- Duplicating engine capabilities with custom systems without measurement.

## Official references

- Bevy documentation: https://bevyengine.org/learn/
- Bevy examples: https://bevyengine.org/examples/
- Bevy API documentation: https://docs.rs/bevy/
- Rust documentation: https://doc.rust-lang.org/

Verify current Bevy version, Rust requirement, platform support, and license at project start.
