# Verify

## When to use

Use this skill when work claims to be done, before reporting completion.

## Rules

- Check evidence, not intentions.
- Run the smallest real check that covers the change: tests, builds, type checks, migration validation, firmware size checks, exported game builds, packaged desktop checks, and other relevant commands.
- Confirm acceptance criteria are met.
- Do not skip failed checks. Fix the cause. Do not weaken assertions or hide errors.
- Report what was checked, what failed, and what was not checked.
- For a website or app, run one build or typecheck and a startup check; report if you did not view it.
- For desktop, do not claim Windows, macOS, or Linux behavior you did not run on that OS. Do not claim permission boundaries you did not test.
- For games, verify exported builds on claimed platforms and report what remains untested. Do not present editor play mode as platform validation.
- For embedded, do not claim hardware validation unless the target board was tested. A successful cross-build or simulator test is not hardware validation.
- Do not claim resource savings or performance improvements without measurement.
- Do not claim completion without verification.

## Output

State:
- What was checked.
- What passed or failed.
- What could not be checked.
