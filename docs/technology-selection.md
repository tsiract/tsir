# Technology Selection Guidelines

This document explains how to choose technologies without turning TSIR defaults into a rigid framework.

## Principles

- Strong default, project-specific choice.
- Select only what the project needs.
- Prefer the simplest technology that meets product, platform, resource, and maintenance requirements.
- Record significant choices in an ADR in the project.
- Preserve existing project decisions when they are sound. Do not rewrite working code to match a default.
- Ask the user only when a choice changes architecture, runtime, toolchain, deployment, or cost.
- Do not ask the user to choose something TSIR owns, such as the web frontend framework.

## Selection order

1. Classify the project category: systems, networking, desktop, game, embedded, web, mobile, or a justified combination.
2. Establish the product goal, users, target platforms or hardware, and resource limits.
3. Check whether an existing codebase already makes the decision. Preserve it unless there is a real problem.
4. Apply the category default from `docs/architecture.md`.
5. Check alternatives only when a requirement, constraint, or measurable trade-off justifies them.
6. Ask the user to confirm a material choice, especially game engine and embedded hardware.
7. Write the choice, reason, alternatives considered, and consequences in the project ADR.
8. Scaffold only the selected stack. Do not add unused frameworks for hypothetical future needs.

## Decision guide

### Systems development

Default: Rust. Choose another language only when a specific requirement makes it better. Examples of a valid reason: a required library or platform SDK exists only in another language, or a maintenance constraint requires an existing team language. "It is faster to write" is not enough when the project is short-lived or the dependency cost is high. Record the unmet Rust requirement and the migration or maintenance consequence.

### Networking

Default: Go. Use Rust when the project already uses Rust, when memory or latency requirements and existing dependencies favor Rust, or when a measured resource or safety requirement makes Rust better. Use another language only with a documented technical reason. Do not run Go and Rust together without a clear boundary and measurable benefit.

Evaluate both languages on CPU, memory, concurrency model, latency and throughput, deployment footprint, development and maintenance complexity, ecosystem, and cross-compilation targets. Do not claim one is faster or smaller without measurement for the actual workload.

### Desktop

Default: Tauri 2 with Rust and Svelte 5. Tailwind CSS may be used where appropriate. Use typed Tauri commands and events, least-privilege capabilities, and native platform bundles.

Electron is allowed only when a documented requirement cannot reasonably be met by Tauri. Examples include a required browser feature not available in the Tauri WebView on a target platform, or a mandated existing ecosystem that cannot be replaced. Record the specific blocker. Do not choose Electron only because it is familiar.

Do not add Tauri to a website. A desktop app is a separate product category with its own build, packaging, update, and platform testing needs.

### Games

Default recommendation: Godot. The agent must ask the user to confirm Godot or select another engine before initializing a game project. Research current engines instead of relying only on a fixed list. Use `game-engine-selection` and `docs/game-engine-comparison.md`.

Consider at minimum Godot, Bevy, Unity, Unreal Engine, Defold, and any other relevant actively maintained engine found in current research. The choice depends on 2D versus 3D, target platforms, hardware limits, runtime and editor resource use, build and export needs, licensing, team experience, and required engine features.

Do not silently select an engine. Do not ask again after the user selects one for that project.

### Embedded and microcontrollers

Default: C. Alternatives: C++, Rust, or another language when the hardware, SDK, toolchain, and resource requirements justify it. Establish the exact board, MCU, architecture, RAM, flash, peripherals, debug and flash method, and vendor SDK before choosing the implementation language.

Do not force Rust when the official SDK is C-first and Rust support is incomplete. Do not force C when the vendor supports a safer or more productive language well. Record toolchain and SDK versions in the project.

### Web and mobile

Use the existing fixed TSIR web and mobile boundaries in `docs/architecture.md`. Do not mix project-category defaults into ordinary web apps without a clear architectural boundary.

## Project ADR minimum content

Every ADR has:

- Title and status.
- Date and decision makers or source.
- Project category and target platforms or hardware.
- Context and constraints.
- Decision.
- Alternatives considered and why they were not selected.
- Technical trade-offs.
- Resource considerations: CPU, RAM, binary or bundle size, build time, storage, power where relevant.
- Platform limitations.
- Maintenance implications.
- References to official documentation and versions checked.

Use `docs/adr/README.md` as the index and template.
