#!/usr/bin/env bash
# One-time setup: the plugin's virtualenv and the workshop folder.
#   setup.sh                 build123d, trimesh, manifold3d, matplotlib, …
#   setup.sh --full          also pymeshlab (stronger mesh repair, ~100 MB)
#   setup.sh --which-python  print the interpreter it would use, and stop
#
# build123d supports Python 3.10–3.13. PRINT3D_PYTHON picks the interpreter;
# otherwise the first in range of: python3, python3.13 … python3.10 on the
# PATH, then a Python installed by mise, uv or pyenv. If none fits, it says
# how to install one instead of failing silently.
#
# Writes to ~/.print3d-workflow (PRINT3D_HOME): Claude Code's Bash sandbox
# does not allow that by default — see workshop.sh.
#
# Manual test (expect: a 3.10–3.13 path, then the install hint and exit 1):
#   d=$(mktemp -d); printf '#!/bin/sh\necho "Python 3.14.0"; exit 1\n' > $d/python3; chmod +x $d/python3
#   PATH=$d:$PATH bash scripts/setup.sh --which-python
#   mkdir $d/bin; for t in bash cat dirname; do ln -s "$(command -v $t)" $d/bin/; done
#   PATH=$d:$d/bin HOME=$d $d/bin/bash scripts/setup.sh --which-python; echo $?
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="${PRINT3D_HOME:-$HOME/.print3d-workflow}"
VENV="${PRINT3D_VENV:-$HOME_DIR/venv}"
VERSIONS="3.13 3.12 3.11 3.10"

in_range() {  # $1: an interpreter path or name
  "$1" -c 'import sys; v=sys.version_info; sys.exit(0 if (3,10) <= v[:2] <= (3,13) else 1)' >/dev/null 2>&1
}

find_python() {
  local c v d
  if [ -n "${PRINT3D_PYTHON:-}" ]; then  # the user's choice: use it or say why not
    if in_range "$PRINT3D_PYTHON"; then echo "$PRINT3D_PYTHON"; return 0; fi
    v="$("$PRINT3D_PYTHON" --version 2>&1)" 2>/dev/null || v=""
    echo "[print3d] PRINT3D_PYTHON=$PRINT3D_PYTHON is ${v:-not runnable}: outside 3.10–3.13." >&2
    return 1
  fi
  for c in python3 $(for v in $VERSIONS; do printf 'python%s ' "$v"; done); do
    if command -v "$c" >/dev/null 2>&1 && in_range "$c"; then command -v "$c"; return 0; fi
  done
  if command -v mise >/dev/null 2>&1; then
    for v in $VERSIONS; do
      d="$(mise where "python@$v" 2>/dev/null)" || continue
      [ -x "$d/bin/python3" ] && in_range "$d/bin/python3" && { echo "$d/bin/python3"; return 0; }
    done
  fi
  if command -v uv >/dev/null 2>&1; then
    for v in $VERSIONS; do
      c="$(uv python find --no-project "$v" 2>/dev/null)" || continue
      [ -n "$c" ] && in_range "$c" && { echo "$c"; return 0; }
    done
  fi
  if command -v pyenv >/dev/null 2>&1; then
    d="$(pyenv root 2>/dev/null)"
    for v in $VERSIONS; do
      for c in "$d"/versions/"$v"*/bin/python3; do
        [ -x "$c" ] && in_range "$c" && { echo "$c"; return 0; }
      done
    done
  fi
  return 1
}

PY="$(find_python)" || {
  [ -n "${PRINT3D_PYTHON:-}" ] && { echo "[print3d] unset PRINT3D_PYTHON to let setup.sh look for one, or point it to a 3.10–3.13 interpreter." >&2; exit 1; }
  have="$(python3 --version 2>&1)" || true
  cat >&2 <<MSG
[print3d] no Python 3.10–3.13 found (python3 is: ${have:-missing}). build123d needs one of those.
Install one with any of these, then run this script again — it finds them by itself:
  mise install python@3.12
  uv python install 3.12
  pyenv install 3.12
  brew install python@3.12                      # macOS
  sudo apt install python3.12 python3.12-venv   # Debian/Ubuntu
Or point to an interpreter you already have:
  PRINT3D_PYTHON=/path/to/python3.12 bash "$DIR/setup.sh"
MSG
  exit 1
}
if [ "${1:-}" = "--which-python" ]; then echo "$PY"; exit 0; fi
echo "[print3d] using $PY ($("$PY" --version 2>&1))" >&2

# The workshop first: it explains what to do when the sandbox blocks ~/.
bash "$DIR/workshop.sh" >/dev/null || exit $?
if [ ! -x "$VENV/bin/python" ]; then
  "$PY" -m venv "$VENV" || {
    echo "[print3d] '$PY -m venv' failed. On Debian/Ubuntu install the venv module: sudo apt install python3.X-venv (X = $("$PY" -c 'import sys; print(sys.version_info[1])'))." >&2
    exit 1
  }
fi
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r "$DIR/requirements.txt"
if [ "${1:-}" = "--full" ]; then
  "$VENV/bin/pip" install -q pymeshlab
fi
"$VENV/bin/python" -c 'import build123d, trimesh, manifold3d, matplotlib; print("[print3d] python ok:", build123d.__version__, trimesh.__version__)'
echo "[print3d] workshop: $HOME_DIR — fill in costs.yaml and export your slicer profiles into profiles/ (see profiles/README.md)"
# Optional: Blender for /publish's photorealistic cover. Only reports.
bash "$DIR/blender-check.sh" || true
