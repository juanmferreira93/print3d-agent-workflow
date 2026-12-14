#!/usr/bin/env bash
# Stop hook: before a turn ends, every part whose model.py changed since its
# last render is rebuilt with the full checks and rendered (out/renders/).
# A model that does not build, or that has check ERRORs, is fed back once —
# `stop_hook_active` lets the next stop through, so a known problem the reply
# already explains does not loop.
#
# Silent when no part changed or the project has no parts folder.
# PRINT3D_RENDER_ON_STOP=0 turns it off.
set -u
[ "${PRINT3D_RENDER_ON_STOP:-1}" = "0" ] && exit 0
source "$(dirname "$0")/lib.sh"
PAYLOAD="$(cat)"
[ "$(json_field '.stop_hook_active')" = "true" ] && exit 0
ROOT="$(parts_root)"
[ -d "$ROOT" ] || exit 0

report=""
for model in "$ROOT"/*/model.py; do
  [ -f "$model" ] || continue
  part="$(dirname "$model")"
  slug="$(basename "$part")"
  views="$part/out/renders/$slug-views.png"
  multi="$(ls "$part"/out/renders/"$slug"-*-views.png 2>/dev/null | head -1)"
  [ -n "$multi" ] && [ ! -f "$views" ] && views="$multi"
  if [ -f "$views" ] && [ ! "$model" -nt "$views" ]; then
    continue
  fi
  out="$("$SCRIPTS/py" "$SCRIPTS/build.py" "$part" --render 2>&1)"
  case $? in
    0) ;;
    1) report="$report\n$slug: checks found errors (renders updated):\n$(printf '%s' "$out" | grep -E 'ERROR|render:')" ;;
    3) exit 0 ;;  # no Python yet; validate-model.sh already said how to set it up
    *) report="$report\n$slug: model.py does not build:\n$(printf '%s' "$out" | tail -15)" ;;
  esac
done
[ -z "$report" ] && exit 0
printf '[print3d-workflow] before you finish:%b\nFix these, or say in your reply why they stay.\n' "$report" >&2
exit 2
