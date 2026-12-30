# Reverse Engineering

## When to use

Use this skill to understand an existing codebase before modernizing, rewriting, or making a large change. It maps what exists before anything changes.

## Rules

- Start with evidence, not assumptions.
- Do not change application source while investigating.
- Label claims as observed, inferred, or unknown.
- Record third-party services and their responsibilities, not just names.
- Mark missing information as unknown instead of inventing it.
- Prefer a clean-room rebuild package when another team must rebuild without the source.

## Codebase mapping

- Map the repository structure, entry points, and build and run commands.
- Map feature flows with file and line references.
- Identify page and route inventory, navigation, and user workflows.
- Identify data models, migrations, and where data is written.
- Identify APIs and external integrations.
- Identify authentication and authorization boundaries.
- Identify duplication, dead code, and unclear ownership.
- Summarize findings for the next change.

Use `ctxforge` only if it is installed and the user wants it. It is an optional external tool, not a TSIR dependency. If it is not available, continue with file reading and manual evidence collection.

## Output

Give a short map of:

- What the system does.
- Main components and their owners.
- Key flows and files.
- Data stores and contracts.
- Unknowns and risks.
