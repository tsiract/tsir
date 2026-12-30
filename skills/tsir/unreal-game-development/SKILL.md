# Unreal Engine Game Development

## When to use

Use this skill after the user selects Unreal Engine as the game engine for a project. Do not use it to choose the engine; use `game-engine-selection` first. Read `docs/adr/0004-godot-default-game-engine.md` and `docs/game-engine-comparison.md` for the decision record.

## Rules

- Use the pinned Unreal Engine version. Verify current release, platform support, toolchain versions, and licensing terms from official sources.
- Use C++ for performance-critical, reusable, or testable gameplay code. Use Blueprints for prototyping, editor wiring, and designer-facing logic where they fit.
- Do not build core systems in Blueprints when C++ gives clearer boundaries, testability, or measurable performance.
- Keep C++ classes focused and use Unreal's reflection, garbage collection, and ownership conventions correctly.
- Use Unreal's built-in rendering, physics, animation, networking, audio, and UI systems where they fit. Do not add a custom engine layer without a measured need.
- Keep gameplay code separate from engine-specific glue where practical. Avoid unnecessary Singletons and cross-system dependencies.
- Check source builds versus launcher/installed engine builds. Source builds enable more control but have heavier setup and compile requirements.
- Do not force Rust into an Unreal project or add Tauri to a game.
- Keep game architecture independent from general systems patterns.

## Project structure

- Use a clear `Source/` layout by module and feature. Keep modules bounded and meaningful.
- Keep Blueprint assets organized and documented. Avoid duplicated Blueprint logic that belongs in a shared C++ base or component.
- Keep generated folders, intermediate build files, derived data cache, and local binaries out of version control.
- Keep configuration and assets versioned deliberately. Document required plugins.

## Resource optimization

- Measure runtime RAM, CPU, GPU, frame time, load time, and package size on target hardware.
- Separately measure editor RAM/CPU and compile/build time. Unreal projects can have heavy editor and compile costs even when the runtime target is efficient.
- Use Unreal Insights and profiling tools before optimizing.
- Check Nanite, Lumen, and other advanced features against the target hardware. Do not enable them by default if the project cannot run them well.
- Control asset size, texture settings, shader permutations, and unnecessary plugin content.
- Measure packaged builds, not only editor PIE. Do not confuse package size with runtime memory.

## Testing and checks

- Use Unreal's automation and testing framework for C++ and game tests where practical.
- Keep pure gameplay logic testable outside heavy engine setup where practical.
- Test packaged builds on each target platform. Editor PIE is not platform validation.
- Test input, loading, save/load, network behavior where relevant, and failure paths.
- `make check` must run the real available checks: compile or build target, automation tests, and a configured build/package validation where supported. Fail clearly when the engine or platform SDK is missing.
- State hardware and platforms not tested.

## Platform considerations

- Install the platform toolchain and SDK for each target. Windows, macOS, Linux, and console builds have different requirements.
- Console development needs platform approval and SDK access. Verify before promising it.
- Shader and graphics API behavior can differ by platform. Test on real hardware.
- Record minimum hardware requirements and expected package size.
- Check Unreal licensing and royalty terms for the project's use. Do not rely on outdated terms.

## Build and deployment

- Pin Unreal version, compiler, platform SDK, and required plugins.
- Provide meaningful Makefile targets wrapping Unreal's real build and automation tools:
  - `make dev`: runs `make kill`, then opens the project or launches a local debug build for the chosen workflow.
  - `make kill`: stops owned Unreal editor or game processes. Never kill unrelated processes.
  - `make check`: runs build, tests, and a packaging check where supported.
  - Add `build`, `package`, `run`, and `clean` targets.
- Do not fake targets when the engine is missing. Report the missing prerequisite.
- Keep credentials, signing keys, and platform SDK secrets out of version control.

## Common mistakes

- Mixing large Blueprint logic with C++ without clear ownership.
- Ignoring Unreal object lifetime and garbage collection rules.
- Testing only in editor PIE and claiming platform or package validation.
- Enabling heavy rendering features without checking minimum hardware.
- Treating editor and compile resource cost as if it were runtime cost.
- Adding plugins or custom rendering code without measuring need.
- Promising console support without platform approval and SDK access.

## Official references

- Unreal Engine documentation: https://dev.epicgames.com/documentation/unreal-engine
- Unreal Engine C++ API: https://dev.epicgames.com/documentation/en-us/unreal-engine/API
- Unreal Engine automation testing: https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine
- Unreal Engine licensing: https://www.unrealengine.com/licensing-terms

Verify current Unreal version, platform tools, and licensing terms at project start.
