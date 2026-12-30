# Frontend: Vue and React

## When to use

Use this skill when the user chooses Vue or React for a web frontend, or when a documented requirement makes one of them a better fit than the default Svelte 5. Do not load it to replace the default without a reason. Record the choice and reason in the project ADR. Keep the same product, security, testing, and verification rules as the default frontend.

## Stack

- Vue 3 with TypeScript strict mode, or React 18+ with TypeScript strict mode.
- A minimal build tool such as Vite unless the selected framework requires another.
- Static pages or server-rendered output where practical. Do not default to a client-only SPA.
- Client-side interactivity only where the page needs it.
- Minimal client JavaScript and no unnecessary UI or state libraries.
- No Angular, Next.js, Flutter, React Native, or other unsupported frontend framework.

## Architecture rules

- Keep static content readable before JavaScript loads where practical.
- Keep public and authenticated or admin areas separated by routes and layouts, not by different frontend stacks.
- Keep business rules on the backend or in shared validation that the UI cannot bypass.
- Validate external input at the boundary. Do not trust client-side validation alone.
- Keep API contracts explicit and typed. Share types where practical without coupling the UI to database internals.
- Use progressive enhancement for forms and navigation. Use the View Transition API with a fallback where supported.
- Keep mobile-first responsive layouts, accessibility, keyboard navigation, focus handling, labels, and semantic HTML.
- Never expose secrets through `VITE_` or other public environment variables.

## Project structure

Keep one clear feature or route layout:

```text
src/
  pages/ or routes/       Page-level components and layouts
  components/             Reusable UI components
  lib/api.ts              Typed API client
  lib/validation.ts       Shared client-side validation helpers
  styles/                 Design tokens and global styles
public/                   Static assets
```

- Keep page components thin. Put API calls and domain logic in modules.
- Avoid global state stores unless multiple distant components share real state.
- Avoid adding a router or state library when the framework or page structure does not need it.
- Keep build tooling minimal and pin dependency versions.

## Resource optimization

- Ship only the JavaScript needed for each page. Use code splitting for heavy interactive parts.
- Avoid large UI frameworks, icon packs, and date libraries when a small local component or native API works.
- Optimize images and fonts. Lazy-load below-the-fold and heavy parts.
- Avoid unnecessary client-side data fetching and polling. Use explicit server data where practical.
- Measure bundle size before and after adding a dependency. Do not claim savings without measurement.

## Testing and checks

- Type check with strict TypeScript.
- Run unit tests for validation, API clients, and important components.
- Run a production build in `make check`.
- Check that core pages render without JavaScript where practical and that only needed JavaScript ships.
- Check keyboard navigation, focus states, labels, contrast, and small-screen layouts.
- Test errors explicitly. Do not fall back silently to fake data.
- Run format and lint checks in `make check`.

## Platform considerations

- Verify browser support for the chosen framework version and build target.
- For a PWA, test installability, offline behavior, and updates on the target browsers.
- Do not assume the framework has a built-in island feature. Verify current official documentation before using a hydration pattern.
- Keep deployment output static where practical. Do not add a frontend server when static delivery works.

## Build and deployment

- Provide `make install`, `make dev`, `make kill`, and `make check`.
- `make dev` runs `make kill` first and binds local development to localhost.
- `make kill` stops only processes owned by this project.
- Serve the static build through Cloudflare Workers Static Assets or the selected static host.
- Document environment variables, build output, and deployment steps. Never commit secrets.

## Common mistakes

- Replacing Svelte 5 with Vue or React without a user choice or documented reason.
- Turning the whole app into a client-only SPA because it has forms or admin pages.
- Adding a large state, UI, or data-fetching library without a measured need.
- Duplicating business rules in the client.
- Exposing secrets through public build variables.
- Claiming an island or hydration feature the framework does not support.
- Skipping type checks, builds, or accessibility checks.

## Official references

- Vue documentation: https://vuejs.org/guide/
- React documentation: https://react.dev/learn
- Vite documentation: https://vite.dev/guide/
- TypeScript documentation: https://www.typescriptlang.org/docs/

Verify current versions and framework capabilities at project start.
