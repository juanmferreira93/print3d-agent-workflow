#!/usr/bin/env bash
# PostToolUse hook (Edit|Write|MultiEdit): every time a part's model.py is
# written, build it (scripts/build.py --quick: export + checks, no thickness
# ray cast) and feed failures back. A model that throws, is not a closed
# solid, does not fit the printer or misses a dimension in spec.md's Checks
# is reported right away, the way a linter reports a syntax error.
#
# Silent (exit 0) for any other file and when the build is clean or only
# warns. Set PRINT3D_VALIDATE=0 to turn it off.
set -u
[ "${PRINT3D_VALIDATE:-1}" = "0" ] && exit 0
source "$(dirname "$0")/lib.sh"
PAYLOAD="$(cat)"
FILE="$(json_field '.tool_input.file_path')"
[ -z "$FILE" ] && exit 0
FILE="$(abspath "$FILE")"
ROOT="$(parts_root)"
case "$FILE" in
  "$ROOT"/*/model.py) ;;
  *) exit 0 ;;
esac
PART="$(dirname "$FILE")"
case "$(dirname "$PART")" in "$ROOT") ;; *) exit 0 ;; esac

out="$("$SCRIPTS/py" "$SCRIPTS/build.py" "$PART" --quick 2>&1)"
status=$?
case $status in
  0) exit 0 ;;
  1) printf '[print3d-workflow] %s builds, but the checks found errors:\n%s\n' "${FILE#"$ROOT"/}" "$out" >&2 ;;
  3) printf '[print3d-workflow] cannot build %s: %s\n' "${FILE#"$ROOT"/}" "$out" >&2 ;;
  *) printf '[print3d-workflow] %s does not build:\n%s\n' "${FILE#"$ROOT"/}" "$(printf '%s' "$out" | tail -25)" >&2 ;;
esac
exit 2
