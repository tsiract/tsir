#!/bin/sh
# Stop only the process started by scripts/dev.sh.
set -eu
if [ -f .dev/dev.pid ]; then
  pid="$(cat .dev/dev.pid)"
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
  fi
  rm -f .dev/dev.pid
fi
