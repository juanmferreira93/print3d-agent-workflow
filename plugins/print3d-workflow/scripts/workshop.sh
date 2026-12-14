#!/usr/bin/env bash
# Print the workshop folder (the user's printers, materials, tolerances,
# costs and slicer profiles), creating whatever is missing from the plugin's
# templates. Never overwrites a file the user has: an update of the plugin
# keeps their numbers. What it seeds is listed on stderr.
#
# Exit 4, with what to do on stderr, when the folder cannot be written —
# usually Claude Code's Bash sandbox, which lets commands write only in the
# project and a temporary folder, not in ~/.print3d-workflow.
#
# Manual test (expect the folder; then the explanation and 4):
#   PRINT3D_HOME=$(mktemp -d)/ws bash scripts/workshop.sh
#   PRINT3D_HOME=/dev/null/ws bash scripts/workshop.sh; echo $?
set -eu
DIR="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${PRINT3D_HOME:-$HOME/.print3d-workflow}"

cannot_write() {  # $1: the system's error
  cat >&2 <<MSG
[print3d] cannot write the workshop folder $HOME_DIR: ${1:-not writable}
If Claude Code's Bash sandbox is on, it allows writes only in the project and a
temporary folder. Either:
  - allow the folder once, in ~/.claude/settings.json:
      { "sandbox": { "filesystem": { "allowWrite": ["$HOME_DIR"] } } }
    (on Linux, create it first: mkdir -p "$HOME_DIR"), or
  - run the setup once outside the sandbox, in a terminal:
      bash "$DIR/scripts/setup.sh"
    after that the plugin only reads the folder, or
  - keep the workshop inside the project, in ~/.claude/settings.json or the
    project's .claude/settings.json:
      { "env": { "PRINT3D_HOME": "<project>/.print3d" } }
MSG
  exit 4
}

if [ ! -d "$HOME_DIR" ]; then
  err="$(mkdir -p "$HOME_DIR" 2>&1)" || cannot_write "$err"
fi
while read -r rel; do
  dst="$HOME_DIR/${rel#./}"
  [ -e "$dst" ] && continue
  err="$( { mkdir -p "$(dirname "$dst")" && cp "$DIR/templates/workshop/${rel#./}" "$dst"; } 2>&1)" \
    || cannot_write "$err"
  echo "[print3d] seeded ${rel#./}" >&2
done < <(cd "$DIR/templates/workshop" && find . -type f)
echo "$HOME_DIR"
