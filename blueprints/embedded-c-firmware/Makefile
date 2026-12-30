SHELL := /bin/sh
.DEFAULT_GOAL := help

CC ?= cc
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -pedantic -Wconversion -Wshadow -Wdouble-promotion -Wformat=2
BUILD_DIR := build

SOURCES := src/monitor.c platform/host/hal_host.c
HEADERS := -Iinclude -Iplatform/host

.PHONY: help dev kill check build test size flash clean

help:
	@printf '%s\n' \
		'TSIR blueprint: Embedded C firmware core (host-simulated reference)' \
		'' \
		'  make dev       Build and run the host simulator firmware image' \
		'  make kill      Remove local run state (.dev/)' \
		'  make check     Strict build, host tests, image size, and hardware status' \
		'  make build     Build the host simulator image' \
		'  make test      Build and run host-side tests' \
		'  make size      Report host image section sizes' \
		'  make flash     Explain that no target board is configured (fails) ' \
		'  make clean     Remove build output and local run state'

dev: build
	@./$(BUILD_DIR)/firmware_host

kill:
	@rm -rf .dev

check: build test size
	@printf 'SKIP hardware: no target board or MCU SDK configured; hardware validation NOT RUN\n'

build: $(BUILD_DIR)/firmware_host

$(BUILD_DIR)/firmware_host: $(SOURCES) app/main.c include/hal.h include/monitor.h platform/host/hal_host.h
	@mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) $(HEADERS) $(SOURCES) app/main.c -o $(BUILD_DIR)/firmware_host

test: $(BUILD_DIR)/test_monitor
	@./$(BUILD_DIR)/test_monitor

$(BUILD_DIR)/test_monitor: $(SOURCES) tests/test_monitor.c include/hal.h include/monitor.h platform/host/hal_host.h
	@mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) $(HEADERS) $(SOURCES) tests/test_monitor.c -o $(BUILD_DIR)/test_monitor

size: $(BUILD_DIR)/firmware_host
	@size $(BUILD_DIR)/firmware_host

flash:
	@printf 'NOT RUN: no target board or MCU SDK is configured. Select the board, MCU, and vendor toolchain first.\n' >&2
	@exit 1

clean:
	@rm -rf $(BUILD_DIR) .dev
