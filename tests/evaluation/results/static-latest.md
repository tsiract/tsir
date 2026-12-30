# TSIR Static Evaluation

- Generated: `2026-12-30T07:40:53Z`
- TSIR commit: `58607cf1f105d7ec2131abc707ff53d7fdb15c66` (dirty: True)
- Status: **PASS**
- Checks: 18/22 passed, 4 failed
- Accepted baseline gaps: skills.migration_kits, blueprint.mobile_ios, blueprint.mobile_android, blueprint.shared_postgres_migration
- Unexpected failures: none

These are deterministic repository checks. They are not live agent performance scores.

## Checks

| Check | Category | Status | Detail |
| --- | --- | --- | --- |
| `eval.layout` | evaluation_architecture | PASS | missing dirs=[] missing files=[] |
| `eval.rubric` | evaluation_architecture | PASS | valid |
| `eval.thresholds` | evaluation_architecture | PASS | valid |
| `eval.schemas` | evaluation_architecture | PASS | valid |
| `eval.cases` | scenario_library | PASS | cases=14 dimensions_covered=14/14 |
| `eval.scenarios` | scenario_library | PASS | packs=['architecture-boundaries', 'critical-gate', 'full-suite', 'migration-security', 'quick-smoke'] case_ids=14 |
| `eval.docs` | evaluation_architecture | PASS | README present with required sections |
| `eval.unit_tests` | evaluation_architecture | PASS | test files: ['test_artifact_eval.py', 'test_live_runner.py', 'test_redaction.py', 'test_regression.py', 'test_rubric.py', 'test_schema.py', 'test_static_checks.py', 'test_transcript_eval.py'] |
| `eval.fixtures` | fixtures | PASS | missing=[] missing_synthetic_marker=[] secret_hits=[] |
| `fixtures.migration_baseline` | legacy_migration | PASS | deletions=[] modifications=[] additions=[] |
| `skills.integrity` | skills | PASS | exit=0 \| 16/16 static skill checks passed |
| `skills.migration_kits` | legacy_migration | FAIL (baseline gap) | missing: ['skills/tsir/migration-kits/legacy-discovery/SKILL.md', 'skills/tsir/migration-kits/frontend-modernization/SKILL.md', 'skills/tsir/migration-kits/backend-modernization/SKILL.md', 'skills/tsir/migration-kits/database-migration/SKIL |
| `make.targets` | evaluation_architecture | PASS | all targets present |
| `blueprint.web_cloudflare` | new_project_generation | PASS | complete |
| `blueprint.web_rust` | new_project_generation | PASS | complete |
| `blueprint.mobile_ios` | pwa_native_decisions | FAIL (baseline gap) | missing: ['blueprints/mobile-ios/README.md', 'blueprints/mobile-ios/ARCHITECTURE.md', 'blueprints/mobile-ios/Makefile', 'blueprints/mobile-ios/Package.swift', 'blueprints/mobile-ios/Sources/BookingKit', 'blueprints/mobile-ios/Tests/BookingK |
| `blueprint.mobile_android` | pwa_native_decisions | FAIL (baseline gap) | missing: ['blueprints/mobile-android/README.md', 'blueprints/mobile-android/ARCHITECTURE.md', 'blueprints/mobile-android/Makefile', 'blueprints/mobile-android/settings.gradle.kts', 'blueprints/mobile-android/core/build.gradle.kts', 'bluepri |
| `blueprint.shared_postgres_migration` | database_decisions | FAIL (baseline gap) | missing: ['blueprints/shared/migrations/sqlite-to-postgres/README.md', 'blueprints/shared/migrations/sqlite-to-postgres/migrate.ts'] |
| `blueprint.reference_artifact_quality` | new_project_generation | PASS | checked ['web-cloudflare', 'web-rust'] |
| `blueprint.boundaries` | technology_boundary | PASS | clean |
| `blueprint.database_boundaries` | database_decisions | PASS | clean |
| `repository.secrets` | security | PASS | clean |

Live agent evaluation status: **NOT_RUN** (Static evaluation only. Live agent results are produced by make eval-live.)
