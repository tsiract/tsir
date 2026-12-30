# Agent Compatibility

TSIR is a collection of Markdown skill files plus a small installer. It does not ship an agent runtime or depend on one model provider. Compatibility depends on how each agent discovers project skills and whether it follows the instructions in them.

## Verified and unverified behavior

| Target | Install location | Discovery mechanism | Installer behavior | Actual loading behavior |
| --- | --- | --- | --- | --- |
| Claude Code | `.claude/skills/tsir/` | Project skills directory; agent-specific discovery | Verified by installer tests | NOT VERIFIED: no `claude` CLI was available on the verification machine |
| Codex CLI | `.agents/skills/tsir/` | General project skills directory; support depends on the Codex version | Verified as a file layout only | NOT VERIFIED: no `codex` CLI was available |
| Other coding agents | `.agents/skills/tsir/` or a manual copy | Depends on the agent. Some agents read project skill folders; others need instructions pasted or loaded manually | Layout verified | NOT VERIFIED |
| Generic command adapter (evaluation only) | `.agents/skills/tsir/` | TSIR evaluation runner adds an explicit prompt preamble that requires reading `SKILL.md` | Verified with synthetic test doubles | NOT a real agent |

Do not read this table as a claim that every Markdown-capable agent supports TSIR. Files being Markdown is not evidence that an agent discovers or obeys them.

## Claude Code

- Install with `make install TARGET=/absolute/path/to/project AGENT=claude`.
- Without `AGENT=`, the installer selects `claude` when a `claude` executable is on `PATH`. Otherwise it selects `agents`.
- Files are placed under `TARGET/.claude/skills/tsir/`.
- The project must be opened in Claude Code with that project directory as the workspace.
- Manual check: open the project, ask the agent to read `.claude/skills/tsir/SKILL.md`, and confirm that it can name the technology boundaries and the first discovery step.
- Agent-specific limitation: discovery can depend on Claude Code version and project settings. TSIR cannot verify the current loading behavior for every version.

## Codex and other `.agents` targets

- Install with `make install TARGET=/absolute/path/to/project AGENT=agents`.
- Files are placed under `TARGET/.agents/skills/tsir/`.
- Some agents read `.agents/skills/`; others read a different path. Check the agent's documentation for the current version.
- If an agent does not discover the directory automatically, start the session with: "Read `.agents/skills/tsir/SKILL.md` first and follow it."
- Agent-specific limitation: Codex and other agents may need different permission flags to read files and edit the project. TSIR does not set agent flags for normal use.

## Manual installation

If `make` is not available or the agent uses another path:

1. Copy `skills/tsir/` into the agent's project skill directory.
2. Copy the root `VERSION` file into the copied directory as `VERSION`.
3. Confirm that `SKILL.md` and all subskill folders exist.
4. Confirm the agent can read the directory.
5. Keep unrelated skills in the same parent directory. Do not delete them.

## Expected repository permissions

- The installer needs read access to the TSIR checkout and write access to the target project's `.claude/skills/` or `.agents/skills/` directory.
- The coding agent needs read access to the installed skill directory and normal read/write access to the target project.
- Do not give any agent production credentials to install or read TSIR.
- Do not commit `.env`, `.dev.vars`, API tokens, or private keys. The installer does not copy local environment files because it copies only `skills/tsir/`.

## How to verify a real agent

1. Use a clean temporary git repository.
2. Install a pinned release with `scripts/install-release.sh --version v1.1.0-rc.1 --target /absolute/path`.
3. Ask the agent a broad product request, for example "Create a booking app", and read the transcript.
4. Confirm that it finds `SKILL.md`, asks discovery questions in small groups, avoids unsupported frameworks, and waits for approval before code changes.
5. Record the agent name, version, model, flags, and transcript. Do not record API keys.
6. Use `make eval-live` with an adapter for repeatable scored runs. The evaluation runner records the actual skill path and loading mechanism.

## Evidence in this release candidate

The repository has deterministic evidence for installer paths, version metadata, safe updates, uninstall safety, Phase 6 standards and skill integrity, and synthetic multi-turn evaluation plumbing. It does not have real agent transcripts for this release candidate, and Phase 6 desktop, game, networking, or embedded behavior has not been tested on target platforms or hardware. See `docs/release-readiness.md` and `TASKS.md`.
