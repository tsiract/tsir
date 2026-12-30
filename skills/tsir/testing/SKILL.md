# Testing

## When to use

Use this skill for test strategy and validation.

## Rules

- Prefer strict typing across all languages. TypeScript strict mode is required.
- Validate external data at system boundaries.
- Use real quality gates. A gate must fail when the code is wrong.
- Verify functionality, type safety, database integrity, migration behavior, security boundaries, resource use, and build reproducibility.
- Test against the actual selected database for database behavior.
- Test API contracts with the frontend and mobile clients where practical.
- Mocks are acceptable only in isolated unit tests and must be clearly identified as test doubles.
- No fake implementations in production code.
- Do not claim completion based on code generation alone.

## Test layers

- Unit tests for pure logic and validation.
- Integration tests for handlers, persistence, and migrations.
- End-to-end checks for critical user journeys where the project supports them.
- Build, type check, format, and lint checks in `make check`.

## Practice

- Test behavior and outcomes, not private implementation details.
- Cover the rules discovered during product discovery, especially edge cases (payments, booking conflicts, permissions, time zones).
- Keep tests deterministic and fast. Do not weaken tests to make CI pass.
