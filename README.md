# TSIR

**An agentic engineering skill system that helps AI coding agents understand products, make architecture decisions, build web and mobile applications, and modernize existing projects.**

## What TSIR is

TSIR is a collection of Markdown skill instructions and a small installer. An AI coding agent reads `skills/tsir/SKILL.md`, then loads only the subskills that the current stage needs. A nontechnical user can describe the product they want. TSIR guides the agent to ask useful questions, choose a supported architecture, summarize the plan, get approval, build the project, and verify the result.

TSIR is product-first. It is agent-oriented. It is modular. It owns the technology choices so the user does not need to know a stack.

## What TSIR is not

TSIR is not:

- A programming language.
- A web framework.
- An ORM.
- A backend runtime.
- An application hosting service.
- A conventional application generator.

TSIR does not require a specific AI model. It does not add a runtime, SDK, or hosted platform to a project.

## Problem it solves

AI coding agents often start coding too early. They ask random questions, repeat answered questions, pick unapproved frameworks, add unused services, and claim success without running checks. TSIR gives an agent a clear operating procedure and a small set of engineering skills.

TSIR helps with these problems:

- Turn a vague request into confirmed product requirements.
- Keep supported technology choices consistent.
- Preserve existing data during modernization.
- Make verification evidence part of delivery.
- Measure agent behavior with repeatable evaluation cases.

## How the orchestrator works

`skills/tsir/SKILL.md` is the single entry point. It uses eight stages:

1. **Classify** the request: new project, modernization, feature, bug fix, performance, or architecture work.
2. **Discover** the product with an adaptive interview. Inspect an existing repository first.
3. **Decide** the product, mobile, backend, database, hosting, security, and performance requirements.
4. **Summarize and agree** on the plan. Get approval before major implementation.
5. **Analyze and plan** tasks, structure, tests, and the project `Makefile`.
6. **Implement** in small steps with only the needed subskills.
7. **Verify** with real checks and tests.
8. **Deliver** the result with evidence and known limitations.

For a small bug fix or a clear feature request, the agent skips the full product interview and goes to the relevant subskills. The repository root `Makefile` is an installer and test runner. A TSIR-built project has its own `Makefile` with `make dev`, `make kill`, and `make check`.

## Technology boundaries

TSIR owns these decisions. The agent must not offer unsupported alternatives.

| Area | Supported scope |
| --- | --- |
| Frontend | Svelte 5, TypeScript strict mode, SSG, client islands, progressive enhancement, View Transition API, mobile-first responsive design, minimal JavaScript, accessibility, SEO |
| Backend | Cloudflare Workers + Hono (TypeScript, Bun tooling, Wrangler) **or** Rust (stable Rust, Tokio, typed interfaces, bounded concurrency) |
| Databases | SQLite and PostgreSQL. New projects start with SQLite behind an adapter boundary. Existing projects keep their database until a migration is planned. |
| Mobile | Mobile-first PWA, native Swift for iOS, native Kotlin for Android. No Flutter and no React Native. |
| Hosting | Cloudflare-first: Workers, Workers Static Assets, D1, R2, KV. Verify current pricing and limits before promising free hosting. |

Do not add a technology outside this scope without a deliberate architecture revision and a version decision. See `skills/tsir/SKILL.md` for the full rules.

## Product discovery

Product discovery is an adaptive multi-turn interview, not a fixed checklist. The agent asks in small groups, records each answer, and does not ask answered questions again. It distinguishes confirmed requirements from assumptions. It stops when it has enough information to summarize the product and the plan.

Discovery covers the product, users and roles, main workflows, geography, mobile delivery, hosting and cost, integrations, and first-release scope. For an existing project, the agent reads the repository before it asks questions. See the `product-discovery` subskill in `skills/tsir/product-discovery/SKILL.md`.

## New projects

For a new project, the agent confirms the product, asks for approval, then builds with:

- Svelte 5 SSG pages and small client islands.
- Cloudflare Workers + Hono or Rust with Tokio, based on workload evidence.
- SQLite from day one behind an adapter boundary, with versioned migrations.
- PWA or native mobile when the product needs it.
- Authentication and security basics, environment examples, tests, documentation, and a project `Makefile`.

The result must pass its own `make check`. A good explanation without working files does not pass.

## Existing projects

For an existing project, the agent inspects real files first. It maps pages, APIs, workflows, and data. It keeps the existing database and tooling during discovery. It plans small migration steps with compatibility checks, record preservation, backup, validation, rollback, and recovery. It does not make destructive changes without explicit authorization.

## Subskills

Load a subskill only when its purpose matches the current stage. The full loading conditions are in the table in `skills/tsir/SKILL.md`.

