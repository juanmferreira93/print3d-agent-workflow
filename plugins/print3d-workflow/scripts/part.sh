#!/usr/bin/env bash
# Print the absolute folder of a part, creating it (with source/ and out/).
#   part.sh <slug>          the part's folder under the parts folder
#   part.sh --root          just the parts folder
# A slug is lowercase ascii, digits and dashes; anything else is refused.
#
# The parts folder, first that is set (hooks/lib.sh and scripts/p3d.py use
# this script or the same rule):
#   1. PRINT3D_PARTS_DIR
#   2. parts_dir: in the workshop's config.yaml (one folder for every project)
#   3. $CLAUDE_PROJECT_DIR/parts — set for hooks, NOT for Bash tool commands
#   4. $PWD/parts — with a warning on stderr, since a session that started in
#      a temporary folder would leave the part there
#
# Manual test (expect the warning naming $PWD/parts; then no warning):
#   cd "$(mktemp -d)" && PRINT3D_HOME=/nonexistent bash <plugin>/scripts/part.sh demo
#   PRINT3D_PARTS_DIR=/tmp/p3d/parts bash <plugin>/scripts/part.sh demo
set -eu
config_parts_dir() {
  local cfg="${PRINT3D_HOME:-$HOME/.print3d-workflow}/config.yaml" v
  [ -f "$cfg" ] || return 1
  v="$(sed -n 's/^parts_dir:[[:space:]]*//p' "$cfg" | head -1 | sed 's/[[:space:]]#.*$//; s/[[:space:]]*$//; s/^["'\'']//; s/["'\'']$//')"
  [ -n "$v" ] || return 1
  case "$v" in "~"|"~/"*) v="$HOME${v#\~}" ;; esac
  echo "$v"
}

FALLBACK=0
if [ -n "${PRINT3D_PARTS_DIR:-}" ]; then ROOT="$PRINT3D_PARTS_DIR"
elif ROOT="$(config_parts_dir)"; then :
elif [ -n "${CLAUDE_PROJECT_DIR:-}" ]; then ROOT="$CLAUDE_PROJECT_DIR/parts"
else ROOT="$PWD/parts"; FALLBACK=1
fi

if [ "${1:-}" = "--root" ]; then echo "$ROOT"; exit 0; fi
SLUG="${1:?usage: part.sh <slug>}"
case "$SLUG" in
  *[!a-z0-9-]*|-*|"") echo "[print3d] bad slug '$SLUG': use lowercase letters, digits and dashes" >&2; exit 1 ;;
esac
if [ "$FALLBACK" = 1 ] && [ ! -d "$ROOT/$SLUG" ]; then
  echo "[print3d] creating the part in $ROOT/$SLUG (the current folder: no PRINT3D_PARTS_DIR, no parts_dir in the workshop's config.yaml, no CLAUDE_PROJECT_DIR). If that is not your print project, set one of them and run this again." >&2
fi
mkdir -p "$ROOT/$SLUG/source" "$ROOT/$SLUG/out"
chmod a-w "$ROOT/$SLUG/source"   # only register.sh adds originals (it unlocks it for the copy)
echo "$ROOT/$SLUG"
