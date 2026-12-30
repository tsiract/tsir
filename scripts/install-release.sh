#!/bin/sh
# Install a specific TSIR release tag into a project using Git.
#
# Usage:
#   sh scripts/install-release.sh --version v1.0.0-rc.1 --target /absolute/path/to/project [--agent claude|agents] [--repo URL]
#
# The script clones the requested tag into a temporary directory, verifies that
# the tag matches the VERSION file, installs TSIR, verifies the installed copy,
# and removes the temporary clone. It replaces only the TSIR-owned skill folder.
set -eu

VERSION_TAG=""
TARGET=""
AGENT=""
REPO_URL="${TSIR_REPO_URL:-https://github.com/tsiract/tsir.git}"

usage() {
    sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --version) VERSION_TAG="${2:-}"; shift 2 ;;
        --target) TARGET="${2:-}"; shift 2 ;;
        --agent) AGENT="${2:-}"; shift 2 ;;
        --repo) REPO_URL="${2:-}"; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "error: unknown argument: $1" >&2; usage >&2; exit 2 ;;
    esac
done

[ -n "$VERSION_TAG" ] || { echo "error: set --version vX.Y.Z" >&2; exit 2; }
case "$VERSION_TAG" in
    v*) ;;
    *) echo "error: version must start with v, for example v1.0.0-rc.1" >&2; exit 2 ;;
esac
[ -n "$TARGET" ] || { echo "error: set --target /absolute/path/to/project" >&2; exit 2; }
case "$TARGET" in
    /*) ;;
    *) echo "error: TARGET must be an absolute path" >&2; exit 2 ;;
esac
[ -d "$TARGET" ] || { echo "error: target directory does not exist: $TARGET" >&2; exit 2; }
if [ -n "$AGENT" ]; then
    case "$AGENT" in claude|agents) ;; *) echo "error: --agent must be claude or agents" >&2; exit 2 ;; esac
fi
command -v git >/dev/null 2>&1 || { echo "error: git is required" >&2; exit 2; }
command -v make >/dev/null 2>&1 || { echo "error: make is required" >&2; exit 2; }

TMP=$(mktemp -d)
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT INT TERM

echo "Fetching TSIR $VERSION_TAG from $REPO_URL"
if ! git clone --quiet --depth 1 --branch "$VERSION_TAG" "$REPO_URL" "$TMP/tsir"; then
    echo "error: could not fetch tag $VERSION_TAG from $REPO_URL" >&2
    echo "Check that the tag exists and that you have read access." >&2
    exit 1
fi

[ -f "$TMP/tsir/VERSION" ] || { echo "error: fetched release has no VERSION file" >&2; exit 1; }
SRC_VERSION=$(tr -d ' \r\n' < "$TMP/tsir/VERSION")
EXPECTED="${VERSION_TAG#v}"
if [ "$SRC_VERSION" != "$EXPECTED" ]; then
    echo "error: tag $VERSION_TAG does not match its VERSION file ($SRC_VERSION)" >&2
    exit 1
fi

if [ -n "$AGENT" ]; then
    make -s -C "$TMP/tsir" install TARGET="$TARGET" AGENT="$AGENT"
    make -s -C "$TMP/tsir" verify-install TARGET="$TARGET" AGENT="$AGENT"
else
    make -s -C "$TMP/tsir" install TARGET="$TARGET"
    make -s -C "$TMP/tsir" verify-install TARGET="$TARGET"
fi
echo "Installed pinned TSIR ${VERSION_TAG} into ${TARGET}"
