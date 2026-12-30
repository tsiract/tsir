# Release Notes

Each release has a file named `docs/releases/v<VERSION>.md`. The release workflow reads that file, appends the tagged commit and archive checksum, and uses the result for the GitHub release.

## Required format

```markdown
# TSIR vX.Y.Z

- Version: X.Y.Z
- Git commit: recorded by the release workflow from the pushed tag
- Release date: YYYY-MM-DD
- Status: published / release candidate (not published)

## Major changes

## Added skills or capabilities

## Removed or renamed skills

## Compatibility implications

## Known limitations

## Verification

## Release artifact

- Archive: `dist/tsir-X.Y.Z.tar.gz`
- Checksum: recorded in the release assets and `dist/tsir-X.Y.Z.tar.gz.sha256`
```

Do not invent a commit hash or a release URL. The release workflow writes the real commit after the tag exists. If a release is not published, say so.
