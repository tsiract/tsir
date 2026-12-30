# Security Policy

## Supported versions

Security fixes are made on the latest released version. Pre-release candidates may receive fixes before a stable release.

## Reporting a vulnerability

Do not open a public issue for a security problem. Use GitHub private vulnerability reporting for `tsiract/tsir` when it is available, or email the maintainer at `hello@daisoncarino.com`.

Include:

- The affected version and commit.
- A short description of the problem.
- Steps to reproduce, if safe.
- Any suggested fix or mitigation.

Do not send real API keys, passwords, customer data, or production secrets. Use synthetic values in reports and screenshots.

## Scope

This policy covers the TSIR installer, skill instructions, release scripts, workflows, and evaluation harness in this repository. It does not cover vulnerabilities in third-party agents, model providers, or hosting providers. Report those to the responsible vendor.

## Expected behavior

- The installer writes only to the TSIR-owned skill directory in the target project.
- The repository must not contain credentials or local environment files.
- Evaluation transcripts are redacted before storage.
- Skills must not ask users to paste secrets into chat and must not recommend unsafe migration actions.

## Response

The maintainer will acknowledge a report when possible, investigate it, and publish a fix and advisory when appropriate. No response-time guarantee is made for this volunteer project.
