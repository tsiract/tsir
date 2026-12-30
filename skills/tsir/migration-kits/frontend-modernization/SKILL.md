# Migration Kit: Frontend Modernization

## When to use

Use this kit when a legacy application has server-rendered pages, templates, or an old browser client that must move to a supported TSIR web frontend. It is a focused companion to `migration-and-rewriting`. Use `frontend-svelte5` for the default, or `frontend-vue-react` when the user chooses Vue or React.

## Target

Default: Svelte 5. If the user chooses Vue or React, use that framework with the same strict TypeScript, static-rendering, accessibility, and minimal-JavaScript expectations.

- Svelte 5 by default, or the user-selected Vue or React.
- TypeScript strict mode.
- Static Site Generation with small client islands.
- Progressive enhancement.
- View Transition API where appropriate.
- Mobile-first responsive layout with minimal JavaScript.
- Server-rendered pages stay server-rendered where they are static; interactive islands mount only the needed component.

## Page inventory and mapping

Before code, map every legacy page:

| Legacy route | Purpose | Roles | Key actions | Modern route | Rendering | Compatibility notes |
| --- | --- | --- | --- | --- | --- | --- |

Rules for the mapping:

- Preserve URLs that users, bookmarks, or external systems depend on. Redirect old URLs when the new route differs.
- Preserve the logical navigation hierarchy and workflows.
- Keep search query parameters and required form fields compatible.
- Do not copy legacy template internals, inline scripts, or CSS frameworks.
- Decide per page whether it can be static, needs an island, or must stay server-rendered.
- Do not turn the whole application into a client-rendered single-page app because it has dashboards, login, or forms.

## Migration order

1. Freeze the page mapping and shared layout.
2. Create the static page shell and design tokens.
3. Move one low-risk read-only page, verify it, and compare behavior with the legacy page.
4. Move form and write workflows with explicit validation and error states.
5. Move role-specific pages and navigation after authentication is verified.
6. Redirect legacy URLs, check SEO metadata, and remove old templates only after parity checks pass.

## Compatibility and verification

- Compare HTTP status, required content, form submissions, validation errors, and redirects for each migrated page.
- Verify keyboard navigation, focus states, labels, contrast, and mobile layout at small and large widths.
- Run typecheck, build, and tests. Check that static pages are readable without JavaScript.
- Check that tokens and personal data are not stored in shared caches, URLs, or client logs.
- Report what is preserved, what changed, and what still needs manual browser verification.

## Rules

- Do not introduce Flutter, React Native, Angular, Next.js, or a framework outside the supported set (Svelte 5, Vue, React).
- Do not keep legacy client-side globals or duplicate business rules in the browser.
- Keep business rules on the backend or in shared validation where they are enforced.
- Do not remove a legacy page until its replacement passes parity checks.
