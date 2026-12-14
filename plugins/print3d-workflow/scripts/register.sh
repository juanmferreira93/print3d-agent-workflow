#!/usr/bin/env bash
# Copy an original into a part's source/ folder and make the copy read-only.
# The user's own file stays where it was, untouched. The one sanctioned way
# into source/ — hooks/part-guard.sh blocks every other.
#   register.sh <file> <part-dir>      prints the path of the registered copy
# A different file with the same name is kept as name-2.ext, never replaced.
set -eu
SRC="${1:?usage: register.sh <file> <part-dir>}"
PART="${2:?usage: register.sh <file> <part-dir>}"
[ -f "$SRC" ] || { echo "[print3d] no such file: $SRC" >&2; exit 1; }
mkdir -p "$PART/source"
name="$(basename "$SRC")"
dst="$PART/source/$name"
if [ -e "$dst" ]; then
  if cmp -s "$SRC" "$dst"; then echo "$dst"; exit 0; fi
  stem="${name%.*}"; ext="${name##*.}"; n=2
  while [ -e "$PART/source/$stem-$n.$ext" ]; do n=$((n + 1)); done
  dst="$PART/source/$stem-$n.$ext"
fi
cp "$SRC" "$dst"
chmod a-w "$dst"
echo "$dst"
