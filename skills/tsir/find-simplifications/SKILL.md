# Find Simplifications

## When to use

Use this skill for cleanup, removing AI-generated slop, or finding dead code, unused APIs, and duplicate logic.

## Rules

- Remove unnecessary code first. Prefer deletion over addition.
- Find dead code, unused APIs, duplicate logic, unused imports, and speculative abstractions.
- Name every consumer before removing anything.
- Keep behavior unchanged unless required.
- Make one verified change at a time.
- Run checks after each change.
- Do not remove code that is used only by tests without updating the tests.

## AI-generated slop

Common signs:

- Layers and wrappers that add no behavior.
- Generic abstractions for one implementation.
- Placeholder or fake production code.
- Repeated validation or error handling.
- Comments that repeat the code.
- Unused dependencies and configuration.

Remove these with the smallest correct change.
