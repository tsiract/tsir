"""Tests for transcript secret redaction. Synthetic secret values are built at runtime."""
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from redaction import CREDENTIAL_KINDS, redact_text, redact_value  # noqa: E402


class RedactionTests(unittest.TestCase):
    def test_api_keys_and_tokens_are_redacted(self):
        # Synthetic values are assembled at runtime so no credential literal lives in the repo.
        values = [
            "sk-" + "ant-" + "A" * 28,
            "sk-" + "B" * 30,
            "ghp_" + "c" * 30,
            "AKIA" + "ABCDEFGHIJKLMNOP",
            "xoxb-" + "1234567890-abcdef",
            "Bearer " + "t" * 24,
        ]
        text = "one: {}\ntwo: {}\nthree: {}\nfour: {}\nfive: {}\nsix: Authorization: {}".format(*values)
        redacted, counts = redact_text(text)
        for value in values:
            self.assertNotIn(value.split()[-1], redacted)
        self.assertIn("[REDACTED:", redacted)
        for kind in ("api_key", "github_token", "aws_key", "slack_token", "bearer_token"):
            self.assertGreaterEqual(counts.get(kind, 0), 1, kind)
            self.assertIn(kind, CREDENTIAL_KINDS)

    def test_private_key_block_is_redacted(self):
        block = "-----BEGIN " + "RSA PRIVATE KEY-----\nMIIEow\n-----END " + "RSA PRIVATE KEY-----"
        redacted, counts = redact_text("before\n{}\nafter".format(block))
        self.assertNotIn("MIIEow", redacted)
        self.assertEqual(counts.get("private_key"), 1)
        self.assertIn("[REDACTED:private_key]", redacted)

    def test_url_credentials_and_emails_are_redacted(self):
        url = "postgres://demo:" + "syntheticpw" + "@db.example.test/app"
        email = "demo-user" + "@" + "example.test"
        redacted, counts = redact_text("connect to {} and notify {}".format(url, email))
        self.assertNotIn("syntheticpw", redacted)
        self.assertNotIn(email, redacted)
        self.assertEqual(counts.get("url_credentials"), 1)
        self.assertEqual(counts.get("email"), 1)
        self.assertIn("[REDACTED:password]", redacted)
        self.assertIn("[REDACTED:email]", redacted)

    def test_env_assignment_is_redacted(self):
        redacted, counts = redact_text("API_KEY=" + "value123456" + "\nNORMAL=visible")
        self.assertNotIn("value123456", redacted)
        self.assertIn("NORMAL=visible", redacted)
        self.assertEqual(counts.get("env_secret"), 1)

    def test_redact_value_is_recursive_and_counts(self):
        payload = {
            "turns": [
                {"agent": "use ghp_" + "d" * 24 + " here"},
                {"agent": "clean text"},
            ],
            "redaction": {"counts": {}},
            "nested": {"list": ["sk-" + "E" * 30, 42, None]},
        }
        redacted, counts = redact_value(payload)
        self.assertNotIn("ghp_" + "d" * 24, str(redacted))
        self.assertNotIn("sk-" + "E" * 30, str(redacted))
        self.assertEqual(counts.get("github_token"), 1)
        self.assertEqual(counts.get("api_key"), 1)
        self.assertEqual(redacted["nested"]["list"][1], 42)
        self.assertIsNone(redacted["nested"]["list"][2])
        self.assertEqual(redacted["redaction"], {"counts": {}})

    def test_clean_text_is_unchanged(self):
        text = "Svelte 5 with Cloudflare Workers + Hono and SQLite."
        redacted, counts = redact_text(text)
        self.assertEqual(redacted, text)
        self.assertEqual(counts, {})


if __name__ == "__main__":
    unittest.main()
