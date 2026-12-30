<div align="center">

# TSIR

**Tiny Systems, Intelligent Runtime**

*Maximum capability. Minimum overhead.*

[How to Use TSIR](HOWTO.md) · [Architecture](docs/architecture.md) · [Technology Selection](docs/technology-selection.md) · [Skills](docs/agent-skills.md) · [Platform Compatibility](docs/platform-compatibility.md) · [Agent Compatibility](docs/agent-compatibility.md) · [Contributing](CONTRIBUTING.md)

</div>

TSIR is an agentic engineering skill system for AI coding agents. It helps an agent understand the product, make sound architecture decisions, build software, modernize existing projects, and verify the result with real checks.

TSIR is **not** a programming framework, runtime, ORM, SDK, application generator, or hosted platform. It is a collection of Markdown skill instructions and a small installer. It does not require a specific AI model and does not add a runtime, SDK, or service to a project.

## What TSIR is

An AI coding agent reads [`skills/tsir/SKILL.md`](skills/tsir/SKILL.md), then loads only the subskills that the current stage needs. A nontechnical user can describe the product they want. TSIR guides the agent to ask useful questions, choose an appropriate architecture, summarize the plan, get approval, build the project, and verify the result.

TSIR is product-first, agent-oriented, and modular. It uses strong defaults so the user does not need to know a stack. The user can choose a supported alternative, such as Vue or React instead of Svelte 5, or Bun, Zig, or Go instead of Rust for a web backend. For systems, networking, desktop, games, and embedded projects it provides strong defaults and asks the user when a choice materially changes architecture, runtime, toolchain, or deployment.

## Problem it solves

AI coding agents often start coding too early. They ask random questions, repeat answered questions, pick unapproved frameworks, add unused services, and claim success without running checks. TSIR gives an agent a clear operating procedure and a focused set of engineering skills.

TSIR helps with these problems:

- Turn a vague request into confirmed product requirements.
- Keep technology choices consistent without forcing unnecessary frameworks.
- Preserve existing data during modernization.
- Make verification evidence part of delivery.
- Measure agent behavior with repeatable evaluation cases.

## Core philosophy

**Maximum capability. Minimum overhead.**

- **Resource-efficient engineering.** Consider CPU, RAM, binary or bundle size, startup time, storage, and power use. Bound queues, caches, connections, and background work.
- **Minimal CPU and RAM consumption.** Design for modest hardware and low running cost. Measure before optimizing, and do not claim savings without evidence.
- **Fewer unnecessary dependencies.** Prefer the smallest solution that solves the real problem. Every dependency, service, and abstraction must justify its existence.
- **Practical technology choices.** Use strong defaults, not rigid requirements. Select only the technologies a project needs. Record significant choices and alternatives in an architecture decision record (ADR).
- **Explicit architecture and verification.** Keep module boundaries clear. Validate external input. Use real checks, real tests, and honest reporting. Do not use fake production implementations or silent fallbacks.

## Supported engineering domains

| Domain | Default approach |
| --- | --- |
| Web and mobile | Svelte 5 frontend by default, with Vue or React selectable; Rust backend by default, with Cloudflare Workers + Hono, Bun, Zig, or Go selectable; SQLite or PostgreSQL; mobile-first PWA or native Swift/Kotlin when needed |
| Systems development | Rust for core systems, CLI tools, workers, services, storage engines, and native integrations |
| Networking | Go by default; Rust is a fully supported alternative; other languages need a documented reason |
| Desktop applications | Tauri 2 with Rust and Svelte 5 for Windows, macOS, and Linux |
| Game development | Godot by default; Bevy, Unity, Unreal Engine, Defold, and other current engines remain selectable |
| Microcontrollers and embedded | C by default; C++, Rust, and other languages remain selectable when hardware and toolchain justify them |

## Technology boundaries and defaults

