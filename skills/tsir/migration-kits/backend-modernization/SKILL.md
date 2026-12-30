# Migration Kit: Backend Modernization

## When to use

Use this kit when a legacy backend must be replaced or wrapped with a TSIR-supported backend while preserving API and data behavior. It is a focused companion to `migration-and-rewriting`, `architecture`, and `backend-database`.

## Target boundary

- Web backend default: Rust with Tokio and the selected deployment target.
- Web backend alternatives: Cloudflare Workers + Hono with TypeScript and Bun tooling, Bun, Zig, or Go. Record the choice and reason in the project ADR.
- Keep one supported backend for an ordinary web application. Do not add a third ordinary web backend.
- Keep routes, validation, and business rules separate from database adapters.

If the legacy system is a separate networking service, choose Go or Rust with an explicit ADR under the Phase 6 networking rules. Do not force a networking runtime into a website backend.

## API and workflow mapping

Build a traceable inventory before implementation:

| Legacy endpoint or job | Method | Auth | Inputs | Output | Side effects | Target route or job | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |

Include:

- Authentication and session behavior.
- Authorization rules for each role.
- Validation messages and error status codes.
- Database writes, emails, payments, webhooks, and file operations.
- Background jobs, cron tasks, and scheduled work.
- Pagination, filters, sorting, and search behavior.
- Required compatibility for external clients.

## Migration approach

1. Inspect the legacy behavior and record the contract.
2. Add a compatibility layer or route-by-route replacement. Prefer incremental slices over a full rewrite.
3. Port pure business rules first and test them.
4. Port routes behind the database adapter boundary.
5. Run legacy and new implementations against the same test cases and compare responses and side effects.
6. Move traffic slice by slice. Keep a rollback path until the new path is proven.
7. Remove legacy routes only after compatibility and data checks pass.

## Security and reliability

- Validate input at the boundary and enforce authorization on the server for every route.
- Use parameterized queries and keep SQL inside database modules.
- Keep secrets in the environment or a secret manager. Never hardcode them or return them in errors.
- Handle timeouts, retries, duplicate requests, and failure paths explicitly.
- Bound connection pools, queues, memory, and background work.
- Do not fake endpoints or return success when a downstream write failed.

## Verification

- Test each ported workflow for success, validation failure, unauthenticated access, forbidden access, not found, and conflict cases.
- Compare legacy and new responses for must-keep clients.
- Run the project's real tests, typecheck, build, and a smoke check against the selected runtime.
- Report what is behavior-compatible, what changed intentionally, and what was not tested.
