# Frontend: Svelte 5

## When to use

Use this skill for frontend work.

## Primary framework

Svelte 5 with TypeScript strict mode.

## Focus

- Svelte 5 runes.
- Modern browser APIs.
- Progressive enhancement.
- Minimal JavaScript delivery.
- Efficient rendering.
- Accessibility.
- Responsive design.
- View Transition API.

## Rendering strategy

Public-facing pages: prefer SSG and prerendering, optimize SEO, deliver static assets, minimize client-side JavaScript, use Cloudflare Pages-compatible deployment.

Administrative applications: prefer SPA architecture, client-side routing, avoid unnecessary server rendering, use View Transition API, keep admin separate from public pages.

Do not force every route into one rendering strategy. Choose based on page purpose.

## Deployment

Cloudflare is preferred for frontend delivery. Optimize for Cloudflare Pages, static asset delivery, CDN caching, edge-compatible APIs, and Cloudflare R2 when applicable. Do not introduce a frontend server when static delivery works.
