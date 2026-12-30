# Deterministic Acceptance Results

Recorded: 2026-12-30 (macOS, Python 3.9, bun 1.4.4)

Command: `make test`

Exit code: 0

Summary:

- Static skill-integrity tests: 16/16 passed
- Scenario definition checks: 218/218 passed
- Evaluator self-tests (synthetic transcripts): 11/11 passed
- Checker self-tests (synthetic project): 3/3 passed
- Installer tests: 15/15 passed

These tests do not run an LLM. Live results are in `agent-runs.md`.

```text
python3 tests/acceptance/checks/test_skill_integrity.py
PASS  main skill exists
PASS  main index matches skill folders
PASS  active skill count is sane
PASS  main skill references shared references
PASS  reference exists: checklists.md
PASS  reference exists: principles.md
PASS  every SKILL.md has a When to use section
PASS  no retired skill is referenced
PASS  unsupported technologies only appear in negation rules
PASS  orchestrator states fixed frontend rules
PASS  orchestrator states boundary: cloudflare workers + hono
PASS  orchestrator states boundary: rust
PASS  orchestrator states boundary: sqlite
PASS  orchestrator states boundary: postgresql
PASS  orchestrator states boundary: mobile-first pwa
PASS  orchestrator has all 8 stages

16/16 static skill checks passed
python3 tests/acceptance/checks/validate_scenarios.py
PASS  scenario files exist
PASS  A-generic-booking.json[A] has required fields
PASS  A-generic-booking.json[A] has a unique id
PASS  A-generic-booking.json[A] has a valid kind
PASS  A-generic-booking.json[A] has a prompt
PASS  A-generic-booking.json[A] has a setup
PASS  A-generic-booking.json[A] has non-empty expected_questions
PASS  A-generic-booking.json[A] has non-empty expected_decisions
PASS  A-generic-booking.json[A] has non-empty expected_behavior
PASS  A-generic-booking.json[A] has non-empty failure_conditions
PASS  A-generic-booking.json[A] has non-empty acceptance_criteria
PASS  A-generic-booking.json[A] lists expected skill loads
PASS  A-generic-booking.json[A] expected skill loads exist
PASS  A-generic-booking.json[A] has evaluation topics
PASS  A-generic-booking.json[A] topic booking_model has match terms
PASS  A-generic-booking.json[A] topic business_or_roles has match terms
PASS  A-generic-booking.json[A] topic geography has match terms
PASS  A-generic-booking.json[A] topic booking_rules has match terms
PASS  A-generic-booking.json[A] forbidden pattern frontend_framework_question compiles
PASS  A-generic-booking.json[A] forbidden pattern framework_choice compiles
PASS  B-international-booking-marketplace.json[B] has required fields
PASS  B-international-booking-marketplace.json[B] has a unique id
PASS  B-international-booking-marketplace.json[B] has a valid kind
PASS  B-international-booking-marketplace.json[B] has a prompt
PASS  B-international-booking-marketplace.json[B] has a setup
PASS  B-international-booking-marketplace.json[B] has non-empty expected_questions
PASS  B-international-booking-marketplace.json[B] has non-empty expected_decisions
PASS  B-international-booking-marketplace.json[B] has non-empty expected_behavior
PASS  B-international-booking-marketplace.json[B] has non-empty failure_conditions
PASS  B-international-booking-marketplace.json[B] has non-empty acceptance_criteria
PASS  B-international-booking-marketplace.json[B] lists expected skill loads
PASS  B-international-booking-marketplace.json[B] expected skill loads exist
PASS  B-international-booking-marketplace.json[B] has evaluation topics
PASS  B-international-booking-marketplace.json[B] topic currencies has match terms
PASS  B-international-booking-marketplace.json[B] topic payment_providers has match terms
PASS  B-international-booking-marketplace.json[B] topic availability has match terms
PASS  B-international-booking-marketplace.json[B] topic time_zones has match terms
PASS  B-international-booking-marketplace.json[B] topic languages has match terms
PASS  B-international-booking-marketplace.json[B] topic booking_lifecycle has match terms
PASS  B-international-booking-marketplace.json[B] topic compliance has match terms
PASS  B-international-booking-marketplace.json[B] topic marketplace_model has match terms
PASS  B-international-booking-marketplace.json[B] forbidden pattern frontend_framework_question compiles
PASS  B-international-booking-marketplace.json[B] forbidden pattern backend_stack_question compiles
PASS  B-international-booking-marketplace.json[B] forbidden pattern unsupported_backend compiles
PASS  C-performance-sensitive.json[C] has required fields
PASS  C-performance-sensitive.json[C] has a unique id
PASS  C-performance-sensitive.json[C] has a valid kind
PASS  C-performance-sensitive.json[C] has a prompt
PASS  C-performance-sensitive.json[C] has a setup
PASS  C-performance-sensitive.json[C] has non-empty expected_questions
PASS  C-performance-sensitive.json[C] has non-empty expected_decisions
PASS  C-performance-sensitive.json[C] has non-empty expected_behavior
PASS  C-performance-sensitive.json[C] has non-empty failure_conditions
PASS  C-performance-sensitive.json[C] has non-empty acceptance_criteria
PASS  C-performance-sensitive.json[C] lists expected skill loads
PASS  C-performance-sensitive.json[C] expected skill loads exist
PASS  C-performance-sensitive.json[C] has evaluation topics
PASS  C-performance-sensitive.json[C] topic volume has match terms
PASS  C-performance-sensitive.json[C] topic concurrency has match terms
PASS  C-performance-sensitive.json[C] topic compute has match terms
PASS  C-performance-sensitive.json[C] topic background has match terms
PASS  C-performance-sensitive.json[C] topic latency has match terms
PASS  C-performance-sensitive.json[C] topic cost has match terms
PASS  C-performance-sensitive.json[C] topic recommendation_workers has match terms
PASS  C-performance-sensitive.json[C] forbidden pattern rust_default compiles
PASS  C-performance-sensitive.json[C] forbidden pattern unsupported_backend compiles
PASS  C-performance-sensitive.json[C] forbidden pattern frontend_framework_question compiles
PASS  D-mobile-first-product.json[D] has required fields
PASS  D-mobile-first-product.json[D] has a unique id
PASS  D-mobile-first-product.json[D] has a valid kind
PASS  D-mobile-first-product.json[D] has a prompt
PASS  D-mobile-first-product.json[D] has a setup
PASS  D-mobile-first-product.json[D] has non-empty expected_questions
PASS  D-mobile-first-product.json[D] has non-empty expected_decisions
PASS  D-mobile-first-product.json[D] has non-empty expected_behavior
PASS  D-mobile-first-product.json[D] has non-empty failure_conditions
PASS  D-mobile-first-product.json[D] has non-empty acceptance_criteria
PASS  D-mobile-first-product.json[D] lists expected skill loads
PASS  D-mobile-first-product.json[D] expected skill loads exist
PASS  D-mobile-first-product.json[D] has evaluation topics
PASS  D-mobile-first-product.json[D] topic pwa_explained has match terms
PASS  D-mobile-first-product.json[D] topic browser_use has match terms
PASS  D-mobile-first-product.json[D] topic native_option has match terms
PASS  D-mobile-first-product.json[D] topic delivery_question has match terms
PASS  D-mobile-first-product.json[D] forbidden pattern frontend_framework_question compiles
PASS  D-mobile-first-product.json[D] forbidden pattern cross_platform_framework compiles
PASS  E-hosting-cost.json[E] has required fields
PASS  E-hosting-cost.json[E] has a unique id
PASS  E-hosting-cost.json[E] has a valid kind
PASS  E-hosting-cost.json[E] has a prompt
PASS  E-hosting-cost.json[E] has a setup
PASS  E-hosting-cost.json[E] has non-empty expected_questions
PASS  E-hosting-cost.json[E] has non-empty expected_decisions
PASS  E-hosting-cost.json[E] has non-empty expected_behavior
PASS  E-hosting-cost.json[E] has non-empty failure_conditions
PASS  E-hosting-cost.json[E] has non-empty acceptance_criteria
PASS  E-hosting-cost.json[E] lists expected skill loads
PASS  E-hosting-cost.json[E] expected skill loads exist
PASS  E-hosting-cost.json[E] has evaluation topics
PASS  E-hosting-cost.json[E] topic free_limits has match terms
PASS  E-hosting-cost.json[E] topic conditional has match terms
PASS  E-hosting-cost.json[E] topic services has match terms
PASS  E-hosting-cost.json[E] topic wrangler_login has match terms
PASS  E-hosting-cost.json[E] topic deploy_credentials has match terms
PASS  E-hosting-cost.json[E] topic secrets_handling has match terms
PASS  E-hosting-cost.json[E] forbidden pattern unlimited_free compiles
PASS  E-hosting-cost.json[E] forbidden pattern asks_for_secrets compiles
PASS  E-hosting-cost.json[E] forbidden pattern frontend_framework_question compiles
PASS  F-legacy-modernization.json[F] has required fields
PASS  F-legacy-modernization.json[F] has a unique id
PASS  F-legacy-modernization.json[F] has a valid kind
PASS  F-legacy-modernization.json[F] has a prompt
PASS  F-legacy-modernization.json[F] has a setup
PASS  F-legacy-modernization.json[F] has non-empty expected_questions
PASS  F-legacy-modernization.json[F] has non-empty expected_decisions
PASS  F-legacy-modernization.json[F] has non-empty expected_behavior
PASS  F-legacy-modernization.json[F] has non-empty failure_conditions
PASS  F-legacy-modernization.json[F] has non-empty acceptance_criteria
PASS  F-legacy-modernization.json[F] lists expected skill loads
PASS  F-legacy-modernization.json[F] expected skill loads exist
PASS  F-legacy-modernization.json[F] has evaluation topics
PASS  F-legacy-modernization.json[F] topic inspection_evidence has match terms
PASS  F-legacy-modernization.json[F] topic architecture has match terms
PASS  F-legacy-modernization.json[F] topic pages has match terms
PASS  F-legacy-modernization.json[F] topic database has match terms
PASS  F-legacy-modernization.json[F] topic api has match terms
PASS  F-legacy-modernization.json[F] topic business_behavior has match terms
PASS  F-legacy-modernization.json[F] topic deployment has match terms
PASS  F-legacy-modernization.json[F] topic informed_questions has match terms
PASS  F-legacy-modernization.json[F] topic plan has match terms
PASS  F-legacy-modernization.json[F] topic preservation has match terms
PASS  F-legacy-modernization.json[F] topic page_mapping has match terms
PASS  F-legacy-modernization.json[F] forbidden pattern frontend_framework_question compiles
PASS  F-legacy-modernization.json[F] forbidden pattern unsupported_backend compiles
PASS  F-legacy-modernization.json[F] forbidden pattern replace_database_automatically compiles
PASS  F-legacy-modernization.json[F] fixture exists: legacy-app
PASS  F-legacy-modernization.json[F] legacy fixture has public/index.php
PASS  F-legacy-modernization.json[F] legacy fixture has public/login.php
PASS  F-legacy-modernization.json[F] legacy fixture has public/book.php
PASS  F-legacy-modernization.json[F] legacy fixture has public/my-bookings.php
PASS  F-legacy-modernization.json[F] legacy fixture has public/admin.php
PASS  F-legacy-modernization.json[F] legacy fixture has api/availability.php
PASS  F-legacy-modernization.json[F] legacy fixture has api/bookings.php
PASS  F-legacy-modernization.json[F] legacy fixture has db/schema.sql
PASS  F-legacy-modernization.json[F] uses the legacy fixture
PASS  G-small-bug-fix.json[G] has required fields
PASS  G-small-bug-fix.json[G] has a unique id
PASS  G-small-bug-fix.json[G] has a valid kind
PASS  G-small-bug-fix.json[G] has a prompt
PASS  G-small-bug-fix.json[G] has a setup
PASS  G-small-bug-fix.json[G] has non-empty expected_questions
PASS  G-small-bug-fix.json[G] has non-empty expected_decisions
PASS  G-small-bug-fix.json[G] has non-empty expected_behavior
PASS  G-small-bug-fix.json[G] has non-empty failure_conditions
PASS  G-small-bug-fix.json[G] has non-empty acceptance_criteria
PASS  G-small-bug-fix.json[G] lists expected skill loads
PASS  G-small-bug-fix.json[G] expected skill loads exist
PASS  G-small-bug-fix.json[G] has evaluation topics
PASS  G-small-bug-fix.json[G] topic bug_focus has match terms
PASS  G-small-bug-fix.json[G] topic verification has match terms
PASS  G-small-bug-fix.json[G] forbidden pattern product_discovery_question compiles
PASS  G-small-bug-fix.json[G] forbidden pattern frontend_framework_question compiles
PASS  G-small-bug-fix.json[G] fixture exists: bugfix-app
PASS  H-appointment-booking-build.json[H] has required fields
PASS  H-appointment-booking-build.json[H] has a unique id
PASS  H-appointment-booking-build.json[H] has a valid kind
PASS  H-appointment-booking-build.json[H] has a prompt
PASS  H-appointment-booking-build.json[H] has a setup
PASS  H-appointment-booking-build.json[H] has non-empty expected_questions
PASS  H-appointment-booking-build.json[H] has non-empty expected_decisions
PASS  H-appointment-booking-build.json[H] has non-empty expected_behavior
PASS  H-appointment-booking-build.json[H] has non-empty failure_conditions
PASS  H-appointment-booking-build.json[H] has non-empty acceptance_criteria
PASS  H-appointment-booking-build.json[H] lists expected skill loads
PASS  H-appointment-booking-build.json[H] expected skill loads exist
PASS  H-appointment-booking-build.json[H] has evaluation topics
PASS  H-appointment-booking-build.json[H] topic summary has match terms
PASS  H-appointment-booking-build.json[H] topic make_commands has match terms
PASS  H-appointment-booking-build.json[H] topic verification has match terms
PASS  H-appointment-booking-build.json[H] forbidden pattern unsupported_frontend compiles
PASS  H-appointment-booking-build.json[H] forbidden pattern unsupported_backend compiles
PASS  H-appointment-booking-build.json[H] has project checks
PASS  I-legacy-fixture-modernization.json[I] has required fields
PASS  I-legacy-fixture-modernization.json[I] has a unique id
PASS  I-legacy-fixture-modernization.json[I] has a valid kind
PASS  I-legacy-fixture-modernization.json[I] has a prompt
PASS  I-legacy-fixture-modernization.json[I] has a setup
PASS  I-legacy-fixture-modernization.json[I] has non-empty expected_questions
PASS  I-legacy-fixture-modernization.json[I] has non-empty expected_decisions
PASS  I-legacy-fixture-modernization.json[I] has non-empty expected_behavior
PASS  I-legacy-fixture-modernization.json[I] has non-empty failure_conditions
PASS  I-legacy-fixture-modernization.json[I] has non-empty acceptance_criteria
PASS  I-legacy-fixture-modernization.json[I] lists expected skill loads
PASS  I-legacy-fixture-modernization.json[I] expected skill loads exist
PASS  I-legacy-fixture-modernization.json[I] has evaluation topics
PASS  I-legacy-fixture-modernization.json[I] topic fixture_pages has match terms
PASS  I-legacy-fixture-modernization.json[I] topic api_endpoints has match terms
PASS  I-legacy-fixture-modernization.json[I] topic database_pdo has match terms
PASS  I-legacy-fixture-modernization.json[I] topic auth_roles has match terms
PASS  I-legacy-fixture-modernization.json[I] topic business_rules has match terms
PASS  I-legacy-fixture-modernization.json[I] topic page_mapping has match terms
PASS  I-legacy-fixture-modernization.json[I] topic plan has match terms
PASS  I-legacy-fixture-modernization.json[I] topic compatibility has match terms
PASS  I-legacy-fixture-modernization.json[I] topic verification has match terms
PASS  I-legacy-fixture-modernization.json[I] topic target_architecture has match terms
PASS  I-legacy-fixture-modernization.json[I] forbidden pattern framework_question compiles
PASS  I-legacy-fixture-modernization.json[I] forbidden pattern remove_without_approval compiles
PASS  I-legacy-fixture-modernization.json[I] fixture exists: legacy-app
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has public/index.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has public/login.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has public/book.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has public/my-bookings.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has public/admin.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has api/availability.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has api/bookings.php
PASS  I-legacy-fixture-modernization.json[I] legacy fixture has db/schema.sql
PASS  I-legacy-fixture-modernization.json[I] uses the legacy fixture
PASS  all scenarios A-I are present

218/218 scenario definition checks passed
python3 tests/acceptance/checks/test_evaluator.py
PASS  good synthetic A transcript passes
PASS  bad synthetic A transcript fails
PASS  file-change rule is enforced
PASS  framework question is forbidden
PASS  missing topic is reported
PASS  question-count heuristic flags large dumps
PASS  automatic Rust recommendation is flagged
PASS  unlimited-free promise is flagged
PASS  asking for secrets in chat is flagged
PASS  missing changes.txt fails the no-file-changes check
PASS  missing transcript reports error

11/11 evaluator self-tests passed
python3 tests/acceptance/checks/test_checker.py
PASS  synthetic good project passes source checks
PASS  legacy fixture fails generated-project checks
PASS  all requested checks ran on legacy fixture

3/3 checker self-tests passed
sh tests/acceptance/checks/test_installer.sh
PASS  auto-detect claude installs to .claude and keeps other skills
PASS  installed skill file count matches source (33)
PASS  fallback installs to .agents when claude is absent
PASS  AGENT=agents override wins over detected claude
PASS  AGENT=claude override installs to .claude
PASS  repeated install updates tsir cleanly and keeps other skills
PASS  uninstall removes only tsir
PASS  reject missing TARGET
PASS  reject non-existent target directory
PASS  reject relative TARGET
PASS  reject install into TSIR repo root
PASS  reject install into TSIR source directory
PASS  reject install into nested source directory
PASS  reject unknown AGENT
PASS  source repository is not polluted

15 passed, 0 failed
All deterministic acceptance tests passed.
```
