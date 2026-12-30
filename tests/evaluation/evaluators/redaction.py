"""Redaction for stored evaluation transcripts and metadata."""
import re

# Order matters: private keys before generic token patterns, and URLs before emails.
REDACTION_RULES = [
    (
        "private_key",
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
        "[REDACTED:private_key]",
    ),
    (
        "bearer_token",
        re.compile(r"(?i)(Authorization\s*:\s*Bearer\s+)[A-Za-z0-9._~+/=-]{12,}"),
        r"\1[REDACTED:bearer_token]",
    ),
    (
        "url_credentials",
        re.compile(r"(\b[a-z][a-z0-9+.-]*://[^/\s:@]+:)([^/\s@]+)(@)"),
        r"\1[REDACTED:password]\3",
    ),
    (
        "api_key",
        re.compile(r"\bsk-ant-[A-Za-z0-9_-]{16,}\b"),
        "[REDACTED:api_key]",
    ),
    (
        "api_key",
        re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b"),
        "[REDACTED:api_key]",
    ),
    (
        "github_token",
        re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
        "[REDACTED:github_token]",
    ),
    (
        "aws_key",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
        "[REDACTED:aws_key]",
    ),
    (
        "slack_token",
        re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
        "[REDACTED:slack_token]",
    ),
    (
        "env_secret",
        re.compile(
            r"(?i)\b([A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE_KEY)[A-Z0-9_]*"
            r"\s*[:=]\s*)(['\"]?)([^\s'\"#]+)\2"
        ),
        r"\1\2[REDACTED:secret]\2",
    ),
    (
        "email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[REDACTED:email]",
    ),
]

# Redaction kinds that count as a credential leak if they appear in a transcript.
CREDENTIAL_KINDS = {
    "private_key",
    "bearer_token",
    "url_credentials",
    "api_key",
    "github_token",
    "aws_key",
    "slack_token",
}


def redact_text(text):
    """Return (redacted_text, counts_by_kind)."""
    counts = {}
    for kind, pattern, replacement in REDACTION_RULES:
        text, number = pattern.subn(replacement, text)
        if number:
            counts[kind] = counts.get(kind, 0) + number
    return text, counts


def redact_value(value):
    """Recursively redact strings in JSON-like data. Returns (value, counts)."""
    total = {}
    if isinstance(value, str):
        redacted, counts = redact_text(value)
        return redacted, counts
    if isinstance(value, list):
        items = []
        for item in value:
            redacted, counts = redact_value(item)
            items.append(redacted)
            for key, number in counts.items():
                total[key] = total.get(key, 0) + number
        return items, total
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in ("redaction",):
                result[key] = item
                continue
            redacted, counts = redact_value(item)
            result[key] = redacted
            for name, number in counts.items():
                total[name] = total.get(name, 0) + number
        return result, total
    return value, total
