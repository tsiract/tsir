#!/usr/bin/env bash
set -euo pipefail

echo "Checking skill collection..."

# Main skill must exist.
if [ ! -f "skills/tsir/SKILL.md" ]; then
  echo "Missing skills/tsir/SKILL.md"
  exit 1
fi

# Every skill folder must contain SKILL.md.
missing=0
for dir in skills/tsir/*/; do
  if [ ! -f "$dir/SKILL.md" ]; then
    echo "Missing SKILL.md in $dir"
    missing=1
  fi
done
if [ "$missing" -ne 0 ]; then
  exit 1
fi

# Every Markdown link must point to an existing file.
python3 - <<'PY'
import os, re, sys
root = os.getcwd()
errors = []
for base, _, files in os.walk(root):
    for name in files:
        if not name.endswith(".md"):
            continue
        path = os.path.join(base, name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
            target = match.group(1)
            if target.startswith("http://") or target.startswith("https://") or target.startswith("#"):
                continue
            target = target.split("#")[0]
            if not target:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if not os.path.exists(resolved):
                errors.append(f"{path}: missing link target {target}")
if errors:
    for e in errors:
        print(e)
    sys.exit(1)
PY

echo "All checks passed."
