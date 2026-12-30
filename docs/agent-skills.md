# Agent Skills Documentation

TSIR ships reusable agent skills. The source of truth in this repository is `skills/tsir/`. Installation copies or links them into the agent skill directory used by the target tool, normally `.agents/skills/tsir/` (with `.claude/skills/tsir/` and other supported locations documented in `docs/agent-compatibility.md`).

Do not create a second copy under `.agents/skills/` inside this repository. That directory is an install destination, not a source tree. Add or edit skills in `skills/tsir/`, index them in `skills/tsir/SKILL.md`, and verify with the repository checks.

## Structure

- `skills/tsir/SKILL.md`: orchestrator, scope, technology defaults, workflow stages, and subskill index.
- `skills/tsir/<name>/SKILL.md`: one focused skill with a `## When to use` section.
- `skills/tsir/reference/`: shared principles and checklists used by many skills.
- `skills/tsir/migration-kits/<kit>/SKILL.md`: five focused migration kits that extend `migration-and-rewriting`.

Every active subskill folder must have `SKILL.md` and must appear in the main index. Every referenced `reference/*.md` file must exist. Do not create empty skills or skills that only restate their name.

## Skill format requirements

Each skill must cover, where relevant:

- When the skill should be used.
- Technology and architecture rules.
- Project structure recommendations.
- Resource optimization guidelines.
- Testing requirements.
- Platform-specific considerations.
- Build and deployment instructions.
- Common mistakes to avoid.
- References to official documentation.

Keep game engine skills engine-specific. Keep embedded skills hardware-aware. Do not assume all MCU families share a toolchain or SDK. Do not duplicate large parts of `docs/architecture.md` in every skill; include the actionable decision rules and point to the authoritative project documents.

## Skill loading map

| Skill | Load when |
| --- | --- |
| `architecture` | Defining or reviewing system boundaries, module structure, or category architecture |
| `product-discovery` | New product, vague request, or decisions about category, engine, hardware, mobile delivery, or hosting |
| `project-planning` | New project setup, task planning, deliverables, or Makefile design |
| `core-engineering` | Every request |
| `backend-rust` | Web backend uses the default Rust with Tokio |
| `backend-cloudflare-workers` | Web backend selected as Cloudflare Workers + Hono |
| `backend-web-alternatives` | Web backend selected as Bun, Zig, or Go |
| `frontend-svelte5` | Web or desktop UI uses the default Svelte 5 |
| `frontend-vue-react` | User chose Vue or React for a web frontend |
| `rust-systems` | Systems software, CLI tools, workers, engines, or native Rust code |
| `go-networking` | Networking service or infrastructure choosing the default Go stack |
| `rust-networking` | Networking project choosing Rust or comparing Go and Rust |
| `tauri-desktop` | Tauri 2 desktop application design, implementation, and packaging |
| `game-engine-selection` | Evaluating engines or starting any new game project |
| `godot-game-development` | Selected engine is Godot |
| `bevy-game-development` | Selected engine is Bevy |
| `unity-game-development` | Selected engine is Unity |
| `unreal-game-development` | Selected engine is Unreal Engine |
| `defold-game-development` | Selected engine is Defold |
| `embedded-c-development` | Embedded or microcontroller firmware in C, including C-first hardware |
| `embedded-platform-selection` | Choosing or validating MCU, board, SDK, compiler, toolchain, and flash/debug setup |

Other existing skills cover evaluation, design, security, performance, testing, verification, migrations, and maintenance. Use only the skills the current work needs. Follow the main workflow in `skills/tsir/SKILL.md`.

## Migration kits

The five focused kits under `skills/tsir/migration-kits/` are loaded with `migration-and-rewriting` when the current step matches:

| Kit | Use for |
| --- | --- |
| `migration-kits/legacy-discovery` | Evidence-based inventory of pages, APIs, data, integrations, and deployment before planning. |
| `migration-kits/frontend-modernization` | Page mapping and replacement using the Svelte 5 static-page and island standard. |
| `migration-kits/backend-modernization` | Route, workflow, and job mapping with parity checks and explicit side effects. |
| `migration-kits/database-migration` | Schema and data moves, including SQLite to PostgreSQL, with backup, verification, and rollback. |
| `migration-kits/incremental-migration` | Small, reversible slices with feature flags, routing boundaries, and stop conditions. |

The kits do not replace the main migration skill's approval and safety rules, and they do not duplicate its full workflow.

## Game engine skills

The selection skill is mandatory before initializing a new game project. Engine skills are loaded after the user chooses the engine:

- Godot is the default recommendation.
- Bevy is the Rust-native alternative.
- Unity, Unreal Engine, Defold, and other engines remain selectable.
- Do not force Rust into Unity, Unreal, Defold, or Godot.
- Do not add Tauri to a game or Bevy to an ordinary desktop application.

Engine research must consider current availability, not only a fixed list. Resource evaluation separates runtime and editor costs and build/export costs. Do not invent benchmarks.

## Embedded skills

`embedded-platform-selection` runs before final toolchain or language selection. `embedded-c-development` applies when the firmware is C-based. They must stay hardware-aware: ESP32, STM32, RP2040/RP2350, AVR, ARM Cortex-M, and RISC-V do not share one toolchain or SDK. C is the default; C++, Rust, and other languages may be selected with documented reasons. Do not claim hardware validation without real target testing.

## Skills versus shared architecture

- `docs/architecture.md` is the master technology standard.
- `docs/adr/` holds the five Phase 6 architecture decisions and their reasons.
- `docs/technology-selection.md`, `docs/platform-compatibility.md`, `docs/game-engine-comparison.md`, and `docs/embedded-development.md` hold category-specific evaluation rules.
- Skills provide concise operational guidance and loading conditions.
- If a skill and the architecture document disagree, fix the contradiction. Do not let agents follow conflicting rules.

## Maintenance and validation

When adding or changing a skill:

1. Add or update `skills/tsir/<name>/SKILL.md` with `## When to use`.
2. Add or update its row in the index in `skills/tsir/SKILL.md`.
3. Keep shared principles in `skills/tsir/reference/` when multiple skills need them.
4. Check that no retired skill name is referenced and no unsupported web technology is recommended. Svelte 5, Vue, React, Rust, Cloudflare Workers + Hono, Bun, Zig, and Go are supported for web.
5. Run `make check-docs`, `make test-standards`, and the rest of `make test`.
6. Update `TASKS.md` and `.checkpoint.md` when the change is part of repository work.

The deterministic checks verify file presence, index consistency, required sections, and absence of known contradictions. They do not prove that a live agent follows every rule. Live model validation remains separate and must be reported honestly.