| Group | Subskills |
| --- | --- |
| Core | `core-engineering`, `architecture`, `project-planning`, `product-discovery` |
| Frontend | `frontend-svelte5`, `frontend-ssg`, `frontend-cloudflare` |
| Backend | `backend-cloudflare-workers`, `backend-rust`, `backend-database`, `backend-sqlite`, `backend-postgres`, `backend-migrations`, `backend-projections` |
| Mobile | `mobile-pwa`, `mobile-swift`, `mobile-kotlin` |
| Existing projects | `migration-and-rewriting`, `reverse-engineering`, `infrastructure-self-hosting` |
| Quality | `security`, `performance`, `testing`, `verify`, `code-review`, `find-simplifications`, `fix-ci`, `repo-hygiene`, `actions-audit` |
| Context and documents | `external-context`, `design-lineage`, `deepinit` |

Shared reference files live in `skills/tsir/reference/principles.md` and `skills/tsir/reference/checklists.md`.

## Booking application example

This example shows how TSIR handles a broad request. It is an illustrative walkthrough, not a recorded agent transcript.

**User:** "Create a booking app."

1. **Classify and discover.** The agent does not pick a framework. It asks a small group of questions: what kind of booking, whether this is one business or a marketplace, which country or region, how confirmation and cancellation work, and what the first release includes.
2. **Remember answers.** The user says it is a small hair salon in Cebu, Philippines, with two stylists, manual confirmation, no payments, a mobile-friendly site, and low traffic. On the next turn the agent uses these answers and does not ask them again.
3. **Decide.** Low traffic and a request-driven booking flow support Cloudflare Workers + Hono. The product needs a mobile-friendly web experience, so a mobile-first PWA on the Svelte 5 frontend fits. New data starts on SQLite behind an adapter boundary. Hosting is Cloudflare-first, with a note to verify current free-tier limits.
4. **Summarize and agree.** The agent gives a short product summary and technical plan in plain language. It lists non-goals, such as no payments and no recurring bookings. It asks for approval. It does not create files yet.
5. **Plan and implement.** After approval, the agent loads frontend, backend, database, testing, and verification subskills. It builds static Svelte 5 pages with client islands, the API, versioned migrations, tests, a project `Makefile`, and docs.
6. **Verify and deliver.** It runs the project checks and reports exactly what passed, what failed, and what was not tested.

## Legacy modernization example

This example shows how TSIR handles an existing PHP CRM. It is illustrative, not a recorded transcript.

**User:** "Modernize this legacy PHP CRM without losing data."

1. **Inspect first.** The agent uses `reverse-engineering` and `migration-and-rewriting` to read the real repository. It finds PHP + SQLite, pages for dashboard, contacts, and deals, APIs for contacts and deals, and staff and manager workflows.
2. **Ask informed questions.** The agent asks about data volume, backups, maintenance windows, and which URLs or integrations must keep working. It does not ask questions the code already answers.
3. **Preserve first.** It keeps the existing database during planning. It maps each page, API, workflow, and compatibility requirement. It plans backup, validation, rollback, and small migration tasks.
4. **Agree on a plan.** The agent summarizes the target Svelte 5 frontend, a supported backend, the existing SQLite database, and a phased cutover. It waits for approval.
5. **Migrate safely.** After approval, it implements one slice at a time, checks records and behavior, and does not run destructive actions without explicit authorization.

## Install TSIR

### If you do not use a terminal

Ask your AI coding agent to read the "Install TSIR" section of this README and install TSIR into your project. Give it the absolute path to your project. The agent can run the commands for you. The normal destinations are `.claude/skills/tsir/` for Claude Code and `.agents/skills/tsir/` for general agent skills.

### Requirements

- `make` and a POSIX shell.
- `git` only for version-pinned installation.
- A target project directory that already exists.
- No package manager, no Python requirement for install, and no model API key for install.

### Standard install

Run these commands from a TSIR checkout. `TARGET` must be an absolute path.

```sh
make install TARGET=/absolute/path/to/project
make install TARGET=/absolute/path/to/project AGENT=claude
make install TARGET=/absolute/path/to/project AGENT=agents
```

Destinations:

- `AGENT=claude`, or automatic `claude` detection: `TARGET/.claude/skills/tsir/`
- `AGENT=agents`, or the fallback when `claude` is not found: `TARGET/.agents/skills/tsir/`

The installer copies the skill collection and writes a derived `VERSION` file into the installed directory. It replaces only the `tsir/` directory. It does not touch other skills or project files. It refuses to install into the TSIR repository itself, refuses relative or missing targets, and reports incomplete existing destinations before replacement.

### Version-pinned install

To install a specific release, use a tag. This clones the tag into a temporary directory, checks the tag against `VERSION`, installs it, verifies the installed copy, and deletes the temporary clone.

```sh
sh scripts/install-release.sh --version v1.0.0-rc.1 --target /absolute/path/to/project
sh scripts/install-release.sh --version v1.0.0-rc.1 --target /absolute/path/to/project --agent agents
```

