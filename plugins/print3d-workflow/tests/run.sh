#!/usr/bin/env bash
# The plugin's offline tests: no tokens, no network (except setup.sh, which
# must have run once). Prints one line per check and exits 1 if any failed.
#   bash tests/run.sh
# Everything happens in a temporary folder; the user's workshop and parts are
# not touched (PRINT3D_HOME and PRINT3D_PARTS_DIR point there).
set -u
PLUGIN="$(cd "$(dirname "$0")/.." && pwd)"
S="$PLUGIN/scripts"
H="$PLUGIN/hooks"
T="$(mktemp -d)"
trap 'chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"' EXIT
FAIL=0
ok()   { printf '  ok    %s\n' "$1"; }
bad()  { printf '  FAIL  %s\n' "$1"; FAIL=1; }
check() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }  # name, condition
ROOT_USER=0; [ "$(id -u)" = 0 ] && ROOT_USER=1
# Keep using the real venv while PRINT3D_HOME points to a throwaway workshop.
export PRINT3D_VENV="${PRINT3D_VENV:-${PRINT3D_HOME:-$HOME/.print3d-workflow}/venv}"

echo "syntax"
for f in "$S"/*.sh "$H"/*.sh "$PLUGIN"/tests/*.sh; do
  check "bash -n $(basename "$f")" "bash -n '$f'"
done

echo "README agents table matches the frontmatter"
for f in "$PLUGIN"/agents/*.md; do
  n="$(basename "$f" .md)"; m="$(sed -n 's/^model: *//p' "$f")"; e="$(sed -n 's/^effort: *//p' "$f")"
  check "$n: $m, $e" "grep -q '^| \`$n\` | $m | $e |' '$PLUGIN/../../README.md'"
done

echo "check_docs.py (markers, per section, es/en)"
if "$S/py" "$PLUGIN/tests/test_check_docs.py" >"$T/cd.log" 2>&1; then ok "test_check_docs.py"; else bad "test_check_docs.py"; tail -20 "$T/cd.log"; fi

echo "setup.sh (Python discovery)"
mkdir -p "$T/fake" "$T/bin"
printf '#!/bin/sh\necho "Python 3.14.0"; exit 1\n' > "$T/fake/python3"; chmod +x "$T/fake/python3"
py="$(PATH="$T/fake:$PATH" bash "$S/setup.sh" --which-python 2>/dev/null)"
check "python3 is 3.14 → finds another ($py)" "[ -n '$py' ] && '$py' -c 'import sys; assert (3,10) <= sys.version_info[:2] <= (3,13)'"
for t in bash cat dirname; do ln -s "$(command -v $t)" "$T/bin/"; done
PATH="$T/fake:$T/bin" HOME="$T" "$T/bin/bash" "$S/setup.sh" --which-python >/dev/null 2>"$T/setup.err"; code=$?
check "no compatible Python → exit 1" "[ $code = 1 ]"
check "… and the install commands" "grep -q 'mise install python@3.12' '$T/setup.err' && grep -q 'uv python install' '$T/setup.err'"
PRINT3D_PYTHON="$T/fake/python3" bash "$S/setup.sh" --which-python >/dev/null 2>&1
check "PRINT3D_PYTHON out of range → refused" "[ $? = 1 ]"

echo "py (memory limit)"
if [ -x "$PRINT3D_VENV/bin/python" ] && [ "$(uname)" = Linux ]; then
  lim='import resource; print(resource.getrlimit(resource.RLIMIT_AS)[0])'
  printf '%s\n' "$lim" > "$T/slice.py"
  free="$("$PRINT3D_VENV/bin/python" -c "$lim")"
  gb() { echo $(($1 * 1024 * 1024 * 1024)); }
  check "default → 12 GB" "[ \"\$(env -u PRINT3D_MAX_MEM_GB '$S/py' -c '$lim')\" = $(gb 12) ]"
  check "PRINT3D_MAX_MEM_GB=3 → 3 GB" "[ \"\$(PRINT3D_MAX_MEM_GB=3 '$S/py' -c '$lim')\" = $(gb 3) ]"
  check "0 → no limit" "[ \"\$(PRINT3D_MAX_MEM_GB=0 '$S/py' -c '$lim')\" = '$free' ]"
  check "not a number → 12 GB, with a warning" "[ \"\$(PRINT3D_MAX_MEM_GB=12GB '$S/py' -c '$lim' 2>'$T/mem.err')\" = $(gb 12) ] && grep -q PRINT3D_MAX_MEM_GB '$T/mem.err'"
  check "slice.py is exempt" "[ \"\$(PRINT3D_MAX_MEM_GB=3 '$S/py' '$T/slice.py')\" = '$free' ]"
  PRINT3D_MAX_MEM_GB=2 "$S/py" -c 'bytearray(3 * 1024**3)' >/dev/null 2>"$T/mem.err"
  check "asking for more → MemoryError" "grep -q MemoryError '$T/mem.err'"
