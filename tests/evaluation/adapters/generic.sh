#!/bin/sh
# Generic agent adapter. Set TSIR_EVAL_AGENT_CMD to any command that reads the
# prompt from stdin (or from EVAL_PROMPT) and writes the response to stdout.
# Multi-turn continuation is requested with EVAL_CONTINUATION=1 and prior turns
# are available in EVAL_HISTORY_FILE. The command is responsible for its own
# session or context handling. TSIR_EVAL_AGENT_CMD is executed with sh -c.
set -eu
if [ -z "${TSIR_EVAL_AGENT_CMD:-}" ]; then
	echo "TSIR_EVAL_AGENT_CMD is not set; generic adapter unavailable" >&2
	exit 2
fi
if [ -z "${EVAL_PROMPT:-}" ]; then
	echo "EVAL_PROMPT is required" >&2
	exit 2
fi
printf '%s' "$EVAL_PROMPT" | sh -c "$TSIR_EVAL_AGENT_CMD"
