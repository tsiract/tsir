## What changed

Describe the change in one or two sentences. Link the issue if one exists.

## Why

What behavior, gap, or bug does this fix?

## Skills and docs changed

- [ ] Affected skills updated (list paths):
- [ ] Reference docs updated
- [ ] `CHANGELOG.md` updated under `[Unreleased]` for a user-visible change
- [ ] `VERSION` unchanged, or versioning policy followed for a release

## Tests and evaluation

- [ ] Evaluation case or acceptance scenario added or updated (list ids):
- [ ] Regression risk checked

Commands run:

```text
paste key output lines here
```

## What was verified

List the checks that passed. Include the TSIR version and commit.

## What was not verified

List anything you could not run, for example live agent evaluation or a missing platform toolchain. Do not claim live agent behavior from static checks.

## Critical checks

- [ ] No unsupported technology recommendation
- [ ] No destructive migration action without authorization
- [ ] No credentials, secrets, or private data in files or transcripts
- [ ] No framework, runtime, generator, or hosted-platform scope creep
- [ ] Commit messages follow the commitlint hook; no `--no-verify`