else
  echo "  skip  needs Linux and the plugin Python"
fi

echo "workshop.sh"
ws="$(PRINT3D_HOME="$T/ws" bash "$S/workshop.sh" 2>/dev/null)"
check "seeds the workshop" "[ '$ws' = '$T/ws' ] && [ -f '$T/ws/config.yaml' ]"
PRINT3D_HOME=/dev/null/ws bash "$S/workshop.sh" >/dev/null 2>"$T/ws.err"; code=$?
check "unwritable folder → exit 4" "[ $code = 4 ]"
check "… explains the sandbox setting" "grep -q 'allowWrite' '$T/ws.err' && grep -q 'setup.sh' '$T/ws.err'"
export PRINT3D_HOME="$T/ws"

echo "part.sh"
mkdir -p "$T/cwd"
p="$(cd "$T/cwd" && env -u CLAUDE_PROJECT_DIR -u PRINT3D_PARTS_DIR bash "$S/part.sh" demo 2>"$T/part.err")"
check "no project dir → ./parts" "[ '$p' = '$T/cwd/parts/demo' ]"
check "… with a warning naming it" "grep -q '$T/cwd/parts/demo' '$T/part.err'"
printf 'parts_dir: "%s/global-parts"  # todas\n' "$T" >> "$T/ws/config.yaml"
p="$(cd "$T/cwd" && env -u PRINT3D_PARTS_DIR CLAUDE_PROJECT_DIR="$T/proj" bash "$S/part.sh" demo 2>"$T/part.err")"
check "config.yaml parts_dir is used" "[ '$p' = '$T/global-parts/demo' ] && [ ! -s '$T/part.err' ]"
check "p3d.parts_dir() agrees" "[ \"\$(env -u PRINT3D_PARTS_DIR '$S/py' -c 'import sys; sys.path.insert(0,\"$S\"); import p3d; print(p3d.parts_dir())')\" = '$T/global-parts' ]"
check "hooks' parts_root agrees" "[ \"\$(env -u PRINT3D_PARTS_DIR bash -c 'source $H/lib.sh; parts_root')\" = '$T/global-parts' ]"
sed -i '/^parts_dir:/d' "$T/ws/config.yaml"
export PRINT3D_PARTS_DIR="$T/proj/parts" CLAUDE_PROJECT_DIR="$T/proj"
P="$(bash "$S/part.sh" pieza)"
check "new part: source/ without write permission" "! ls -ld '$P/source' | cut -c1-10 | grep -q w"

echo "register.sh"
printf 'solid x\nendsolid x\n' > "$T/orig.stl"
r="$(bash "$S/register.sh" "$T/orig.stl" "$P")"
check "copies into source/" "[ '$r' = '$P/source/orig.stl' ] && cmp -s '$T/orig.stl' '$r'"
check "the copy is read-only" "! ls -ld '$r' | cut -c1-10 | grep -q w"
check "source/ stays without write permission" "! ls -ld '$P/source' | cut -c1-10 | grep -q w"
mkdir -p "$T/orig2"; printf 'solid y\nendsolid y\n' > "$T/orig2/orig.stl"
r2="$(bash "$S/register.sh" "$T/orig2/orig.stl" "$P")"
check "a different file with the same name → orig-2.stl" "[ '$r2' = '$P/source/orig-2.stl' ] && ! ls -ld '$P/source' | cut -c1-10 | grep -q w"
if [ $ROOT_USER = 0 ]; then
  check "touch in source/ is refused by the filesystem" "! touch '$P/source/new' 2>/dev/null"
fi

