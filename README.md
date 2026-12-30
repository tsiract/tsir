# TSIR

TSIR is a product-first agentic engineering skill collection for web and mobile applications.

It helps an AI coding agent understand what a user wants to build, ask the right questions, make sound engineering decisions, modernize existing projects, and verify the result.

TSIR is not a framework, runtime, ORM, application generator, or technology ecosystem.

## Scope

TSIR covers:

- Web application development.
- Mobile application development.
- New project creation.
- Existing project modernization.
- Legacy application migration.
- Performance, maintainability, security, and architecture improvements.

TSIR does not cover desktop applications, general systems administration, or AI infrastructure.

## Technology choices

TSIR owns these decisions. A nontechnical user does not need to know the stack.

| Area | Supported choice |
| --- | --- |
| Frontend | Svelte 5, TypeScript strict mode, SSG by default, client islands for interactive parts, progressive enhancement, View Transition API, mobile-first responsive design, minimal JavaScript, accessibility, SEO |
| Backend | Option A: Cloudflare Workers + Hono (TypeScript, Bun tooling, Wrangler). Option B: Rust (stable Rust, Tokio, typed interfaces, bounded concurrency) |
| Database | SQLite and PostgreSQL. New projects start with SQLite and keep a switchable adapter boundary. Existing projects keep their database until a migration is planned. |
| Mobile | Mobile-first PWA (default recommendation when it meets the needs) or native Swift (iOS) + Kotlin (Android). No Flutter or React Native. |
| Hosting | Cloudflare-first (Workers, Workers Static Assets, D1, R2, KV). Verify current pricing and limits before promising free hosting. |

## Install TSIR into a project

The project must already exist as a directory. Use an absolute path.

```sh
make install TARGET=/absolute/path/to/project
make install TARGET=/absolute/path/to/project AGENT=claude
make install TARGET=/absolute/path/to/project AGENT=agents
```

Install destinations:

- `AGENT=claude` (or auto-detected `claude` executable): `TARGET/.claude/skills/tsir/`
- `AGENT=agents` (fallback when `claude` is not found): `TARGET/.agents/skills/tsir/`

The installer copies the complete `skills/tsir/` collection. It does not touch other skills or project files. Running it again updates the installed skill and replaces only `tsir/`.

To update: pull the latest TSIR changes, then run the same `make install` command again.

To remove TSIR from a project:

```sh
make uninstall TARGET=/absolute/path/to/project
```

The installer refuses to install into the TSIR repository itself, requires an absolute existing target directory, and reports the exact destination.

## Use TSIR

1. Open the target project in your coding agent.
2. The agent reads `skills/tsir/SKILL.md` (or `.claude/skills/tsir/SKILL.md` / `.agents/skills/tsir/SKILL.md`).
3. The agent classifies the request, loads the needed subskills, runs product discovery, agrees on decisions, plans, implements, verifies, and delivers.

The repository's root `Makefile` is only an installer. A project built with TSIR has its own `Makefile` with `make dev`, `make kill`, and `make check`.

## Repository layout

```text
Makefile
README.md
skills/tsir/
  SKILL.md                 Main product-first orchestrator
  reference/
    principles.md          Shared engineering principles
    checklists.md          Shared checklists
  <subskill>/SKILL.md      Subskills loaded on demand
```

## Maintain TSIR

- Keep `skills/tsir/SKILL.md` as the single entry point.
- Every active subskill must appear in its index.
- Every referenced file must exist.
- Do not reference removed skills.
- Keep one purpose per subskill and avoid duplicated rules.
- When you change the skill set, check that all docs agree on technology choices.
