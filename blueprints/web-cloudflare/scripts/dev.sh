#!/bin/sh
# Start local development: build once for the Worker static assets, apply local D1
# migrations and seed data, then run the Worker (8787) and Vite (5173).
#
# Wrangler runs under Node (not Bun): Miniflare's local proxy needs Node's undici
# fetch dispatcher. Bun is used for dependencies, tests, and Vite.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p .dev

if ! command -v node >/dev/null 2>&1; then
	echo "error: node is required to run Wrangler dev" >&2
	exit 1
fi

export WRANGLER_SEND_METRICS=false

# Local D1 schema and seed are idempotent (seed uses INSERT OR IGNORE).
node node_modules/wrangler/bin/wrangler.js d1 migrations apply booking-db --local \
	> .dev/migrate.log 2>&1
node node_modules/wrangler/bin/wrangler.js d1 execute booking-db --local --file=db/seed.sql \
	> .dev/seed.log 2>&1 || true

# Build static assets so the Worker can serve them. Vite dev server is used for HMR.
bun node_modules/vite/bin/vite.js build > .dev/build.log 2>&1

node node_modules/wrangler/bin/wrangler.js dev --ip 127.0.0.1 --port 8787 \
	> .dev/worker.log 2>&1 &
echo $! > .dev/worker.pid

bun node_modules/vite/bin/vite.js > .dev/frontend.log 2>&1 &
echo $! > .dev/frontend.pid

wait_for() {
	url=$1
	pid=$2
	name=$3
	attempt=0
	while [ "$attempt" -lt 60 ]; do
		if curl -fsS "$url" > /dev/null 2>&1; then
			return 0
		fi
		if ! kill -0 "$pid" 2>/dev/null; then
			echo "error: $name exited during startup" >&2
			tail -n 30 ".dev/$name.log" >&2 || true
			return 1
		fi
		attempt=$((attempt + 1))
		sleep 1
	done
	echo "error: $name did not become ready at $url" >&2
	tail -n 30 ".dev/$name.log" >&2 || true
	return 1
}

if ! wait_for "http://127.0.0.1:8787/api/health" "$(cat .dev/worker.pid)" worker; then
	sh scripts/kill.sh || true
	exit 1
fi
if ! wait_for "http://127.0.0.1:5173/" "$(cat .dev/frontend.pid)" frontend; then
	sh scripts/kill.sh || true
	exit 1
fi

echo "Worker API:  http://127.0.0.1:8787/api/health"
echo "Frontend:    http://127.0.0.1:5173/"
echo "Seeded staff login: staff@example.test / password123"
echo "Run 'make kill' to stop."
