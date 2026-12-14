#!/usr/bin/env python3
"""Slice a part with OrcaSlicer's command line, using the workshop's profiles
plus the part's own overrides.

    slice.py <part-dir> [--material pla] [--mesh <file> ...] [--dry-run]

Profiles (never modified): <workshop>/profiles/machine.json, process.json,
filament-<material>.json — exported from OrcaSlicer or Creality Print.
Overrides: <part-dir>/print-setup.json, written by the print-engineer:
    {"process": {"layer_height": 0.16, "wall_loops": 4, ...},
     "filament": {"nozzle_temperature": 215, ...}}
They are merged into copies under out/slice/, keeping each key's type in the
base profile (Orca stores most values as strings, per-extruder ones as lists).

Meshes: by default every out/*.stl of the part (a /fix part: its *-fixed.stl).
Output: out/slice/<slug>.gcode.3mf and out/slice/stats.json (gcode_stats.py).

The slicer binary: $PRINT3D_ORCA, else `orca-slicer`/`OrcaSlicer` on PATH,
else the macOS app. $PRINT3D_SLICE_CMD replaces the whole command, with
{machine} {process} {filament} {outdir} {out3mf} {meshes} filled in.

Exit 3 when there is no slicer or no profile: the caller falls back to
"slice it in the GUI and give me the G-code".
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gcode_stats  # noqa: E402
import p3d  # noqa: E402

MAC_APP = "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"


def find_orca() -> str | None:
    if os.environ.get("PRINT3D_ORCA"):
        return os.environ["PRINT3D_ORCA"]
    for name in ("orca-slicer", "OrcaSlicer", "orcaslicer"):
        if path := shutil.which(name):
            return path
    return MAC_APP if Path(MAC_APP).exists() else None


def merged(base: dict, overrides: dict) -> dict:
    out = dict(base)
    for key, value in overrides.items():
        ref = base.get(key)
        if isinstance(ref, list):
            out[key] = [str(v) for v in value] if isinstance(value, list) else [str(value)] * max(len(ref), 1)
        elif isinstance(ref, str) or ref is None:
            out[key] = str(value).lower() if isinstance(value, bool) else str(value)
        else:
            out[key] = value
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--material")
    ap.add_argument("--mesh", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true", help="write the merged profiles and print the command")
    a = ap.parse_args()

    part = Path(a.part).resolve()
    slug = part.name
    material = (a.material or p3d.workshop_config().get("default_material") or "pla").lower()
    profiles = p3d.workshop_dir() / "profiles"
    need = {"machine": profiles / "machine.json", "process": profiles / "process.json",
            "filament": profiles / f"filament-{material}.json"}
    missing = [str(p) for p in need.values() if not p.exists()]
    if missing:
        print("[print3d] missing slicer profiles:\n  " + "\n  ".join(missing)
              + f"\nExport them from OrcaSlicer/Creality Print into {profiles} (see its README.md).", file=sys.stderr)
        return 3

    meshes = [Path(m).resolve() for m in a.mesh]
    if not meshes:
        fixed = sorted((part / "out").glob("*-fixed.stl"))
        meshes = fixed or sorted((part / "out").glob("*.stl"))
    if not meshes:
        p3d.die(f"no meshes in {part / 'out'} — build or repair the part first")

    overrides = {}
    setup = part / "print-setup.json"
    if setup.exists():
        overrides = json.loads(setup.read_text(encoding="utf-8"))
    outdir = part / "out" / "slice"
    outdir.mkdir(parents=True, exist_ok=True)
    files = {}
    for kind in ("machine", "process", "filament"):
        base = json.loads(need[kind].read_text(encoding="utf-8"))
        data = merged(base, overrides.get(kind, {})) if kind != "machine" else base
        files[kind] = outdir / f"{kind}.json"
        files[kind].write_text(json.dumps(data, indent=2), encoding="utf-8")
    out3mf = outdir / f"{slug}.gcode.3mf"

    template = os.environ.get("PRINT3D_SLICE_CMD")
    if template:
        cmd = shlex.split(template.format(machine=files["machine"], process=files["process"],
                                          filament=files["filament"], outdir=outdir, out3mf=out3mf,
                                          meshes=" ".join(shlex.quote(str(m)) for m in meshes)))
    else:
        orca = find_orca()
        if not orca:
            print("[print3d] no OrcaSlicer CLI found (set PRINT3D_ORCA to its binary). The merged profiles are in "
                  f"{outdir}; slice in the GUI and pass the G-code to /quote.", file=sys.stderr)
            return 3
        cmd = [orca, "--slice", "0", "--arrange", "1",
               "--load-settings", f"{files['machine']};{files['process']}",
               "--load-filaments", str(files["filament"]),
               "--outputdir", str(outdir), "--export-3mf", str(out3mf), *map(str, meshes)]
    print("$ " + " ".join(shlex.quote(c) for c in cmd))
    if a.dry_run:
        return 0
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=900, check=False)
    if proc.returncode != 0 or not (out3mf.exists() or list(outdir.glob("*.gcode"))):
        tail = (proc.stdout + proc.stderr).strip().splitlines()[-25:]
        print(f"[print3d] slicer failed (exit {proc.returncode}):\n" + "\n".join(tail), file=sys.stderr)
        return 1
    sliced = out3mf if out3mf.exists() else sorted(outdir.glob("*.gcode"))[0]
    st = gcode_stats.stats(sliced, material)
    p3d.dump(st, outdir / "stats.json")
    print(f"sliced: {sliced}")
    print(f"time: {gcode_stats.human(st['time_s'])}, filament: {st['filament_g']} g")
    return 0


if __name__ == "__main__":
    sys.exit(main())
