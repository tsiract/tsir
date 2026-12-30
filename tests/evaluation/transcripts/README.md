# Live Transcripts

Live evaluation runs write one directory per attempt here:

```text
transcripts/<timestamp>-<adapter>-<case-id>-a<attempt>/
  transcript.json      normalized multi-turn transcript with redaction metadata
  transcript.md        human-readable transcript
  meta.json            agent, model, configuration, TSIR commit, timestamps, turns, refs
  evaluation.json      deterministic checks, critical failures, rubric score, verdict
  artifacts/           redacted copy of the workspace (implementation/migration cases only)
```

## Handling rules

- Transcripts and artifact copies are redacted before they are written. See `evaluators/redaction.py` for the detected credential classes.
- Redaction counts are recorded, and a transcript that needed secret redaction fails the deterministic credential-safety check.
- Only synthetic fixtures are used. Do not place real user data, production secrets, or private conversations in `fixtures/` or commit live transcripts that contain them.
- Committed baseline and report files live in `results/`. Live run transcript directories are working evidence and should normally stay out of version control unless intentionally selected for review.
- No credentials are stored in transcript metadata. Only the adapter name, CLI version, model identifier, non-secret flags, and skill-loading mechanism are recorded.
