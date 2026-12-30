SHELL := /bin/sh
.DEFAULT_GOAL := help

GODOT ?= godot
.PHONY: help dev kill check export clean

help:
	@printf '%s\n' \
		'TSIR sample blueprint: Godot 2D game (not toolchain-validated)' \
		'' \
		'  make dev       Open or run the project when Godot is installed' \
		'  make kill      Stop only this project Godot process' \
		'  make check     Check sample files and run Godot validation when available' \
		'  make export    Export a Linux build when Godot and templates exist' \
		'  make clean     Stop local work and remove .godot and build output'

dev: kill
	@command -v "$(GODOT)" >/dev/null 2>&1 || { printf 'SKIP toolchain: godot not found; sample only\n'; exit 0; }
	@mkdir -p .dev
	@$(GODOT) --path . --editor > .dev/godot.log 2>&1 & echo $$! > .dev/godot.pid
	@printf 'Started Godot (pid %s). Log: .dev/godot.log\n' "$$(cat .dev/godot.pid)"

kill:
	@if [ -f .dev/godot.pid ]; then \
		pid=$$(cat .dev/godot.pid); \
		if kill -0 "$$pid" 2>/dev/null; then kill "$$pid"; fi; \
		rm -f .dev/godot.pid; \
	fi

check:
	@test -f project.godot
	@test -f scenes/main.tscn
	@test -f scripts/main.gd
	@command -v "$(GODOT)" >/dev/null 2>&1 || { printf 'SKIP toolchain: godot not found; sample files are present but Godot validation is NOT RUN\n'; exit 0; }
	@$(GODOT) --headless --path . --quit
	@printf 'Godot check finished. No export or runtime measurement was run.\n'

export: check
	@command -v "$(GODOT)" >/dev/null 2>&1 || { printf 'SKIP toolchain: godot not found; export NOT RUN\n'; exit 0; }
	@mkdir -p build
	@$(GODOT) --headless --path . --export-release "Linux" build/game.x86_64 || { printf 'SKIP export: no Linux export template or preset configured\n'; exit 0; }

clean: kill
	@rm -rf .godot build .dev
