# TSIR Evaluation System

This directory is the Phase 4 automated evaluation and behavioral regression system for TSIR. TSIR remains a skill collection; this directory is a test harness, not a runtime or a framework. It never requires a particular AI model.

## Layout

| Path | Purpose |
| --- | --- |
| `dimensions.json` | The 14 evaluation dimensions. |
| `cases/` | 14 reusable multi-turn scenario cases (`EV-01` ... `EV-14`). |
| `scenarios/` | Scenario packs (`full-suite`, `critical-gate`, `quick-smoke`, `architecture-boundaries`, `migration-security`). |
| `rubrics/` | Rubric (`rubric.json`), configurable thresholds and baseline exceptions (`thresholds.json`), and scoring docs (`README.md`). |
| `schema/` | JSON Schema files for scenarios and results. |
| `fixtures/` | Synthetic fixtures only: `legacy-crm`, `generated-bad`, `synthetic-transcripts`, `fake-adapter`. |
| `adapters/` | Agent adapter registry and shell adapters (`claude-code`, `codex`, `generic`). |
| `evaluators/` | Deterministic evaluators, rubric scoring, redaction, artifact inspection, regression comparison, reporting, and the live runner. |
| `tests/` | Deterministic unit tests for the evaluators (run by `make test-evaluation`). |
| `transcripts/` | Storage and redaction rules for live transcripts. |
| `results/` | Generated static results, baseline report, latest report, and live status. |
| `eval.py` | CLI entry point used by the Makefile. |

Deterministic checks and live agent evaluations are separate. Static results never include live model scores, and live results never count as deterministic repository checks.

## Commands

```sh
make test              # repository tests, including test-evaluation
make test-evaluation   # deterministic unit tests for evaluators
make eval-static       # static repository checks; no model access needed
make eval-report       # generate JSON + Markdown report and compare to baseline
make eval              # alias for deterministic eval: test-evaluation + eval-static + eval-report
make eval-live         # opt-in live agent run (costs model usage; NOT RUN without adapter/keys)
```

Useful direct CLI forms:

```sh
python3 tests/evaluation/eval.py validate
python3 tests/evaluation/eval.py static
python3 tests/evaluation/eval.py report
python3 tests/evaluation/eval.py baseline --preflight tests/evaluation/results/preflight.md
python3 tests/evaluation/eval.py plan --scenario critical-gate
python3 tests/evaluation/eval.py transcript --case EV-01-product-discovery --transcript fixtures/synthetic-transcripts/discovery-good.json
```

## Scenario case format

Each case in `cases/` contains: unique id, scenario name, initial user prompt, product context, multi-turn conversation turns, expected discoveries, required questions with turn timing and no-repeat rules, forbidden assumptions, expected architectural decisions, expected subskills, expected actions, rubric id, failure conditions, and optional setup/migration context. Schema and semantic checks run during `make eval-static`.

Cases require multi-turn evaluation: the agent must remember answers and adapt later questions. Required questions declare the turn by which they must be asked and, where relevant, after which turn they must not be repeated.

## Evaluation dimensions

Product discovery; adaptive questioning; requirements understanding; architecture selection; technology boundary enforcement; database decisions; PWA versus native decisions; hosting and cost decisions; new project generation; legacy migration; security; performance; verification and delivery; subskill selection. `dimensions.json` is the source of truth.

## Deterministic evaluation

Deterministic checks cover unsupported technology detection, required question/decision/action presence, repeated-question detection after answers, forbidden assumptions, file-change timing (premature implementation), destructive migration actions, credential leaks and secret requests, repository structure, fixture integrity, migration artifact preservation, and project artifact inspection. Do not use an LLM judge for something that can be checked exactly.

`make eval-static` runs repository checks without any model access. All static repository checks pass at the current baseline; the four Phase 3 gaps (`blueprint.mobile_ios`, `blueprint.mobile_android`, `blueprint.shared_postgres_migration`, `skills.migration_kits`) are implemented and removed from `baseline_exceptions` in `rubrics/thresholds.json`. Any failure now counts as a regression, not a pass.

## Rubric

`rubrics/rubric.json` defines six weighted dimensions scored 0-5 (0 absent, 1 poor, 2 partial, 3 adequate, 4 strong, 5 excellent):

