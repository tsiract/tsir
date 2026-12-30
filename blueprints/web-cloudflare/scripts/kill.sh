#!/bin/sh
# Stop only the development processes started by this project.
# PIDs come from .dev/*.pid. A root PID is only acted on when it belongs to this
# project's tooling (vite, wrangler, workerd, or this directory). Descendants of
# a verified root are collected and stopped until none remain. Wrangler restarts
# workerd while shutting down, so the loop re-collects children before force-stop.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

command_line() {
	ps -p "$1" -o command= 2>/dev/null || true
}

is_ours() {
	case "$(command_line "$1")" in
		*"$ROOT"* | *node_modules/vite* | *node_modules/wrangler* | *workerd*) return 0 ;;
		*) return 1 ;;
	esac
}

# Iterative breadth-first tree walk. Avoid recursive shell functions because
# they overwrite the caller's variables in POSIX sh.
collect_tree() {
	_queue="$1"
	while [ -n "$_queue" ]; do
		_next=""
		for _node in $_queue; do
			printf '%s\n' "$_node"
			for _child in $(pgrep -P "$_node" 2>/dev/null || true); do
				_next="$_next $_child"
			done
		done
		_queue="$_next"
	done
}

PIDS=""
for file in .dev/frontend.pid .dev/worker.pid; do
	[ -f "$file" ] || continue
	pid=$(cat "$file" 2>/dev/null || true)
	if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
		if is_ours "$pid"; then
			for tree_pid in $(collect_tree "$pid"); do
				PIDS="$PIDS $tree_pid"
			done
		else
			echo "skip $file: PID $pid is not a project process" >&2
		fi
	fi
	rm -f "$file"
done

# Ask politely first.
for pid in $PIDS; do
	kill "$pid" 2>/dev/null || true
done
sleep 0.3

# Re-collect descendants of every surviving tracked PID, then force-stop them.
# Repeat because the wrangler CLI can spawn a new workerd child during shutdown.
round=0
while [ "$round" -lt 20 ]; do
	remaining=""
	for pid in $PIDS; do
		if kill -0 "$pid" 2>/dev/null; then
			if is_ours "$pid" || pgrep -P "$pid" >/dev/null 2>&1; then
				for tree_pid in $(collect_tree "$pid"); do
					case " $remaining " in
						*" $tree_pid "*) ;;
						*) remaining="$remaining $tree_pid" ;;
					esac
				done
			fi
		fi
	done
	[ -z "$remaining" ] && break
	for pid in $remaining; do
		kill -9 "$pid" 2>/dev/null || true
	done
	PIDS="$PIDS $remaining"
	round=$((round + 1))
	sleep 0.2
done

exit 0
