SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help install dev kill check build test clean

help:
	@printf '%s\n' \
		'TSIR blueprint: Rust systems CLI (duplicate file finder)' \
		'' \
		'  make install   Fetch Cargo dependencies (none required)' \
		'  make dev       Build and run a dry-run scan on sample files in .dev/' \
		'  make kill      Remove the .dev sample workspace' \
		'  make check     Format, lint, test, and release build' \
		'  make build     Build the release binary' \
		'  make test      Run the test suite' \
		'  make clean     Stop local work and remove build output'

install:
	@cargo fetch

dev: build
	@rm -rf .dev && mkdir -p .dev/sample/.dev
	@printf 'same content\n' > .dev/sample/one.txt
	@printf 'same content\n' > .dev/sample/.dev/two.txt
	@printf 'unique content\n' > .dev/sample/three.txt
	@cargo run --quiet -- .dev/sample --dry-run

kill:
	@rm -rf .dev

check:
	@cargo fmt --check
	@cargo clippy --all-targets -- -D warnings
	@cargo test
	@cargo build --release

build:
	@cargo build --release

test:
	@cargo test

clean: kill
	@cargo clean
