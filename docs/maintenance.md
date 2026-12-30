# Maintenance Workflow

Use this loop for future TSIR changes. Keep the skill set small. Add a skill only when a real capability gap exists.

## Change loop

1. Update the smallest relevant skill instruction.
2. Update reference documentation and examples that describe the changed behavior.
3. Add or update an evaluation case or acceptance scenario.
4. Run deterministic validation:
   - `make test`
   - `make check-docs`
   - `make check-version`
   - `make eval-report`
5. Run relevant live agent evaluations when an agent adapter and judge are available:
   - `make eval-live SCENARIO=quick-smoke`
   - `make eval-live SCENARIO=critical-gate`
   - Record agent name, version, model, attempts, and transcript references.
6. Read the stored transcript before changing a skill. Correct the smallest responsible instruction. Do not rewrite skills automatically from a judge suggestion.
7. Compare results with `tests/evaluation/results/baseline.json`. Resolve critical regressions before accepting the change.
8. Update `CHANGELOG.md`. Increment `VERSION` only for a release, using the rules in `docs/versioning.md`.
9. For a release, follow `docs/versioning.md` and complete `docs/release-readiness.md`.

## Skill inventory discipline

- Keep one purpose per subskill.
- Every indexed skill must exist. Every referenced file must exist.
- Every active skill must have a clear loading condition in `skills/tsir/SKILL.md`.
- Remove references to removed skills.
- Do not add a technology outside the supported boundaries without a deliberate architecture revision and a MAJOR or MINOR version decision.
- Do not add a skill for a single narrow task unless the capability is reusable and has a clear trigger.

## Supported scope changes

Changing frontend, backend, database, mobile, or hosting boundaries is a breaking change for users and evaluations. Treat it as a MAJOR release, update all skills and docs together, and update or add evaluation cases before release.
