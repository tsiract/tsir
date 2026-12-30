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

.PHONY: help install uninstall test test-skills test-scenarios test-evaluator test-checker test-installer test-live \
	test-evaluation eval eval-test eval-static eval-report eval-baseline eval-live

help:
	@printf '%s\n' \
		'TSIR skill installer and acceptance tests' \
		'' \
		'  make install TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
		'  make uninstall TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
		'  make test            Run deterministic acceptance and evaluation unit tests (no LLM)' \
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
	if [ -e "$$dest" ]; then mv "$$dest" "$$backup"; fi; \
	if ! mv "$$stage" "$$dest"; then \
		if [ -e "$$backup" ]; then mv "$$backup" "$$dest"; fi; \
		rm -rf "$$stage"; \
		echo "error: could not install TSIR into $$dest" >&2; \
		exit 1; \
	fi; \
	rm -rf "$$backup"; \
	echo "Installed TSIR skill (agent: $$agent) to $$dest"

test: test-skills test-scenarios test-evaluator test-checker test-installer test-evaluation
	@echo 'All deterministic acceptance tests passed.'

test-skills:
	python3 tests/acceptance/checks/test_skill_integrity.py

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
	rm -rf "$$dest"; \
	echo "Removed TSIR skill from $$dest"
