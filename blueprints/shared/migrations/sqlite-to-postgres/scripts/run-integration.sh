#!/bin/sh
# Start a temporary local PostgreSQL cluster, run the migration tests against it,
# then stop and delete the cluster. No existing database is touched.
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$here"

if ! command -v initdb >/dev/null 2>&1 || ! command -v pg_ctl >/dev/null 2>&1 || ! command -v createdb >/dev/null 2>&1; then
  echo "SKIP  sqlite-to-postgres integration tests: PostgreSQL server binaries not found"
  exec bun test
fi

export LC_ALL=C
export LANG=C
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()' 2>/dev/null || echo 55433)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/tsir-pg-test.XXXXXX")

cleanup() {
  pg_ctl -D "$tmp/data" -m immediate stop >/dev/null 2>&1 || true
  rm -rf "$tmp"
}
trap cleanup EXIT HUP INT TERM

initdb -D "$tmp/data" -A trust -U postgres --no-locale -E UTF8 >/dev/null
pg_ctl -D "$tmp/data" -o "-p $port -k $tmp -h 127.0.0.1" -l "$tmp/postgres.log" start >/dev/null

ready=0
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  if pg_isready -h 127.0.0.1 -p "$port" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 0.25
done
if [ "$ready" -ne 1 ]; then
  echo "error: temporary PostgreSQL did not start" >&2
  cat "$tmp/postgres.log" >&2 || true
  exit 1
fi

createdb -h 127.0.0.1 -p "$port" -U postgres tsir_test
TEST_POSTGRES_URL="postgres://postgres@127.0.0.1:$port/tsir_test" bun test
