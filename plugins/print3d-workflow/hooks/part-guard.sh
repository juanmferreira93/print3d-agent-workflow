#!/usr/bin/env bash
# PreToolUse hook (Write|Edit|MultiEdit|NotebookEdit|Bash): two hard rules for
# the parts folder of a print project, silent everywhere else.
#
#  1. parts/<slug>/source/ holds the user's originals and is read-only: no
#     file tool may write there — an existing file or a new one — and no
#     shell command may rm, mv, sed -i, truncate, tee or redirect into it,
#     copy or link into it, or touch, mkdir, chmod, chown or dd there. Every
#     change goes to out/ as a new file; repair.py, build.py and render.py
#     refuse to write into source/, and register.sh leaves the folder itself
#     without write permission.
#  2. Meshes, CAD and G-code are exported by scripts, never typed: the Write
#     tool may not create .stl/.3mf/.obj/.step/.stp/.gcode under parts/.
#
# Only paths under the parts folder count (lib.sh: parts_root), so a `source/`
# folder in an unrelated code project is never affected.
#
# Manual test, from plugins/print3d-workflow (expect 2, 2, 2, 0, 0, 0, 2, 2, 2, 2, 0):
#   export CLAUDE_PROJECT_DIR=/tmp/p3d; P=$CLAUDE_PROJECT_DIR/parts/a
#   printf '{"tool_name":"Edit","tool_input":{"file_path":"%s/source/x.stl"}}' "$P" | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Write","tool_input":{"file_path":"%s/out/x.stl"}}' "$P" | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","tool_input":{"command":"rm parts/a/source/x.stl"}}' | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","tool_input":{"command":"cp parts/a/source/x.stl parts/a/out/"}}' | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Write","tool_input":{"file_path":"%s/model.py"}}' "$P" | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/other/source/main.c"}}' | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","cwd":"%s","tool_input":{"command":"sed -i s/a/b/ source/x.stl"}}' "$P" | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Write","tool_input":{"file_path":"%s/source/nuevo.md"}}' "$P" | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","tool_input":{"command":"touch parts/a/source/nuevo.png"}}' | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","tool_input":{"command":"chmod u+w parts/a/source"}}' | hooks/part-guard.sh; echo $?
#   printf '{"tool_name":"Bash","tool_input":{"command":"mkdir -p parts/a/out && cp parts/a/source/x.stl parts/a/out/"}}' | hooks/part-guard.sh; echo $?
set -u
source "$(dirname "$0")/lib.sh"
PAYLOAD="$(cat)"
TOOL="$(json_field '.tool_name')"
ROOT="$(parts_root)"
REL_ROOT="${ROOT#"${CLAUDE_PROJECT_DIR:-$PWD}"/}"

block() {
  printf '[print3d-workflow] blocked: %s\n' "$1" >&2
  exit 2
}

if [ "$TOOL" = "Bash" ]; then
  CMD="$(json_field '.tool_input.command')"
  CWD="$(json_field '.cwd')"
  case "$CMD" in *source*) ;; *) exit 0 ;; esac
  # Only a command about the parts folder counts: it names it, or runs inside it.
  case "$CMD" in
    *"$ROOT/"*|*"$REL_ROOT/"*) ;;
    *) case "${CWD:-}" in "$ROOT"|"$ROOT"/*) ;; *) exit 0 ;; esac ;;
  esac
  case "$CMD" in *source/*) MENTIONS_FILE=1 ;; *) MENTIONS_FILE=0 ;; esac
  if [ "$MENTIONS_FILE" = 1 ] && printf '%s' "$CMD" | grep -Eq '(^|[;&|[:space:]])(rm|mv|truncate|shred|unlink|tee)[[:space:]]|sed[[:space:]]+(-[a-zA-Z]*i|--in-place)|>[>]?[[:space:]]*[^[:space:]]*source/'; then
    block "this command would change or remove an original in a part's source/ folder. Originals are read-only: write the result to out/ as a new file."
  fi
  # cp/rsync/install/ln whose last argument (the destination) is inside source/
  if printf '%s' "$CMD" | grep -Eq '(^|[;&|[:space:]])(cp|rsync|install|ln)[[:space:]][^;&|]*[[:space:]]([^[:space:];&|]*/)?source(/[^[:space:];&|]*)?[[:space:]]*($|[;&|])'; then
    block "this command copies into a part's source/ folder. Only the skill that registers an original puts files there (scripts/register.sh); outputs go to out/."
  fi
  # creating files or folders there, or giving the folder its write permission back
  if printf '%s' "$CMD" | grep -Eq '(^|[;&|[:space:]])(touch|mkdir|chmod|chown|chgrp|setfacl|chattr)[[:space:]]([^;&|]*[[:space:]/])?source(/|[[:space:];&|]|$)|(^|[[:space:]])of=[^[:space:]]*source/'; then
    block "this command would create or unlock something in a part's source/ folder, which holds the read-only originals. Write new files to out/."
  fi
  exit 0
fi

FILE="$(json_field '.tool_input.file_path')"
[ -z "$FILE" ] && FILE="$(json_field '.tool_input.notebook_path')"
[ -z "$FILE" ] && exit 0
FILE="$(abspath "$FILE")"
case "$FILE" in
  "$ROOT"/*/source/*)
    block "$FILE is an original in a part's source/ folder and is read-only. Write changes to out/ (repair.py, build.py) as a new file." ;;
esac
if [ "$TOOL" = "Write" ]; then
  case "$FILE" in
    "$ROOT"/*.stl|"$ROOT"/*.STL|"$ROOT"/*.3mf|"$ROOT"/*.obj|"$ROOT"/*.step|"$ROOT"/*.stp|"$ROOT"/*.gcode)
      block "meshes, CAD and G-code are exported by scripts, not written by hand: change model.py and run scripts/build.py, or use repair.py / slice.py." ;;
  esac
fi
exit 0