echo "part-guard.sh"
guard() { printf '%s' "$1" | bash "$H/part-guard.sh" 2>/dev/null; echo $?; }
while IFS='|' read -r want json; do
  [ -z "$want" ] && continue
  json="${json//@P@/$P}"
  got="$(guard "$json")"
  check "$want ← $(printf '%s' "$json" | cut -c1-90)" "[ '$got' = '$want' ]"
done <<'CASES'
2|{"tool_name":"Edit","tool_input":{"file_path":"@P@/source/x.stl"}}
2|{"tool_name":"Write","tool_input":{"file_path":"@P@/source/nuevo.md"}}
2|{"tool_name":"Write","tool_input":{"file_path":"@P@/out/x.stl"}}
0|{"tool_name":"Write","tool_input":{"file_path":"@P@/model.py"}}
0|{"tool_name":"Edit","tool_input":{"file_path":"/tmp/other/source/main.c"}}
2|{"tool_name":"Bash","tool_input":{"command":"rm @P@/source/x.stl"}}
2|{"tool_name":"Bash","tool_input":{"command":"touch @P@/source/nuevo.png"}}
2|{"tool_name":"Bash","tool_input":{"command":"mkdir -p @P@/source/renders"}}
2|{"tool_name":"Bash","tool_input":{"command":"chmod u+w @P@/source"}}
2|{"tool_name":"Bash","tool_input":{"command":"ln -s /tmp/x.stl @P@/source/"}}
2|{"tool_name":"Bash","tool_input":{"command":"cp /tmp/x.stl @P@/source/"}}
0|{"tool_name":"Bash","tool_input":{"command":"mkdir -p @P@/out && cp @P@/source/x.stl @P@/out/"}}
0|{"tool_name":"Bash","tool_input":{"command":"ls -l @P@/source"}}
CASES

echo "build.py + render.py (needs setup.sh)"
if "$S/py" -c 'import build123d, trimesh, matplotlib' 2>/dev/null; then
  G="$(bash "$S/part.sh" gauge)"
  cp "$PLUGIN/templates/parts/tolerance-gauge/model.py" "$G/"
  "$S/py" "$S/build.py" "$G" --render >"$T/build.log" 2>&1
  check "tolerance-gauge builds and renders" "ls '$G'/out/renders/*-views.png >/dev/null 2>&1"
  stl="$(ls "$G"/out/*.stl | head -1)"
  chmod u+w "$G/source"; cp "$stl" "$G/source/orig.stl"; chmod a-w "$G/source/orig.stl" "$G/source"  # an original, as register.sh leaves it
  "$S/py" "$S/render.py" "$G/source/orig.stl" >"$T/render.log" 2>&1
  check "rendering an original writes to out/renders/" "[ -f '$G/out/renders/orig-views.png' ]"
  check "… and nothing into source/" "[ \"\$(ls '$G/source')\" = orig.stl ]"
  "$S/py" "$S/render.py" "$G/source/orig.stl" --section z=1 >/dev/null 2>&1
  check "sections too" "ls '$G'/out/renders/orig-section-z1.png >/dev/null 2>&1 && [ \"\$(ls '$G/source')\" = orig.stl ]"
  "$S/py" "$S/render.py" "$G/out/$(basename "$stl")" --out "$G/source/r" >/dev/null 2>&1
  check "--out inside source/ is refused" "[ $? != 0 ] && [ ! -e '$G/source/r' ]"
  cp "$stl" "$T/loose.stl"
  "$S/py" "$S/render.py" "$T/loose.stl" >/dev/null 2>&1
  check "a file outside a part needs --out" "[ $? != 0 ] && [ ! -e '$T/renders' ]"

  echo "check.py: curved walls, layer by layer"
  C="$(bash "$S/part.sh" curves)"
  cat > "$C/model.py" <<'PY'
"""Test shapes for the layer pass."""
import math

from build123d import *

PARAMS = dict(shape="ring", wall=1.6, lean=60)