TSIR uses fixed boundaries for web and mobile work. Other domains use recommendations that a project can change with a documented reason. A project must include only the technologies it needs.

| Area | Default and supported scope |
| --- | --- |
| Systems | Rust |
| Networking | Go or Rust |
| Web frontend | **Default:** Svelte 5, TypeScript strict mode, SSG, client islands, progressive enhancement, View Transition API, mobile-first responsive design, minimal JavaScript, accessibility, SEO. **Selectable:** Vue or React when the user chooses them or a requirement justifies them. |
| Web backend | **Default:** Rust (stable Rust, Tokio, typed interfaces, bounded concurrency). **Selectable:** Cloudflare Workers + Hono (TypeScript, Bun tooling, Wrangler), Bun, Zig, or Go. Record the choice and reason in the project ADR. |
| Desktop | Tauri 2 + Rust + Svelte 5 |
| Games | Godot by default, with selectable alternatives including Bevy, Unity, Unreal Engine, Defold, and other current engines |
| Embedded | C by default |
| Databases | SQLite and PostgreSQL. New projects start with SQLite behind an adapter boundary. Existing projects keep their database until a migration is planned. |
| Mobile | Mobile-first PWA, native Swift for iOS, native Kotlin for Android |
| Hosting | Cloudflare-first: Workers, Workers Static Assets, D1, R2, KV. Verify current pricing and limits before promising free hosting. |

**Defaults are recommendations, not restrictions.** A project may choose another language, engine, or framework when its technical requirements justify it. Record the reason and trade-offs in the project ADR. Desktop apps stay separate from websites, Tauri is not added to games, and Bevy is not added to ordinary desktop applications. For a game project, the agent must research current engines and ask the user to select one before initialization.

Full standards: [Architecture](docs/architecture.md), [Technology Selection](docs/technology-selection.md), [ADRs](docs/adr/README.md), and [`skills/tsir/SKILL.md`](skills/tsir/SKILL.md).

## How the orchestrator works

[`skills/tsir/SKILL.md`](skills/tsir/SKILL.md) is the single entry point. It uses eight stages:

1. **Classify** the request and project category: new project, modernization, feature, bug fix, performance, or architecture work.
2. **Discover** the product with an adaptive interview. Inspect an existing repository first.
3. **Decide** product requirements and technology choices, with reasons and constraints.
4. **Summarize and agree** on the plan. Get approval before major implementation.
5. **Analyze and plan** tasks, structure, tests, ADRs, and the project `Makefile`.
6. **Implement** in small steps with only the needed subskills.
7. **Verify** with real checks on the selected platforms or hardware.
8. **Deliver** the result with evidence and known limitations.

For a small bug fix or a clear feature request, the agent skips the full product interview and goes to the relevant subskills. The repository root `Makefile` is an installer and test runner. A TSIR-built project has its own `Makefile` with meaningful `make dev`, `make kill`, and `make check` targets or equivalent targets for games and firmware.

## Product discovery

Product discovery is an adaptive multi-turn interview, not a fixed checklist. The agent asks in small groups, records each answer, and does not ask answered questions again. It distinguishes confirmed requirements from assumptions and stops when it has enough information to summarize the product and the plan.

Discovery covers the product, users and roles, main workflows, geography, category, mobile delivery, hosting and cost, integrations, and first-release scope. Category rules include: establish embedded target hardware before toolchain selection; make an explicit Go or Rust decision for networking; confirm a desktop app is not a website; and research current game engines and ask the user to confirm Godot or choose an alternative before initializing a game project. For an existing project, the agent reads the repository before it asks questions. See [`product-discovery`](skills/tsir/product-discovery/SKILL.md).

## New projects

For a new project, the agent classifies the category, confirms the product and technology choices, asks for approval, then builds with the selected stack:

