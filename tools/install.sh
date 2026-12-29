#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS="$ROOT/skills/tsir"
REFERENCE="$ROOT/reference"

echo "TSIR skill installer"
echo
echo "Which agentic IDE/tools do you use?"
echo "Examples: claude-code, cursor, windsurf, cline, aider, codex, other"
echo "Enter a comma-separated list:"
read -r TOOLS

install_to() {
  local name="$1"
  local dir="$2"
  if [ -d "$(dirname "$dir")" ]; then
    mkdir -p "$dir"
    cp -R "$SKILLS/." "$dir/"
    cp -R "$REFERENCE" "$dir/"
    echo "Installed TSIR skills to $dir"
  else
    echo "Skipped $name: parent directory not found ($dir)"
    echo "  Copy $SKILLS and $REFERENCE to $dir manually."
  fi
}

IFS=',' read -ra SELECTED <<< "$TOOLS"
for raw in "${SELECTED[@]}"; do
  tool="$(echo "$raw" | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]')"
  case "$tool" in
    claude-code|claude)
      install_to "Claude Code" "$HOME/.claude/skills/tsir"
      ;;
    cursor)
      install_to "Cursor" "$HOME/.cursor/skills/tsir"
      ;;
    windsurf)
      install_to "Windsurf" "$HOME/.windsurf/skills/tsir"
      ;;
    cline)
      install_to "Cline" "$HOME/.cline/skills/tsir"
      ;;
    aider)
      install_to "Aider" "$HOME/.aider/skills/tsir"
      ;;
    codex)
      install_to "Codex" "$HOME/.codex/skills/tsir"
      ;;
    other|"")
      echo "Manual install: copy the contents of $SKILLS and $REFERENCE to your tool's tsir skill directory."
      ;;
    *)
      echo "Unknown tool: $tool"
      echo "Manual install: copy the contents of $SKILLS and $REFERENCE to your tool's tsir skill directory."
      ;;
  esac
done


echo
echo "Done."
