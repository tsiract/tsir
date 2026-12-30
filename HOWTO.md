# How to Install and Use TSIR

TSIR is a set of Markdown skill instructions for AI coding agents. It installs into an existing project folder. The agent reads the skills, asks useful questions, chooses a stack, builds the product, and verifies the result.

## Requirements

- `make` and a POSIX shell.
- `git` only for version-pinned installation.
- An AI coding agent that can read project skill files, such as Claude Code or Codex CLI.
- No package manager, Python, model API key, or hosted service is required for installation.

The target project directory must already exist.

## 1. Get TSIR

Clone the repository somewhere on your machine:

```sh
git clone git@github.com:tsiract/tsir.git
cd tsir
```

## 2. Install TSIR into your project

Run these commands from the TSIR checkout. `TARGET` must be an absolute path.

```sh
make install TARGET=/absolute/path/to/project
make install TARGET=/absolute/path/to/project AGENT=claude
make install TARGET=/absolute/path/to/project AGENT=agents
```

Where TSIR goes:

- `AGENT=claude`, or automatic `claude` detection: `TARGET/.claude/skills/tsir/`
- `AGENT=agents`, or the fallback when `claude` is not found: `TARGET/.agents/skills/tsir/`

The installer replaces only the `tsir/` directory. Other skills and project files stay unchanged. It refuses relative or missing targets and refuses to install into the TSIR repository itself.

If you do not use a terminal, ask your coding agent to read this section and run the install for you. Give it the absolute path to your project.

### Version-pinned install

Use a published Git tag. The helper clones the tag, checks it against `VERSION`, installs it, verifies the copy, and removes the temporary clone.

```sh
sh scripts/install-release.sh --version v1.1.0-rc.1 --target /absolute/path/to/project
sh scripts/install-release.sh --version v1.1.0-rc.1 --target /absolute/path/to/project --agent agents
```

No tag is published for `1.1.0-rc.1` yet. Use the `make install` commands above until a release tag exists.

### Verify the install

```sh
make version
make verify-install TARGET=/absolute/path/to/project AGENT=agents
make version TARGET=/absolute/path/to/project AGENT=agents
```

`verify-install` checks `SKILL.md`, `VERSION`, the version match with the checkout, and the number of installed `SKILL.md` files. An incomplete or invalid install is reported as an error.

### Manual install

Copy `skills/tsir/` into the agent skill directory and copy the root `VERSION` file into the copied folder as `VERSION`. See [docs/agent-compatibility.md](docs/agent-compatibility.md).

## 3. Use TSIR in your agent

Open your coding agent in the project folder. Tell it to read TSIR and then describe your product.

Example prompt:

```text
Read .agents/skills/tsir/SKILL.md and follow it.

Understand this {tsir-url} then create an Uber-like mobile app.
```

Replace `{tsir-url}` with the URL of the TSIR repository or the product reference you want. The example uses `.agents/skills/tsir/SKILL.md`; use `.claude/skills/tsir/SKILL.md` for Claude Code.

You can also start with a local project:

```text
Read .claude/skills/tsir/SKILL.md and follow it.

Understand this existing project and modernize it without losing data.
```

What happens next:

1. The agent classifies the request and reads the product skills.
2. It asks a small group of product questions. It does not repeat answered questions.
3. It proposes a product summary and a technical plan in plain language.
4. It waits for your approval before major implementation.
5. It builds the project and runs real checks.
6. It reports what passed, what failed, and what was not tested.

## Default stack and choices

TSIR uses strong defaults. You can choose a supported alternative and the agent records the reason in an architecture decision record (ADR).

| Area | Default | Supported alternatives |
| --- | --- | --- |
| Web frontend | Svelte 5 with TypeScript strict, SSG, and client islands | Vue or React when you choose them |
| Web backend | Rust with Tokio | Cloudflare Workers + Hono, Bun, Zig, or Go |
| Database | SQLite behind an adapter boundary | PostgreSQL when requirements justify it |
| Mobile | Mobile-first PWA | Native Swift for iOS, native Kotlin for Android |
| Hosting | Cloudflare-first | Self-hosted or container when requirements justify it |
| Desktop | Tauri 2 with Rust and Svelte 5 | Electron with a documented requirement |
| Games | Godot recommendation | You must choose the engine before the project starts |
| Embedded | C | C++, Rust, or another language when hardware and SDK justify it |

For example, to choose a different frontend or backend, say it in the prompt:

```text
Read .agents/skills/tsir/SKILL.md and follow it.

Build a booking web app. Use React for the frontend and Go for the backend.
```

The agent still follows the TSIR security, testing, and verification rules. It records the chosen alternatives in the project ADR.

## Update TSIR

Install the wanted version into the same target. The installer replaces only the TSIR-owned directory and keeps other skills.

```sh
# From a newer TSIR checkout:
make install TARGET=/absolute/path/to/project AGENT=agents

# Or install a specific published release tag:
sh scripts/install-release.sh --version v1.1.0-rc.1 --target /absolute/path/to/project --agent agents
```

To go back to a known-good version, run the pinned install again with the older tag. Then run `make verify-install` to confirm the installed version.

## Uninstall TSIR

```sh
make uninstall TARGET=/absolute/path/to/project
make uninstall TARGET=/absolute/path/to/project AGENT=agents
```

Uninstall removes only `TARGET/.claude/skills/tsir/` or `TARGET/.agents/skills/tsir/`. Other skills and project files stay. For a manual install, delete only the copied TSIR directory.

## Agent compatibility

See [docs/agent-compatibility.md](docs/agent-compatibility.md) for install paths, discovery behavior, limitations, permissions, and manual checks. Markdown files alone do not prove that an agent discovers or follows them. Read the actual transcript before you claim compatibility.

## Run validation yourself

Deterministic checks do not call a model and cost nothing beyond local compute.

```sh
make test              # skills, scenarios, evaluator, checker, installer, evaluation, release, standards, version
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
