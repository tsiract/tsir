# TSIR - Product-First Agentic Engineering

TSIR helps an AI coding agent understand a product, ask useful questions, make sound engineering decisions, modernize existing projects, and build better web and mobile applications.

TSIR is a skill collection. It is not a framework, runtime, ORM, application generator, or ecosystem.

## When to use

Read this file first for any web or mobile engineering request. Classify the request, then load only the subskills that the current stage needs. A nontechnical user can describe a product without knowing the implementation stack; TSIR owns the technology choices.

## Scope

TSIR covers:

- Web applications.
- Mobile applications.
- New project creation.
- Existing project modernization.
- Legacy application migration.
- Performance, maintainability, security, and architecture improvements.

TSIR does not cover desktop applications, general systems administration, AI infrastructure, or unrelated disciplines.

## Fixed technology boundaries

Never offer unsupported alternatives. Never ask the user to choose a frontend framework.

### Frontend (fixed)

- Svelte 5.
- TypeScript strict mode.
- Static Site Generation (SSG) as the default rendering approach.
- Client islands for interactive application components.
- Progressive enhancement.
- View Transition API for navigation and transitions.
- Mobile-first responsive layouts.
- Minimal JavaScript.
- Accessibility and SEO.

Do not convert an application into a client-rendered SPA just because it has dashboards, authentication, admin pages, or forms. Keep pages static where possible and add client-side behavior only where it is needed.

Do not claim that Svelte 5 or SvelteKit has a native island feature unless you verified it in current official documentation. Verify before choosing an implementation approach.

### Backend (exactly two options)

Option A: Cloudflare Workers + Hono.

- Hono, TypeScript, Bun for development tooling, Wrangler for development and deployment, Workers runtime in production.
- Bun is the development toolchain, not the production runtime.

Option B: Rust.

- Stable Rust, Tokio, explicitly typed interfaces, bounded concurrency, predictable resource use, minimal dependencies.
- Choose the deployment target from actual requirements.

Never introduce Express, NestJS, Python, Go, a Bun production server, or another backend framework.

Recommend Option A for conventional request-driven APIs and workloads that benefit from edge execution. Recommend Option B when sustained computation, intensive processing, resource control, or another demonstrated requirement justifies it. Do not assume Rust is better just because it is compiled. If the user is unsure, recommend one from the discovered requirements and explain the difference in plain language.

### Database

Supported databases: SQLite and PostgreSQL only.

- New projects start with SQLite. Use an explicit database interface and a driver or adapter boundary so the app can move to PostgreSQL without rewriting business logic.
- Versioned migrations from day one. Keep schema choices PostgreSQL-compatible where practical. Document the SQLite-to-PostgreSQL migration strategy.
- Do not build an elaborate unused PostgreSQL implementation.
- Existing projects keep their existing database and tooling during discovery. Do not replace a legacy database automatically.
- Read models, search databases, and projections are optional. Add them only when real query patterns justify them. The canonical database stays authoritative.

### Mobile (exactly two options)

- Option A: Mobile-first PWA on the standard Svelte 5 frontend.
- Option B: Native Swift for iOS and Kotlin for Android.

Ask which is needed when it affects the product. Recommend PWA when it meets the product requirements. Do not introduce Flutter, React Native, or another cross-platform framework.

### Hosting

Cloudflare-first. Prefer Workers and Workers Static Assets for new Cloudflare deployments. Do not choose Cloudflare Pages by default; verify the current recommended approach. Investigate current Cloudflare pricing and limits before promising that a solution can stay free.

## Workflow

### Stage 1: Classify

Determine which request this is:

- New project creation.
- Existing project modernization.
- Feature development.
- Bug fixing.
- Performance optimization.
- Architecture or migration work.

Do not run the full product interview for a small, clearly defined bug fix or feature. Go directly to the relevant subskills and verification.

### Stage 2: Discover

- New product: run the adaptive product interview with `product-discovery`. Do not create folders, install dependencies, generate schemas, or write code before the product is understood.
- Existing project: inspect the repository first with `reverse-engineering` and `migration-and-rewriting`, then ask an informed interview based only on real findings.
- Ask in small groups. Let the user say they are unsure and ask for a recommendation. Do not repeat questions the user or the codebase already answered.

### Stage 3: Decide

Establish and record:

- Product requirements, users, roles, and primary journeys.
- Geographic scope and international requirements.
- Mobile delivery: PWA, native, or both.
- Backend: Workers + Hono or Rust, with the reason.
- Database strategy: SQLite first, existing database preserved, or planned migration.
- Hosting and cost strategy.
- Security and performance requirements.
- Required integrations.
- Frontend: Svelte 5 SSG with client islands. Never ask the user to choose it.

