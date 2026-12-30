# Security

## When to use

Use this skill for security design and review, authentication, secrets, and data protection.

## Requirements

Consider from the start:

- Authentication and secure session management.
- Authorization and role-based access control.
- Input validation at boundaries.
- Output encoding.
- Password hashing with a current standard algorithm.
- Secret management.
- Encryption of sensitive data in transit and at rest.
- Rate limiting and abuse prevention.
- Audit logging where appropriate.
- Secure file handling and upload limits.
- Dependency vulnerability checks.
- Database access boundaries.

## Rules

- Never trust frontend validation as a security boundary.
- Never expose secrets in frontend bundles, logs, source control, or public environment variables.
- Prefer explicit security boundaries over hidden framework behavior.
- Use graceful error handling, request timeouts, bounded retries, and idempotent operations where needed.
- Provide health checks, graceful shutdown, backup and restoration, and data integrity verification.
- Never ask a user to share production secrets in conversation.
- Use least-privilege tokens for CI/CD and `wrangler login` for interactive local development.
- Keep `.env`, `.env.local`, and `.dev.vars` untracked and provide only example files.
- For international products, check applicable privacy and consumer protection rules with `external-context` and keep confirmed requirements separate from assumptions.

## Review output

Report findings by severity with a concrete fix. Do not approve work without a reason.
