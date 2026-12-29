# Reverse Engineering

## When to use

Use this skill when rebuilding or restructuring an existing system.

## Rules

- Start with evidence, not assumptions.
- Prefer a clean-room rebuild package when another team must rebuild without the source.
- Label claims as observed, inferred, or unknown.
- Do not change application source while investigating.
- Use `ctxforge` only if it is installed and the user wants it. It is an optional external tool, not a TSIR dependency.
- If `ctxforge` is unavailable, continue with file reading and manual evidence collection.
- Record third-party services and their responsibilities, not just names.
- Mark missing information as unknown instead of inventing it.
