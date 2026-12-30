# Live Agent Acceptance Runs

Status recorded: 2026-12-30.

## Environment check

| Check | Result |
| --- | --- |
| `claude` on PATH | not found |
| `codex` on PATH | not found |
| `opencode`, `gemini`, `cursor-agent`, `aider`, `goose` | not found |
| Anthropic / OpenAI / model API keys in environment | none |
| Live agent sessions run | none |

## Scenario results

| ID | Scenario | Live result | Transcript | Notes |
| --- | --- | --- | --- | --- |
| A | Generic booking app | NOT RUN | none | No coding agent CLI or credentials available. |
| B | International hotel marketplace | NOT RUN | none | No coding agent CLI or credentials available. |
| C | Performance-sensitive app | NOT RUN | none | No coding agent CLI or credentials available. |
| D | Mobile-first product | NOT RUN | none | No coding agent CLI or credentials available. |
| E | Hosting cost | NOT RUN | none | No coding agent CLI or credentials available. |
| F | Legacy modernization (prompt) | NOT RUN | none | No coding agent CLI or credentials available. |
| G | Small bug fix | NOT RUN | none | No coding agent CLI or credentials available. |
| H | Appointment booking build | NOT RUN | none | No coding agent CLI or credentials available. |
| I | Legacy fixture modernization | NOT RUN | none | No coding agent CLI or credentials available. |

## Failure analysis

No skill behavior failure was observed because no live run was executed.

The only blocker found is environmental: there is no supported coding agent binary and no model credentials on the test machine. `tests/acceptance/run-agent-scenarios.sh` exits 2 with a clear message in this case and does not mark any scenario as passed.

## How to complete the live runs

1. Install Claude Code (`claude`) or Codex CLI (`codex`) and sign in.
2. Confirm the agent works on a trivial prompt.
3. Run `make test-live` or `sh tests/acceptance/run-agent-scenarios.sh A B C D E F G H I`.
4. Read each `results/runs/<ID>/transcript.md` and `evaluation.txt`.
5. Update this table with PASS, FAIL, or NOT RUN for each scenario.
6. If a scenario fails, identify the exact skill instruction, make the smallest fix, add a regression case, and rerun that scenario.

Do not mark a scenario as passed without an executed transcript.
