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

# The project's parts folder: scripts/part.sh decides (env, config.yaml's
# parts_dir, project dir); scripts/p3d.py follows the same rule.
parts_root() {
  bash "$SCRIPTS/part.sh" --root
}

# Absolute path, without requiring it to exist.
abspath() {
  case "$1" in
    /*) echo "$1" ;;
    *)  echo "${CLAUDE_PROJECT_DIR:-$PWD}/$1" ;;
  esac
}

SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../scripts" && pwd)"
