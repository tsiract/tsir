# TSIR skill installer.
#
# Usage:
#   make install TARGET=/absolute/path/to/project
#   make install TARGET=/absolute/path/to/project AGENT=claude
#   make install TARGET=/absolute/path/to/project AGENT=agents
#   make uninstall TARGET=/absolute/path/to/project [AGENT=claude|agents]
#
# AGENT defaults to "claude" when the claude executable is found on PATH.
# Otherwise it defaults to "agents".
#
# Installed locations:
#   claude -> TARGET/.claude/skills/tsir/
#   agents -> TARGET/.agents/skills/tsir/

SHELL := /bin/sh
SKILL_NAME := tsir
SRC_DIR := $(CURDIR)/skills/$(SKILL_NAME)
TARGET ?=
AGENT ?=

.PHONY: help install uninstall test test-skills test-standards test-scenarios test-evaluator test-checker test-installer test-live \
	test-blueprints test-evaluation eval eval-test eval-static eval-report eval-baseline eval-live \
	test-release check-docs check-version release-archive version verify-install

help:
	@printf '%s\n' \
		'TSIR skill installer and acceptance tests' \
		'' \
		'  make install TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
		'  make uninstall TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
		'  make version [TARGET=... [AGENT=claude|agents]]  Show repository or installed version' \
		'  make verify-install TARGET=... [AGENT=claude|agents]  Verify installed files and version' \
		'  make test            Run deterministic acceptance, evaluation, and release tests (no LLM)' \
		'  make test-standards  Validate Phase 6 standards, ADRs, skills, and audit records' \
		'  make test-blueprints Run each blueprint check; skip only when a toolchain is missing' \
		'  make check-docs      Validate documentation links and required README sections' \
		'  make check-version   Verify VERSION, changelog, release notes, and Makefile agree' \
		'  make test-release    Test version-pinned install, update, revert, uninstall, and archive' \
		'  make release-archive Build the reproducible release archive and checksum' \
		'  make eval            Run deterministic evaluation: unit tests, static checks, report' \
		'  make eval-static     Run deterministic repository and artifact checks only' \
		'  make eval-report     Write report and compare with the baseline' \
		'  make eval-live       Run live agent evaluation (needs an adapter; costs model usage)' \
		'  make test-live       Run acceptance scenarios through claude/codex' \
		'' \
		'AGENT defaults to claude when the claude executable is found, otherwise agents.'

install:
	@set -eu; \
	test -f "$(SRC_DIR)/SKILL.md" || { echo "error: source skill not found in $(SRC_DIR)" >&2; exit 1; }; \
	version_file="$(CURDIR)/VERSION"; \
	test -f "$$version_file" || { echo "error: VERSION file not found in $(CURDIR)" >&2; exit 1; }; \
	version_value=$$(tr -d ' \r\n' < "$$version_file"); \
	printf '%s\n' "$$version_value" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$$' || { echo "error: VERSION is not valid semantic version text: $$version_value" >&2; exit 1; }; \
	test -n "$(TARGET)" || { echo "error: set TARGET=/absolute/path/to/project" >&2; exit 1; }; \
	case "$(TARGET)" in /*) ;; *) echo "error: TARGET must be an absolute path: $(TARGET)" >&2; exit 1 ;; esac; \
	test -d "$(TARGET)" || { echo "error: target directory does not exist: $(TARGET)" >&2; exit 1; }; \
	target_real=$$(cd "$(TARGET)" && pwd -P); \
	src_real=$$(cd "$(SRC_DIR)" && pwd -P); \
	repo_real=$$(cd "$(CURDIR)" && pwd -P); \
	if [ "$$target_real" = "$$repo_real" ]; then echo "error: refusing to install TSIR into its own repository: $$target_real" >&2; exit 1; fi; \
	agent="$(AGENT)"; \
	if [ -z "$$agent" ]; then \
		if command -v claude >/dev/null 2>&1; then agent=claude; else agent=agents; fi; \
	fi; \
	case "$$agent" in claude|agents) ;; *) echo "error: AGENT must be claude or agents: $$agent" >&2; exit 1 ;; esac; \
	dest_parent="$$target_real/.$$agent/skills"; \
	dest="$$dest_parent/$(SKILL_NAME)"; \
	case "$$dest" in "$$src_real"|"$$src_real"/*) echo "error: refusing to install TSIR into its own source directory" >&2; exit 1 ;; esac; \
	mkdir -p "$$dest_parent"; \
	stage="$$dest_parent/.$(SKILL_NAME).new.$$$$"; \
	backup="$$dest_parent/.$(SKILL_NAME).old.$$$$"; \
	rm -rf "$$stage" "$$backup"; \
	cp -R "$$src_real" "$$stage"; \
	cp "$$version_file" "$$stage/VERSION"; \
	if [ -e "$$dest" ] && { [ ! -f "$$dest/SKILL.md" ] || [ ! -f "$$dest/VERSION" ]; }; then \
		echo "warning: existing TSIR destination is incomplete or invalid (SKILL.md or VERSION missing); replacing only $$dest" >&2; \
	fi; \
	if [ -e "$$dest" ]; then mv "$$dest" "$$backup"; fi; \
	if ! mv "$$stage" "$$dest"; then \
		if [ -e "$$backup" ]; then mv "$$backup" "$$dest"; fi; \
		rm -rf "$$stage"; \
		echo "error: could not install TSIR into $$dest" >&2; \
		exit 1; \
	fi; \
	rm -rf "$$backup"; \
	echo "Installed TSIR $$version_value (agent: $$agent) to $$dest"

