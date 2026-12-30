SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help install dev kill check build test seed clean

help:
	@printf '%s\n' \
		'TSIR blueprint: Svelte 5 SSG + Rust (axum, Tokio, SQLite)' \
		'' \
		'  make install   Install frontend dependencies' \
		'  make dev       Start API (8080) and Vite (5173) locally' \
		'  make kill      Stop only this project development processes' \
		'  make check     Format, lint, typecheck, tests, and build' \
		'  make build     Build frontend and backend' \
		'  make seed      Apply migrations and seed the local database' \
		'  make clean     Stop processes and remove build output'

install:
	@cd frontend && bun install
	@cd backend && cargo fetch

dev: kill
	@sh scripts/dev.sh

kill:
	@sh scripts/kill.sh

check:
	@cd frontend && bun run format:check
	@cd frontend && bun run typecheck
	@cd frontend && bun test
	@cd frontend && bun run build
	@cd backend && cargo fmt --check
	@cd backend && cargo clippy --all-targets -- -D warnings
	@cd backend && cargo test
	@cd backend && cargo build

build:
	@cd frontend && bun run build
	@cd backend && cargo build

test:
	@cd frontend && bun test
	@cd backend && cargo test

seed:
	@cd backend && cargo run --quiet --bin seed

clean: kill
	@rm -rf frontend/dist .dev backend/data
