# Code Review

## When to use

Use this skill when reviewing changes or designs, or when you need adversarial review before accepting work.

## Review checks

- Does the change solve the actual problem?
- Is it the smallest reasonable change?
- Are module and security boundaries clear?
- Are dependencies justified?
- Is external input validated?
- Are errors handled explicitly?
- Are security boundaries preserved?
- Are tests meaningful?
- Is documentation accurate?
- Does the change avoid unrelated refactoring?
- Does it use only TSIR-supported technologies?

## Adversarial review

Look for failure modes and hidden assumptions:

- Challenge correctness, security, and performance.
- Check concurrency, error paths, and partial failure.
- Check database and data migration risks.
- Prefer evidence over opinion.
- Report severity and an actionable fix.
- Do not approve work without a clear reason.

## Reject when

- It adds unnecessary abstraction.
- It introduces unverified claims.
- It hides errors.
- It uses fake implementations as production substitutes.
- It forces a framework or ecosystem where not needed.
- It introduces an unsupported technology choice.
