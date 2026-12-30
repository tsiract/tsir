# Game Engine Selection

## When to use

Use this skill before initializing any new game project, when evaluating a game engine, or when a game project needs a documented engine decision. This skill is mandatory before the first project file is created. Read `docs/game-engine-comparison.md` and `docs/adr/0004-godot-default-game-engine.md` in the TSIR repository for the full decision record and comparison process.

## Mandatory behavior

Before initializing a new game project, the agent MUST ask the user which engine they want to use. Do not silently select an engine. Do not create project files or install an engine before the user answers. Do not ask again after the user has selected an engine for that project; use the engine-specific skill from then on.

Ask only after doing the research below so the question is useful.

## Selection process

1. Understand the game type, core loop, scope, and whether it is 2D, 3D, or specialized.
2. Identify target platforms and hardware constraints, including minimum RAM, GPU class, CPU class, and frame rate goals if known.
3. Research currently relevant engines from official sources. Do not rely only on a fixed list. Look for newer or increasingly relevant maintained engines that fit the game.
4. Include Godot as the default candidate unless a requirement clearly rules it out. At minimum consider Godot, Bevy, Unity, Unreal Engine, Defold, and other relevant current engines.
5. Compare candidates on the criteria below. Separate runtime resource use, editor resource use, build and compilation requirements, exported size, development experience, hardware needs, platform limits, and licensing.
6. Recommend Godot when no special requirement suggests otherwise. Present the trade-offs in plain language.
7. Ask the user to confirm Godot or choose an alternative. Record the selected engine and reason in the project ADR.
8. Load the matching engine skill after selection.

## Evaluation criteria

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

## Evidence rules

- Do not rely only on vendor claims. Use reproducible benchmarks where possible.
- Do not confuse a small exported binary with low runtime RAM use.
- If comparable benchmarks are unavailable, explicitly state the missing measurements. Do not invent figures.
- Record engine version, hardware, scene, settings, resolution, and measurement method when reporting benchmarks.
- Check current licenses, platform export restrictions, and commercial terms from official sources. Do not rely on memory.

## Recommendation shape

Give the user a short comparison:

- Game type and target platforms.
- Shortlisted engines and why each fits or does not fit.
- Runtime and editor resource concerns, or "not measured" when evidence is missing.
- Build, export, and platform limits.
- Licensing and maintenance concerns.
- Recommended engine, defaulting to Godot when appropriate.
- Clear question asking the user to confirm or choose.

## Boundaries

- Do not add Tauri to a game project automatically.
- Do not add Bevy to an ordinary desktop application automatically.
- Do not force Rust into engines with another primary language.
- Do not force Godot into projects that need another engine's capabilities.
- Keep game architecture separate from general systems architecture.
- Do not plan custom renderers, physics engines, ECS implementations, or networking layers when the engine provides suitable ones.
- Engine selection is project-specific. The user may choose a different engine for each game.

## After selection

Record in the project ADR: category, engine, version checked, target platforms, alternatives considered, reasons, missing measurements, resource risks, and licensing notes. Then create the project with the selected engine's skill.

Project structure and delivery expectations after selection:

- Organize the project with the selected engine's supported project layout, with gameplay separated from engine glue where practical.
- Select the engine skill for implementation, testing requirements, platform-specific constraints, resource optimization, and build, export, or deployment instructions.
- Provide meaningful Makefile targets for development or local run, cleanup, validation, export, and clean where supported by the engine.
- Test exported builds on each claimed platform and report runtime versus editor resource measurements separately.

## Common mistakes

- Selecting Godot or another engine without asking the user.
- Re-asking after the user already chose for that project.
- Treating Godot as mandatory or treating the candidate list as closed.
- Comparing export size as if it were runtime RAM use.
- Inventing benchmark numbers or repeating vendor claims as facts.
- Ignoring licensing or platform export limits.
- Adding a second engine or a custom engine layer without a measured need.

## Official references

- Godot: https://docs.godotengine.org/
- Bevy: https://bevyengine.org/learn/
- Unity: https://docs.unity3d.com/
- Unreal Engine: https://dev.epicgames.com/documentation/unreal-engine
- Defold: https://defold.com/manuals/

Verify current engine versions, licenses, and platform support at selection time.
