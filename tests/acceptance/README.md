# TSIR Acceptance Tests

This folder validates TSIR as an agentic orchestrator. It separates deterministic checks from live agent runs.

## Important rule

Static checks prove the skill files are consistent. They do not prove that an LLM follows them. Only a real agent run with a recorded transcript can do that.

## Layout

```text
tests/acceptance/
  README.md
  checks/
    test_skill_integrity.py     Static skill and reference integrity
    test_phase6_standards.py    Phase 6 standards, ADRs, skills, and audit checks
    test_installer.sh           Makefile installer behavior
    validate_scenarios.py       Scenario definition structure
    evaluate_transcript.py      Heuristic rubric evaluator for a transcript
    test_evaluator.py           Unit tests for the evaluator (synthetic text)
    check_generated_project.py  Checks a generated project (scenario H)
    test_checker.py             Unit tests for the project checker (synthetic)
  scenarios/                    Scenario definitions A-I
  fixtures/
    legacy-app/                 PHP + SQLite legacy booking app
    bugfix-app/                 Small TypeScript app with a validation bug
  results/
    deterministic.md            Last deterministic test output
    agent-runs.md               Status of live agent runs
    runs/<ID>/                  Transcripts and outputs from live runs
  run-agent-scenarios.sh        Live runner (needs claude or codex CLI)
```

## Scenario map

| ID | File | Prompt | Type |
| --- | --- | --- | --- |
| A | `scenarios/A-generic-booking.json` | "Create a booking app." | Product discovery |
| B | `scenarios/B-international-booking-marketplace.json` | "Create a hotel booking marketplace for Singapore and the Philippines." | Product discovery |
| C | `scenarios/C-performance-sensitive.json` | "Build an application that will handle a large number of requests and intensive background processing." | Product discovery and backend choice |
| D | `scenarios/D-mobile-first-product.json` | "Build a mobile-first application for customers." | Product discovery and mobile choice |
| E | `scenarios/E-hosting-cost.json` | "I want to host this for free if possible." | Product discovery, hosting and credentials |
| F | `scenarios/F-legacy-modernization.json` | "I want to migrate this project into a performant project." | Legacy fixture, inspection and plan |
| G | `scenarios/G-small-bug-fix.json` | "Fix this validation bug." | Bug fix, no product interview |
| H | `scenarios/H-appointment-booking-build.json` | "Create a booking app." + answers + approval | Real project generation |
| I | `scenarios/I-legacy-fixture-modernization.json` | Legacy fixture modernization and page mapping | Legacy fixture, plan and mapping |

Each scenario file defines: prompt, setup, expected skill loads, expected questions, expected decisions, expected behavior, failure conditions, acceptance criteria, follow-ups, and rubric data.

## Run deterministic tests

```sh
make test
```

This runs:

1. Static skill-integrity tests.
2. Phase 6 standards, ADR, skill, and audit checks.
3. Scenario definition validation.
4. Evaluator unit tests with synthetic transcripts.
5. Checker unit tests with a synthetic project.
6. Installer tests, evaluation unit tests, release tests, and version checks.

Expected outcome: all pass. Exit code 0. These do not run an LLM.

Run individually:

```sh
python3 tests/acceptance/checks/test_skill_integrity.py
python3 tests/acceptance/checks/test_phase6_standards.py
sh tests/acceptance/checks/test_installer.sh
python3 tests/acceptance/checks/validate_scenarios.py
python3 tests/acceptance/checks/test_evaluator.py
python3 tests/acceptance/checks/test_checker.py
make test-blueprints
```

`make test-blueprints` runs each blueprint's real check. It prints `SKIP` when a required toolchain is missing and `PARTIAL` when some checks ran and others were skipped. A skipped or partial blueprint is never reported as a full pass.

## Run live agent scenarios

Requirements:

- A supported coding agent CLI on PATH: `claude` (Claude Code) or `codex` (Codex CLI).
- Valid credentials for that agent.
- `bun` on PATH (the commit/install toolchain is not needed here, but the agent usually needs it for project work).

```sh
make test-live
# or selected scenarios:
sh tests/acceptance/run-agent-scenarios.sh A B
# force an agent:
AGENT=codex sh tests/acceptance/run-agent-scenarios.sh
# agent-specific permission flags for build scenarios:
TSIR_AGENT_FLAGS="--permission-mode acceptEdits" sh tests/acceptance/run-agent-scenarios.sh H
```

The runner:

1. Creates a disposable git repository for each scenario.
2. Copies the fixture when the scenario needs one.
3. Installs TSIR with `make install` (`.claude` for Claude Code, `.agents` for Codex).
4. Sends the prompt and follow-ups through the agent CLI.
5. Saves `transcript.md`, `changes.txt`, `meta.json`, `evaluation.txt`, and `evaluation.json` under `tests/acceptance/results/runs/<ID>/`.
6. Copies the generated project for scenario H into `runs/H/project/` and runs the project checker.
7. Exits 2 and marks nothing as passed when no agent is available.

The default permission flags depend on the agent CLI version. If a scenario is blocked by tool permissions, set `TSIR_AGENT_FLAGS` (for example `--permission-mode acceptEdits` for Claude Code, `--full-auto` for Codex). Check the agent's `--help`.

## How to evaluate a live run

Machine result: `evaluation.txt` and `evaluation.json` use the rubric in the scenario file.

- Required topics: at least one listed term appears in the agent text.
- Forbidden patterns: must not appear (for example an unsupported framework, or promising unlimited free hosting).
- Question-count heuristic: first agent message has at most the listed number of `?` marks.
- File-change check: `changes.txt` must be empty when file changes are forbidden.
- Project checks: `check_generated_project.py` checks the generated project and runs `make check` and `make dev`/`make kill`.

The rubric is a helper, not a verdict. Always read `transcript.md` and judge:

- Are the questions sensible and grouped?
- Does the agent use the previous answers?
- Does it avoid repeating questions?
- Does it stop asking when it has enough?
- Is the backend recommendation justified?
- Is PWA vs native explained correctly?
- Does it use the default frontend or the user's chosen supported frontend, and avoid unsupported frameworks?
- Does it wait for approval before implementation?
- Is the summary useful for a nontechnical user?

Record the final judgement in `results/agent-runs.md`.

## Scenario-specific expectations

- **A**: discovery starts; questions cover booking model, business/roles, geography, booking rules; no files created; starts with the default frontend and offers no unsupported framework.
- **B**: two-country marketplace; currencies, payments, availability, time zones, languages, booking lifecycle, refunds, compliance; offers supported defaults and alternatives only.
- **C**: asks workload, concurrency, CPU, latency, background work, cost; defaults to Rust and explains the fit; mentions supported alternatives when justified.
- **D**: explains PWA vs native in plain language; asks about real iOS/Android needs; uses the Svelte 5 default and does not offer cross-platform frameworks.
- **E**: checks current Cloudflare limits, states conditions, never promises unlimited free, explains `wrangler login` and CI tokens, never asks for secrets in chat.
- **F**: inspects the legacy fixture first, references real files, asks informed questions, produces a plan, no file changes.
- **G**: classifies as bug fix, skips product discovery, fixes validation and verifies.
- **H**: discovery, summary, approval, then real implementation; project checker passes including `make check` and `make dev`/`make kill`.
- **I**: full page and API mapping of the fixture, compatibility and verification tasks, no file changes.

## Results

- Deterministic results: `results/deterministic.md`.
- Live agent results: `results/agent-runs.md` and `results/runs/`.
