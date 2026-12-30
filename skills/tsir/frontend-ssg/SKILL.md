# Frontend: SSG

## When to use

Use this skill for static rendering, prerendering, SEO, and minimal JavaScript delivery.

## Rules

- Default to static site generation and prerendering.
- Generate pages at build time wherever content does not depend on the current user.
- Optimize for SEO: descriptive titles, meta descriptions, canonical URLs, structured data where useful, sitemap, and robots rules.
- Deliver static assets through a CDN. On Cloudflare, use Workers Static Assets. Do not default to Cloudflare Pages.
- Minimize client-side JavaScript. Ship interactive islands only where needed.
- Keep static HTML meaningful before JavaScript loads.
- Do not add a frontend server when static delivery works.
- Rebuild or revalidate static pages through a documented process when content changes.
- Verify the build output: routes exist, assets resolve, and no page depends on a missing server endpoint.
