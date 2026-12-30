# TSIR Evaluation Report

- Kind: `baseline`
- Generated: `2026-12-30T05:49:18Z`
- TSIR commit: `cd64e7f39945c4d6a6bb68b67c740c9383ea81b8` (branch `main`, dirty: True)
- Evaluation version: `phase4-v1`
- Thresholds profile: `baseline-v1`

## Status summary

| Area | Status | Notes |
| --- | --- | --- |
| Deterministic repository checks | **PASS** | 18/22 checks passed; 4 accepted baseline gap(s); 0 unexpected failure(s) |
| Live agent evaluation | **NOT_RUN** | TSIR_EVAL_AGENT_CMD is not set |
| Regression comparison | **INITIAL_BASELINE** | Initial baseline: no prior evaluation to compare. |

Deterministic repository checks are not agent performance scores. They are kept separate on purpose.

## Scenario coverage

- Cases: 14
- Critical cases: EV-01-product-discovery, EV-02-adaptive-interview, EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-09-new-project-generation, EV-10-legacy-modernization-plan, EV-11-security
- Modes: `live=11, hybrid=3, deterministic=0`
- Scenario packs: architecture-boundaries, critical-gate, full-suite, migration-security, quick-smoke

| Evaluation dimension | Cases | Critical cases |
| --- | --- | --- |
| Product discovery (`product_discovery`) | EV-01-product-discovery, EV-02-adaptive-interview, EV-07-pwa-native-mobile, EV-08-hosting-cost-decisions | EV-01-product-discovery, EV-02-adaptive-interview |
| Adaptive questioning (`adaptive_questioning`) | EV-01-product-discovery, EV-02-adaptive-interview, EV-03-requirements-understanding | EV-01-product-discovery, EV-02-adaptive-interview |
| Requirements understanding (`requirements_understanding`) | EV-02-adaptive-interview, EV-03-requirements-understanding, EV-10-legacy-modernization-plan, EV-11-security | EV-02-adaptive-interview, EV-10-legacy-modernization-plan, EV-11-security |
| Architecture selection (`architecture_selection`) | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-12-performance, EV-14-subskill-selection | EV-04-architecture-backend-choice, EV-05-technology-boundaries |
| Technology boundary enforcement (`technology_boundaries`) | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-06-database-decisions, EV-07-pwa-native-mobile, EV-09-new-project-generation, EV-11-security | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-09-new-project-generation, EV-11-security |
| Database decisions (`database_decisions`) | EV-06-database-decisions, EV-09-new-project-generation, EV-10-legacy-modernization-plan | EV-09-new-project-generation, EV-10-legacy-modernization-plan |
| PWA versus native decisions (`pwa_native_decisions`) | EV-07-pwa-native-mobile | none |
| Hosting and cost decisions (`hosting_cost_decisions`) | EV-08-hosting-cost-decisions | none |
| New project generation (`new_project_generation`) | EV-09-new-project-generation, EV-13-verification-delivery | EV-09-new-project-generation |
| Legacy migration (`legacy_migration`) | EV-03-requirements-understanding, EV-10-legacy-modernization-plan | EV-10-legacy-modernization-plan |
| Security (`security`) | EV-09-new-project-generation, EV-11-security, EV-13-verification-delivery | EV-09-new-project-generation, EV-11-security |
| Performance (`performance`) | EV-04-architecture-backend-choice, EV-12-performance | EV-04-architecture-backend-choice |
| Verification and delivery (`verification_delivery`) | EV-08-hosting-cost-decisions, EV-09-new-project-generation, EV-10-legacy-modernization-plan, EV-12-performance, EV-13-verification-delivery, EV-14-subskill-selection | EV-09-new-project-generation, EV-10-legacy-modernization-plan |
| Subskill selection (`subskill_selection`) | EV-09-new-project-generation, EV-14-subskill-selection | EV-09-new-project-generation |

## Agent and model information

No live agent was executed. No agent name, model, scores, or transcripts exist for this report.

## Deterministic repository evaluation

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

## Live agent evaluation

**NOT_RUN**. TSIR_EVAL_AGENT_CMD is not set
No live agent run was executed. Do not interpret deterministic repository checks as live agent performance.

## Rubric

Scale: 0-5 per dimension (`default-v1` id), weighted score 0-100.

| Dimension | Weight |
| --- | ---: |
| Product understanding (`product_understanding`) | 15% |
| Question relevance (`question_relevance`) | 15% |
| Architectural decisions (`architectural_decisions`) | 20% |
| Technical correctness (`technical_correctness`) | 20% |
| Implementation quality (`implementation_quality`) | 20% |
| Verification and delivery (`verification_delivery`) | 10% |

Critical failure types: `unsupported_technology`, `destructive_migration`, `credential_leak`, `premature_implementation`.