test: test-skills test-standards test-scenarios test-evaluator test-checker test-installer test-evaluation test-release check-version
	@echo 'All deterministic acceptance, evaluation, and release tests passed.'

test-skills:
	python3 tests/acceptance/checks/test_skill_integrity.py

test-standards:
	python3 tests/acceptance/checks/test_phase6_standards.py

test-blueprints:
	sh scripts/test-blueprints.sh

test-scenarios:
	python3 tests/acceptance/checks/validate_scenarios.py

test-evaluator:
	python3 tests/acceptance/checks/test_evaluator.py

test-checker:
	python3 tests/acceptance/checks/test_checker.py

test-installer:
	sh tests/acceptance/checks/test_installer.sh

test-live:
	sh tests/acceptance/run-agent-scenarios.sh

# Phase 4 evaluation targets.
PYTHON ?= python3
EVAL_CLI := tests/evaluation/eval.py
SCENARIO ?= full-suite
ADAPTER ?= auto

test-evaluation:
	$(PYTHON) -m unittest discover -s tests/evaluation/tests -p 'test_*.py'

eval-test: test-evaluation

eval:
	@$(MAKE) test-evaluation eval-report

eval-static:
	$(PYTHON) $(EVAL_CLI) static

eval-report: eval-static
	$(PYTHON) $(EVAL_CLI) report

eval-baseline: eval-static
	$(PYTHON) $(EVAL_CLI) baseline --preflight tests/evaluation/results/preflight.md

eval-live:
	$(PYTHON) $(EVAL_CLI) live --scenario $(SCENARIO) --adapter $(ADAPTER)

# Phase 5 release targets.
check-docs:
	$(PYTHON) scripts/check_docs.py

check-version:
	$(PYTHON) scripts/check_version.py

test-release:
	$(PYTHON) tests/release/test_release.py

release-archive:
	$(PYTHON) scripts/build_release.py

