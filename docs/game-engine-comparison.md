# Game Engine Comparison and Selection Record

Review date: 2026-12-30. This is a decision guide, not a benchmark report. Verify current versions, licenses, platform support, and measurements when you start a game project. Do not copy stale numbers into a project ADR.

## Decision

Godot is the official default recommendation for new game projects. The agent must still ask the user to confirm Godot or choose another engine before project initialization. Bevy, Unity, Unreal Engine, Defold, and other relevant maintained engines remain selectable. The list of alternatives is not closed.

See `docs/adr/0004-godot-default-game-engine.md`.

## Candidate overview

| Engine | Primary language | Best fit | Main trade-offs to check |
| --- | --- | --- | --- |
| Godot | GDScript; C#, C++, or GDExtension where justified | 2D and 3D independent games, fast iteration, low-friction editor | Verify runtime performance on target hardware, export template availability, console export conditions, and plugin needs |
| Bevy | Rust | Rust-native gameplay and ECS-driven projects | Younger ecosystem than mature commercial engines; check editor workflow, platform export maturity, compile times, and available plugins |
| Unity | C# | Broad 2D/3D commercial projects, large asset and plugin ecosystem | Check editor and runtime resource use, licensing terms, build size, platform modules, and runtime fees or distribution terms |
| Unreal Engine | C++ and Blueprints | High-fidelity 3D, large worlds, advanced rendering | Check editor and runtime RAM/CPU needs, build and compile requirements, package size, and licensing terms |
| Defold | Lua | Lightweight 2D games and focused exports | Check 3D support limits, plugin ecosystem, platform support, and team familiarity |
| Other engines | Varies | A game-specific requirement, emerging engine, or specialized platform | Research current maintenance, license, platform support, benchmarks, and community. Do not ignore a newer engine that fits better |

## Evaluation criteria and priorities

| Criterion | Priority |
| --- | --- |
| Runtime RAM consumption | Very high |
| Runtime CPU consumption | Very high |
| Editor RAM consumption | High |
| Editor CPU consumption | High |
| Cross-platform support | Very high |
| 2D development | High |
| 3D development | High |
| Build output size | High |
| Development experience | High |
| Ecosystem and community | High |
| Licensing and commercial restrictions | High |
| Extensibility | Medium |
| Asset and plugin ecosystem | Medium |

Evaluate these separately:

- Engine runtime resource use.
- Editor resource use.
- Build and compilation requirements.
- Exported application size.
- Actual development experience.
- Hardware requirements.
- Platform-specific limitations.
- Licensing and distribution restrictions.

Do not confuse a small exported binary with low runtime RAM use. Editor memory can be high even when runtime memory is low. A large editor download or long first compile can still be the right trade-off for a complex project.

## Research process for a new game

1. Identify the game category: 2D, 3D, simulation, narrative, multiplayer, mobile, desktop, web, or specialized.
2. Identify target platforms and hardware constraints. Include minimum RAM, GPU or integrated graphics needs, CPU class, and target frame rate if known.
3. Check current engine releases and maintenance status from official sources. Look for engines beyond the fixed list when the game has special needs.
4. Shortlist at least two credible engines. Include Godot as the default candidate unless a requirement clearly rules it out.
5. Evaluate each candidate with the criteria table. Use official docs for supported platforms, current license terms, and export requirements.
6. Look for reproducible benchmarks that match the game type and target hardware. Prefer independent tests with stated scene, hardware, resolution, and build settings. Do not rely only on vendor marketing.
7. If comparable benchmarks are missing, write "not measured" and list what needs measurement. Do not invent numbers.
8. Recommend an engine in plain language: fit, resource cost, platform support, licensing, and main risk.
9. Ask the user to confirm Godot or select another engine before initializing the project.
10. Record the selected engine, alternatives, reasons, and missing measurements in the project ADR.

## Minimal measurements to request or run when hardware is available

- Runtime RAM and CPU during a representative gameplay scene at target resolution and frame rate.
- Editor RAM and CPU with the project open and during a normal edit/play cycle.
- Clean build time and incremental build time.
- Build toolchain disk requirements.
- Exported package size per target platform.
- Cold start time and load time for the main scene.
- Performance on the minimum supported hardware.

Keep benchmark method and version details with the results so another person can repeat them. If the target hardware is unavailable, state that validation is incomplete.

## Game architecture boundaries

- Do not add Tauri to a game project automatically.
- Do not add Bevy to an ordinary desktop application automatically.
- Do not force Rust into Unity, Unreal, Defold, or Godot projects.
- Do not add a custom renderer, physics engine, ECS, or networking layer when the engine already gives a suitable one.
- Keep gameplay code separate from engine-specific glue where practical, but do not build a second framework around the engine.
- Use the engine's supported build, export, test, and clean workflow in the project Makefile.

## Official references

- Godot documentation: https://docs.godotengine.org/
- Godot license: https://godotengine.org/license/
- Bevy documentation: https://bevyengine.org/learn/
- Unity documentation: https://docs.unity3d.com/
- Unreal Engine documentation: https://dev.epicgames.com/documentation/unreal-engine
- Defold manuals: https://defold.com/manuals/
- Defold license: https://defold.com/license/

Check the current official pages at selection time. Licenses and platform terms can change.
