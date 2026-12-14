#!/usr/bin/env python3
"""Print time and filament of a sliced job.

    gcode_stats.py <file.gcode | file.gcode.3mf | file.3mf> [--material pla] [--json out.json]

Reads the slicer's own estimates from the G-code comments (OrcaSlicer,
Creality Print, Bambu Studio, PrusaSlicer, Cura). When there are none, it adds
up the extrusion moves itself and converts length to grams with the
material's density; time is then unknown, and it says so.
"""
from __future__ import annotations

import argparse
import io
import math
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

DURATION = re.compile(r"(?:(\d+)\s*d)?\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m(?!m))?\s*(?:(\d+)\s*s)?")
TIME_PATTERNS = [
    re.compile(r";\s*total estimated time\s*[:=]\s*([0-9dhms ]+)", re.I),
    re.compile(r";\s*estimated printing time \(normal mode\)\s*[:=]\s*([0-9dhms ]+)", re.I),
    re.compile(r";\s*model printing time\s*[:=]\s*([0-9dhms ]+)", re.I),
]
CURA_TIME = re.compile(r"^;TIME:(\d+)", re.M)
GRAMS = [
    re.compile(r";\s*total filament (?:used|weight) \[g\]\s*[:=]\s*([\d.]+)", re.I),
    re.compile(r";\s*filament used \[g\]\s*[:=]\s*([\d.,\s]+)", re.I),
]
MM = re.compile(r";\s*(?:total )?filament used \[mm\]\s*[:=]\s*([\d.,\s]+)", re.I)
CURA_M = re.compile(r"^;Filament used:\s*([\d.]+)m", re.M)
LAYER_H = re.compile(r";\s*layer_height\s*=\s*([\d.]+)")


def read_gcode(path: Path) -> str:
    if path.suffix.lower() == ".3mf":
        with zipfile.ZipFile(path) as z:
            names = sorted(n for n in z.namelist() if n.lower().endswith(".gcode"))
            if not names:
                p3d.die(f"{path.name} has no G-code inside — slice it first (export the *sliced* 3MF)")
            return "\n".join(io.TextIOWrapper(z.open(n), encoding="utf-8", errors="replace").read() for n in names)
    return path.read_text(encoding="utf-8", errors="replace")


def seconds(text: str) -> int | None:
    m = DURATION.fullmatch(text.strip())
    if not m or not any(m.groups()):
        return None
    d, h, mi, s = (int(g or 0) for g in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s


def sum_numbers(raw: str) -> float:
    return sum(float(x) for x in re.split(r"[,\s]+", raw.strip()) if x)


def extruded_mm(gcode: str) -> float:
    """Filament length pushed by G0/G1/G2/G3 moves, honouring M82/M83 and G92."""
    absolute, last, total = True, 0.0, 0.0
    for line in gcode.splitlines():
        code = line.split(";", 1)[0].strip().upper()
        if not code:
            continue
        if code.startswith("M82"):
            absolute = True
        elif code.startswith("M83"):
            absolute = False
        elif code.startswith("G92"):
            m = re.search(r"\bE(-?[\d.]+)", code)
            if m:
                last = float(m.group(1))
        elif code[:3] in ("G0 ", "G1 ", "G2 ", "G3 ") or code in ("G0", "G1"):
            m = re.search(r"\bE(-?[\d.]+)", code)
            if not m:
                continue
            e = float(m.group(1))
            delta = e - last if absolute else e
            if absolute:
                last = e
            if delta > 0:
                total += delta
    return total


def stats(path: Path, material: str | None = None) -> dict:
    g = read_gcode(path)
    head_tail = g[:200_000] + "\n" + g[-200_000:]
    out: dict = {"file": str(path), "time_s": None, "filament_g": None, "filament_mm": None, "source": {}}

    for pat in TIME_PATTERNS:
        m = pat.search(head_tail)
        if m and (s := seconds(m.group(1))):
            out["time_s"], out["source"]["time"] = s, "slicer estimate"
            break
    if out["time_s"] is None and (m := CURA_TIME.search(head_tail)):
        out["time_s"], out["source"]["time"] = int(m.group(1)), "slicer estimate (Cura)"

    for pat in GRAMS:
        if (m := pat.search(head_tail)) and (v := sum_numbers(m.group(1))) > 0:
            out["filament_g"], out["source"]["filament_g"] = round(v, 2), "slicer estimate"
            break
    if (m := MM.search(head_tail)) and (v := sum_numbers(m.group(1))) > 0:
        out["filament_mm"] = round(v, 1)
    elif m := CURA_M.search(head_tail):
        out["filament_mm"] = round(float(m.group(1)) * 1000, 1)
    if out["filament_mm"] is None:
        out["filament_mm"] = round(extruded_mm(g), 1)
        out["source"]["filament_mm"] = "summed from extrusion moves"

    if out["filament_g"] is None and out["filament_mm"]:
        mat = p3d.material_profile(material)
        dia = float(mat.get("diameter_mm", 1.75))
        dens = float(mat.get("density_g_cm3", 1.24))
        cm3 = out["filament_mm"] * math.pi * (dia / 2) ** 2 / 1000
        out["filament_g"] = round(cm3 * dens, 2)
        out["source"]["filament_g"] = f"computed from length × {dens} g/cm³ ({mat.get('name')})"
    if m := LAYER_H.search(head_tail):
        out["layer_height_mm"] = float(m.group(1))
    return out


def human(s: int | None) -> str:
    if s is None:
        return "unknown"
    h, rem = divmod(int(s), 3600)
    return f"{h}h {rem // 60:02d}m"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("gcode")
    ap.add_argument("--material")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = stats(Path(a.gcode), a.material)
    if a.json:
        p3d.dump(res, Path(a.json))
    print(f"time: {human(res['time_s'])} ({res['source'].get('time', 'no estimate in the file')})")
    print(f"filament: {res['filament_g']} g, {res['filament_mm']} mm ({res['source'].get('filament_g', '')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
