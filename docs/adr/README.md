# Architecture Decision Records

TSIR records its cross-project technology decisions here. Each project created with TSIR keeps its own ADRs in the project repository and uses the same structure.

| ADR | Decision | Status | Date |
| --- | --- | --- | --- |
| [0001](0001-rust-first-systems.md) | Rust-first systems development | Accepted | 2026-12-30 |
| [0002](0002-go-vs-rust-networking.md) | Go default for networking; Rust as supported alternative | Accepted | 2026-12-30 |
| [0003](0003-tauri-2-desktop.md) | Tauri 2 + Rust + Svelte 5 desktop default | Accepted | 2026-12-30 |
| [0004](0004-godot-default-game-engine.md) | Godot default game engine; explicit user selection required | Accepted | 2026-12-30 |
| [0005](0005-c-first-embedded.md) | C-first microcontroller and embedded development | Accepted | 2026-12-30 |

## Project ADR template

```markdown
# ADR: <decision title>

- Status: Proposed | Accepted | Superseded
- Date: YYYY-MM-DD
- Project category:
- Target platforms or hardware:

## Context

What product, requirement, constraint, or measurement requires a decision?

## Decision

What technology or architecture is selected?

## Alternatives considered

Which options were evaluated and why were they rejected? Include resource measurements and missing measurements.

## Consequences

Technical trade-offs, resource considerations, platform limitations, and maintenance implications.

## References

Official documentation, versions, and access dates.
```

Do not create an ADR for a trivial choice. Do create one for a category default alternative, game engine choice, networking language choice, desktop framework alternative, embedded language/SDK choice, or a decision that constrains deployment or data.
