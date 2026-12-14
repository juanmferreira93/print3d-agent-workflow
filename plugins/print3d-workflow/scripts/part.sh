#!/usr/bin/env bash
# Print the absolute folder of a part, creating it (with source/ and out/).
#   part.sh <slug>          parts/<slug>/ under the project (PRINT3D_PARTS_DIR overrides)
#   part.sh --root          just the parts folder
# A slug is lowercase ascii, digits and dashes; anything else is refused.
set -eu
ROOT="${PRINT3D_PARTS_DIR:-${CLAUDE_PROJECT_DIR:-$PWD}/parts}"
if [ "${1:-}" = "--root" ]; then echo "$ROOT"; exit 0; fi
SLUG="${1:?usage: part.sh <slug>}"
case "$SLUG" in
  *[!a-z0-9-]*|-*|"") echo "[print3d] bad slug '$SLUG': use lowercase letters, digits and dashes" >&2; exit 1 ;;
esac
mkdir -p "$ROOT/$SLUG/source" "$ROOT/$SLUG/out"
echo "$ROOT/$SLUG"
