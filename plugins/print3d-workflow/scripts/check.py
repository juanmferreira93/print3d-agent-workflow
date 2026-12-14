#!/usr/bin/env python3
"""Printability check of one mesh: is it a closed solid, does it sit on the
bed and fit the printer, where does it overhang, where are its walls thin, and
does it meet the `## Checks` block of the part's spec.md.

    check.py <mesh|step> [--part <part-dir>] [--printer <name>] [--material <name>]
             [--json <out.json>] [--no-thickness]

Prints one line per finding (`ERROR`, `WARN`, `INFO`) and exits 1 when there is
at least one ERROR, 0 otherwise. The JSON has the same findings plus the
measurements, for the reviewer and the render.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

OVERHANG_DEG = 45.0  # from vertical; the usual FDM limit without supports


def analyze(mesh, printer: dict, checks: dict | None = None, *, thickness: bool = True,
            nozzle: float | None = None, built: bool = False) -> dict:
    """`built=True` for a model.py output: the contract says it sits on the
    bed, so a lowest point off z=0 is an ERROR there, a WARN for any mesh."""
    import trimesh  # noqa: PLC0415

    checks = checks or {}
    nozzle = nozzle or float(printer.get("nozzle_mm", 0.4))
    findings: list[dict] = []

    def add(level: str, code: str, msg: str) -> None:
        findings.append({"level": level, "code": code, "msg": msg})

    # --- solid ---------------------------------------------------------------
    bodies = mesh.split(only_watertight=False)
    n_bodies = len(bodies)
    watertight = bool(mesh.is_watertight)
    winding = bool(mesh.is_winding_consistent)
    degenerate = int((mesh.area_faces < 1e-10).sum())
    if not watertight:
        add("ERROR", "not-watertight", "the mesh is not closed (holes or non-manifold edges); slicers guess at it — repair it")
    if not winding:
        add("ERROR", "winding", "face winding is inconsistent (flipped normals)")
    if degenerate:
        add("WARN", "degenerate", f"{degenerate} zero-area faces")
    volume = float(mesh.volume) if watertight else float("nan")
    if watertight and volume <= 0:
        add("ERROR", "inside-out", "volume is negative: normals point inwards")
    want_bodies = checks.get("bodies")
    if want_bodies is not None and n_bodies != int(want_bodies):
        add("ERROR", "bodies", f"{n_bodies} separate bodies, spec expects {want_bodies}")
    elif want_bodies is None and n_bodies > 1:
        small = [b for b in bodies if b.is_watertight and abs(b.volume) < 1.0]
        add("WARN" if small else "INFO", "bodies",
            f"{n_bodies} separate bodies" + (f", {len(small)} smaller than 1 mm³ (debris?)" if small else ""))

    # --- placement and size -------------------------------------------------------
    lo, hi = mesh.bounds
    size = hi - lo
    if abs(lo[2]) > 0.01:
        add("ERROR" if built else "WARN", "not-on-bed", f"lowest point is at z={lo[2]:.3f} mm, not 0 — models are built in print orientation, sitting on the bed")
    vol = printer.get("build_volume_mm", {})
    margin = float(printer.get("margin_mm", 0))
    limits = np.array([vol.get("x", 1e9), vol.get("y", 1e9), vol.get("z", 1e9)], float) - [2 * margin, 2 * margin, 0]
    if (size > limits).any():
        # A part that fits rotated about Z still fits.
        fits_rotated = size[0] <= limits[1] and size[1] <= limits[0] and size[2] <= limits[2]
        diag = math.hypot(limits[0], limits[1])
        if fits_rotated:
            add("WARN", "rotate", f"{size[0]:.1f}×{size[1]:.1f} fits only rotated 90° on the bed")
        elif size[2] <= limits[2] and math.hypot(size[0], size[1]) <= diag:
            add("WARN", "diagonal", f"{size[0]:.1f}×{size[1]:.1f}×{size[2]:.1f} mm fits only if placed diagonally — check in the slicer")
        else:
            add("ERROR", "too-big", f"{size[0]:.1f}×{size[1]:.1f}×{size[2]:.1f} mm does not fit {printer.get('name')} "
                f"({limits[0]:.0f}×{limits[1]:.0f}×{limits[2]:.0f} usable) — split it or reorient it")

    # --- bed contact and stability --------------------------------------------------
    centroids = mesh.triangles_center
    normals = mesh.face_normals
    areas = mesh.area_faces
    on_bed = (centroids[:, 2] - lo[2] < 0.05) & (normals[:, 2] < -0.99)
    bed_area = float(areas[on_bed].sum())
    if bed_area < 1.0:
        add("ERROR", "no-bed-contact", "no flat face on the bed — it will need supports or a different orientation")
    elif bed_area < 50:
        add("WARN", "small-bed-contact", f"only {bed_area:.0f} mm² touch the bed — use a brim or reorient")
    footprint_min = max(min(size[0], size[1]), 1e-6)
    if size[2] / footprint_min > 4:
        add("WARN", "tall-thin", f"height/width ratio {size[2] / footprint_min:.1f} — wobble or tipping risk; brim, slower outer walls")

    # --- overhangs ----------------------------------------------------------------
    limit = -math.sin(math.radians(OVERHANG_DEG))
    over = (normals[:, 2] < limit) & ~on_bed
    over_area = float(areas[over].sum())
    regions = []
    if over.any():
        idx = np.nonzero(over)[0]
        adj = mesh.face_adjacency
        keep = over[adj[:, 0]] & over[adj[:, 1]]
        groups = trimesh.graph.connected_components(adj[keep], nodes=idx, min_len=1)
        for g in groups:
            g = np.asarray(g)
            a = float(areas[g].sum())
            if a < 0.5:
                continue
            z = float(centroids[g, 2].mean())
            flat = bool((normals[g, 2] < -0.99).all())
            regions.append({"area_mm2": round(a, 1), "z_mm": round(z, 2), "horizontal": flat,
                            "center": [round(float(c), 1) for c in centroids[g].mean(axis=0)]})
        regions.sort(key=lambda r: -r["area_mm2"])
    max_over = checks.get("max_overhang_mm2")
    if regions:
        level = "ERROR" if (max_over is not None and over_area > float(max_over)) else "WARN"
        flat = sum(r["area_mm2"] for r in regions if r["horizontal"])
        add(level, "overhang", f"{over_area:.0f} mm² steeper than {OVERHANG_DEG:.0f}° in {len(regions)} region(s)"
            + (f", {flat:.0f} mm² of it flat ceilings (bridges if both ends are supported)" if flat else "")
            + (f"; spec allows {max_over}" if max_over is not None else "")
            + " — supports, chamfers or reorientation")

    # --- wall thickness (ray cast inwards from a sample of faces) -------------------
    thick = {}
    if thickness and watertight:
        thick = wall_thickness(mesh)
        min_wall = float(checks.get("min_wall_mm", 2 * nozzle))
        if thick:
            if thick["p1_mm"] < nozzle:
                add("ERROR", "too-thin", f"walls down to {thick['p1_mm']:.2f} mm (1st percentile) — thinner than one "
                    f"{nozzle} mm line, they will not print")
            elif thick["p1_mm"] < min_wall:
                add("WARN", "thin-wall", f"walls down to {thick['p1_mm']:.2f} mm (1st percentile), under {min_wall:.2f} mm "
                    "— weak or gappy; thicken or accept")

    # --- spec dimensions ----------------------------------------------------------
    tol = float(checks.get("tolerance", 0.1))
    for axis, i in (("x", 0), ("y", 1), ("z", 2)):
        want = (checks.get("bbox") or {}).get(axis)
        if want is None:
            continue
        if abs(size[i] - float(want)) > tol:
            add("ERROR", f"bbox-{axis}", f"{axis} size is {size[i]:.2f} mm, spec says {float(want):.2f} ±{tol}")

    if not any(f["level"] == "ERROR" for f in findings):
        add("INFO", "ok", "no blocking problems found")

    return {
        "findings": findings,
        "watertight": watertight,
        "bodies": n_bodies,
        "size_mm": [round(float(s), 3) for s in size],
        "bounds_mm": [[round(float(v), 3) for v in lo], [round(float(v), 3) for v in hi]],
        "volume_cm3": round(volume / 1000, 3) if watertight else None,
        "area_cm2": round(float(mesh.area) / 100, 2),
        "triangles": int(len(mesh.faces)),
        "bed_contact_mm2": round(bed_area, 1),
        "overhang_mm2": round(over_area, 1),
        "overhang_regions": regions[:10],
        "thickness": thick,
        "printer": printer.get("name"),
    }


def wall_thickness(mesh, samples: int = 2500) -> dict:
    """Local thickness at area-weighted sample faces: distance from the face,
    inwards along -normal, to the next surface."""
    n = len(mesh.faces)
    if n == 0:
        return {}
    rng = np.random.default_rng(0)
    p = mesh.area_faces / mesh.area_faces.sum()
    pick = rng.choice(n, size=min(samples, n), replace=False, p=p) if n > samples else np.arange(n)
    origins = mesh.triangles_center[pick] - mesh.face_normals[pick] * 1e-3
    dirs = -mesh.face_normals[pick]
    try:
        loc, ray_idx, _ = mesh.ray.intersects_location(origins, dirs, multiple_hits=False)
    except Exception:  # noqa: BLE001 — no ray backend: skip, the reviewer still has the render
        return {}
    if len(ray_idx) == 0:
        return {}
    d = np.linalg.norm(loc - origins[ray_idx], axis=1) + 1e-3
    return {"min_mm": round(float(d.min()), 3), "p1_mm": round(float(np.percentile(d, 1)), 3),
            "p5_mm": round(float(np.percentile(d, 5)), 3), "median_mm": round(float(np.median(d)), 3),
            "samples": int(len(d))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mesh")
    ap.add_argument("--part", help="part folder; its spec.md `## Checks` block is applied")
    ap.add_argument("--printer")
    ap.add_argument("--material")
    ap.add_argument("--json")
    ap.add_argument("--no-thickness", action="store_true")
    a = ap.parse_args()

    mesh = p3d.load_mesh(Path(a.mesh))
    checks = p3d.spec_checks(Path(a.part)) if a.part else {}
    result = analyze(mesh, p3d.printer_profile(a.printer), checks, thickness=not a.no_thickness)
    result["file"] = str(Path(a.mesh).resolve())
    if a.json:
        p3d.dump(result, Path(a.json))
    s = result["size_mm"]
    print(f"{Path(a.mesh).name}: {s[0]:.2f} × {s[1]:.2f} × {s[2]:.2f} mm, "
          f"{result['volume_cm3'] if result['volume_cm3'] is not None else '?'} cm³, "
          f"{result['bodies']} body(ies), {result['triangles']} triangles")
    for f in result["findings"]:
        print(f"{f['level']:5} {f['code']}: {f['msg']}")
    return 1 if any(f["level"] == "ERROR" for f in result["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
