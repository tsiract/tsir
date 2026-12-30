# Unity Game Development

## When to use

Use this skill after the user selects Unity as the game engine for a project. Do not use it to choose the engine; use `game-engine-selection` first. Read `docs/adr/0004-godot-default-game-engine.md` and `docs/game-engine-comparison.md` for the decision record.

## Rules

- Use the Unity version pinned by the project and verify current Long Term Support status, platform modules, and license terms from official sources.
- Use C# with explicit types and clear ownership. Avoid deep inheritance hierarchies and hidden global state.
- Keep MonoBehaviour components focused on one responsibility. Put reusable game rules in plain C# classes that can be tested without a scene.
- Use Unity's built-in physics, animation, UI, audio, input, and asset pipeline where they fit. Do not write custom replacements without a measured need.
- Avoid `FindObjectOfType`, expensive `GetComponent` calls in hot paths, and per-frame allocations where profiling shows cost.
- Use ScriptableObjects and serialized references deliberately. Do not use them as unvalidated global mutable stores.
- Keep editor-only code behind editor folders or conditionals so it does not ship in player builds.
- Do not force Rust into a Unity project. Use the engine's primary C# workflow.
- Keep game architecture separate from general systems or Tauri desktop patterns.

## Project structure

- Keep runtime code under clear feature or domain folders. Separate editor tooling, tests, third-party packages, and assets.
- Keep scenes small and compose behavior with prefabs where practical.
- Keep configuration and balance data in versioned assets with validation.
- Use assembly definitions where they improve compile time and boundary clarity, not for unnecessary complexity.
- Keep generated folders, build output, and local package caches out of version control.

## Resource optimization

- Measure runtime RAM and CPU on target hardware, and separately measure editor RAM, editor CPU, import time, and build time.
- Profile with Unity's profiler on a representative scene before optimizing.
- Reduce draw calls, overdraw, unnecessary realtime lights, heavy post-processing, and oversized textures where measurements justify it.
- Avoid per-frame allocations, boxing, LINQ in hot paths, and excessive instantiate/destroy churn. Use pooling where measured.
- Check build size and asset compression separately from runtime memory.
- Check editor and build machine requirements. Do not confuse a small player build with a light editor workflow.

## Testing and checks

- Use Unity Test Framework for edit-mode logic tests and play-mode integration tests where practical.
- Test core game rules in plain C# tests.
- Test input, scene loading, save/load, and failure handling.
- Build and run the player on each target platform. Editor play mode is not platform validation.
- `make check` must run the real Unity batch-mode checks available in the project, such as compilation, tests, and a build check. If batch mode needs a licensed editor, document requirements and fail clearly when unavailable.
- State any platform or device not tested.

## Platform considerations

- Install only the platform build modules the project needs.
- Desktop, mobile, web, and console targets have different input, memory, graphics API, and packaging requirements.
- Console development needs platform-specific licenses and SDKs. Verify eligibility and terms before promising support.
- Test on minimum supported hardware; editor performance is not a proxy for player performance.
- Check Unity licensing and distribution terms for the project's revenue and platform situation. Do not rely on outdated terms.

## Build and deployment

- Pin the Unity version and document required modules and packages.
- Provide meaningful Makefile targets that call Unity batch mode or documented build scripts:
  - `make dev`: runs `make kill`, then opens the project or launches the local debug build as appropriate.
  - `make kill`: stops owned Unity or game processes. Never kill unrelated processes.
  - `make check`: runs compile, tests, and a build check with real failure reporting.
  - Add `build`, `run`, `package`, and `clean` targets where supported.
- Do not create targets that pretend to work when the Unity editor is missing. Give a clear error.
- Keep credentials, signing keys, and license files out of version control.

## Common mistakes

- Putting game rules in MonoBehaviours that need a scene to test.
- Using global mutable singletons and unvalidated serialized references everywhere.
- Ignoring per-frame allocations and expensive scene lookups.
- Testing only in editor play mode and claiming platform validation.
- Ignoring Unity's license, platform module, or console requirements.
- Adding custom systems that duplicate built-in packages without a measurement.
- Committing Library, Temp, Build, or user-specific editor folders.

## Official references

- Unity documentation: https://docs.unity3d.com/
- Unity Test Framework: https://docs.unity3d.com/Packages/com.unity.test-framework@latest
- Unity profiler: https://docs.unity3d.com/Manual/Profiler.html
- Unity licensing: https://unity.com/legal

Verify current Unity version, licensing, and platform requirements at project start.
