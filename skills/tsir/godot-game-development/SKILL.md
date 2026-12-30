# Godot Game Development

## When to use

Use this skill after the user selects Godot as the game engine for a project. Do not use it to choose the engine; use `game-engine-selection` first. Read `docs/adr/0004-godot-default-game-engine.md` and `docs/game-engine-comparison.md` in the TSIR repository for the decision record and comparison criteria.

## Rules

- Godot is the default recommendation, not a mandatory engine. Follow the user's confirmed selection.
- Use the Godot version pinned in the project. Verify current stable release and export templates from official sources.
- Keep gameplay logic in clear nodes, scenes, and scripts. Do not build a second framework around the engine.
- Prefer GDScript for most gameplay unless C#, C++, or GDExtension gives a measured or ecosystem reason. Do not force Rust into a Godot project.
- Use typed GDScript where practical. Validate external data, save files, and network input.
- Keep scene and resource dependencies explicit. Avoid hidden global state and fragile node paths.
- Keep editor-only tools under `addons/` or tool scripts and out of exported builds where possible.
- Use Godot's built-in physics, navigation, animation, audio, UI, and resource systems when they fit. Do not write custom replacements without a measured reason.
- Keep game-specific architecture independent from Tauri, Bevy, or general systems patterns.
- Do not add a custom renderer or networking layer when Godot provides a suitable one.

## Project structure

- Organize by gameplay feature or scene domain, not by file type alone.
- Keep reusable scenes and scripts separate from project-specific configuration.
- Keep assets organized and avoid duplicates and unused large files.
- Keep generated exports, caches, and local editor state out of version control.
- Document the main scene, input map, autoloads, and export presets.

## Resource optimization

- Measure runtime RAM and CPU on target hardware with a representative scene. Editor memory is a separate cost.
- Check draw calls, node count, physics bodies, particles, textures, audio streams, and script work on hot paths.
- Use instancing, visibility ranges, occlusion, and level-of-detail features where they fit.
- Avoid loading large scenes or assets you do not need. Stream or lazy-load where practical.
- Measure export size separately from runtime memory. Do not confuse the two.
- Profile before optimizing. Record engine version, target hardware, resolution, and settings.

## Testing and checks

- Run the project headless or through the engine's supported test tooling for logic tests where practical.
- Test input, scene transitions, save/load, pause, and failure paths.
- Test exported builds on each claimed target platform, not only editor play mode.
- Check runtime memory, frame behavior, load time, and package size on minimum supported hardware when available.
- `make check` runs engine validation, project tests, and a build or export check where supported.
- State what was not tested on real target hardware.

## Platform considerations

- Install export templates for each target. A missing template is a build failure.
- Web, desktop, mobile, and console exports have different features and limits. Verify console and platform terms separately.
- Test input differences: keyboard, mouse, gamepad, touch.
- Check GPU, graphics API, and minimum OS requirements for each target.
- Do not claim console or mobile support without the required templates and licenses.

## Build and deployment

- Use Godot's CLI with a pinned engine binary in scripts where practical.
- Provide meaningful Makefile targets:
  - `make dev`: runs `make kill`, then opens the editor or launches the local debug build as appropriate for iterative work.
  - `make kill`: stops owned editor or game processes and releases owned resources. Never kill unrelated processes.
  - `make check`: runs validation, tests, and a build/export check.
  - Add `export`, `run`, `clean`, and platform-specific targets where supported.
- Keep export templates, signing keys, and credentials out of version control.
- Document export presets and required SDKs or templates.

## Common mistakes

- Locking node paths or globals everywhere instead of clean scene boundaries.
- Ignoring typed GDScript and validation for save data or network input.
- Treating a small export file as proof of low runtime memory use.
- Testing only in the editor and claiming exported platform validation.
- Adding Rust or GDExtension where GDScript is sufficient, or adding a custom engine layer.
- Committing `.godot` cache or exported builds.
- Adding Tauri to wrap a game when the engine already exports to desktop.

## Official references

- Godot documentation: https://docs.godotengine.org/
- GDScript reference: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/
- Exporting projects: https://docs.godotengine.org/en/stable/tutorials/export/
- Godot license: https://godotengine.org/license/

Verify the current Godot version, export templates, and platform terms for the project.
