#!/bin/sh
# Start local development: build once so the API can serve static files, apply
# migrations and seed data (idempotent), then run the Rust API (8080) and Vite (5173).
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p .dev

if [ ! -d frontend/node_modules ]; then
	(cd frontend && bun install) > .dev/install.log 2>&1
fi

# Build frontend and backend before starting background processes.
(cd frontend && bun run build) > .dev/build-frontend.log 2>&1
(cd backend && cargo build --quiet) > .dev/build-backend.log 2>&1

DATABASE_PATH="${DATABASE_PATH:-$ROOT/backend/data/booking.sqlite}"
export DATABASE_PATH
(cd backend && cargo run --quiet --bin seed) > .dev/seed.log 2>&1

HOST=127.0.0.1 PORT=8080 STATIC_DIR="$ROOT/frontend/dist" \
	"$ROOT/backend/target/debug/booking-api" > .dev/backend.log 2>&1 &
echo $! > .dev/backend.pid

(cd frontend && bun node_modules/vite/bin/vite.js) > .dev/frontend.log 2>&1 &
echo $! > .dev/frontend.pid

wait_for() {
	url=$1
	pid=$2
	name=$3
	attempt=0
	while [ "$attempt" -lt 120 ]; do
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

if ! wait_for "http://127.0.0.1:8080/api/health" "$(cat .dev/backend.pid)" backend; then
	sh scripts/kill.sh || true
	exit 1
fi
if ! wait_for "http://127.0.0.1:5173/" "$(cat .dev/frontend.pid)" frontend; then
	sh scripts/kill.sh || true
	exit 1
fi

echo "Rust API:    http://127.0.0.1:8080/api/health"
echo "Frontend:    http://127.0.0.1:5173/"
echo "Seeded staff login: staff@example.test / password123"
echo "Run 'make kill' to stop."
