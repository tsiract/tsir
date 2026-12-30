# Sample Blueprint: 2D Game with Godot

> **Sample only. Not opened, built, or exported here.**
>
> This blueprint is generated as a reference sample of the TSIR game default recommendation: Godot with GDScript. The machine that produced it has no Godot editor or export templates, so no game was opened, run, or exported.
>
> The game engine choice is still mandatory. Before initializing a real game project, the agent must research current engines and ask the user to confirm Godot or select another engine. This sample assumes the user confirmed Godot. It is not proof that Godot is the right engine for every game.

## What the sample shows

- A minimal `project.godot` for a Godot 4 project.
- One main scene with a label and a counter button.
- A small GDScript script separated from engine scenes where practical.
- A `Makefile` with `dev`, `kill`, `check`, `export`, and `clean` targets.
- Resource-conscious defaults: no unnecessary nodes, textures, or plugins.

The sample is a tiny counter, not the shared booking contract. It demonstrates the project shape and Makefile targets only.

## Layout

```text
project.godot          Godot 4 project settings
scenes/main.tscn       Main scene
scripts/main.gd        Scene behavior in GDScript
Makefile               dev, kill, check, export, clean
```

## Setup

Requirements when you decide to validate it:

- Godot 4 editor or command-line binary on `PATH`.
- Export templates for each claimed target platform.

```sh
make check
make dev
```

## Commands

| Command | Purpose |
| --- | --- |
| `make dev` | Stop old runner processes, then open the project in the Godot editor or run it. |
| `make kill` | Stop only the Godot process started by this project. |
| `make check` | Check that the sample files exist, and run Godot validation when available; print `SKIP` otherwise. |
| `make export` | Export a build when Godot and export templates exist; print `SKIP` otherwise. |
| `make clean` | Stop local work and remove `.godot` and export output. |

## Verification status

- Static sample files: present.
- Godot import or editor run: **NOT RUN**.
- Runtime memory or frame measurements: **NOT RUN**.
- Exported builds for any platform: **NOT RUN**.

Do not claim engine validation, runtime resource use, or exported builds until the project is run and exported with the real Godot toolchain on each claimed platform.
