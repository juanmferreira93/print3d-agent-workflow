#!/usr/bin/env bash
# One line per part: which stages have run, and the review verdict.
#   status.sh [slug]
set -u
ROOT="$(bash "$(dirname "$0")/part.sh" --root)"
[ -d "$ROOT" ] || { echo "no parts yet ($ROOT does not exist)"; exit 0; }
for d in "$ROOT"/${1:-*}/; do
  [ -d "$d" ] || continue
  s="$(basename "$d")"
  stages=""
  [ -n "$(ls -A "$d/source" 2>/dev/null)" ] && stages="$stages source"
  [ -f "$d/spec.md" ]        && stages="$stages spec($(sed -n 's/.*status=\([a-z-]*\).*/\1/p' "$d/spec.md" | head -1))"
  [ -f "$d/model.py" ]       && stages="$stages model"
  [ -f "$d/repair-log.md" ]  && stages="$stages repaired"
  [ -f "$d/review.md" ]      && stages="$stages review($(sed -n 's/.*status=\([a-z-]*\).*/\1/p' "$d/review.md" | head -1))"
  [ -f "$d/print-setup.md" ] && stages="$stages setup"
  ls "$d"/out/*.gcode* >/dev/null 2>&1 || ls "$d"/out/slice/*.gcode* >/dev/null 2>&1 && stages="$stages sliced"
  [ -f "$d/quote.md" ]       && stages="$stages quoted"
  [ -f "$d/publish.md" ]     && stages="$stages post($(sed -n 's/.*status=\([a-z-]*\).*/\1/p' "$d/publish.md" | head -1))"
  printf '%-28s%s\n' "$s" "${stages:- (empty)}"
done
