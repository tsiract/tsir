#!/bin/sh
# Claude Code adapter. Uses the official `claude -p` CLI.
# The evaluation runner sets EVAL_PROMPT, EVAL_CONTINUATION, and EVAL_AGENT_FLAGS.
set -eu
if [ -z "${EVAL_PROMPT:-}" ]; then
	echo "EVAL_PROMPT is required" >&2
	exit 2
fi
flags="${EVAL_AGENT_FLAGS:-}"
if [ "${EVAL_CONTINUATION:-0}" = "1" ]; then
	# shellcheck disable=SC2086
	exec claude -p --continue "$EVAL_PROMPT" $flags
fi
# shellcheck disable=SC2086
exec claude -p "$EVAL_PROMPT" $flags
