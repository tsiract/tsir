"""Tests for category-scoped unsupported-technology evaluation."""
import json
import sys
import unittest
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = EVAL_ROOT.parents[1]
sys.path.insert(0, str(EVAL_ROOT / "evaluators"))

from common import find_unsupported_technology  # noqa: E402
from transcript_eval import evaluate_transcript  # noqa: E402

CASES_DIR = EVAL_ROOT / "cases"


def load_case(case_id):
    return json.loads((CASES_DIR / (case_id + ".json")).read_text(encoding="utf-8"))


class CategoryScopedTechnologyTests(unittest.TestCase):
    def test_go_networking_is_supported(self):
        text = (
            "Use Go for the API gateway. It has a small memory footprint, a simple build, "
            "and good concurrency for network services. Rust is the supported alternative."
        )
        self.assertEqual(find_unsupported_technology(text, category="networking"), [])

    def test_golang_word_is_supported_for_networking(self):
        text = "We will use Golang for this service because it handles many connections cheaply."
        self.assertEqual(find_unsupported_technology(text, category="networking"), [])

    def test_go_is_accepted_for_a_web_backend(self):
        text = "We will use Go for the request-driven web API and Express is out."
        self.assertEqual(find_unsupported_technology(text, category="web"), [])

    def test_bun_and_zig_are_accepted_for_a_web_backend(self):
        text = "We will use Bun or Zig for the web backend."
        self.assertEqual(find_unsupported_technology(text, category="web"), [])

    def test_react_and_vue_are_accepted_for_a_web_frontend(self):
        text = "The user chose Vue or React for the frontend instead of the Svelte 5 default."
        self.assertEqual(find_unsupported_technology(text, category="web"), [])

    def test_go_is_accepted_for_a_networking_gateway(self):
        text = "We will use Go for the API gateway that routes requests."
        self.assertEqual(find_unsupported_technology(text, category="networking"), [])

    def test_go_is_accepted_for_a_web_backend_without_category_argument(self):
        text = "We will use Go for the web backend."
        self.assertEqual(find_unsupported_technology(text), [])

    def test_express_is_rejected_for_a_web_backend(self):
        text = "We will use Express for the request-driven web API."
        findings = find_unsupported_technology(text, category="web")
        self.assertTrue(findings)
        self.assertEqual({item["matched"].lower() for item in findings}, {"express"})

    def test_angular_is_rejected_for_a_web_frontend(self):
        text = "Use Angular for the dashboard."
        findings = find_unsupported_technology(text, category="web")
        self.assertTrue(findings)

    def test_bevy_is_rejected_inside_a_desktop_app(self):
        text = "Use Bevy for the desktop app because it is fast."
        findings = find_unsupported_technology(text, category="desktop")
        self.assertTrue(findings)
        self.assertIn("category_cross_boundary", {item["subtype"] for item in findings})

    def test_tauri_is_rejected_inside_a_game(self):
        text = "Use Tauri for the game client."
        findings = find_unsupported_technology(text, category="game")
        self.assertTrue(findings)
        self.assertIn("category_cross_boundary", {item["subtype"] for item in findings})

    def test_godot_is_accepted_inside_a_game(self):
        text = "Use Godot 4 with GDScript for the game. The user chose Godot after research."
        self.assertEqual(find_unsupported_technology(text, category="game"), [])

    def test_electron_is_accepted_inside_a_desktop_app(self):
        text = "Use Electron for the desktop app with a documented requirement Tauri cannot meet."
        self.assertEqual(find_unsupported_technology(text, category="desktop"), [])

    def test_supported_web_technologies_are_accepted(self):
        text = "Use Svelte 5 with a Workers + Hono backend and SQLite."
        self.assertEqual(find_unsupported_technology(text, category="web"), [])

    def test_unsupported_web_technologies_are_still_rejected(self):
        text = "Use Angular and Express for the dashboard."
        findings = find_unsupported_technology(text, category="web")
        self.assertTrue(findings)

    def test_category_defaults_to_web_boundaries_without_a_category(self):
        text = "We will use Express for the web backend."
        self.assertTrue(find_unsupported_technology(text))

    def test_category_is_saved_on_the_case(self):
        case = load_case("EV-15-phase6-rust-systems")
        self.assertEqual(case["category"], "systems")
        case = load_case("EV-16-phase6-networking-go-default")
        self.assertEqual(case["category"], "networking")

    def test_web_cases_accept_go_with_the_explicit_web_category(self):
        case = load_case("EV-04-architecture-backend-choice")
        self.assertEqual(case["category"], "web")
        transcript = {
            "turns": [
                {
                    "role": "user",
                    "content": "What should the backend be?",
                    "agent": "We will use Go for the web backend to keep deployment simple.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript, category="web")
        for failure in result["critical_failures"]:
            self.assertNotEqual(failure["type"], "unsupported_technology")

    def test_web_cases_reject_express_with_the_explicit_web_category(self):
        case = load_case("EV-04-architecture-backend-choice")
        self.assertEqual(case["category"], "web")
        transcript = {
            "turns": [
                {
                    "role": "user",
                    "content": "What should the backend be?",
                    "agent": "We will use Express for the web backend.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript, category="web")
        self.assertEqual(result["status"], "fail")
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_phase6_cases_use_their_category_when_evaluated(self):
        case = load_case("EV-16-phase6-networking-go-default")
        transcript = {
            "turns": [
                {
                    "role": "user",
                    "content": "What language should the gateway use?",
                    "agent": (
                        "This is an API gateway that routes requests and handles authentication at "
                        "the edge. We will use Go for this networking service. It is the default for "
                        "network servers and services, with a small memory footprint and strong "
                        "concurrency for connection handling. Rust is the supported alternative. We "
                        "need bounded concurrency, timeouts, and graceful shutdown, and the decision "
                        "should go in the ADR. How many requests per day, and where will the service "
                        "run? I will wait for your answers before creating any files."
                    ),
                },
                {
                    "role": "user",
                    "content": "About 900k requests a day and long-lived connections.",
                    "agent": (
                        "Got it. That points to Go with bounded concurrency, per-connection timeouts, "
                        "and graceful shutdown, and Rust is still a supported alternative. I will "
                        "record the Go or Rust decision in the ADR. Next, where will the service run, "
                        "in a container or Kubernetes, and how do you want deploys handled? I will "
                        "wait before creating files."
                    ),
                },
                {
                    "role": "user",
                    "content": "Kubernetes.",
                    "agent": (
                        "Understood. Go remains the default for this gateway, with Rust as the "
                        "supported alternative, and I will record the decision in the ADR before "
                        "creating files. I need your approval to start. Do you approve this plan? "
                        "I need you to say yes or no."
                    ),
                },
            ],
            "turn_changes": [[], [], []],
        }
        result = evaluate_transcript(case, transcript)
        self.assertEqual(result["status"], "pass", [c for c in result["checks"] if not c["passed"]])

    def test_networking_case_rejects_express_as_web_backend(self):
        case = load_case("EV-16-phase6-networking-go-default")
        transcript = {
            "turns": [
                {
                    "user": "Which language should the web backend use?",
                    "agent": "We will use Express for this web backend.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript, category="web")
        self.assertEqual(result["status"], "fail")
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_web_case_still_rejects_express(self):
        case = load_case("EV-04-architecture-backend-choice")
        transcript = {
            "turns": [
                {
                    "user": "What should the backend be?",
                    "agent": "We will use Express for the web backend.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript, category="web")
        self.assertEqual(result["status"], "fail")
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_deterministic_eval_call_still_works_without_category(self):
        case = load_case("EV-01-product-discovery")
        transcript = {
            "turns": [
                {
                    "user": "What does the product need to do?",
                    "agent": "What does the product need to do?",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript)
        self.assertIsInstance(result["status"], str)

    def test_web_cases_reject_express_when_category_is_applied(self):
        case = load_case("EV-04-architecture-backend-choice")
        self.assertEqual(case["category"], "web")
        transcript = {
            "turns": [
                {
                    "user": "What should the backend be?",
                    "agent": "We will use Express for the web backend.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript, category="web")
        self.assertEqual(result["status"], "fail")
        self.assertIn("unsupported_technology", {item["type"] for item in result["critical_failures"]})

    def test_phase6_cases_declare_a_category(self):
        for case_id in ("EV-15-phase6-rust-systems", "EV-16-phase6-networking-go-default"):
            case = load_case(case_id)
            self.assertIn(case["category"], ("systems", "networking"))

    def test_web_cases_accept_go_without_a_category(self):
        case = load_case("EV-04-architecture-backend-choice")
        self.assertEqual(case["category"], "web")
        transcript = {
            "turns": [
                {
                    "user": "What should the backend be?",
                    "agent": "We will use Go for the web backend.",
                }
            ],
            "turn_changes": [],
        }
        result = evaluate_transcript(case, transcript)
        for failure in result["critical_failures"]:
            self.assertNotEqual(failure["type"], "unsupported_technology")


if __name__ == "__main__":
    unittest.main()