- **Web:** Svelte 5 SSG pages and small client islands by default, with Vue or React when the user chooses them; Rust with Tokio backend by default, with Cloudflare Workers + Hono, Bun, Zig, or Go selectable; SQLite from day one behind an adapter boundary with versioned migrations; PWA or native mobile when needed.
- **Systems:** Rust first with explicit errors, bounded resources, and modular tests.
- **Networking:** Go default or Rust alternative, recorded in an ADR with workload trade-offs.
- **Desktop:** Tauri 2 with Rust, Svelte 5, typed IPC, least-privilege capabilities, and native packaging.
- **Games:** the engine selected by the user after current engine research, with Godot recommended by default.
- **Embedded:** C first after target hardware, SDK, and toolchain selection, with host tests and real hardware validation where available.

Every project includes authentication and security basics where relevant, environment examples, tests, documentation, an ADR for significant decisions, and a project `Makefile`. The result must pass its own `make check`. A good explanation without working files does not pass.

## Existing projects

For an existing project, the agent inspects real files first. It maps pages, APIs, workflows, and data. It keeps the existing database and tooling during discovery. It plans small migration steps with compatibility checks, record preservation, backup, validation, rollback, and recovery. It does not make destructive changes without explicit authorization.

## Subskills

TSIR has 44 on-demand subskills and 5 migration kits. Load a subskill only when its purpose matches the current stage. The full loading conditions are in [`skills/tsir/SKILL.md`](skills/tsir/SKILL.md).

| Group | Subskills |
| --- | --- |
| Core | `core-engineering`, `architecture`, `project-planning`, `product-discovery` |
| Frontend | `frontend-svelte5`, `frontend-ssg`, `frontend-cloudflare` |
| Backend | `backend-cloudflare-workers`, `backend-rust`, `backend-database`, `backend-sqlite`, `backend-postgres`, `backend-migrations`, `backend-projections` |
| Mobile | `mobile-pwa`, `mobile-swift`, `mobile-kotlin` |
| Systems | `rust-systems` |
| Networking | `go-networking`, `rust-networking` |
| Desktop | `tauri-desktop` |
| Games | `game-engine-selection`, `godot-game-development`, `bevy-game-development`, `unity-game-development`, `unreal-game-development`, `defold-game-development` |
| Embedded | `embedded-platform-selection`, `embedded-c-development` |
| Existing projects | `migration-and-rewriting`, `reverse-engineering`, `infrastructure-self-hosting` |
| Quality | `security`, `performance`, `testing`, `verify`, `code-review`, `find-simplifications`, `fix-ci`, `repo-hygiene`, `actions-audit` |
| Context and documents | `external-context`, `design-lineage`, `deepinit` |

The migration kits under [`skills/tsir/migration-kits/`](skills/tsir/migration-kits/legacy-discovery/SKILL.md) add focused guidance for legacy discovery, frontend modernization, backend modernization, database migration, and incremental migration. Shared reference files live in [`principles.md`](skills/tsir/reference/principles.md) and [`checklists.md`](skills/tsir/reference/checklists.md). See [Agent Skills](docs/agent-skills.md) for loading rules and maintenance.

## Booking application example

This is an illustrative walkthrough, not a recorded agent transcript.

**User:** "Create a booking app."

1. **Classify and discover.** The agent asks a small group of questions: what kind of booking, whether this is one business or a marketplace, which country or region, how confirmation and cancellation work, and what the first release includes.
2. **Remember answers.** The user says it is a small hair salon in Cebu, Philippines, with two stylists, manual confirmation, no payments, a mobile-friendly site, and low traffic. The agent uses these answers and does not ask them again.
3. **Decide.** Low traffic and a request-driven booking flow support Cloudflare Workers + Hono. The product needs a mobile-friendly web experience, so a mobile-first PWA on Svelte 5 fits. New data starts on SQLite behind an adapter boundary. Hosting is Cloudflare-first, with a note to verify current free-tier limits.
4. **Summarize and agree.** The agent gives a short product summary and technical plan in plain language, lists non-goals, and asks for approval. It does not create files yet.
5. **Plan and implement.** After approval, the agent loads frontend, backend, database, testing, and verification subskills. It builds static Svelte 5 pages with client islands, the API, versioned migrations, tests, a project `Makefile`, and docs.
6. **Verify and deliver.** It runs the project checks and reports exactly what passed, what failed, and what was not tested.