def build(p):
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    if p["shape"] == "ring":          # curved wall, concentric
        return Cylinder(15, 25, align=up) - Cylinder(15 - p["wall"], 25, align=up)
    if p["shape"] == "eccentric":     # inner circle off-centre: 0.5 mm on one side
        return Cylinder(20, 25, align=up) - Pos(1.5, 0, 0) * Cylinder(18, 25, align=up)
    if p["shape"] == "rounded":       # every edge filleted: three fillets meet at each corner
        return fillet(Box(30, 20, 15, align=up).edges(), 3)
    if p["shape"] == "ball":          # a ball hanging from an arm: its bottom starts in mid-air
        return (Box(10, 10, 30, align=up) + Pos(12, 0, 26) * Box(24, 6, 4, align=up)
                + Pos(20, 0, 22) * Sphere(6))
    if p["shape"] == "bent":          # a bar standing on its end that bends forward at `lean`°
        run = 15 * math.tan(math.radians(p["lean"]))
        with BuildPart() as b:
            with BuildSketch(Plane.XZ):
                Polygon((0, 0), (20, 0), (20, 45), (20 + run, 60), (20 + run, 110), (run, 110), (run, 72),
                        (0, 72 - 15), align=None)
            extrude(amount=20, both=True)
        return b.part
    box = Box(40, 30, 15, align=up)
    if p["shape"] == "bed-fillet":
        return fillet(box.edges().group_by(Axis.Z)[0], 4)
    return chamfer(box.edges().group_by(Axis.Z)[0], 0.6)
PY
  cb() { "$S/py" "$S/build.py" "$C" --set "shape=$1" >"$T/cb-$1.log" 2>&1; echo $?; }
  check "concentric curved wall 1.6 mm → clean" "[ \"\$(cb ring)\" = 0 ] && ! grep -q 'thin-' '$T/cb-ring.log'"
  check "eccentric curved wall → ERROR thin-layer-wall with its height" "[ \"\$(cb eccentric)\" = 1 ] && grep -q 'ERROR thin-layer-wall: wall about 0.5.* at z=0.1–24.9' '$T/cb-eccentric.log'"
  check "… measured in check.json" "'$S/py' -c 'import json,sys; t=json.load(open(\"$C/out/check.json\"))[\"bodies\"][\"curves\"][\"layers\"][\"thin\"]; sys.exit(not (t and t[0][\"width_mm\"] < 0.7))'"
  "$S/py" "$S/build.py" "$C" --set shape=ring --set wall=0.3 >"$T/cb-line.log" 2>&1
  check "a 0.3 mm curved wall → ERROR thin-line" "grep -q 'ERROR thin-line' '$T/cb-line.log'"
  check "every edge rounded → watertight STL" "[ \"\$(cb rounded)\" = 0 ] && ! grep -q not-watertight '$T/cb-rounded.log'"
  check "a ball hanging in mid-air, no supports declared → ERROR island" "[ \"\$(cb ball)\" = 1 ] && grep -q 'ERROR island: a piece starts in mid-air at z=16' '$T/cb-ball.log'"
  check "fillet on the bed edge → bed-edge-overhang" "cb bed-fillet >/dev/null; grep -q bed-edge-overhang '$T/cb-bed-fillet.log'"
  check "45° chamfer on the bed edge → no overhang" "[ \"\$(cb chamfer)\" = 0 ] && ! grep -q overhang '$T/cb-chamfer.log'"
  check "a bar that bends forward 60° standing up → ERROR sloped-overhang (needs undeclared supports)" "[ \"\$(cb bent)\" = 1 ] && grep -q 'ERROR sloped-overhang: a sloped or curved underside leaning out up to 60°.*does not declare' '$T/cb-bent.log'"
  check "… and a side that avoids it" "grep -q 'WARN  orientation: with its [-+]Y side on the bed it would have 0 mm² of overhang' '$T/cb-bent.log'"
  "$S/py" "$S/build.py" "$C" --set shape=bent --set lean=45 >"$T/cb-bent45.log" 2>&1
  check "the same bend at 45° → prints, no error" "[ \$? = 0 ] && ! grep -q 'sloped-overhang' '$T/cb-bent45.log'"
  check "a ring has no better side" "cb ring >/dev/null; ! grep -q orientation '$T/cb-ring.log'"
  printf '<!-- print3d: stage=spec status=approved -->\n## Checks\n```yaml\nbodies: 1\nmin_wall_mm: 0.4\nmax_overhang_mm2: 0\n```\n' > "$C/spec.md"
  check "spec min_wall_mm 0.4 accepts the thin wall" "[ \"\$(cb eccentric)\" = 0 ]"
  check "spec max_overhang_mm2 0 → the island is an ERROR" "cb ball >/dev/null; grep -q 'ERROR island' '$T/cb-ball.log'"
  sed -i.bak 's/max_overhang_mm2: 0/supports: true/' "$C/spec.md"
  check "spec declares supports → WARN, and where they go" "[ \"\$(cb bent)\" = 0 ] && grep -q 'WARN  sloped-overhang' '$T/cb-bent.log' && grep -q 'INFO  supports: supports needed at' '$T/cb-bent.log'"
  check "… listed in check.json" "grep -q '\"kind\": \"sloped-overhang\"' '$C/out/check.json'"
  printf '{"process": {"layer_height": 0.28}}\n' > "$C/print-setup.json"
  cb ring >/dev/null
  check "layer height from print-setup.json" "grep -q '\"step_mm\": 0.28' '$C/out/check.json'"

  echo "photos.py + publish.py (Creality Cloud bundle)"
  "$S/py" "$S/photos.py" "$G" --size 400 --views cover,top >"$T/photos.log" 2>&1
  check "photos: cover first, square" "[ \"\$('$S/py' -c 'from PIL import Image; print(Image.open(\"$G/out/publish/photos/01-cover.png\").size)')\" = '(400, 400)' ] && [ -f '$G/out/publish/photos/02-top.png' ]"
  "$S/py" "$S/photos.py" "$G/source/orig.stl" --out "$G/source/p" >/dev/null 2>&1
  check "photos: --out inside source/ is refused" "[ $? != 0 ] && [ ! -e '$G/source/p' ]"
  mkdir -p "$G/photos" && cp "$G/out/publish/photos/02-top.png" "$G/photos/impresa.png"
  body="$(ls "$G"/out/*.stl | head -1)"; body="out/$(basename "$body")"
  cat > "$G/publish.md" <<MD
