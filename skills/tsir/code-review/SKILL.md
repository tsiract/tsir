# Code Review

## When to use

Use this skill when reviewing changes.

## Review checks

- Does the change solve the actual problem?
- Is it the smallest reasonable change?
- Are boundaries clear?
- Are dependencies justified?
- Is external input validated?
- Are errors handled explicitly?
- Are security boundaries preserved?
- Are tests meaningful?
- Is documentation accurate?
- Does the change avoid unrelated refactoring?

## Reject when

- It adds unnecessary abstraction.
- It introduces unverified claims.
- It hides errors.
- It uses fake implementations as production substitutes.
- It forces a framework or ecosystem where not needed.
