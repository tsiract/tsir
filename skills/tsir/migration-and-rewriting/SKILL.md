# Migration and Rewriting

## When to use

Use this skill when the user wants to modernize an existing project, migrate a legacy application, or rewrite a system.

Do not create a replacement project immediately. Modernization is a first-class workflow with discovery before implementation.

## Step 1: Inspect before asking

Inspect the repository with `reverse-engineering`:

- Repository structure and docs.
- Frontend and backend, frameworks, dependencies.
- Database, schema, migrations, data volume.
- Existing APIs and contracts.
- Authentication and authorization.
- Page inventory and user workflows.
- Tests and quality gates.
- Deployment infrastructure.
- Security and performance issues.
- What works and what does not.

Use existing documentation and code as evidence. Do not invent features or requirements.

## Step 2: Informed interview

Ask only what the inspection cannot answer:

- Primary reason for modernization: performance, maintainability, security, cost, scalability, or all?
- Must existing functionality stay identical?
- Features to remove or redesign?
- Allowed downtime?
- Must URLs and API contracts stay compatible?
- Must existing database records be preserved?
- Incremental migration or approved full rewrite?
- Any compliance or data residency constraints?

## Step 3: Target architecture

Use TSIR technology boundaries:

- Frontend target: Svelte 5 SSG with client islands and View Transition API.
- Backend target: Cloudflare Workers + Hono, or Rust.
- Database: keep the existing database and tooling during investigation. Migrate to SQLite or PostgreSQL only with an explicit plan, data verification, recovery, and rollback or forward-recovery strategy.

Preserve existing behavior and data unless the user explicitly approves changes. Do not automatically rewrite a working application. Prefer incremental replacement when it lowers risk.

## Legacy page structure

When replacing an existing frontend:

- Build a page inventory: route, purpose, roles, key actions, data shown.
- Map existing pages to modernized pages in a traceable table.
- Preserve the logical page hierarchy, navigation, user workflows, and required URLs.
- Do not copy the old rendering implementation or assume the legacy component structure is worth keeping.
- Implement the required page structure with the Svelte 5 SSG and island architecture.

Example mapping:

| Legacy route | Purpose | Modern route | Rendering | Notes |
| --- | --- | --- | --- | --- |
| `/listings.php` | Listing search | `/listings` | Static page + search island | Keep query parameters |

## Rewrites

- Document existing behavior and contracts before writing code.
- Identify technical debt and limitations.
- Establish migration and compatibility strategies.
- Rewrite only what is justified.
- Validate behavioral parity before removing the old implementation.

## Rules

- Do not assume a rewrite is automatically better than incremental improvement.
- Do not remove working functionality without parity checks.
- Keep migration repeatable and verifiable.
- Preserve UUIDs, data integrity, and contracts where required.
- Test database-specific behavior against the actual database.
- Report what was preserved, what changed, and what remains.
