# Fake Adapter (synthetic fixture)

This directory contains synthetic test doubles for the agent and judge interfaces. They exist only to test the live runner plumbing (multi-turn invocation, transcript storage, redaction hooks, scoring merge) without network access or model calls.

- `fake-agent.sh` replays scripted EV-01 text by `EVAL_TURN`. It is used through the generic adapter by setting `TSIR_EVAL_AGENT_CMD="sh /absolute/path/to/fake-agent.sh"`.
- `fake-judge.sh` reads the judge payload and prints a fixed synthetic rubric JSON.

Neither script is a real agent or a real judge. Unit tests that use them must label their output as synthetic and must never write these results into the committed baseline report. No API keys, private conversations, or real user data are present.
