# Backend: Cloudflare Workers + Hono

## When to use

Use this skill when Cloudflare Workers + Hono is selected as the web backend alternative to the Rust default, or when an existing project already uses Cloudflare Workers.

Load `backend-database`, `backend-migrations`, and `security` with it where relevant.

## Stack

- Hono for routing and middleware.
- TypeScript strict mode.
- Bun for dependency management, scripts, and development tooling.
- Wrangler for local development and deployment.
- Cloudflare Workers runtime in production.

Bun is the development toolchain, not the production runtime.

## Worker runtime constraints

- Workers are stateless request handlers. Do not rely on in-memory state between requests.
- CPU time and memory are limited by the plan. Verify current limits from official Cloudflare documentation before promising performance or free-tier fit.
- Do not assume full Node.js APIs. Use Workers-compatible APIs, or enable `nodejs_compat` only when a required library needs it.
- Use `waitUntil` for work that may finish after the response. Use Queues or Durable Objects only when the product needs background processing or coordination.
- Bound external subrequests and set timeouts. Handle failures explicitly.
- Stream large responses when appropriate.

## Project structure

Keep one Worker as a modular monolith with clear modules for routes, domain logic, and data access. Example:

```text
wrangler.jsonc (or wrangler.toml)
src/
  index.ts          Hono app and fetch export
  routes/           HTTP route modules
  modules/          business logic by capability
  db/               persistence interfaces and D1/SQLite adapter
  env.ts            typed bindings
migrations/         versioned SQL migrations
test/
```

- Keep bindings typed. Generate or maintain explicit types for `env` instead of casting to `any`.
- Validate request bodies, query parameters, and headers at the boundary.
- Return explicit error responses. Do not leak stack traces or secrets.

## Bindings and resources

Choose only resources the product needs.

| Need | Resource |
| --- | --- |
| Relational data (new projects start here) | D1 (SQLite) or the chosen SQLite adapter |
| PostgreSQL when justified | Hyperdrive or a PostgreSQL service with Workers-compatible driver |
| Object storage | R2 |
| Small key-value cache or config | KV, only with a clear need |
| Background jobs | Queues, only when needed |
| Coordination or stateful sessions | Durable Objects, only when needed |
| Static frontend | Workers Static Assets |

Verify current limits and pricing for each resource before relying on it. Do not add paid services by default.

## Environment and secrets

- Put local Worker secrets in `.dev.vars`. Never commit it.
- Provide `.dev.vars.example` with variable names and safe placeholders.
- Add `.env`, `.env.local`, `.dev.vars`, and build output to `.gitignore`.
- In production, set secrets with `wrangler secret put` or the Cloudflare dashboard.
- For CI/CD, inject a least-privilege `CLOUDFLARE_API_TOKEN` (and account ID) through the CI environment.
- For local interactive login, prefer `wrangler login`.
- Never expose server secrets through `PUBLIC_`/`VITE_` frontend variables.
- Never ask the user for production secrets in conversation.

## Local development

- Use `wrangler dev` for the Worker. Use Miniflare-backed bindings through Wrangler.
- Provide `make dev`, `make kill`, and `make check` in the project Makefile. See `project-planning`.
- `make kill` must stop only processes and ports owned by this project.
- Keep the Worker bound to localhost during development.

## Testing

- Unit-test Hono routes with `app.request(...)`.
- Test Workers runtime behavior with the current Cloudflare-supported test setup (verify the recommended tool in official docs, for example the Workers Vitest integration).
- Test the database against a real SQLite/D1 instance in tests, not a fake in-memory substitute where behavior matters.
- Test secrets and environment handling without real credentials.

## Deployment

- Authenticate with `wrangler login` locally or a scoped API token in CI.
- Deploy with `wrangler deploy` (or `bun run deploy`).
- Serve the static frontend (Svelte 5 by default, or user-selected Vue or React) with Workers Static Assets where appropriate. Do not default to Cloudflare Pages; verify the current recommended approach.
- Check compatibility date, routes, custom domains, and environment-specific variables before deploy.
- Verify the deployed Worker with real requests after a change when possible.

## Checklist

- [ ] Hono app with typed bindings and strict TypeScript.
- [ ] Bun scripts for dev, test, check, and deploy.
- [ ] Wrangler config with only required bindings.
- [ ] `.dev.vars.example` and `.gitignore` entries.
- [ ] Database migrations versioned and tested.
- [ ] Local `make dev` / `make kill` / `make check` work.
- [ ] Secrets never reach frontend bundles or git.
- [ ] Current limits and pricing verified before promising free hosting.
