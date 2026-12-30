#!/bin/sh
# Codex CLI adapter. Uses `codex exec` and `codex exec resume --last`.
set -eu
if [ -z "${EVAL_PROMPT:-}" ]; then
	echo "EVAL_PROMPT is required" >&2
	exit 2
fi
flags="${EVAL_AGENT_FLAGS:-}"
if [ "${EVAL_CONTINUATION:-0}" = "1" ]; then
	# shellcheck disable=SC2086
	exec codex exec resume --last "$EVAL_PROMPT" $flags
fi
# shellcheck disable=SC2086
exec codex exec "$EVAL_PROMPT" $flags
