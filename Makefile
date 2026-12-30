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

.PHONY: help install uninstall

help:
	@printf '%s\n' \
		'TSIR skill installer' \
		'' \
		'  make install TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
		'  make uninstall TARGET=/absolute/path/to/project [AGENT=claude|agents]' \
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
