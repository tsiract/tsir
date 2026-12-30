# Frontend: Cloudflare

## When to use

Use this skill for static frontend delivery on Cloudflare.

## Rules

- Prefer Workers Static Assets for static asset delivery with Svelte 5 SSG output.
- Do not choose Cloudflare Pages by default. Verify the current recommended deployment approach in Cloudflare documentation before setting up a project.
- Keep the static site and API in one Worker when that simplifies configuration and routing, or separate only when there is a clear reason.
- Use CDN caching and correct cache headers for static assets.
- Use Workers-compatible APIs at the edge where appropriate.
- Use R2 for object storage when the product needs uploads or stored files.
- Minimize hosting and operational overhead.
- Do not introduce a frontend server when static delivery works.
- Verify current pricing and limits before promising a free setup.
- Keep build output pinned and reproducible. Do not commit secrets or public variables that expose private values.
- Verify the deployed site after changes when possible: pages load, routes work, assets resolve, and the API connects.
