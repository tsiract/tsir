SHELL := /bin/sh
.DEFAULT_GOAL := help

GATEWAY_PORT ?= 8080

.PHONY: help install dev kill check build test clean

help:
	@printf '%s\n' \
		'TSIR blueprint: Go networking gateway (stdlib only)' \
		'' \
		'  make install   Resolve Go modules (stdlib only)' \
		'  make dev       Build and start the gateway on 127.0.0.1:8080' \
		'  make kill      Stop the gateway started by make dev' \
		'  make check     gofmt, go vet, go test -race, and build' \
		'  make build     Build the gateway binary at bin/gateway' \
		'  make test      Run the test suite with the race detector' \
		'  make clean     Stop the gateway and remove build output'

install:
	@go mod download

dev: kill build
	@mkdir -p .dev
	@GATEWAY_LISTEN=127.0.0.1:$(GATEWAY_PORT) \
		GATEWAY_UPSTREAM=$${GATEWAY_UPSTREAM:-http://127.0.0.1:9000} \
		GATEWAY_AUTH_TOKEN=$${GATEWAY_AUTH_TOKEN:-} \
		./bin/gateway > .dev/gateway.log 2>&1 & echo $$! > .dev/gateway.pid
	@printf 'Gateway started on 127.0.0.1:%s (pid %s). Log: .dev/gateway.log\n' \
		"$(GATEWAY_PORT)" "$$(cat .dev/gateway.pid)"

kill:
	@if [ -f .dev/gateway.pid ]; then \
		pid=$$(cat .dev/gateway.pid); \
		if kill -0 "$$pid" 2>/dev/null; then kill "$$pid"; fi; \
		rm -f .dev/gateway.pid; \
	fi

check:
	@files=$$(gofmt -l .); \
	if [ -n "$$files" ]; then echo "gofmt needed:"; echo "$$files"; exit 1; fi
	@go vet ./...
	@go test -race ./...
	@go build -o bin/gateway ./cmd/gateway

build:
	@mkdir -p bin
	@go build -o bin/gateway ./cmd/gateway

test:
	@go test -race ./...

clean: kill
	@rm -rf bin .dev
