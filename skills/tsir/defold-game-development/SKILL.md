# Defold Game Development

## When to use

Use this skill after the user selects Defold as the game engine for a project, especially for lightweight 2D games. Do not use it to choose the engine; use `game-engine-selection` first. Read `docs/adr/0004-godot-default-game-engine.md` and `docs/game-engine-comparison.md` for the decision record.

## Rules

- Use a pinned Defold version. Verify current editor, engine, extension, and platform support from official sources.
- Use Lua for gameplay logic. Keep code clear and typed by convention and validation tests where practical.
- Keep game objects, message passing, and collections explicit. Avoid spawning unnecessary game objects and message traffic.
- Use Defold's built-in rendering, physics, input, audio, particle, and GUI systems where they fit. Do not add a custom engine layer without a measured need.
- Keep native extensions small and justified. Each extension adds build, platform, and maintenance cost.
- Do not force Rust into a Defold project unless a specific native extension requirement justifies it.
- Defold is a 2D-focused choice. Verify 3D capability and community support before selecting it for a 3D game.
- Keep game architecture independent from Tauri and general systems patterns.

## Project structure

- Keep collections, game objects, scripts, and assets organized by gameplay feature.
- Keep shared modules in a clear library path. Avoid circular message dependencies.
- Keep generated build output, editor caches, and local extension build artifacts out of version control.
- Document required extensions, dependencies, and native build setup.

## Resource optimization

- Measure runtime RAM, CPU, frame time, startup time, and exported build size on target hardware.
- Measure editor RAM and CPU separately from runtime cost.
- Bound game objects, particles, physics bodies, and message frequency. Measure before optimizing.
- Control texture and audio size and compression for target platforms.
- Avoid unnecessary native extensions and large unused assets.
- Profile with Defold's profiler and target-device measurements. Do not confuse small builds with low runtime memory.

## Testing and checks

- Use Defold's test tooling or headless tests for logic where practical.
- Test input, collection loading, save/load, and failure paths.
- Build bundles and run them on each claimed platform. Editor preview is not exported platform validation.
- `make check` runs the real project validation and bundle/build check available in the project. Fail clearly when the editor or tools are unavailable.
- State platforms and devices not tested.

## Platform considerations

- Verify current Defold platform support and native extension support per target.
- Desktop, web, mobile, and console targets have different bundle, input, and extension constraints.
- Native extensions can break cross-platform builds. Test each target when extensions are used.
- HTML5/web exports have browser and memory limits. Test on target browsers and devices.
- Record minimum platform versions and bundle requirements.

## Build and deployment

- Pin Defold editor/engine version and document required extensions and tools.
- Provide meaningful Makefile targets using Defold's CLI or documented project scripts:
  - `make dev`: runs `make kill`, then opens the editor or launches the local build for iterative work.
  - `make kill`: stops owned Defold or game processes. Never kill unrelated processes.
  - `make check`: runs validation, tests where available, and a bundle/build check.
  - Add `bundle`, `run`, and `clean` targets where supported.
- Keep credentials, signing keys, and provisioning files out of version control.

## Common mistakes

- Creating too many game objects or per-frame messages without profiling.
- Adding native extensions without checking every target platform.
- Testing only in the editor preview and claiming exported validation.
- Treating Defold's lightweight reputation as proof of low runtime memory without measuring.
- Selecting Defold for a 3D project without checking current capability and ecosystem.
- Committing build output or editor caches.
- Adding a custom renderer or physics layer that duplicates engine features.

## Official references

- Defold manuals: https://defold.com/manuals/
- Defold API reference: https://defold.com/ref/stable/
- Defold examples: https://defold.com/examples/
- Defold license: https://defold.com/license/

Verify current Defold version, platform support, and license at project start.
