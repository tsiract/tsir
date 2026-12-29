# RFC 0002 — Redefine Tsir as an agentic engineering skill collection

- **Status:** Accepted
- **Date:** 2026-12-29
- **Author:** tsiract
- **Affects:** repository identity, `src/`, `plans/`, `docs/`, `Makefile`, CI, README
- **Related:** none yet

---

## 1. Summary

This proposal redefines Tsir. Tsir stops being a TypeScript backend framework. Tsir becomes an agentic engineering skill collection. The collection guides AI coding agents in planning, architecture, implementation, review, testing, and deployment of production-ready software.

The repository keeps its name. The repository changes its content. Framework code is removed in phases. Skill files in Markdown replace it.

This is a breaking change for every consumer of the framework.

---

## 2. Motivation

The current repository is a framework. It ships runtime packages, a CLI, apps, and build tooling. That conflicts with the new mission. The new mission says TSIR must not become another framework, ORM, runtime, or ecosystem that developers adopt.

The framework already contains useful engineering knowledge. That knowledge should be preserved as skill content, not as runtime code.

Who is affected:

- Framework users lose the framework.
- Skill users gain reusable engineering guidance.
- Maintainers stop maintaining runtime code and start maintaining skill content.

What is impossible or awkward today:

- There is no skill collection in the repository.
- The identity, README, and tooling describe a framework.
- There is no path to publish or consume skills.

---

## 3. Proposed design

### 3.1 New repository shape

```text
tsir/
  README.md
  skills/
    core-engineering/
      SKILL.md
    architecture/
      SKILL.md
    backend-rust/
      SKILL.md
    backend-database/
      SKILL.md
    backend-sqlite/
      SKILL.md
    backend-postgres/
      SKILL.md
    backend-migrations/
      SKILL.md
    backend-projections/
      SKILL.md
    frontend-svelte5/
      SKILL.md
    frontend-ssg/
      SKILL.md
    frontend-spa/
      SKILL.md
    frontend-cloudflare/
      SKILL.md
    mobile-swift/
      SKILL.md
    mobile-kotlin/
      SKILL.md
    desktop-tauri/
      SKILL.md
    infrastructure-docker/
      SKILL.md
    infrastructure-self-hosting/
      SKILL.md
    security/
      SKILL.md
    testing/
      SKILL.md
    performance/
      SKILL.md
    project-planning/
      SKILL.md
    code-review/
      SKILL.md
    migration-and-rewriting/
      SKILL.md
  reference/
    principles.md
    checklists.md
  Makefile
```

### 3.2 Skill format

Each `SKILL.md` contains:

- A short description.
- When to use the skill.
- Core rules.
- A small set of procedures.
- Links to reference docs when needed.

Skills use progressive disclosure:

1. A small core skill with universal principles.
2. Technology skills loaded only when relevant.
3. Reference documents loaded only when needed.
4. Task workflows for complex activities.

Shared principles live in one place. Skills do not repeat them.

### 3.3 Repository tooling

The Makefile changes:

- `make check` validates Markdown, links, and skill structure.
- `make dev` is removed or replaced with a preview command.
- `make test` validates skill files and examples.

CI changes:

- Remove framework build and test jobs.
- Add skill validation jobs.

### 3.4 Phased migration

Phase 0 — Freeze and document.

- Stop new framework features.
- Add this RFC.
- Record the freeze in `status.json` or a new status file.

Phase 1 — Add skill skeleton.

- Create `skills/` with all skill folders.
- Add a minimal `SKILL.md` to each folder.
- Keep framework code untouched.

Phase 2 — Port knowledge.

- Move useful content from `plans/`, `src/docs/`, and ADRs into skill files.
- Keep source references until the port is complete.

Phase 3 — Switch identity.

- Rewrite `README.md`.
- Update `package.json` metadata.
- Update `Makefile` and CI.
- Update `status.json`.

Phase 4 — Remove framework code.

- Remove `src/framework/`, `src/apps/`, and `src/tools/`.
- Remove framework-only configuration.
- Keep only skill content and validation tooling.

Phase 5 — Publish and verify.

- Validate all skills.
- Check links.
- Tag a release.

---

## 4. Alternatives considered

| Alternative | Why it lost | Would win if |
| ----------- | ----------- | ------------ |
| Keep framework and add skills alongside | The repository identity stays split. Users still see a framework. | The framework must remain supported. |
| Create a new repository for skills | Loses repository history and existing knowledge. | A clean break is required by policy. |
| Remove framework code immediately | Too risky. Knowledge is lost before it is ported. | Skill content already exists. |

---

## 5. Impact

| Question | Answer |
| -------- | ------ |
| Breaking change? | Yes. All framework packages and APIs are removed. |
| Packages affected | All under `src/framework/`. |
| Public API surface | Removed. |
| Deploy targets | No longer relevant. |
| New runtime dependency | None planned. |
| Bundle budget | Not applicable. |
| Performance | Not applicable. |
| Security | Trust boundaries move from runtime code to skill guidance. |

---

## 6. Migration and rollout

1. Deprecation: announce framework freeze and migration plan.
2. Migration: port knowledge into skills in phases.
3. Removal: remove framework code only after skills cover the same topics.

No removal happens before the corresponding skill content exists.

---

## 7. Testing

- Validate Markdown structure.
- Check all relative links.
- Validate skill front matter or metadata.
- Check that every skill folder has a `SKILL.md`.
- Review skill content for accuracy.

---

## 8. Evidence

No performance or security claims are made. No evidence exists yet.

---

## 9. Open questions

1. What exact skill file format and metadata should be used?
2. Should the skill collection be split into multiple repositories?
3. How should agents discover and load the skills?
4. Should any framework code be preserved as examples?
5. What validation tools should replace the current Makefile gates?

---

## 10. Review log

| Date | Status | Who | Note |
| ---- | ------ | --- | ---- |
| 2026-12-29 | Accepted | tsiract | Implementation started |
