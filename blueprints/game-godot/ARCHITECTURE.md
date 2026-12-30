# Architecture: Game Sample with Godot

This is a generated reference sample. It was not opened, built, or exported with Godot.

## Boundaries

| Module | Responsibility |
| --- | --- |
| `project.godot` | Project name, main scene, rendering, and display settings. |
| `scenes/main.tscn` | Scene tree and UI nodes. |
| `scripts/main.gd` | Input handling and UI state for the main scene. |

## Decisions

- **Godot with GDScript.** This follows the default recommendation only after the user confirms Godot. The mandatory engine-selection step still applies to every real game project. Record the selected engine and reason in the project ADR.
- **Small scene tree.** Keep nodes, textures, and plugins to what the product needs. Measure runtime RAM and frame behavior before adding more.
- **Gameplay separate from engine glue.** Keep pure rules testable and avoid custom renderers, physics, ECS, or networking when the engine provides them.
- **No Tauri or web framework.** A game is a separate category. Do not add desktop or web defaults to it.

## Not included

- No real game loop, assets, save system, audio, or input map for a production game.
- No exported build, runtime memory measurement, or platform test.
- No claim of validation. See the README disclaimer.