<!-- print3d: stage=publish status=draft updated=2026-12-14 -->
# gauge — Creality Cloud

## Title

Galga de tolerancias para impresión 3D

## Category

Tools

## Tags

galga, tolerancias, calibración, pla

## Description

Una galga para medir el juego real de tu impresora.

## Print settings

- Material: PLA

## Instructions

1. Imprimí la placa y las piezas sueltas.

## License

CC BY 4.0

## Source

Original design.

## Images

1. \`out/publish/photos/01-cover.png\` — portada
2. \`out/publish/photos/02-top.png\` — vista superior

## Files

- \`$body\` — para imprimir

## Before publishing

1. Confirmar la licencia. [blocking]
MD
  "$S/py" "$S/check_docs.py" "$G" publish >"$T/cdp.log" 2>&1
  check "check_docs publish passes" "[ $? = 0 ]"
  bundle="$("$S/py" "$S/publish.py" "$G" 2>"$T/pub.err")"
  check "publish.py writes the bundle" "[ '$bundle' = '$G/out/publish/creality-cloud' ] && [ -f '$bundle/upload.json' ]"
  check "… cover, then the real photo, then renders" "[ \"\$(ls '$bundle/images' | tr '\\n' ' ')\" = '01-cover.png 02-impresa.png 03-top.png ' ]"
  check "… files and texts" "[ -f '$bundle/files/$(basename "$body")' ] && grep -q Galga '$bundle/title.txt' && [ \"\$(wc -l < '$bundle/tags.txt')\" = 4 ]"
  check "… pending decision reported" "grep -q 'licencia' '$T/pub.err' && grep -q 'Confirmar la licencia' '$bundle/upload.json'"
  sed -i 's/^## Tags$/## Etiquetas/' "$G/publish.md"
  "$S/py" "$S/publish.py" "$G" >/dev/null 2>&1
  check "an incomplete publish.md builds no bundle" "[ $? != 0 ]"
  sed -i 's/^## Etiquetas$/## Tags/' "$G/publish.md"

  echo "postfx.py + Blender covers in publish (no Blender needed)"
  C="$G/out/publish/cover"
  "$S/py" "$S/postfx.py" "$G/out/publish/photos/01-cover.png" "$C/web-cover.jpg" >/dev/null 2>&1
  "$S/py" "$S/postfx.py" "$G/out/publish/photos/01-cover.png" "$T/again.jpg" >/dev/null 2>&1
  check "postfx: a JPG, deterministic" "[ -f '$C/web-cover.jpg' ] && cmp -s '$C/web-cover.jpg' '$T/again.jpg'"
  "$S/py" "$S/postfx.py" "$G/out/publish/photos/02-top.png" "$C/app-cover.jpg" >/dev/null 2>&1
  "$S/py" "$S/postfx.py" "$C/web-cover.jpg" "$G/source/x.jpg" >/dev/null 2>&1
  check "postfx: refuses source/" "[ $? != 0 ] && [ ! -e '$G/source/x.jpg' ]"
  "$S/py" "$S/check_docs.py" "$G" publish >"$T/cdc.log" 2>&1
  check "covers exist but are not listed first → fails" "grep -q 'must start with' '$T/cdc.log'"
  "$S/py" - "$G/publish.md" <<'PY'
import sys; from pathlib import Path
p = Path(sys.argv[1]); s = p.read_text()
s = s.replace("## Images\n\n", "## Images\n\n1. `out/publish/cover/web-cover.jpg` — Render — on the wall\n"
              "2. `out/publish/cover/app-cover.jpg` — foto de la pieza\n")
p.write_text(s)
PY
  "$S/py" "$S/check_docs.py" "$G" publish >"$T/cdc.log" 2>&1
  check "a cover not captioned as a render → fails" "grep -q 'app-cover.jpg.*must say it is a render' '$T/cdc.log' && ! grep -q 'web-cover.jpg.*must say' '$T/cdc.log'"
  sed -i 's/— foto de la pieza/— render, app cover/' "$G/publish.md"
  "$S/py" "$S/check_docs.py" "$G" publish >"$T/cdc.log" 2>&1
  check "covers first, captioned as renders → passes" "[ $? = 0 ]"
  bundle="$("$S/py" "$S/publish.py" "$G" 2>/dev/null)"
  check "publish.py: covers first, then the real photo" "[ \"\$(ls '$bundle/images' | tr '\\n' ' ')\" = '01-web-cover.jpg 02-app-cover.jpg 03-impresa.png 04-cover.png 05-top.png ' ]"
  check "… web_cover and app_cover in upload.json" "'$S/py' -c 'import json,sys; d=json.load(open(\"$bundle/upload.json\")); sys.exit(0 if d[\"web_cover\"].endswith(\"01-web-cover.jpg\") and d[\"app_cover\"].endswith(\"02-app-cover.jpg\") and d[\"images\"][0][\"role\"] == \"web_cover\" else 1)'"
else
  echo "  skip  no plugin Python: run scripts/setup.sh once"
fi

echo "blender-check.sh"
PATH="$T/bin" "$T/bin/bash" "$S/blender-check.sh" >/dev/null 2>&1
check "no blender on the PATH → exit 1" "[ $? = 1 ]"
mkdir -p "$T/bl/5.3/scripts/addons_core/cycles/lib"
printf '#!/bin/sh\necho "Blender 5.3.1"\n' > "$T/bl/blender"; chmod +x "$T/bl/blender"
PATH="$T/bl:$PATH" bash "$S/blender-check.sh" >"$T/bc.out" 2>"$T/bc.err"
check "a build without GPU kernels → CPU warning" "[ $? = 0 ] && grep -q 'CPU only' '$T/bc.err' && grep -q 'excludedCommands' '$T/bc.err'"
touch "$T/bl/5.3/scripts/addons_core/cycles/lib/kernel_sm_86.cubin.zst"
PATH="$T/bl:$PATH" bash "$S/blender-check.sh" >"$T/bc.out" 2>/dev/null
check "official build → GPU kernels found" "grep -q 'GPU kernels: yes' '$T/bc.out'"

echo "render_photo.py (needs a real blender)"
if command -v blender >/dev/null 2>&1 && [ -n "${G:-}" ]; then
  blender -b -P "$S/render_photo.py" -- "$stl" "$T/cover.png" 160 120 8 --setting wall >"$T/blender.log" 2>&1
  check "renders a cover" "[ -f '$T/cover.png' ] && grep -q 'render_photo: Blender' '$T/blender.log'"
else
  echo "  skip  no blender on the PATH"
fi

echo
if [ $FAIL = 0 ]; then echo "all passed"; else echo "FAILED"; fi
exit $FAIL