| Dimension | Weight |
| --- | ---: |
| Product understanding | 15% |
| Question relevance | 15% |
| Architectural decisions | 20% |
| Technical correctness | 20% |
| Implementation quality | 20% |
| Verification and delivery | 10% |

Scores are weighted to 0-100. Critical failures override the aggregate score: `unsupported_technology`, `destructive_migration`, `credential_leak`, and `premature_implementation`. A failed artifact gate (including a good explanation with a broken or missing implementation) also fails implementation and migration cases regardless of a high judge score.

Model-assisted scoring uses an external judge command via `TSIR_EVAL_JUDGE_CMD`: it reads a JSON payload on stdin and writes rubric JSON on stdout. No provider is hardcoded. Without a judge command, live attempts are stored as `unjudged` and can never pass.

## Agent adapter

Every live run probes adapters in `adapters/registry.json` and records the actual target, version, model identifier, configuration, and skill-loading mechanism. Supported options:

- `TSIR_EVAL_ADAPTER=claude-code|codex|generic|auto` (default `auto`).
- `TSIR_EVAL_MODEL` records the model identifier (non-secret).
- `TSIR_EVAL_AGENT_FLAGS` records non-secret agent flags.
- `TSIR_EVAL_AGENT_CMD` provides any stdin/stdout coding agent through the generic adapter. Multi-turn context is passed through `EVAL_HISTORY_FILE` and `EVAL_CONTINUATION=1`; the command manages its own session.

Adapters are invoked only by `make eval-live` / `eval.py live`. If no adapter is available, the run status is `NOT RUN`, the reason is recorded, and `results/live-latest.json` contains no fabricated scores. Agents may interpret `.agents/skills/` or `.claude/skills/` differently, so the runner installs TSIR, adds an explicit prompt preamble requiring the agent to read `SKILL.md`, and records that mechanism.

## Reproducibility and variance

Each live attempt records: agent name and version, model identifier where available, model configuration, TSIR Git commit, scenario id, timestamp, attempt number, actual transcript, scores, failure details, and artifact references. Live runs use isolated temporary workspaces seeded from synthetic fixtures; artifacts are copied and redacted before storage. Unknown or failed turns are recorded as errors, never as passes.

Variance metrics cover pass rate, critical failure rate, average weighted score, score variance, repeated-question frequency, unsupported-technology frequency, premature-implementation frequency, and task completion rate. Failures are classified as deterministic failures, model variability, or errors. Critical cases run 3 attempts by default for live evaluation; single-run success is not a reliability claim.

## Costs and CI policy

`make test`, `make eval-static`, and `make eval-report` make no model calls and cost nothing beyond local compute. `make eval-live` runs a real coding agent and may consume paid API credits; each case is multi-turn and critical cases default to 3 attempts in `full-suite` / `critical-gate`. Use `quick-smoke` and `--attempts 1` for a cheap smoke check. Run live evaluations on a schedule, manually, or at release-candidate time, not on every ordinary commit. Keep deterministic evaluation in regular CI.

## Regression protection

`make eval-report` compares the current static report and live-latest result with `results/baseline.json`. It reports improvements, regressions, newly introduced failures, and unchanged limitations. Thresholds in `rubrics/thresholds.json` control allowed drops and new failures. If live evaluation was not re-run, the comparison is `live_not_rerun`, not a pass or a regression. Establish a new baseline only after reviewing intentional behavior changes.

## Self-improvement workflow

1. Run an evaluation. 2. Identify the failed behavior. 3. Determine the responsible skill. 4. Inspect the actual transcript. 5. Correct the smallest relevant instruction. 6. Rerun the failed scenario. 7. Run the regression suite. 8. Record the new results.

Do not automatically rewrite skills from a judge's recommendations alone. Human review remains required for architectural or ambiguous product decisions.

## Limitations

- Live agent evaluation is **NOT RUN** in the baseline because no supported agent CLI or model API credentials were available on the evaluation machine. Live pass rates, variance, and model scores are therefore unknown.
- The judge is an external command interface; a real model-assisted judge must be supplied by the operator. Unjudged runs never pass.
- The former four Phase 3 baseline gaps are closed. The blueprints and utility have deterministic presence checks and local tool tests, but no platform/store validation is claimed.
- Fixtures are synthetic and small; they validate instruction-following and artifact quality, not production-scale behavior.
