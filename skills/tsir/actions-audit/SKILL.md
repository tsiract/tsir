# Actions Audit

## When to use

Use this skill to review GitHub Actions workflows.

## Rules

- Check permissions, secrets, and triggers.
- Look for injection risks and unsafe inputs.
- Verify pinned versions where appropriate.
- Keep workflows minimal.
- Prefer least-privilege tokens passed through the CI environment.
- Never commit tokens or credentials.
- Report findings as approved or rejected.
