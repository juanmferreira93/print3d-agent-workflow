#!/usr/bin/env bash
# Copy an original into a part's source/ folder and make it read-only: the
# copy (chmod a-w) and the folder itself, so nothing — a script that writes
# next to its input, a stray `touch` — can add files there either. Write
# permission on the folder is given back only for the copy, here.
# The user's own file stays where it was, untouched. The one sanctioned way
# into source/ — hooks/part-guard.sh blocks every other.
#   register.sh <file> <part-dir>      prints the path of the registered copy
# A different file with the same name is kept as name-2.ext, never replaced.
#
# Manual test (as a normal user; root ignores permissions):
#   p=$(mktemp -d)/a; echo x > /tmp/o.stl; bash scripts/register.sh /tmp/o.stl $p
#   touch $p/source/new; ls -ld $p/source      # Permission denied; dr-xr-xr-x
set -eu
SRC="${1:?usage: register.sh <file> <part-dir>}"
PART="${2:?usage: register.sh <file> <part-dir>}"
[ -f "$SRC" ] || { echo "[print3d] no such file: $SRC" >&2; exit 1; }
DIR="$PART/source"
mkdir -p "$DIR"
name="$(basename "$SRC")"
dst="$DIR/$name"
if [ -e "$dst" ]; then
  if cmp -s "$SRC" "$dst"; then chmod a-w "$DIR"; echo "$dst"; exit 0; fi
  stem="${name%.*}"; ext="${name##*.}"; n=2
  while [ -e "$DIR/$stem-$n.$ext" ]; do n=$((n + 1)); done
  dst="$DIR/$stem-$n.$ext"
fi
chmod u+w "$DIR"
trap 'chmod a-w "$DIR"' EXIT   # read-only again even if the copy fails
cp "$SRC" "$dst"
chmod a-w "$dst"
echo "$dst"
