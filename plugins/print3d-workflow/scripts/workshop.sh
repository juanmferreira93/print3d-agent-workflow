#!/usr/bin/env bash
# Print the workshop folder (the user's printers, materials, tolerances,
# costs and slicer profiles), creating whatever is missing from the plugin's
# templates. Never overwrites a file the user has: an update of the plugin
# keeps their numbers. What it seeds is listed on stderr.
set -eu
DIR="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${PRINT3D_HOME:-$HOME/.print3d-workflow}"
mkdir -p "$HOME_DIR"
( cd "$DIR/templates/workshop" && find . -type f ) | while read -r rel; do
  dst="$HOME_DIR/${rel#./}"
  if [ ! -e "$dst" ]; then
    mkdir -p "$(dirname "$dst")"
    cp "$DIR/templates/workshop/${rel#./}" "$dst"
    echo "[print3d] seeded ${rel#./}" >&2
  fi
done
echo "$HOME_DIR"
