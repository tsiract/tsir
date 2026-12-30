SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help check test unit-test integration-test clean

help:
	@printf '%s\n' 'TSIR shared SQLite-to-PostgreSQL migration utility' '' \
		'  make check             Run unit tests and PostgreSQL integration tests when available' \
		'  make test              Same as check' \
		'  make unit-test         Run conversion and schema parsing tests only' \
		'  make integration-test  Start a temporary PostgreSQL cluster and run all tests' \
		'  make clean             Remove local test scratch files'

check:
	@if ! command -v bun >/dev/null 2>&1; then echo "SKIP  sqlite-to-postgres: bun is not installed"; exit 0; fi
	@if command -v initdb >/dev/null 2>&1 && command -v pg_ctl >/dev/null 2>&1 && command -v createdb >/dev/null 2>&1; then \
		sh scripts/run-integration.sh; \
	else \
		echo "SKIP  sqlite-to-postgres integration tests: PostgreSQL server binaries not found"; \
		bun test; \
	fi

test: check

unit-test:
	@if ! command -v bun >/dev/null 2>&1; then echo "SKIP  sqlite-to-postgres: bun is not installed"; exit 0; fi
	@bun test

integration-test:
	@sh scripts/run-integration.sh

clean:
	rm -rf .dev
