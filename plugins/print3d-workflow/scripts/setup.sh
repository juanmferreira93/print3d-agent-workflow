#!/usr/bin/env bash
# One-time setup: the plugin's virtualenv and the workshop folder.
#   setup.sh            build123d, trimesh, manifold3d, matplotlib, …
#   setup.sh --full     also pymeshlab (stronger mesh repair, ~100 MB)
# PRINT3D_PYTHON picks the interpreter (build123d supports Python 3.10–3.13).
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="${PRINT3D_HOME:-$HOME/.print3d-workflow}"
VENV="${PRINT3D_VENV:-$HOME_DIR/venv}"
PY="${PRINT3D_PYTHON:-python3}"

"$PY" -c 'import sys; v=sys.version_info; sys.exit(0 if (3,10) <= v[:2] <= (3,13) else 1)' || {
  echo "[print3d] $("$PY" --version 2>&1) is outside 3.10–3.13, which build123d needs. Set PRINT3D_PYTHON=python3.12 (for example)." >&2
  exit 1
}
mkdir -p "$HOME_DIR"
[ -x "$VENV/bin/python" ] || "$PY" -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r "$DIR/requirements.txt"
if [ "${1:-}" = "--full" ]; then
  "$VENV/bin/pip" install -q pymeshlab
fi
"$VENV/bin/python" -c 'import build123d, trimesh, manifold3d, matplotlib; print("[print3d] python ok:", build123d.__version__, trimesh.__version__)'
bash "$DIR/workshop.sh" >/dev/null
echo "[print3d] workshop: $HOME_DIR — fill in costs.yaml and export your slicer profiles into profiles/ (see profiles/README.md)"
