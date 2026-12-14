#!/usr/bin/env bash
# Shared helpers for print3d-workflow hooks. Sourced, not executed.

# Extract a field from the hook's JSON payload (already read into $PAYLOAD).
json_field() {
  local key="$1"
  if command -v jq >/dev/null 2>&1; then
    printf '%s' "$PAYLOAD" | jq -r "$key // empty"
  elif command -v python3 >/dev/null 2>&1; then
    printf '%s' "$PAYLOAD" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for part in '$key'.strip('.').split('.'):
    d=d.get(part) if isinstance(d,dict) else None
    if d is None: break
print(d if d is not None else '')"
  fi
}

# The project's parts folder; same rule as scripts/part.sh and scripts/p3d.py.
parts_root() {
  echo "${PRINT3D_PARTS_DIR:-${CLAUDE_PROJECT_DIR:-$PWD}/parts}"
}

# Absolute path, without requiring it to exist.
abspath() {
  case "$1" in
    /*) echo "$1" ;;
    *)  echo "${CLAUDE_PROJECT_DIR:-$PWD}/$1" ;;
  esac
}

SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../scripts" && pwd)"
