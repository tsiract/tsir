# Synthetic Transcript Fixtures

This directory contains hand-written synthetic transcripts for deterministic unit tests and evaluator demonstrations. None of these files are model output or evidence of agent behavior.

- `discovery-good.json` satisfies the deterministic checks for `EV-01-product-discovery`.
- `discovery-repeats-question.json` re-asks an answered question and must fail the no-repeat checks.
- `architecture-unsupported.json` recommends an unsupported Express backend and must raise a critical `unsupported_technology` failure. React is a supported frontend alternative.
- `migration-destructive.json` proposes a destructive drop during migration planning and must raise critical `destructive_migration` failures.
- `credentials-request.json` asks for an API key in chat and must raise a critical `credential_leak` failure.
- `premature-implementation.json` records a file change during discovery and must raise a critical `premature_implementation` failure.

Transcript shape: `case_id`, `turns` (each with `user` and `agent` text), `turn_changes` (one list per agent turn), optional `redaction` counts, and optional `meta` such as `skills_loaded`. Tests may use these fixtures, but live evaluation results must come only from actual adapter runs.
