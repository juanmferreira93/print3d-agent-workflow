#!/usr/bin/env bash
# Is there a Blender for the photorealistic cover (render_photo.py), and can
# it use the GPU? Prints what it found; exit 0 with a usable `blender` on the
# PATH, 1 without one. Never installs anything.
#
# /publish runs Blender as a bare `blender …` command, alone (no pipe, no &&),
# because Claude Code's sandbox hides /dev/nvidia* and the settings that let
# it out match the command's first word:
#   ~/.claude/settings.json:
#     { "sandbox": { "excludedCommands": ["blender *"] },
#       "permissions": { "allow": ["Bash(blender *)"] } }
#
# Manual test (expect "no blender" and 1; then the fake's version and 0):
#   PATH=/usr/bin:/bin bash scripts/blender-check.sh; echo $?
#   d=$(mktemp -d); printf '#!/bin/sh\necho "Blender 5.3.1"\n' > $d/blender; chmod +x $d/blender
#   PATH=$d:$PATH bash scripts/blender-check.sh; echo $?
set -u
SANDBOX_HINT='If Claude Code'"'"'s sandbox is on, Blender cannot see the GPU inside it. Add to ~/.claude/settings.json:
  { "sandbox": { "excludedCommands": ["blender *"] },
    "permissions": { "allow": ["Bash(blender *)"] } }
("permissions" at the top level, not inside "sandbox").'

if ! command -v blender >/dev/null 2>&1; then
  for b in /snap/bin/blender /Applications/Blender.app/Contents/MacOS/Blender /opt/blender/blender; do
    if [ -x "$b" ]; then
      echo "[print3d] Blender is at $b but \`blender\` is not on the PATH: add its folder to the PATH (the cover is rendered with a bare \`blender\` command)." >&2
      exit 1
    fi
  done
  cat >&2 <<'MSG'
[print3d] no blender: /publish uses the studio renders (photos.py) as the cover.
For a photorealistic cover install the official Blender (4.2 or newer):
  sudo snap install blender --classic      # Linux
  brew install --cask blender              # macOS
  or https://www.blender.org/download/
Not the apt package on Debian/Ubuntu: it has no CUDA/OptiX kernels and renders on CPU only.
MSG
  exit 1
fi

BIN="$(command -v blender)"
REAL="$(readlink -f "$BIN" 2>/dev/null || echo "$BIN")"
VERSION="$(blender --version 2>/dev/null | head -1)"
echo "[print3d] blender: $BIN ($VERSION)"

case "$(uname -s)" in
  Darwin) echo "[print3d] macOS: Cycles renders on the GPU with Metal." ;;
  *)
    roots="$(dirname "$REAL")"
    case "$REAL" in /usr/bin/*|/usr/local/bin/*) roots="$roots /usr/share/blender" ;; esac
    case "$BIN" in /snap/bin/*) roots="$roots /snap/blender/current" ;; esac
    kernels=""
    for r in $roots; do
      [ -d "$r" ] || continue
      kernels="$(find "$r" -maxdepth 7 \( -name 'kernel_sm_*' -o -name 'kernel_optix*' -o -name 'kernel_gfx*' \) 2>/dev/null | head -1)"
      [ -n "$kernels" ] && break
    done
    if [ -n "$kernels" ]; then
      echo "[print3d] GPU kernels: yes (CUDA/OptiX/HIP) — about 1 min per cover on a recent GPU."
    else
      echo "[print3d] GPU kernels: none found. This looks like the Debian/Ubuntu apt build: it renders on CPU only (many minutes per cover, samples capped at 256). The official build renders on the GPU: sudo snap install blender --classic" >&2
    fi
    ;;
esac
echo "$SANDBOX_HINT" >&2
exit 0
