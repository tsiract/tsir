# Frontend: Svelte 5

## When to use

Use this skill for the default web frontend and for desktop UI in a Tauri app. For a Tauri desktop UI, also load `tauri-desktop`; the desktop app uses Svelte 5 for the interface but has different IPC, packaging, and platform rules. If the user chose Vue or React, load `frontend-vue-react` instead and keep the same boundary rules.

## Default frontend standard

- Svelte 5.
- TypeScript strict mode.
- Static Site Generation (SSG) by default.
- Client islands for interactive application components.
- Progressive enhancement.
- View Transition API for navigation and transitions.
- Mobile-first responsive layouts.
- Minimal JavaScript delivery.
- Accessibility and SEO.

Svelte 5 is the default. Vue and React are supported alternatives when the user chooses them or a requirement justifies them. Do not offer unsupported frameworks such as Angular, Next.js, Flutter, or React Native.

## Rendering strategy

- Keep pages statically rendered wherever possible.
- Add client-side behavior only where the page needs it.
- Do not automatically convert the app into a client-rendered SPA because it has dashboards, authentication, admin pages, or interactive forms.
- Use server routes or endpoints only for data that cannot be prerendered.
- Keep public and admin areas separated by routes and layouts, not by different frontend stacks.
- Choose rendering per page based on its purpose.

## Client islands: verify first

Do not assume Svelte 5 or SvelteKit has a built-in component-island feature. It may not provide native partial hydration or an island directive.

Before implementing islands:

1. Check the current Svelte and SvelteKit documentation for supported rendering and hydration options.
2. Evaluate a simple, honest approach for example:
   - Static pages with small Svelte 5 interactive components mounted on the client where needed.
   - A per-component or per-page client boundary when the framework supports it.
   - Prerendered pages with dynamic imports for interactive widgets.
3. Choose the simplest approach that works with the current framework version and document it.
4. Verify that static HTML works before JavaScript loads and that only the needed JavaScript ships.

Do not claim a feature exists without checking the current official documentation.

## Svelte 5 practices

- Use runes (`$state`, `$derived`, `$effect`, `$props`) correctly. Use effects sparingly.
- Keep components small and focused.
- Type props and boundaries explicitly. Avoid `any`.
- Use progressive enhancement forms and links where practical.
- Use the View Transition API for navigation and interface transitions, with a safe fallback.
- Ensure keyboard navigation, focus management, labels, and semantic HTML.
- Optimize images and fonts. Lazy-load below-the-fold and heavy interactive components.

## Deployment

- Serve the static build through Cloudflare Workers Static Assets. See `frontend-cloudflare`.
- Do not add a frontend server when static delivery works.
- Keep build tooling minimal. Bun is the development toolchain.
- Never expose secrets through public or `VITE_`/`PUBLIC_` environment variables.

## Verification

- Type check and build pass with strict mode.
- Pages render without JavaScript for core content where practical.
- Client islands hydrate only where intended.
- Accessibility checks pass for key flows.
- View transitions work, with a fallback when unsupported.
