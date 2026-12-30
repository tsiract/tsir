#!/bin/sh
# Start the Tauri development app and record only this project's process.
set -eu
mkdir -p .dev
bun run tauri dev > .dev/dev.log 2>&1 &
printf '%s\n' "$!" > .dev/dev.pid
printf 'Started desktop sample (pid %s). Log: .dev/dev.log\n' "$(cat .dev/dev.pid)"