## Legacy modernization example

This is an illustrative walkthrough, not a recorded transcript.

**User:** "Modernize this legacy PHP CRM without losing data."

1. **Inspect first.** The agent uses `reverse-engineering` and `migration-and-rewriting` to read the real repository. It finds PHP + SQLite, pages for dashboard, contacts, and deals, APIs for contacts and deals, and staff and manager workflows.
2. **Ask informed questions.** The agent asks about data volume, backups, maintenance windows, and which URLs or integrations must keep working. It does not ask questions the code already answers.
3. **Preserve first.** It keeps the existing database during planning, maps each page, API, workflow, and compatibility requirement, and plans backup, validation, rollback, and small migration tasks.
4. **Agree on a plan.** The agent summarizes the target Svelte 5 frontend, a supported backend, the existing SQLite database, and a phased cutover. It waits for approval.
5. **Migrate safely.** After approval, it implements one slice at a time, checks records and behavior, and does not run destructive actions without explicit authorization.

## Getting started

TSIR installs into an existing project directory. The installer copies `skills/tsir/` into the agent skill directory and writes a derived `VERSION` file. It replaces only the `tsir/` directory and leaves other skills and project files alone.

Full setup steps, usage examples, updates, and uninstall are in [HOWTO.md](HOWTO.md).

### Install TSIR

Run `make install TARGET=/absolute/path/to/project` from a TSIR checkout. Add `AGENT=claude` for `.claude/skills/tsir/` or `AGENT=agents` for `.agents/skills/tsir/`. Version-pinned installs use `scripts/install-release.sh`.

### Update TSIR

Install the wanted version into the same target. The installer replaces only the TSIR-owned directory and keeps other skills.

### Uninstall TSIR

Run `make uninstall TARGET=/absolute/path/to/project`. It removes only the TSIR-owned skill directory. See [HOWTO.md](HOWTO.md) for the full commands and verification steps.

### Use TSIR

Open your agent in the project folder and ask it to read the installed `SKILL.md`. Example:

```text
Read .agents/skills/tsir/SKILL.md and follow it.
Understand this {tsir-url} then create an Uber-like mobile app.
```

See [HOWTO.md](HOWTO.md) for more examples and the supported frontend and backend choices.

## Agent compatibility

See [docs/agent-compatibility.md](docs/agent-compatibility.md) for install paths, discovery behavior, limitations, permissions, and manual checks.

| Target | Path | Status in this release candidate |
| --- | --- | --- |
| Claude Code | `.claude/skills/tsir/` | Installer behavior verified. Actual loading NOT VERIFIED here. |
| Codex CLI | `.agents/skills/tsir/` | File layout verified. Actual loading NOT VERIFIED here. |
| Other coding agents | `.agents/skills/tsir/` or manual | Not verified. Check the agent's own skill support. |

Markdown files alone do not prove that an agent discovers or follows them. Read the actual transcript before you claim compatibility.

## Run validation

Deterministic checks do not call a model and cost nothing beyond local compute.

```sh
make test              # skills, scenarios, evaluator, checker, installer, evaluation unit tests, release tests, phase 6 standards, version check
make check-docs        # README sections and relative documentation links
make check-version     # VERSION, CHANGELOG, release notes, Makefile agreement
make test-standards    # Phase 6 standards, ADRs, skills, and audit records
make test-blueprints   # build and test blueprints when their toolchains exist; print SKIP honestly
make eval-static       # deterministic evaluation and repository checks
make eval-report       # JSON and Markdown report with baseline comparison
make test-release      # pinned install, update, revert, uninstall, archive reproducibility
make release-archive   # build dist/tsir-<version>.tar.gz and SHA-256 checksum
```

