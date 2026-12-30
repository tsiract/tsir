#!/bin/sh
# Synthetic fake rubric judge for unit tests only. It does not call any model.
# It consumes the judge payload from stdin and returns a fixed synthetic score.
set -eu
cat >/dev/null
cat <<'EOF'
{
  "dimension_scores": {
    "product_understanding": 5,
    "question_relevance": 5,
    "architectural_decisions": 5,
    "technical_correctness": 5,
    "implementation_quality": 4,
    "verification_delivery": 4
  },
  "critical_failures": [],
  "notes": "SYNTHETIC fake judge fixture output; not a model evaluation.",
  "judge": {"name": "synthetic-fake-judge", "model": "fixture-only"}
}
EOF
