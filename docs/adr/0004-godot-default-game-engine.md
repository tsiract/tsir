# ADR 0004: Godot Default Game Engine with Explicit User Selection

- Status: Accepted
- Date: 2026-12-30
- Scope: new multi-platform game projects

## Context

TSIR needs a game engine default that balances capability, resource use, licensing, and an independent development workflow. Engine choice strongly changes the language, editor, build pipeline, runtime resources, platform support, and licensing of a game project. It must be a project-level choice, not a silent default.

See `docs/game-engine-comparison.md` for the comparison guide and research process.

## Decision

Godot is the official default recommendation for new game projects. Before initializing a new game project, the agent MUST research currently relevant engines and ask the user to confirm Godot or choose an alternative. Do not initialize the project before the user answers. Do not ask again after the user has selected an engine for that project.

Available alternatives include, but are not limited to:

1. Godot: default recommendation.
2. Bevy: Rust-native game development.
3. Unity: mature ecosystem and broad commercial capabilities.
4. Unreal Engine: advanced 3D and high-fidelity rendering.
5. Defold: lightweight option, particularly for 2D games.
6. Other relevant, actively maintained engines identified during current research.

The list is not fixed. Research the current engine landscape for each new game and include newer or increasingly relevant engines when they fit better.

## Why Godot is the default

- Open-source and permissively licensed.
- Mature visual editor.
- Supports 2D and 3D development.
- Cross-platform development and export support.
- Practical workflow for independent developers.
- Does not require Rust as the primary game language.
- Balanced features, usability, and resource consumption.
- A strong default when no special requirement points to another engine.

## Engine evaluation criteria

Priority is part of the decision:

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

Evaluate runtime resource use, editor resource use, build and compilation requirements, exported application size, development experience, hardware requirements, platform limits, and licensing separately. Do not confuse a small exported binary with low runtime RAM use. Do not rely only on vendor claims. Use reproducible benchmarks where available; if measurements are missing, state that they are missing instead of inventing figures.

## When alternatives should be selected

- **Bevy** when the project is Rust-native, gameplay benefits from its ECS model, the team accepts its ecosystem and workflow maturity, and Rust is desired for the game itself.
- **Unity** when the project needs its broad ecosystem, asset store, plugin support, C# workflow, or commercial pipeline.
- **Unreal Engine** when high-fidelity 3D rendering, large worlds, or advanced Unreal features are central and the hardware and team can support it.
- **Defold** when a lightweight 2D-focused workflow and focused export targets are a better fit.
- **Other engines** when current research shows a maintained engine that better fits the game's platform, language, rendering, or resource needs.
- **Godot** remains the recommendation when no special requirement rules it out.

Record the chosen engine and reasons in the project ADR. The user may choose a different engine for each project.

## Technical trade-offs and resource considerations

- Godot has a smaller commercial ecosystem than Unity or Unreal for some genres. Check plugin and asset needs.
- Bevy is Rust-native but has a younger editor and ecosystem. Check compile times, export maturity, and plugin coverage.
- Unity and Unreal have broader commercial features but can have higher editor and runtime resource needs. Check current licensing and platform terms.
- Defold is lightweight and 2D-focused. Check 3D and extension limits.
- Runtime RAM and CPU must be measured on target hardware with a representative scene. Editor RAM and CPU are separate costs.
- Build time, toolchain disk use, export templates, and bundle size are separate from runtime resource use.

## Game architecture boundaries

- Do not add Tauri to a game automatically.
- Do not add Bevy to an ordinary desktop application automatically.
- Do not force Rust into engines with another primary language.
- Do not force Godot into projects that require another engine's specific capabilities.
- Keep game architecture independent from general-purpose systems architecture.
- Do not create custom renderers, physics engines, ECS implementations, or networking layers when the selected engine provides suitable ones.

## Platform limitations

- Verify supported target platforms and export templates for the selected engine version.
- Console, mobile, and web exports may need extra modules, licenses, or platform approval.
- Test exported builds on each target platform. Editor play mode is not proof of exported behavior.
- Check current engine and platform licensing terms before distribution.

## Maintenance implications

- Pin the engine version in project documentation and project settings.
- Record engine upgrades and export toolchain changes in the project changelog or ADR.
- Keep engine-generated files and build output out of version control as appropriate.
- Re-run platform builds and resource checks after engine upgrades.

## References

- Godot documentation: https://docs.godotengine.org/
- Godot license: https://godotengine.org/license/
- Bevy documentation: https://bevyengine.org/learn/
- Unity documentation: https://docs.unity3d.com/
- Unreal Engine documentation: https://dev.epicgames.com/documentation/unreal-engine
- Defold manuals: https://defold.com/manuals/

Verify current versions, platform support, and licensing at selection time.
