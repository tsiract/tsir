# TSIR Static Evaluation

- Generated: `2026-12-30T19:55:18Z`
- TSIR commit: `241b8ad20de895e7a6583676a6475d51178b81d4` (dirty: True)
- Status: **PASS**
- Checks: 27/27 passed, 0 failed
- Accepted baseline gaps: none
- Unexpected failures: none

These are deterministic repository checks. They are not live agent performance scores.

## Checks

| Check | Category | Status | Detail |
| --- | --- | --- | --- |
| `eval.layout` | evaluation_architecture | PASS | missing dirs=[] missing files=[] |
| `eval.rubric` | evaluation_architecture | PASS | valid |
| `eval.thresholds` | evaluation_architecture | PASS | valid |
| `eval.schemas` | evaluation_architecture | PASS | valid |
| `eval.cases` | scenario_library | PASS | cases=16 dimensions_covered=14/14 |
| `eval.scenarios` | scenario_library | PASS | packs=['architecture-boundaries', 'critical-gate', 'full-suite', 'migration-security', 'quick-smoke'] case_ids=16 |
| `eval.docs` | evaluation_architecture | PASS | README present with required sections |
| `eval.unit_tests` | evaluation_architecture | PASS | test files: ['test_artifact_eval.py', 'test_category_scoped_eval.py', 'test_live_runner.py', 'test_redaction.py', 'test_regression.py', 'test_rubric.py', 'test_schema.py', 'test_static_checks.py', 'test_transcript_eval.py'] |
| `eval.fixtures` | fixtures | PASS | missing=[] missing_synthetic_marker=[] secret_hits=[] |
| `fixtures.migration_baseline` | legacy_migration | PASS | deletions=[] modifications=[] additions=[] |
| `skills.integrity` | skills | PASS | exit=0 \| 21/21 static skill checks passed |
| `skills.migration_kits` | legacy_migration | PASS | all 5 kits present |
| `make.targets` | evaluation_architecture | PASS | all targets present |
| `blueprint.web_cloudflare` | new_project_generation | PASS | complete |
| `blueprint.web_rust` | new_project_generation | PASS | complete |
| `blueprint.mobile_ios` | pwa_native_decisions | PASS | complete |
| `blueprint.mobile_android` | pwa_native_decisions | PASS | complete |
| `blueprint.shared_postgres_migration` | database_decisions | PASS | complete |
| `blueprint.systems_rust_cli` | new_project_generation | PASS | complete |
| `blueprint.networking_go_gateway` | new_project_generation | PASS | complete |
| `blueprint.embedded_c_firmware` | new_project_generation | PASS | complete |
| `blueprint.desktop_tauri_sample` | new_project_generation | PASS | sample present (not toolchain-verified) |
| `blueprint.game_godot_sample` | new_project_generation | PASS | sample present (not toolchain-verified) |
| `blueprint.reference_artifact_quality` | new_project_generation | PASS | checked ['web-cloudflare', 'web-rust'] |
| `blueprint.boundaries` | technology_boundary | PASS | clean |
| `blueprint.database_boundaries` | database_decisions | PASS | clean |
| `repository.secrets` | security | PASS | clean |

Live agent evaluation status: **NOT_RUN** (Static evaluation only. Live agent results are produced by make eval-live.)
