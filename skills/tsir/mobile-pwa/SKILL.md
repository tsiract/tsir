# Mobile: PWA

## When to use

Use this skill when the product needs a mobile-first web application or when mobile delivery Option A (PWA) is selected.

It builds on the standard Svelte 5 frontend. It does not introduce a second frontend stack.

## Core requirements

- Responsive, mobile-first layout with safe-area handling.
- Web app manifest with name, icons, theme color, display mode, and start URL.
- HTTPS in production.
- A service worker only where offline or caching behavior is needed.
- Installability from the browser.
- Accessible touch targets, readable text, and keyboard support.
- Minimal JavaScript and fast first load on mobile networks.

## Installability

- Provide icons in required sizes and a manifest that meets current browser install criteria.
- Verify install behavior in current browser documentation. Requirements change.
- Do not rely on an install button alone; support normal browsing too.

## Offline behavior

- Define which data and pages work offline. Do not cache everything by default.
- Use a deliberate caching strategy for the app shell and static assets.
- Never cache private or sensitive user data in shared caches.
- Show a clear offline state and recover when the network returns.
- Make writes safe: queue or block actions that need the server.
- Test offline mode in real browsers.

## Notifications

- Use Web Push only when the product needs it.
- Verify current platform support in browser documentation. Support and permission behavior differ between platforms, especially on iOS.
- Ask for permission only after a clear user action.
- Never use notifications for critical flows without a fallback.

## Service workers and updates

- Keep service worker logic small and explicit.
- Define cache versioning and cleanup.
- Handle updates so users do not stay on stale assets.
- Test upgrade from an older cached version.

## Browser compatibility

- Target modern mobile browsers: Safari on iOS, Chrome and other browsers on Android.
- Verify behavior on real devices or browser device emulation for critical flows.
- Test file and camera access, notifications, and install prompts where used.
- Do not assume features work on every browser; detect support and degrade gracefully.

## Performance

- Set a simple performance budget (for example, fast load on a mid-range phone and slow network).
- Lazy-load interactive islands and heavy assets.
- Optimize images and fonts.
- Measure with browser tools and real-device checks. Do not claim speed without measurement.

## Verification

- [ ] Manifest and icons are valid.
- [ ] App installs on supported browser/platform.
- [ ] Offline behavior tested.
- [ ] Cache does not store sensitive data.
- [ ] Update flow tested.
- [ ] Critical flows tested on iOS and Android browsers.
- [ ] Notifications tested on each supported platform when used.
- [ ] Performance measured on a mobile profile.