Without the helper script, the same Git-based workflow is:

```sh
tmp=$(mktemp -d)
git clone --depth 1 --branch v1.0.0-rc.1 https://github.com/tsiract/tsir.git "$tmp/tsir"
make -C "$tmp/tsir" install TARGET=/absolute/path/to/project AGENT=agents
rm -rf "$tmp"
```

You can also download a release archive from the GitHub release page, extract it, and run `make install` from the extracted folder.

### Verify the installed version

```sh
make version
make verify-install TARGET=/absolute/path/to/project AGENT=agents
make version TARGET=/absolute/path/to/project AGENT=agents
```

`verify-install` checks `SKILL.md`, `VERSION`, the version match with the checkout, and the number of installed `SKILL.md` files. An incomplete or invalid installation is reported as an error.

### Manual install

Copy `skills/tsir/` into the agent's skill directory and copy the root `VERSION` file into the copied folder as `VERSION`. See [docs/agent-compatibility.md](docs/agent-compatibility.md).

## Update TSIR

Update by installing the wanted version into the same target. The installer replaces only the TSIR-owned directory and keeps other skills.

```sh
# From a newer TSIR checkout:
make install TARGET=/absolute/path/to/project AGENT=agents

# Or install a specific release:
sh scripts/install-release.sh --version v1.0.0-rc.1 --target /absolute/path/to/project --agent agents
```

To go back to a known-good version, run the pinned install again with the older tag. Then run `make verify-install` to confirm the installed version. The installer reports a warning when an existing destination is incomplete or invalid before it replaces only that TSIR directory.

## Uninstall TSIR

```sh
make uninstall TARGET=/absolute/path/to/project
make uninstall TARGET=/absolute/path/to/project AGENT=agents
```

Uninstall removes only `TARGET/.claude/skills/tsir/` or `TARGET/.agents/skills/tsir/`. Other skills and project files stay. For a manual install, delete only the copied TSIR directory.

## Agent compatibility

See [docs/agent-compatibility.md](docs/agent-compatibility.md) for install paths, discovery behavior, limitations, permissions, and manual checks. Summary:

| Target | Path | Status in this release candidate |
| --- | --- | --- |
| Claude Code | `.claude/skills/tsir/` | Installer behavior verified. Actual loading NOT VERIFIED here. |
| Codex CLI | `.agents/skills/tsir/` | File layout verified. Actual loading NOT VERIFIED here. |
| Other coding agents | `.agents/skills/tsir/` or manual | Not verified. Check the agent's own skill support. |

Markdown files alone do not prove that an agent discovers or follows them. Read the actual transcript before you claim compatibility.

## Run validation

Deterministic checks do not call a model and cost nothing beyond local compute.

```sh
make test              # skills, scenarios, evaluator, checker, installer, evaluation unit tests, release tests, version check
make check-docs        # README sections and relative documentation links
make check-version     # VERSION, CHANGELOG, release notes, Makefile agreement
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

The current candidate is `1.0.0-rc.1`. It is **not published** as a GitHub release. Read [docs/release-readiness.md](docs/release-readiness.md) for the checklist, verification evidence, and blockers. Read [docs/versioning.md](docs/versioning.md) for the full policy. Semantic versioning describes TSIR's own contracts; it does not guarantee compatibility with every agent or model.

The release workflow validates the tag against `VERSION`, reruns deterministic checks, builds a reproducible archive and checksum, and publishes a GitHub release only when the tag is pushed. It refuses to replace an existing release or tag.

## License

TSIR is released under the MIT License. See [LICENSE](LICENSE).

## Repository layout

```text
VERSION                    Single authoritative version
CHANGELOG.md               Release history
README.md                  Public starting point
Makefile                   Installer, validation, and release targets
skills/tsir/               Orchestrator, subskills, and references
docs/                      Versioning, compatibility, maintenance, releases, readiness
scripts/                   Pinned install, archive builder, docs and version checks
tests/acceptance/          Phase 2 deterministic acceptance and live scenario runner
tests/evaluation/          Phase 4 multi-turn evaluation and regression system
tests/release/             Release workflow tests
.github/                   Validation, live evaluation, release workflows, templates
```

## Known limitations of this release candidate

- Live agent sessions are NOT RUN. Actual skill loading in Claude Code and Codex is not verified here.
- The baseline evaluation shows four accepted static gaps from incomplete Phase 3 work: mobile iOS blueprint, mobile Android blueprint, shared SQLite-to-PostgreSQL utility, and migration kits. The tested web reference blueprints are committed under `blueprints/`, but they are not included in the release archive allowlist.
- Evaluation keyword checks are heuristics. Read transcripts and reviewer notes for ambiguous cases.
