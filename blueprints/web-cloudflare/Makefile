SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help install dev kill check build seed deploy clean

help:
	@printf '%s\n' \
		'TSIR blueprint: Svelte 5 SSG + Hono on Cloudflare Workers' \
		'' \
		'  make install   Install dependencies' \
		'  make dev       Start Worker (8787) and Vite (5173) locally' \
		'  make kill      Stop only this project development processes' \
		'  make check     Format, typecheck, tests, and build' \
		'  make build     Build the static frontend' \
		'  make seed      Apply local D1 migrations and seed data' \
		'  make deploy    Deploy with Wrangler (needs Cloudflare credentials)'

install:
	bun install

dev: kill
	@sh scripts/dev.sh

kill:
	@sh scripts/kill.sh

check:
	@bun run format:check
	@bun run typecheck
	@bun test
	@bun run build

build:
	bun run build

seed:
	bun run db:migrate:local
	bun run db:seed:local

deploy:
	bun run deploy

clean: kill
	rm -rf dist .wrangler .dev
