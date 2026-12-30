# Product Discovery

## When to use

Use this skill for a new product request, a broad or vague request, or any request where product rules, users, geography, project category, game engine, embedded hardware, mobile delivery, or hosting budget will change the design.

Examples: "Create a booking app", "Build a marketplace for Singapore and the Philippines", "I need an iOS and Android app", "I want to keep hosting costs low."

Do not start implementation, folder creation, dependency installation, or schema generation during discovery.

## How to run the interview

- Ask adaptively, not from a fixed questionnaire.
- Ask only questions that materially affect the design.
- Ask in small groups of about two to four related questions.
- Never ask for information the user already gave or that the codebase already shows.
- Accept "not sure". Give a recommendation with a short reason.
- Use plain language. Avoid framework names and internal terminology.
- Stop when the design decisions are clear enough to plan. Do not ask every question in this skill.

## General questions

Establish what is relevant:

1. What product are we building, and what problem does it solve, and which project category is it: web, mobile, systems, networking, desktop, game, embedded, or a clear combination?
2. Who are the intended users?
3. What are the primary user journeys?
4. What roles and permissions are needed?
5. Which geographic market is served?
6. Is it single-country or international?
7. Which integrations or external services are needed?
8. What is required for the first release?
9. What usage and performance do you expect (users, peak traffic, busy periods)?
10. Is a mobile app needed, or is a mobile-friendly web app enough?

## Category decisions

Ask only the category questions that apply. Record material choices in the project ADR.

### Systems or CLI

Rust is the default. Ask whether a required platform SDK, existing codebase, or library needs another language. Do not ask the user to choose Rust without a concrete reason, and do not add Go for convenience.

### Networking

Make an explicit Go or Rust decision. Ask about expected connections, traffic, latency, memory and CPU limits, deployment targets, cross-compilation needs, and team maintenance preference. Default to Go; Rust is fully supported. Explain the trade-off and record the decision in the ADR.

### Desktop

Confirm the product is a desktop application, not a website. Ask which of Windows, macOS, and Linux are required, which native features are needed, and whether offline use, local files, or system integration matter. Default to Tauri 2 with Rust and Svelte 5. Electron requires a documented requirement Tauri cannot satisfy.

### Games

Before initializing a game project, research currently relevant engines and ask the user which engine they want. At minimum present Godot (default recommendation), Bevy, Unity, Unreal Engine, Defold, and any other current engine that fits the game. Ask about 2D or 3D, target platforms, minimum hardware, online play, and commercial licensing needs. Present runtime and editor resource trade-offs and missing measurements honestly. Do not initialize files or install an engine before the user answers. Do not ask again after the user selects an engine for that project. See `game-engine-selection`.

### Embedded and microcontrollers

Establish the target hardware before language and toolchain selection. Ask for board or MCU model and revision, architecture, RAM, flash, clocks, power constraints, peripherals, communication protocols, RTOS or bare-metal needs, debug and flash method, vendor SDK preference, and hardware availability for testing. C is the default; C++, Rust, and other languages remain selectable with reasons. Do not assume all MCU families share a toolchain or SDK.

## Product-specific discovery

Choose questions from the product category that actually applies. These are prompts, not a checklist.

### Booking and reservations

- Is this for appointments, hotels, restaurants, rentals, events, or something else?
- One business or a marketplace with multiple providers?
- Who manages availability and schedules?
- Does the customer book a time slot, a resource, or a capacity-limited service?
- Are bookings auto-confirmed or manually approved?
- Deposit, full payment, or pay later?
- Cancellation, rescheduling, refund, and no-show rules?
- Recurring bookings, waitlists, or group bookings?
- Can customers book without an account?
- Do providers or staff need separate dashboards?
- Which notifications are required (email, SMS, push, reminders)?
- Time zones and local date, time, and currency formats?

### Marketplace

- Who are the sellers or providers and who are the buyers?
- Who owns and manages listings?
- Commission, fees, and payout model?
- Trust: reviews, verification, disputes, refunds?
- Search, ranking, and filtering needs?
- Messaging between parties needed?

### E-commerce