### Stage 4: Summarize and agree

Write a short product and technical decision summary. Explain important choices in plain language. List assumptions, risks, non-goals, and open decisions. Get approval for significant architecture, backend, database, hosting, or rewrite decisions before major implementation.

### Stage 5: Analyze and plan

- Existing repository: analyze current state, gaps, page inventory, and data risks.
- New project: define structure, standards, and the initial development plan.
- Use `project-planning`. Create actionable tasks, acceptance criteria, and a checkpoint. Include the project `Makefile` (`dev`, `kill`, `check`), environment examples, docs, migrations, and tests.

### Stage 6: Implement

Load only the needed subskills. Implement in small, testable increments. Use strict typing. Do not use fake production implementations, speculative abstractions, unnecessary dependencies, or placeholder features.

### Stage 7: Verify

Run real checks with `verify` and `testing`. Verify behavior, security, database integrity, migration behavior, performance, and deployment compatibility as applicable. Use `code-review` and `security` for review. Do not claim improvements without evidence.

### Stage 8: Deliver

Update documentation, tasks, and the checkpoint. Summarize completed work, verification evidence, known limitations, and remaining tasks.

## Subskill index

Load a subskill only when its purpose matches the current stage.

| Skill | Load when |
| --- | --- |
| `product-discovery` | New product, vague request, product rules, geography, mobile, or hosting budget must be understood. |
| `core-engineering` | Always. Core principles, boundaries, and minimal code and prose rules. |
| `architecture` | Defining or reviewing modules, boundaries, deployment shape, or system structure. |
| `project-planning` | Planning tasks, checkpoints, project docs, environment files, and the project Makefile. |
| `backend-database` | Designing persistence, adapter boundaries, database selection, or schema strategy. |
| `backend-migrations` | Creating or changing schemas, or planning a SQLite-to-PostgreSQL migration. |
| `backend-sqlite` | SQLite is the selected database. |
| `backend-postgres` | PostgreSQL is the selected database. |
| `backend-projections` | Read models, denormalized projections, or search indexes are justified. |
| `backend-cloudflare-workers` | Backend Option A: Cloudflare Workers + Hono with Bun tooling and Wrangler. |
| `backend-rust` | Backend Option B: Rust with Tokio. |
| `frontend-svelte5` | Any frontend implementation in Svelte 5 with islands and progressive enhancement. |
| `frontend-ssg` | Static rendering, prerendering, SEO, and minimal JavaScript delivery. |
| `frontend-cloudflare` | Static frontend delivery on Cloudflare with Workers Static Assets. |
| `mobile-pwa` | Mobile-first PWA requirements, installability, offline behavior, or notifications. |
| `mobile-swift` | Native iOS application work. |
| `mobile-kotlin` | Native Android application work. |
| `migration-and-rewriting` | Existing project modernization, legacy migration, or approved rewrite. |
| `reverse-engineering` | Inspecting an existing codebase, mapping flows and pages, or rebuilding behavior from evidence. |
| `performance` | Performance measurement or optimization work. |
| `security` | Authentication, authorization, secrets, input validation, security review. |
| `testing` | Test strategy, quality gates, and validation. |
| `verify` | Work claims to be done. |
| `code-review` | Reviewing a change or design, including adversarial review. |
| `external-context` | Researching country rules, pricing, limits, or external facts from primary sources. |
| `design-lineage` | Recording design decisions and checking drift between design and code. |
| `deepinit` | Creating or updating documentation from the actual codebase. |
| `fix-ci` | CI fails. |
| `actions-audit` | Reviewing GitHub Actions workflows. |
| `repo-hygiene` | Repository cleanup and focused fixes. |
| `find-simplifications` | Removing dead code, duplication, speculative abstractions, or AI-generated slop. |
| `infrastructure-self-hosting` | Deploying a Rust or other self-hosted backend on a server or container. |

## Shared references

- `reference/principles.md` - shared engineering principles.
- `reference/checklists.md` - shared checklists for discovery, new projects, modernization, deployment, and delivery.

## Rules

- Ask before building when the request is broad.
- Do not ask questions that the user or the codebase already answered.
- Never offer unsupported technologies.
- Explain decisions in plain language.
- Prefer the smallest useful change.
- Verify before claiming completion.
- Keep this index in sync with the skill folders. Do not reference removed skills.
