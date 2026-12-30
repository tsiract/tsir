SHELL := /bin/sh
.DEFAULT_GOAL := help
GRADLE ?= gradle

# Homebrew OpenJDK is common on macOS; Gradle needs JAVA_HOME or java on PATH.
JAVA_HOME := $(shell if [ -n "$$JAVA_HOME" ]; then echo "$$JAVA_HOME"; elif [ -x /opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home/bin/java ]; then echo /opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home; elif [ -x /usr/local/opt/openjdk/libexec/openjdk.jdk/Contents/Home/bin/java ]; then echo /usr/local/opt/openjdk/libexec/openjdk.jdk/Contents/Home; fi)
export JAVA_HOME
PATH := $(JAVA_HOME)/bin:$(PATH)
export PATH
ANDROID_SDK := $(shell if [ -n "$$ANDROID_HOME" ]; then echo "$$ANDROID_HOME"; elif [ -n "$$ANDROID_SDK_ROOT" ]; then echo "$$ANDROID_SDK_ROOT"; elif [ -d "$$HOME/Library/Android/sdk" ]; then echo "$$HOME/Library/Android/sdk"; fi)

.PHONY: help check test core-test app-build dev kill clean

help:
	@printf '%s\n' 'TSIR mobile Android blueprint' '' \
		'  make check      Run core JVM tests; build the Android app when an SDK is configured' \
		'  make core-test  Run the :core unit tests' \
		'  make app-build  Build the debug APK (needs Android SDK)' \
		'  make dev        Install and launch on a connected device or emulator (needs SDK)' \
		'  make kill       Stop the app on a connected device (needs adb)' \
		'  make clean      Remove Gradle build output'

check:
	@if ! command -v "$(GRADLE)" >/dev/null 2>&1; then echo "SKIP  Android: gradle is not installed"; exit 0; fi
	@if ! command -v java >/dev/null 2>&1; then echo "SKIP  Android: Java is not installed"; exit 0; fi
	$(GRADLE) --no-daemon :core:test
	@set -eu; \
	if [ -n "$(ANDROID_SDK)" ] && [ -d "$(ANDROID_SDK)" ]; then \
		$(MAKE) --no-print-directory app-build; \
	else \
		echo "SKIP  Android app build: Android SDK not found (core JVM tests passed)"; \
	fi

core-test:
	@if ! command -v "$(GRADLE)" >/dev/null 2>&1; then echo "SKIP  Android: gradle is not installed"; exit 0; fi
	@if ! command -v java >/dev/null 2>&1; then echo "SKIP  Android: Java is not installed"; exit 0; fi
	$(GRADLE) --no-daemon :core:test

app-build:
	@set -eu; \
	if [ -z "$(ANDROID_SDK)" ] || [ ! -d "$(ANDROID_SDK)" ]; then echo "SKIP  Android app build: Android SDK not found"; exit 0; fi; \
	export ANDROID_HOME="$(ANDROID_SDK)"; \
	if ! command -v "$(GRADLE)" >/dev/null 2>&1; then echo "SKIP  Android: gradle is not installed"; exit 0; fi; \
	$(GRADLE) --no-daemon :app:assembleDebug

dev:
	@set -eu; \
	if [ -z "$(ANDROID_SDK)" ] || [ ! -d "$(ANDROID_SDK)" ]; then echo "SKIP  Android dev: Android SDK not found"; exit 0; fi; \
	$(MAKE) --no-print-directory app-build; \
	"$(ANDROID_SDK)/platform-tools/adb" install -r app/build/outputs/apk/debug/app-debug.apk; \
	"$(ANDROID_SDK)/platform-tools/adb" shell am start -n test.tsir.booking.android/.MainActivity

kill:
	@set -eu; \
	adb="$(ANDROID_SDK)/platform-tools/adb"; \
	if [ ! -x "$$adb" ]; then echo "SKIP  Android kill: adb not found"; exit 0; fi; \
	"$$adb" shell am force-stop test.tsir.booking.android && echo "Stopped test.tsir.booking.android"

clean:
	rm -rf .gradle build core/build app/build local.properties
