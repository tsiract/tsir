# Versioning

TSIR uses Semantic Versioning. The root `VERSION` file is the single authoritative version source. Do not keep a second version number in the skills or installer.

## Rules

| Part | When to increment | Examples |
| --- | --- | --- |
| MAJOR | Breaking change to core orchestration behavior, supported technology boundaries, required skill contracts, or installed layout | Removing a supported backend, changing when approval is required, changing the skill directory name |
| MINOR | New compatible capability, skill, reference architecture, scenario, or workflow | Adding a new evaluation dimension or a compatible subskill |
| PATCH | Correction, clarification, documentation fix, or compatible improvement | Fixing a contradictory instruction or improving a test |

Release candidates use a SemVer pre-release suffix, for example `1.0.0-rc.1`. Git tags use `v` plus the exact `VERSION` value, for example `v1.0.0-rc.1`.

## Release metadata

Each public release identifies:

- Version: the exact value in `VERSION`.
- Git commit: the commit tagged for the release, recorded by the release workflow in the release notes.
- Release date: the date in `CHANGELOG.md` and in the tagged release notes.
- Major changes: the matching `CHANGELOG.md` entry.
- Added skills or capabilities.
- Removed or renamed skills.
- Compatibility implications.
- Known limitations.

The release notes format lives in `docs/releases/README.md`. Each release has a file at `docs/releases/v<VERSION>.md`.

## Installed version

`make install` copies the source skill collection and writes a derived `VERSION` file into the installed skill directory:

- `.claude/skills/tsir/VERSION`
- `.agents/skills/tsir/VERSION`

The value comes only from the root `VERSION` file of the TSIR checkout used for installation. This is metadata for the installed copy, not a second source of truth. Change the root `VERSION` first, then run the release checks.

Check the repository version:

```sh
make version
```

Check an installed copy:

```sh
make verify-install TARGET=/absolute/path/to/project AGENT=claude
make version TARGET=/absolute/path/to/project AGENT=claude
```

## Tag and release process

1. Update the skills, tests, documentation, and `CHANGELOG.md`.
2. Set the new version in `VERSION`.
3. Create or update `docs/releases/v<VERSION>.md`.
4. Run `make test`, `make check-docs`, `make check-version`, `make eval-report`, and `make release-archive`.
5. Resolve critical regressions and review `docs/release-readiness.md`.
6. Commit the change.
7. Create the tag with `git tag -a "v<VERSION>" -m "TSIR v<VERSION>"` and push the tag.
8. The release workflow validates the tag against `VERSION`, runs deterministic checks, builds the archive and checksum, and publishes the GitHub release. It refuses to replace an existing release or tag.

Never force-push or overwrite an existing release tag. Never silently replace an existing version. If a release is wrong, publish a new patch or pre-release version.

## Compatibility statement

Semantic versioning describes TSIR's own contracts and skill behavior. It does not guarantee compatibility with every AI coding agent, model version, or agent release. See `docs/agent-compatibility.md`.
