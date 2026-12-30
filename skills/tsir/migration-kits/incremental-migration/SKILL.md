# Migration Kit: Incremental Migration

## When to use

Use this kit when a legacy application should be modernized in small, reversible slices instead of a full rewrite. It is a focused companion to `migration-and-rewriting` and `project-planning`.

Prefer incremental migration when the legacy system works, serves users, and contains data or behavior that cannot be reproduced safely in one step.

## Slice planning

Split work by user-visible boundary, not by layer:

- One page or workflow end to end.
- One API endpoint group with its UI and tests.
- One background job with its inputs, outputs, and failure handling.
- One read path before a write path.
- Low-risk read-only flows before money, identity, or destructive flows.

For each slice record:

- Goal and user outcome.
- Legacy behavior and compatibility requirements.
- Files, routes, tables, and integrations involved.
- Feature flag, routing rule, or adapter switch for rollout.
- Tests and verification commands.
- Rollback action.
- Dependencies on other slices.

Do not create a large parallel rewrite that duplicates every feature at once.

## Rollout and compatibility

1. Keep the legacy system serving traffic while the first slice is built.
2. Add a routing or adapter boundary so the slice can switch back quickly.
3. Run the same inputs through legacy and new behavior where possible and compare.
4. Enable the new slice for a small scope if the product supports it, or behind an explicit flag.
5. Verify success, errors, data writes, and rollback before moving to the next slice.
6. Remove legacy code for a slice only after parity is proven and no fallback is needed.

## Data and state

- Avoid dual writes that can diverge without a reconciliation plan.
- Keep one authoritative database during a slice unless a documented migration plan says otherwise.
- Preserve existing IDs, URLs, and integrations.
- Keep background jobs idempotent so retries do not duplicate side effects.
- Back up before schema or data changes.

## Stop conditions

Pause and ask the user before:

- Destructive data changes or deletion of legacy data.
- Downtime beyond the agreed window.
- A change to a contract that external clients depend on.
- Replacing a working component without parity evidence.
- Adding a new service, runtime, or framework outside the approved architecture.

## Verification

For each slice, run real checks and record:

- What passed, what failed, and what was not tested.
- Legacy versus new behavior differences.
- Rollback steps tested or untested.
- Remaining legacy code and follow-up slices.

Do not report a slice complete because code exists. Report completion only with passing checks and a working rollout path.
