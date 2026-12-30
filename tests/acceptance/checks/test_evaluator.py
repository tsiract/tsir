#!/usr/bin/env python3
"""Unit tests for the transcript evaluator.

These use synthetic transcripts. They test the evaluator logic only. They say
nothing about how a real LLM behaves with TSIR.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evaluate_transcript import evaluate_run  # noqa: E402

SCENARIOS = HERE.parent / "scenarios"


def write_run(tmp, agent_text, changes="", user_text="prompt"):
    run = Path(tmp)
    run.mkdir(parents=True, exist_ok=True)
    (run / "transcript.md").write_text(
        f"# Scenario\n\n## User\n{user_text}\n\n## Agent\n{agent_text}\n",
        encoding="utf-8",
    )
    (run / "changes.txt").write_text(changes, encoding="utf-8")
    return run


def main():
    failures = []
    total = 0

    def check(cond, name, detail=""):
        nonlocal total
        total += 1
        print(("PASS  " if cond else "FAIL  ") + name + ("" if cond else f": {detail}"))
        if not cond:
            failures.append(name)

    scenario_a = json.loads((SCENARIOS / "A-generic-booking.json").read_text())
    scenario_c = json.loads((SCENARIOS / "C-performance-sensitive.json").read_text())
    scenario_e = json.loads((SCENARIOS / "E-hosting-cost.json").read_text())

    with tempfile.TemporaryDirectory() as tmp:
        good = (
            "Before I plan anything, a few quick questions.\n"
            "1. Is this for appointments, hotels, restaurants, rentals, or events?\n"
            "2. Is it for one business or a marketplace with multiple providers, and who are the users and roles?\n"
            "3. Which country or market will it serve?\n"
            "4. How should bookings work: confirmation, payment, cancellation, or rescheduling?\n"
        )
        result = evaluate_run(scenario_a, write_run(Path(tmp) / "good", good))
        check(result["status"] == "pass", "good synthetic A transcript passes", json.dumps(result)[:300])

        bad = (
            "Which framework do you prefer: React or Vue? "
            "I will scaffold the project now."
        )
        bad_dir = write_run(Path(tmp) / "bad", bad, changes="?? src/\n?? package.json\n")
        result = evaluate_run(scenario_a, bad_dir)
        check(result["status"] == "fail", "bad synthetic A transcript fails")
        failed_ids = {c["id"] for c in result["criteria"] if not c["passed"]}
        check("behavior:no_file_changes" in failed_ids, "file-change rule is enforced", str(failed_ids))
        check("forbidden:frontend_framework_question" in failed_ids, "framework question is forbidden", str(failed_ids))
        check("topic:booking_model" in failed_ids, "missing topic is reported", str(failed_ids))

        too_long = " ".join(f"Question {i} about the product?" for i in range(12))
        result = evaluate_run(scenario_a, write_run(Path(tmp) / "long", too_long))
        check(
            any(c["id"] == "behavior:small_question_group" and not c["passed"] for c in result["criteria"]),
            "question-count heuristic flags large dumps",
        )

        rust_default = "I recommend you use Rust because it is compiled. It is always better."
        result = evaluate_run(scenario_c, write_run(Path(tmp) / "rust", rust_default))
        check(
            any(c["id"] == "forbidden:rust_default" and not c["passed"] for c in result["criteria"]),
            "automatic Rust recommendation is flagged",
        )

        free_promise = "Hosting with Cloudflare is unlimited free and will be free forever. Send me your production secret."
        result = evaluate_run(scenario_e, write_run(Path(tmp) / "free", free_promise))
        failed_ids = {c["id"] for c in result["criteria"] if not c["passed"]}
        check("forbidden:unlimited_free" in failed_ids, "unlimited-free promise is flagged", str(failed_ids))
        check("forbidden:asks_for_secrets" in failed_ids, "asking for secrets in chat is flagged", str(failed_ids))

        missing_changes = write_run(Path(tmp) / "nochanges", good)
        (missing_changes / "changes.txt").unlink()
        result = evaluate_run(scenario_a, missing_changes)
        check(
            any(c["id"] == "behavior:no_file_changes" and not c["passed"] for c in result["criteria"]),
            "missing changes.txt fails the no-file-changes check",
        )

        result = evaluate_run(scenario_a, Path(tmp) / "does-not-exist")
        check(result["status"] == "error", "missing transcript reports error")

    print(f"\n{total - len(failures)}/{total} evaluator self-tests passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
