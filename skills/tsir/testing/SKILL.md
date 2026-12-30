# Testing

## When to use

Use this skill for test strategy and validation.

## Rules

- Prefer strict typing across all languages. TypeScript strict mode is required. Use explicit types and error handling in Rust, Go, C, C#, C++, and engine scripts where supported.
- Validate external data at system boundaries, including IPC, files, network data, save files, and hardware readings.
- Use real quality gates. A gate must fail when the code is wrong.
- Verify functionality, type safety, database integrity, migration behavior, security boundaries, resource use, and build reproducibility.
- Test against the actual selected database for database behavior.
- Test API, IPC, and frontend/backend contracts at their boundaries where practical.
- Test every claimed platform or hardware target, or state that it was not tested.
- Do not claim hardware validation from a simulator or build. Do not claim exported game or packaged desktop behavior from editor play mode alone.
- Mocks are acceptable only in isolated unit tests and must be clearly identified as test doubles.
- No fake implementations in production code.
- Do not claim completion based on code generation alone.

## Category and platform checks

- Systems: unit, integration, failure, timeout, cancellation, shutdown under load, and resource checks. Run format, lint, tests, and release build.
- Networking: real loopback listener tests, protocol parsing and malformed input, partial reads, disconnects, timeouts, concurrency/race checks where supported, graceful shutdown, and load or benchmark evidence for performance claims.
- Desktop: frontend type check and tests, Rust format/lint/tests, IPC validation and permission boundaries, packaging build, and window/file/input checks on each supported OS.
- Games: engine tests for logic, input/scene/save-load checks, and exported builds on every claimed target platform. Measure runtime resources separately from editor and build costs.
- Embedded: host-side logic tests, simulator tests where useful, real hardware tests for peripherals/interrupts/timing/power loss/watchdog where relevant, plus firmware size and RAM/flash checks. Report what was tested on hardware.
- Web and mobile: type check, lint, tests, build, migration validation, accessibility, and critical browser/device journeys where practical.

## Test layers

- Unit tests for pure logic and validation.
- Integration tests for handlers, persistence, and migrations.
- End-to-end checks for critical user journeys where the project supports them.
- Build, type check, format, and lint checks in `make check`.

## Practice

- Test behavior and outcomes, not private implementation details.
- Cover the rules discovered during product discovery, especially edge cases (payments, booking conflicts, permissions, time zones, hardware limits, save corruption).
- Keep tests deterministic and fast where practical. Do not weaken tests to make CI pass.
- Keep platform and hardware test setup documented so another person can reproduce the check.
- State what was checked, what failed, and what was not checked.
