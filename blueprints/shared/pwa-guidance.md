# PWA Capability Profile

A PWA is an optional capability profile on the standard Svelte 5 frontend. It is not a separate frontend framework and not a separate blueprint.

## When to enable it

Enable PWA capabilities only when the product needs them:

- Customers install the app from the browser.
- Some pages or data must work offline.
- Push notifications are useful and supported on the target devices.
- The product is mobile-first but does not need native hardware, App Store, or Play Store distribution.

If the product needs native hardware, background execution, or store distribution, use the native Swift or Kotlin blueprint instead.

## Minimum setup

1. `manifest.webmanifest` with `name`, `short_name`, `start_url`, `display: standalone`, `background_color`, `theme_color`, and 192px + 512px icons.
2. `<link rel="manifest" href="/manifest.webmanifest">` and `<meta name="theme-color">` in each HTML page or shared head include.
3. HTTPS in production.
4. A service worker only if offline behavior or notifications are needed.

## Service worker rules

- Cache the app shell and static build assets with a versioned cache name.
- Use network-first for API data. Do not cache authenticated API responses in a shared cache.
- Never cache secrets or tokens.
- Clean old caches on activate.
- Provide an update path: when a new service worker is waiting, show an update action or reload after activation.
- Keep the worker small and explicit. Do not use a large caching library unless needed.

## Offline behavior

- Decide what works offline. Static pages and the app shell are the safe default.
- Show a clear offline banner when fetches fail.
- Disable or queue writes. Do not pretend a booking succeeded offline.
- For read-only offline data, store it per user and clear it on logout.

## Notifications

- Use Web Push only when needed.
- Ask for permission after a clear user action.
- Verify current platform support in browser documentation. Support and permission behavior differ by platform, especially on iOS.
- Keep a fallback (email or in-app list) for every notification flow.

## Mobile performance and accessibility

- Mobile-first layout, safe-area padding, touch targets of at least 44px.
- Viewport meta with `width=device-width, initial-scale=1`.
- Minimal JavaScript per page. Keep islands small.
- Optimize fonts and images. Lazy-load below-the-fold content.
- Keyboard, focus states, labels, and readable contrast.

## Verification checklist

- [ ] Manifest is valid and icons exist.
- [ ] Install prompt or manual install works on a supported browser.
- [ ] Offline behavior tested with the network disabled.
- [ ] No authenticated data or secrets in Cache Storage.
- [ ] Update flow tested with a changed service worker.
- [ ] Critical pages tested on iOS Safari and Android Chrome.
- [ ] Performance measured on a mobile profile.
