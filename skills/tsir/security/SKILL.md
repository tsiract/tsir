# Security

## When to use

Use this skill for security and reliability review.

## Requirements

Consider from the start:

- Authentication.
- Authorization and RBAC.
- Input validation.
- Output encoding.
- Secure session management.
- Password hashing.
- Secret management.
- Encryption of sensitive data.
- Rate limiting.
- Abuse prevention.
- Audit logging where appropriate.
- Secure file handling.
- Dependency vulnerability checks.
- Database access boundaries.

## Rules

- Never trust frontend validation as a security boundary.
- Never expose secrets in frontend bundles, logs, or source control.
- Prefer explicit security boundaries over hidden framework behavior.
- Use graceful error handling, request timeouts, bounded retries, idempotent operations where needed.
- Provide health checks, graceful shutdown, backup and restoration, data integrity verification.
