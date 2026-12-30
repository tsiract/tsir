#!/bin/sh
# Run each blueprint check from the repository root.
# A blueprint is skipped only when its required toolchain is missing.
# A partial result means some checks ran and some were skipped; it is never reported as a full pass.
set -u

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/tsir-blueprints.XXXXXX")
cleanup() {
  rm -rf "$tmp"
}
trap cleanup EXIT HUP INT TERM

passed=0
partial=0
skipped=0
failed=0

has() {
  command -v "$1" >/dev/null 2>&1
}

run_blueprint() {
  name=$1
  dir=$2
  log="$tmp/$name.log"
  printf '\n== %s ==\n' "$name"
  if make -C "$root/$dir" check >"$log" 2>&1; then
    cat "$log"
    if grep -q '^SKIP' "$log"; then
      printf 'PARTIAL  %s: check finished with skipped work\n' "$name"
      partial=$((partial + 1))
    else
      printf 'PASS  %s\n' "$name"
      passed=$((passed + 1))
    fi
  else
    status=$?
    cat "$log"
    printf 'FAIL  %s: exit %s\n' "$name" "$status"
    failed=$((failed + 1))
  fi
}

skip_blueprint() {
  name=$1
  reason=$2
  printf '\n== %s ==\nSKIP  %s: %s\n' "$name" "$name" "$reason"
  skipped=$((skipped + 1))
}

# Web: Cloudflare Workers (Bun + Node for Wrangler).
if has bun && has node; then
  run_blueprint "web-cloudflare" "blueprints/web-cloudflare"
else
  skip_blueprint "web-cloudflare" "missing toolchain (bun and node are required)"
fi

# Web: Rust (Bun + Cargo).
if has bun && has cargo; then
  run_blueprint "web-rust" "blueprints/web-rust"
else
  skip_blueprint "web-rust" "missing toolchain (bun and cargo are required)"
fi

# Mobile: iOS (Swift 6 toolchain).
if has swift; then
  run_blueprint "mobile-ios" "blueprints/mobile-ios"
else
  skip_blueprint "mobile-ios" "missing toolchain (swift is required)"
fi

# Mobile: Android (JDK + Gradle; app build also needs Android SDK and reports SKIP without it).
if has gradle && { has java || [ -x /opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home/bin/java ]; }; then
  run_blueprint "mobile-android" "blueprints/mobile-android"
else
  skip_blueprint "mobile-android" "missing toolchain (gradle and a JDK are required)"
fi

# Systems: Rust CLI (Cargo, rustfmt, clippy).
if has cargo; then
  run_blueprint "systems-rust-cli" "blueprints/systems-rust-cli"
else
  skip_blueprint "systems-rust-cli" "missing toolchain (cargo is required)"
fi

# Networking: Go gateway (Go toolchain).
if has go; then
  run_blueprint "networking-go-gateway" "blueprints/networking-go-gateway"
else
  skip_blueprint "networking-go-gateway" "missing toolchain (go is required)"
fi

# Embedded: C firmware core (C compiler; hardware validation needs a target board/SDK and is not run).
if has cc || has gcc || has clang; then
  run_blueprint "embedded-c-firmware" "blueprints/embedded-c-firmware"
else
  skip_blueprint "embedded-c-firmware" "missing toolchain (a C compiler is required)"
fi

# Shared SQLite-to-PostgreSQL utility (Bun; PostgreSQL server binaries for integration tests).
if has bun; then
  run_blueprint "sqlite-to-postgres" "blueprints/shared/migrations/sqlite-to-postgres"
else
  skip_blueprint "sqlite-to-postgres" "missing toolchain (bun is required)"
fi

printf '\nBlueprint summary: %s passed, %s partial, %s skipped, %s failed\n' "$passed" "$partial" "$skipped" "$failed"
if [ "$failed" -gt 0 ]; then
  exit 1
fi
if [ "$partial" -gt 0 ]; then
  printf 'Some blueprints have skipped checks. They are not reported as full passes.\n'
fi
exit 0
