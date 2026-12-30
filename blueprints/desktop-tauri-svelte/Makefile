SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help install dev kill check clean

help:
	@printf '%s\n' \
		'TSIR sample blueprint: Tauri 2 + Rust + Svelte 5 (not toolchain-validated)' \
		'' \
		'  make install   Install frontend packages with Bun' \
		'  make dev       Start the Tauri development app (needs desktop toolchain)' \
		'  make kill      Stop only this project dev process' \
		'  make check     Run frontend type check and cargo check when available' \
		'  make clean     Stop local work and remove build output'

install:
	bun install

dev: kill
	@sh scripts/dev.sh

kill:
	@sh scripts/kill.sh

check:
	@command -v bun >/dev/null 2>&1 || { printf 'SKIP toolchain: bun not found\n'; exit 0; }
	@command -v cargo >/dev/null 2>&1 || { printf 'SKIP toolchain: cargo not found\n'; exit 0; }
	bun run typecheck
	cargo check --manifest-path src-tauri/Cargo.toml

clean: kill
	rm -rf dist node_modules src-tauri/target