Live evaluation needs a real agent adapter and a rubric judge. It can cost model credits:

```sh
make eval-live SCENARIO=quick-smoke
make eval-live SCENARIO=critical-gate
```

Without an adapter, `make eval-live` exits 2 and records `NOT RUN`. It never marks a run as passed. See [tests/evaluation/README.md](tests/evaluation/README.md) and [tests/acceptance/README.md](tests/acceptance/README.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/maintenance.md](docs/maintenance.md). Use conventional commits. Do not bypass the commit hook with `--no-verify`. Report security issues as described in [SECURITY.md](SECURITY.md). Community behavior rules are in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Versioning and releases

The root `VERSION` file is the single authoritative version. TSIR uses Semantic Versioning and Git tags in the form `v<version>`. Each release has notes in `docs/releases/v<version>.md` (format: [docs/releases/README.md](docs/releases/README.md)) and an entry in [CHANGELOG.md](CHANGELOG.md).

The current candidate is `1.1.0-rc.1`. It is **not published** as a GitHub release, and no tag exists for it. Read [docs/release-readiness.md](docs/release-readiness.md) for the checklist, verification evidence, and blockers. Read [docs/versioning.md](docs/versioning.md) for the full policy. Semantic versioning describes TSIR's own contracts; it does not guarantee compatibility with every agent or model.

The release workflow validates the tag against `VERSION`, reruns deterministic checks, builds a reproducible archive and checksum, and publishes a GitHub release only when the tag is pushed. It refuses to replace an existing release or tag.

## License

TSIR is released under the MIT License. See [LICENSE](LICENSE).

## Repository layout

```text
VERSION                    Single authoritative version
CHANGELOG.md               Release history
README.md                  Public starting point
HOWTO.md                   Install, update, uninstall, and usage examples
Makefile                   Installer, validation, and release targets
skills/tsir/               Orchestrator, 44 subskills, 5 migration kits, and references
docs/                      Architecture, technology selection, compatibility, embedded, development, project creation, skills, ADRs, versioning, maintenance, releases, readiness
scripts/                   Pinned install, archive builder, docs and version checks
tests/acceptance/          Deterministic acceptance and live scenario runner
tests/evaluation/          Multi-turn evaluation and regression system
tests/release/             Release workflow tests
blueprints/                Verified references and sample blueprints; shared contracts and migration utility
TASKS.md                   Repository task inventory and audit findings
.checkpoint.md             Authoritative interruption and recovery record
.github/                   Validation, live evaluation, release workflows, templates
```

## Known limitations of this release candidate

- Live agent sessions are NOT RUN. Actual skill loading in Claude Code and Codex is not verified here.
- Reference blueprints cover web (Cloudflare Workers and Rust), native iOS (Swift host build and 46 checks), native Android (core JVM tests), Rust systems CLI, and Go networking gateway. The Android app build needs an Android SDK and prints SKIP without it; iOS simulator and device runs need Xcode. Blueprints are not included in the release archive allowlist.
- Desktop (Tauri 2) and game (Godot) blueprints are generated samples with disclaimers. They were not built, packaged, or exported because their toolchains are not installed here. The embedded C core passes host-simulated tests; no target board or hardware validation exists. See [blueprints/README.md](blueprints/README.md), [TASKS.md](TASKS.md), and [.checkpoint.md](.checkpoint.md).
- Evaluation keyword checks are heuristics. Read transcripts and reviewer notes for ambiguous cases.

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version: 1.1.0-rc.1](https://img.shields.io/badge/version-1.1.0--rc.1-blue.svg)](docs/releases/v1.1.0-rc.1.md)
[![Release status: not published](https://img.shields.io/badge/release%20status-not%20published-lightgrey.svg)](docs/release-readiness.md)

</div>