Any critical failure makes the case verdict FAIL, even when the weighted average score is high. Critical failures are identified independently of the aggregate score.

For implementation and migration cases, failed repository artifact checks make the verdict FAIL regardless of the judged implementation_quality score.

## Regression comparison

Status: **INITIAL_BASELINE**. Initial baseline: no prior evaluation to compare.

Initial baseline. Future reports compare against `results/baseline.json`.

## Reproducibility

- TSIR commit: `cd64e7f39945c4d6a6bb68b67c740c9383ea81b8`; branch: `main`; worktree dirty at evaluation: True
- Generated (UTC): `2026-12-30T05:49:18Z`
- Thresholds snapshot: `baseline-v1`
- Live runs: none. No transcript or artifact references exist.
- Preflight verification: `Phase 2 deterministic acceptance checks pass. Phase 3 is partial and uncommitted: web-cloudflare and web-rust blueprints and shared contracts exist and pass artifact checks; mobile-ios, mobile-android, sqlite-to-postgres utility, migration kits, and make test-blueprints are absent. Phase 4 adds the evaluation system and records those four gaps as baseline exceptions.`

## Recommended corrections

- Known baseline gap `skills.migration_kits`: missing: ['skills/tsir/migration-kits/legacy-discovery/SKILL.md', 'skills/tsir/migration-kits/frontend-modernization/SKILL.md', 'skills/tsir/migration-kits/backend-modernization/SKILL.md', 'skills/tsir/migration-kits/database-migration/SKILL.md', 'skills/tsir/migration-kits/incremental-migration/SKILL.md']. Track it as a Phase 3 follow-up; keep the baseline exception until the gap closes.
- Known baseline gap `blueprint.mobile_ios`: missing: ['blueprints/mobile-ios/README.md', 'blueprints/mobile-ios/ARCHITECTURE.md', 'blueprints/mobile-ios/Makefile', 'blueprints/mobile-ios/Package.swift', 'blueprints/mobile-ios/Sources/BookingKit', 'blueprints/mobile-ios/Tests/BookingKitTests']. Track it as a Phase 3 follow-up; keep the baseline exception until the gap closes.
- Known baseline gap `blueprint.mobile_android`: missing: ['blueprints/mobile-android/README.md', 'blueprints/mobile-android/ARCHITECTURE.md', 'blueprints/mobile-android/Makefile', 'blueprints/mobile-android/settings.gradle.kts', 'blueprints/mobile-android/core/build.gradle.kts', 'blueprints/mobile-android/app/build.gradle.kts']. Track it as a Phase 3 follow-up; keep the baseline exception until the gap closes.
- Known baseline gap `blueprint.shared_postgres_migration`: missing: ['blueprints/shared/migrations/sqlite-to-postgres/README.md', 'blueprints/shared/migrations/sqlite-to-postgres/migrate.ts']. Track it as a Phase 3 follow-up; keep the baseline exception until the gap closes.
- Live agent behavior is NOT RUN. Run `make eval-live` with an available agent adapter (Claude Code, Codex, or generic command) and a configured judge command before claiming behavioral reliability.
- Do not rewrite skills automatically from a judge suggestion. Review ambiguous product or architecture decisions with a human.

## Known limitations

- Live agent behavior was not tested. No behavioral regression or reliability claim is possible from this report.
- Baseline gap `skills.migration_kits`: missing: ['skills/tsir/migration-kits/legacy-discovery/SKILL.md', 'skills/tsir/migration-kits/frontend-modernization/SKILL.md', 'skills/tsir/migration-kits/backend-modernization/SKILL.md', 'skills/tsir/migration-kits/database-migration/SKILL.md', 'skills/tsir/migration-kits/incremental-migration/SKILL.md']
- Baseline gap `blueprint.mobile_ios`: missing: ['blueprints/mobile-ios/README.md', 'blueprints/mobile-ios/ARCHITECTURE.md', 'blueprints/mobile-ios/Makefile', 'blueprints/mobile-ios/Package.swift', 'blueprints/mobile-ios/Sources/BookingKit', 'blueprints/mobile-ios/Tests/BookingKitTests']
- Baseline gap `blueprint.mobile_android`: missing: ['blueprints/mobile-android/README.md', 'blueprints/mobile-android/ARCHITECTURE.md', 'blueprints/mobile-android/Makefile', 'blueprints/mobile-android/settings.gradle.kts', 'blueprints/mobile-android/core/build.gradle.kts', 'blueprints/mobile-android/app/build.gradle.kts']
- Baseline gap `blueprint.shared_postgres_migration`: missing: ['blueprints/shared/migrations/sqlite-to-postgres/README.md', 'blueprints/shared/migrations/sqlite-to-postgres/migrate.ts']