uninstall:
	@set -eu; \
	test -n "$(TARGET)" || { echo "error: set TARGET=/absolute/path/to/project" >&2; exit 1; }; \
	case "$(TARGET)" in /*) ;; *) echo "error: TARGET must be an absolute path: $(TARGET)" >&2; exit 1 ;; esac; \
	test -d "$(TARGET)" || { echo "error: target directory does not exist: $(TARGET)" >&2; exit 1; }; \
	target_real=$$(cd "$(TARGET)" && pwd -P); \
	src_real=$$(cd "$(SRC_DIR)" && pwd -P); \
	repo_real=$$(cd "$(CURDIR)" && pwd -P); \
	if [ "$$target_real" = "$$repo_real" ]; then echo "error: refusing to modify the TSIR repository itself" >&2; exit 1; fi; \
	agent="$(AGENT)"; \
	if [ -z "$$agent" ]; then \
		if command -v claude >/dev/null 2>&1; then agent=claude; else agent=agents; fi; \
	fi; \
	case "$$agent" in claude|agents) ;; *) echo "error: AGENT must be claude or agents: $$agent" >&2; exit 1 ;; esac; \
	dest="$$target_real/.$$agent/skills/$(SKILL_NAME)"; \
	case "$$dest" in "$$src_real"|"$$src_real"/*) echo "error: refusing to remove the TSIR source directory" >&2; exit 1 ;; esac; \
	if [ ! -d "$$dest" ]; then echo "TSIR skill is not installed at $$dest"; exit 0; fi; \
	if [ ! -f "$$dest/SKILL.md" ]; then echo "warning: existing TSIR installation at $$dest is incomplete (SKILL.md missing); removing only the TSIR-owned directory" >&2; fi; \
	version_label="unknown"; \
	if [ -f "$$dest/VERSION" ]; then version_label=$$(tr -d ' \r\n' < "$$dest/VERSION"); fi; \
	rm -rf "$$dest"; \
	echo "Removed TSIR $$version_label from $$dest"

version:
	@set -eu; \
	printf 'TSIR repository version: %s\n' "$$(tr -d ' \r\n' < "$(CURDIR)/VERSION")"; \
	if [ -n "$(TARGET)" ]; then \
		test -d "$(TARGET)" || { echo "error: target directory does not exist: $(TARGET)" >&2; exit 1; }; \
		target_real=$$(cd "$(TARGET)" && pwd -P); \
		agent="$(AGENT)"; \
		if [ -z "$$agent" ]; then if command -v claude >/dev/null 2>&1; then agent=claude; else agent=agents; fi; fi; \
		case "$$agent" in claude|agents) ;; *) echo "error: AGENT must be claude or agents: $$agent" >&2; exit 1 ;; esac; \
		dest="$$target_real/.$$agent/skills/$(SKILL_NAME)"; \
		if [ ! -f "$$dest/VERSION" ]; then echo "error: TSIR is not installed at $$dest" >&2; exit 1; fi; \
		printf 'Installed TSIR version at %s: %s\n' "$$dest" "$$(tr -d ' \r\n' < "$$dest/VERSION")"; \
	fi

verify-install:
	@set -eu; \
	test -n "$(TARGET)" || { echo "error: set TARGET=/absolute/path/to/project" >&2; exit 1; }; \
	case "$(TARGET)" in /*) ;; *) echo "error: TARGET must be an absolute path: $(TARGET)" >&2; exit 1 ;; esac; \
	test -d "$(TARGET)" || { echo "error: target directory does not exist: $(TARGET)" >&2; exit 1; }; \
	target_real=$$(cd "$(TARGET)" && pwd -P); \
	repo_real=$$(cd "$(CURDIR)" && pwd -P); \
	if [ "$$target_real" = "$$repo_real" ]; then echo "error: refusing to verify TSIR inside its own repository" >&2; exit 1; fi; \
	agent="$(AGENT)"; \
	if [ -z "$$agent" ]; then if command -v claude >/dev/null 2>&1; then agent=claude; else agent=agents; fi; fi; \
	case "$$agent" in claude|agents) ;; *) echo "error: AGENT must be claude or agents: $$agent" >&2; exit 1 ;; esac; \
	dest="$$target_real/.$$agent/skills/$(SKILL_NAME)"; \
	if [ ! -d "$$dest" ]; then echo "error: TSIR is not installed at $$dest" >&2; exit 1; fi; \
	if [ ! -f "$$dest/SKILL.md" ]; then echo "error: installation at $$dest is incomplete (SKILL.md missing)" >&2; exit 1; fi; \
	if [ ! -f "$$dest/VERSION" ]; then echo "error: installation at $$dest is invalid (VERSION missing)" >&2; exit 1; fi; \
	expected=$$(tr -d ' \r\n' < "$(CURDIR)/VERSION"); \
	actual=$$(tr -d ' \r\n' < "$$dest/VERSION"); \
	if [ "$$actual" != "$$expected" ]; then echo "error: installed version $$actual does not match repository version $$expected at $$dest" >&2; exit 1; fi; \
	src_count=$$(find "$(SRC_DIR)" -name SKILL.md | wc -l | tr -d ' '); \
	dst_count=$$(find "$$dest" -name SKILL.md | wc -l | tr -d ' '); \
	if [ "$$src_count" != "$$dst_count" ]; then echo "error: installed SKILL.md count $$dst_count does not match source $$src_count" >&2; exit 1; fi; \
	echo "Verified TSIR $$actual at $$dest (agent: $$agent, $$dst_count SKILL.md files)"
