# Maintenance Workflow

Use this loop for future TSIR changes. Keep the skill set small. Add a skill only when a real capability gap exists. Phase 6 added the systems, networking, desktop, game, and embedded categories. Their standards live in `docs/architecture.md`, `docs/adr/`, and the category docs listed in `docs/agent-skills.md`.

## Change loop

1. Update the smallest relevant skill instruction.
2. Update reference documentation and examples that describe the changed behavior.
3. Add or update an evaluation case or acceptance scenario for behavior changes. For Phase 6 categories, deterministic standards checks live in `tests/acceptance/checks/test_phase6_standards.py`.
4. Run deterministic validation:
   - `make test`
   - `make check-docs`
   - `make check-version`
   - `make test-blueprints`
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
- Skill source lives in `skills/tsir/`. The `.agents/skills/tsir/` path is an install destination created by the installer, not a second repository source tree.

## Supported scope changes

Changing supported web frontend or backend choices, database, mobile, or hosting boundaries is a breaking change for users and evaluations. Treat it as a MAJOR release, update all skills and docs together, and update or add evaluation cases before release. Current web choices: Svelte 5 default with Vue and React selectable; Rust default with Cloudflare Workers + Hono, Bun, Zig, and Go selectable.

Adding a new project category or changing a category default is a capability change. Update `docs/architecture.md`, `docs/technology-selection.md`, the relevant ADR and skills, the main index, README, tests, and release notes. Keep existing web and mobile boundaries unchanged unless the change is deliberate.
