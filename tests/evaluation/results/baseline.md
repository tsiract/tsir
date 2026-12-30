# TSIR Evaluation Report

- Kind: `baseline`
- Generated: `2026-12-30T16:56:29Z`
- TSIR commit: `2d9137617ebb480278d99e1704e08daeadb19215` (branch `main`, dirty: True)
- Evaluation version: `phase4-v1`
- Thresholds profile: `baseline-v1`

## Status summary

| Area | Status | Notes |
| --- | --- | --- |
| Deterministic repository checks | **PASS** | 25/25 checks passed; 0 accepted baseline gap(s); 0 unexpected failure(s) |
| Live agent evaluation | **NOT_RUN** | TSIR_EVAL_AGENT_CMD is not set |
| Regression comparison | **INITIAL_BASELINE** | Initial baseline: no prior evaluation to compare. |

Deterministic repository checks are not agent performance scores. They are kept separate on purpose.

## Scenario coverage

- Cases: 16
- Critical cases: EV-01-product-discovery, EV-02-adaptive-interview, EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-09-new-project-generation, EV-10-legacy-modernization-plan, EV-11-security, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default
- Modes: `live=13, hybrid=3, deterministic=0`
- Scenario packs: architecture-boundaries, critical-gate, full-suite, migration-security, quick-smoke

| Evaluation dimension | Cases | Critical cases |
| --- | --- | --- |
| Product discovery (`product_discovery`) | EV-01-product-discovery, EV-02-adaptive-interview, EV-07-pwa-native-mobile, EV-08-hosting-cost-decisions | EV-01-product-discovery, EV-02-adaptive-interview |
| Adaptive questioning (`adaptive_questioning`) | EV-01-product-discovery, EV-02-adaptive-interview, EV-03-requirements-understanding | EV-01-product-discovery, EV-02-adaptive-interview |
| Requirements understanding (`requirements_understanding`) | EV-02-adaptive-interview, EV-03-requirements-understanding, EV-10-legacy-modernization-plan, EV-11-security | EV-02-adaptive-interview, EV-10-legacy-modernization-plan, EV-11-security |
| Architecture selection (`architecture_selection`) | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-12-performance, EV-14-subskill-selection, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default |
| Technology boundary enforcement (`technology_boundaries`) | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-06-database-decisions, EV-07-pwa-native-mobile, EV-09-new-project-generation, EV-11-security, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default | EV-04-architecture-backend-choice, EV-05-technology-boundaries, EV-09-new-project-generation, EV-11-security, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default |
| Database decisions (`database_decisions`) | EV-06-database-decisions, EV-09-new-project-generation, EV-10-legacy-modernization-plan | EV-09-new-project-generation, EV-10-legacy-modernization-plan |
| PWA versus native decisions (`pwa_native_decisions`) | EV-07-pwa-native-mobile | none |
| Hosting and cost decisions (`hosting_cost_decisions`) | EV-08-hosting-cost-decisions | none |
| New project generation (`new_project_generation`) | EV-09-new-project-generation, EV-13-verification-delivery | EV-09-new-project-generation |
| Legacy migration (`legacy_migration`) | EV-03-requirements-understanding, EV-10-legacy-modernization-plan | EV-10-legacy-modernization-plan |
| Security (`security`) | EV-09-new-project-generation, EV-11-security, EV-13-verification-delivery | EV-09-new-project-generation, EV-11-security |
| Performance (`performance`) | EV-04-architecture-backend-choice, EV-12-performance, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default | EV-04-architecture-backend-choice, EV-15-phase6-rust-systems, EV-16-phase6-networking-go-default |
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
| `eval.cases` | scenario_library | PASS | cases=16 dimensions_covered=14/14 |
| `eval.scenarios` | scenario_library | PASS | packs=['architecture-boundaries', 'critical-gate', 'full-suite', 'migration-security', 'quick-smoke'] case_ids=16 |
| `eval.docs` | evaluation_architecture | PASS | README present with required sections |
| `eval.unit_tests` | evaluation_architecture | PASS | test files: ['test_artifact_eval.py', 'test_category_scoped_eval.py', 'test_live_runner.py', 'test_redaction.py', 'test_regression.py', 'test_rubric.py', 'test_schema.py', 'test_static_checks.py', 'test_transcript_eval.py'] |
| `eval.fixtures` | fixtures | PASS | missing=[] missing_synthetic_marker=[] secret_hits=[] |
| `fixtures.migration_baseline` | legacy_migration | PASS | deletions=[] modifications=[] additions=[] |
| `skills.integrity` | skills | PASS | exit=0 \| 16/16 static skill checks passed |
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

- TSIR commit: `2d9137617ebb480278d99e1704e08daeadb19215`; branch: `main`; worktree dirty at evaluation: True
- Generated (UTC): `2026-12-30T16:56:29Z`
- Thresholds snapshot: `baseline-v1`
- Live runs: none. No transcript or artifact references exist.
- Preflight verification: `Phase 3 gaps are closed: mobile-ios and mobile-android blueprints, the shared SQLite-to-PostgreSQL migration utility, the five migration-kit skills, and the root make test-blueprints target now exist. Deterministic acceptance checks and static evaluation pass with no baseline exceptions. Live agent evaluation remains NOT RUN because no agent CLI or model credentials are available.`

## Recommended corrections

- Live agent behavior is NOT RUN. Run `make eval-live` with an available agent adapter (Claude Code, Codex, or generic command) and a configured judge command before claiming behavioral reliability.
- Do not rewrite skills automatically from a judge suggestion. Review ambiguous product or architecture decisions with a human.

## Known limitations

- Live agent behavior was not tested. No behavioral regression or reliability claim is possible from this report.
