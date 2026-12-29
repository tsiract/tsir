# Migration and Rewriting

## When to use

Use this skill for existing projects, modernization, or rewrites.

## Existing projects

- Inspect current architecture.
- Understand existing conventions.
- Identify architectural problems.
- Preserve working functionality.
- Improve incrementally without unnecessary rewrites.

## Rewrites

- Analyze the existing implementation.
- Document existing behavior and contracts.
- Identify technical debt and limitations.
- Establish migration and compatibility strategies.
- Rewrite only what is justified.
- Validate behavioral parity before removing the old implementation.

## Rules

- Do not assume a rewrite is automatically better than incremental improvement.
- Do not remove working functionality without parity checks.
- Keep migration repeatable and verifiable.
- Preserve UUIDs, data integrity, and contracts where required.
