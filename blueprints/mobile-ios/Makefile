SHELL := /bin/sh
.DEFAULT_GOAL := help
PID_FILE := .dev/bookingapp.pid

.PHONY: help build test check dev kill clean

help:
	@printf '%s\n' 'TSIR mobile iOS blueprint' '' \
		'  make build  Build BookingKit and the SwiftUI app' \
		'  make test   Run BookingKit tests' \
		'  make check  Build and test' \
		'  make dev    Run the SwiftUI app on the host (API URL: BOOKING_API_URL)' \
		'  make kill   Stop a host app started by make dev' \
		'  make clean  Remove local build output'

build:
	swift build

test:
	swift run BookingKitTests

check: build test

dev:
	@mkdir -p .dev
	@if [ -f "$(PID_FILE)" ] && kill -0 "$$(cat $(PID_FILE))" 2>/dev/null; then \
		echo "BookingApp already running with PID $$(cat $(PID_FILE))"; exit 0; \
	fi
	@swift build
	@(BOOKING_API_URL="$${BOOKING_API_URL:-http://127.0.0.1:8080}" swift run BookingApp > .dev/bookingapp.log 2>&1 & echo $$! > "$(PID_FILE)")
	@echo "Started BookingApp with PID $$(cat $(PID_FILE)). Log: .dev/bookingapp.log"
	@echo "On iOS, open Package.swift in Xcode and run the BookingApp target on a simulator or device."

kill:
	@if [ -f "$(PID_FILE)" ]; then \
		pid="$$(cat $(PID_FILE))"; \
		if kill -0 "$$pid" 2>/dev/null; then kill "$$pid"; echo "Stopped BookingApp PID $$pid"; else echo "BookingApp PID $$pid is not running"; fi; \
		rm -f "$(PID_FILE)"; \
	else \
		echo "No BookingApp PID file found"; \
	fi

clean: kill
	rm -rf .build .swiftpm .dev
