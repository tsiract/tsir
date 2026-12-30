# Performance

## When to use

Use this skill for performance investigation, optimization, and resource review.

## Rules

- Measure before claiming improvement. Capture a baseline and repeat the same measurement after.
- Find the actual bottleneck before changing code. Do not rewrite for speed without evidence.
- Prefer efficient native libraries.
- Avoid unnecessary allocations and copies.
- Use bounded concurrency and bounded queues.
- Avoid unbounded caches.
- Avoid excessive database connections.
- Avoid unnecessary polling.
- Use efficient serialization.
- Index for real query patterns. Measure query plans where useful.
- Keep frontend JavaScript minimal. Lazy-load heavy islands.
- Verify performance claims with committed benchmarks, profiling results, or measured checks.
- Do not sacrifice correctness, security, or reliability for marginal savings.

## Web and mobile checks

- Measure load on a mobile network and mid-range device where relevant.
- Check page weight, image and font size, and time to first interactive content.
- Check server response time and database time separately.
- Check memory and CPU under expected and peak load.
- Verify Cloudflare or hosting limits against measured usage before promising a plan.

## Report

State the baseline, the change, the result, and what was not measured.
