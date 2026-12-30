#!/bin/sh
# Deterministic Makefile installer tests.
set -eu

REPO=$(cd "$(dirname "$0")/../../.." && pwd -P)
TMP=$(mktemp -d)
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT
PASS=0
FAIL=0

pass() { PASS=$((PASS + 1)); echo "PASS  $1"; }
fail() { FAIL=$((FAIL + 1)); echo "FAIL  $1"; }
expect_fail() {
    label=$1; shift
    if "$@" >/dev/null 2>&1; then fail "$label (unexpected success)"; else pass "$label"; fi
}

FAKEBIN="$TMP/bin"
mkdir -p "$FAKEBIN"
printf '#!/bin/sh\nexit 0\n' > "$FAKEBIN/claude"
chmod +x "$FAKEBIN/claude"

P1="$TMP/p1"; mkdir -p "$P1/.claude/skills/other"
printf 'keep me\n' > "$P1/.claude/skills/other/SKILL.md"
P2="$TMP/p2"; mkdir -p "$P2"
P3="$TMP/p3"; mkdir -p "$P3"
P4="$TMP/p4"; mkdir -p "$P4"

# 1. Auto-detect claude.
PATH="$FAKEBIN:$PATH" make -s -C "$REPO" install TARGET="$P1" >/dev/null
if [ -f "$P1/.claude/skills/tsir/SKILL.md" ] && \
   [ -f "$P1/.claude/skills/tsir/product-discovery/SKILL.md" ] && \
   [ -f "$P1/.claude/skills/tsir/reference/principles.md" ] && \
   [ ! -e "$P1/.agents" ] && \
   [ "$(cat "$P1/.claude/skills/other/SKILL.md")" = "keep me" ]; then
    pass "auto-detect claude installs to .claude and keeps other skills"
else
    fail "auto-detect claude install"
fi
src_count=$(find "$REPO/skills/tsir" -name SKILL.md | wc -l | tr -d ' ')
dst_count=$(find "$P1/.claude/skills/tsir" -name SKILL.md | wc -l | tr -d ' ')
if [ "$src_count" = "$dst_count" ]; then pass "installed skill file count matches source ($src_count)"; else fail "skill count $src_count vs $dst_count"; fi

# 2. Fallback to agents when claude is not on PATH.
CLEANPATH="/usr/bin:/bin:/usr/sbin:/sbin"
if PATH="$CLEANPATH" command -v claude >/dev/null 2>&1; then
    echo "SKIP  claude exists in clean PATH; fallback test skipped"
else
    PATH="$CLEANPATH" make -s -C "$REPO" install TARGET="$P2" >/dev/null
    if [ -f "$P2/.agents/skills/tsir/SKILL.md" ] && [ ! -e "$P2/.claude" ]; then
        pass "fallback installs to .agents when claude is absent"
    else
        fail "agents fallback install"
    fi
fi

# 3. Explicit overrides.
PATH="$FAKEBIN:$PATH" make -s -C "$REPO" install TARGET="$P3" AGENT=agents >/dev/null
if [ -f "$P3/.agents/skills/tsir/SKILL.md" ] && [ ! -e "$P3/.claude" ]; then
    pass "AGENT=agents override wins over detected claude"
else
    fail "AGENT=agents override"
fi
make -s -C "$REPO" install TARGET="$P4" AGENT=claude >/dev/null
if [ -f "$P4/.claude/skills/tsir/SKILL.md" ]; then
    pass "AGENT=claude override installs to .claude"
else
    fail "AGENT=claude override"
fi

# 4. Idempotent update replaces only tsir and preserves unrelated skills.
printf 'stale\n' > "$P1/.claude/skills/tsir/stale.txt"
printf 'local edit\n' > "$P1/.claude/skills/tsir/SKILL.md"
PATH="$FAKEBIN:$PATH" make -s -C "$REPO" install TARGET="$P1" >/dev/null
if [ ! -e "$P1/.claude/skills/tsir/stale.txt" ] && \
   cmp -s "$P1/.claude/skills/tsir/SKILL.md" "$REPO/skills/tsir/SKILL.md" && \
   [ "$(cat "$P1/.claude/skills/other/SKILL.md")" = "keep me" ]; then
    pass "repeated install updates tsir cleanly and keeps other skills"
else
    fail "repeated install update"
fi

# 5. Uninstall removes only tsir.
make -s -C "$REPO" uninstall TARGET="$P1" AGENT=claude >/dev/null
if [ ! -e "$P1/.claude/skills/tsir" ] && [ -f "$P1/.claude/skills/other/SKILL.md" ]; then
    pass "uninstall removes only tsir"
else
    fail "uninstall"
fi

# 6. Invalid targets are rejected.
expect_fail "reject missing TARGET" make -s -C "$REPO" install
expect_fail "reject non-existent target directory" make -s -C "$REPO" install TARGET="$TMP/nope"
expect_fail "reject relative TARGET" make -s -C "$REPO" install TARGET="relative/path"
expect_fail "reject install into TSIR repo root" make -s -C "$REPO" install TARGET="$REPO"
expect_fail "reject install into TSIR source directory" make -s -C "$REPO" install TARGET="$REPO/skills/tsir"
expect_fail "reject install into nested source directory" make -s -C "$REPO" install TARGET="$REPO/skills/tsir/sub"
expect_fail "reject unknown AGENT" make -s -C "$REPO" install TARGET="$P2" AGENT=unknown

# 7. The TSIR repo source was not polluted.
if [ ! -e "$REPO/.claude" ] && [ ! -e "$REPO/.agents" ]; then
    pass "source repository is not polluted"
else
    fail "source repository polluted"
fi

echo ""
echo "$PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
