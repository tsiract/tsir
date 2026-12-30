# Migration Kit: Legacy Discovery

## When to use

Use this kit during the inspection step of modernization, before planning a target architecture or writing code. It is a focused companion to `migration-and-rewriting` and `reverse-engineering`.

Do not start a rewrite from an interview alone. Inspect the real repository first.

## Goal

Produce an evidence-based inventory of the legacy system that is small enough to review and complete enough to plan safe migration slices.

## Discovery checklist

- **Runtime and dependencies:** languages, framework versions, package managers, lockfiles, build steps, environment variables, external services.
- **Entry points:** web routes, HTML pages, API endpoints, CLI commands, scheduled jobs, background workers, webhooks.
- **Users and roles:** authentication method, session or token handling, authorization checks, staff or admin paths.
- **Pages and workflows:** route, purpose, allowed roles, key actions, data shown, forms, validation, redirects, and confirmation steps.
- **Data:** database engine, schema, migrations, row counts, file storage, backups, retention rules, and data that must stay unchanged.
- **Integrations:** payment, email, SMS, maps, analytics, identity providers, and third-party APIs. Record which ones are active.
- **Deployment:** hosting, reverse proxy, TLS, cron, logs, monitoring, and how a release currently happens.
- **Tests and quality:** existing tests, lint, manual test steps, known bugs, and what currently works.
- **Secrets:** locations and variable names only. Never copy secret values into notes, transcripts, or the repository.
- **Evidence:** file paths, route paths, table names, and command output that support each finding.

## Output

Write a discovery summary in the project checkpoint or migration document with:

1. System overview and runtime versions.
2. Route and page inventory table.
3. API and workflow inventory table.
4. Data inventory and preservation requirements.
5. Integration and deployment inventory.
6. Risks, unknowns, and questions that code inspection cannot answer.

Mark assumptions as assumptions. Do not invent features, traffic numbers, or data volumes. If a count or behavior is unknown, say so and describe how to measure it.

## Rules

- Prefer reading code, migrations, and configuration over asking questions the repository already answers.
- Keep reads read-only. Do not modify legacy files during discovery.
- Do not copy credentials or personal data into notes or fixtures.
- Do not delete or modify legacy data to make inspection easier.
- Stop when the inventory is complete enough for informed questions and a migration plan.