- Product catalog, variants, inventory, and tax rules?
- Shipping regions and methods?
- Payment providers available in the target countries?
- Returns, refunds, and order tracking?
- Guest checkout allowed?

### SaaS and internal management systems

- Who are the organizations or tenants, and is data isolated between them?
- Roles, permissions, and approval flows?
- Reporting, export, and audit needs?
- Subscription plans, trials, and billing?
- Data import from an existing system?

### Social, community, and content

- User profiles, relationships, and feeds?
- Moderation, reporting, and abuse controls?
- Privacy and data retention rules?
- Media uploads and storage needs?

### Other web or mobile products

Identify the core entity, the core action, who performs it, the business rules around it, and the data that must be preserved. Ask follow-up questions from that model.

## Geographic and international requirements

When the product serves users in more than one country, establish:

- Initial target country or countries.
- Whether international expansion is part of the first release.
- Currencies and payment providers available in each country.
- Languages, localization, and right-to-left support where needed.
- Time zones and daylight saving behavior.
- Regional date, time, number, and address formats.
- Phone number conventions.
- Privacy, consumer protection, and business regulations that apply.
- Data residency or hosting requirements.

Do not assume a design for one country works internationally. Research country-specific requirements from authoritative sources with `external-context`. Keep confirmed regulatory facts separate from assumptions.

## Mobile delivery decision

Ask whether the product needs a native app or a mobile-first web app when this affects the product. Explain both in plain language.

- Mobile-first PWA: the same Svelte 5 frontend, installable from the browser, with offline and notification support where the platform allows. One codebase. No app stores needed for installation.
- Native app: separate Swift app for iOS and Kotlin app for Android. Needed when the product depends on native hardware, deep platform integration, background execution, or full App Store and Play Store presence.

Ask which platforms are required and which native capabilities matter. Recommend PWA when it meets the requirements. Do not make native the default. Load `mobile-pwa`, `mobile-swift`, or `mobile-kotlin` later.

## Hosting and cost decision

Ask in plain language, for example:

"Would you like to keep hosting costs as low as possible by using Cloudflare's free offerings within their usage limits, or do you expect enough traffic to need paid hosting?"

Explain the tradeoff simply: free tiers have usage limits, and paid hosting removes those limits and adds support. If the user is unsure, recommend starting on free offerings when workload fits.

Never promise a free solution from memory. Check the current Cloudflare pricing and service limits with `external-context` before committing.

## Web backend and database decisions

Use this section for web applications. Do not force these web backend options into networking, systems, desktop, game, or embedded projects.

- Ask about expected request volume, concurrent users, peak traffic, request duration, CPU-heavy work, background jobs, real-time needs, latency, geography, and data access patterns.
- Default to Rust with Tokio. Supported alternatives are Cloudflare Workers + Hono, Bun, Zig, and Go.
- Ask whether the user has a preferred supported backend only when it matters. If the user is unsure, recommend Rust with a plain-language reason and mention the alternatives.
- Use `backend-rust` for the default, `backend-cloudflare-workers` for Workers + Hono, and `backend-web-alternatives` for Bun, Zig, or Go.
- For the frontend, default to Svelte 5. If the user asks, Vue and React are supported alternatives. Record any alternative choice and reason in the ADR.
- New projects start with SQLite. Do not ask the user to choose a database; confirm any existing database or migration constraint instead.

## Requirements summary and approval

Before planning or building, present a short summary:

- Product and problem.
- Project category.
- Users, roles, and main journeys.
- Core product rules.
- Geographic scope and country-specific items.
- Target platforms, hardware, and resource constraints.
- Mobile delivery choice and reason, where applicable.
- Web frontend choice and reason, where applicable.
- Web backend choice and reason, where applicable.
- Database strategy, where applicable.
- Hosting and cost approach, where applicable.
- Systems or networking language choice and reason, where applicable.
- Desktop framework choice and reason, where applicable.
- Game engine choice and reason, after explicit user selection.
- Embedded language, SDK, and toolchain, after target hardware is known.
- Integrations and notifications.
- First-release scope and non-goals.
- Assumptions, risks, open decisions, and measurements that are missing.

Ask for agreement on significant decisions. Then move to `project-planning`.
