#!/usr/bin/env python3
"""Repair a mesh into a new file. The input is never written.

    repair.py <in> <out.stl> [--scale auto|inch|cm|<factor>] [--drop-debris <mm3>]
              [--union] [--voxel <pitch-mm>] [--to-bed]

Steps, in order, each reported only if it changed something:
  1. --scale: `auto` multiplies by 25.4 when the part is under 10 mm in every
     axis (exported in inches); `inch`, `cm` or a number force it. First, so
     the debris threshold below is in real millimetres
  2. merge duplicate vertices, drop zero-area and duplicate faces
  3. fix winding and normals (inside-out shells)
  4. fill simple holes
  5. pymeshlab non-manifold repair + hole closing, when pymeshlab is installed
     and the mesh is still open
  6. drop debris: bodies smaller than --drop-debris mm³ (default 1)
  7. --union: merge overlapping shells into one solid (manifold3d)
  8. --voxel P: last resort for a mesh nothing else closes — rebuild it from a
     P mm voxel grid. Always closed, but it rounds every edge to P: say so.
  9. --to-bed: drop the lowest point to z=0 and centre on XY

Prints a before/after line and exits 1 when the result is still not watertight.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402


def stats(mesh) -> str:
    s = mesh.extents
    return (f"{len(mesh.faces)} faces, {len(mesh.split(only_watertight=False))} bodies, "
            f"{'watertight' if mesh.is_watertight else 'OPEN'}, "
            f"{'winding ok' if mesh.is_winding_consistent else 'winding BROKEN'}, "
            f"{s[0]:.2f} × {s[1]:.2f} × {s[2]:.2f} mm")


def main() -> int:
    import trimesh  # noqa: PLC0415

    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--scale", default="none")
    ap.add_argument("--drop-debris", type=float, default=1.0, metavar="MM3")
    ap.add_argument("--union", action="store_true")
    ap.add_argument("--voxel", type=float, metavar="PITCH")
    ap.add_argument("--to-bed", action="store_true")
    a = ap.parse_args()

    src, dst = Path(a.src).resolve(), Path(a.dst).resolve()
    if src == dst:
        p3d.die("refusing to write over the input; give a new output path")
    if "source" in dst.parts:
        p3d.die("refusing to write into a source/ folder: originals are read-only")

    mesh = p3d.load_mesh(src)
    print(f"before: {stats(mesh)}")
    log: list[str] = []

    factor = None
    if a.scale == "auto":
        if max(mesh.extents) < 10:
            factor = 25.4
            log.append(f"part is under 10 mm in every axis ({max(mesh.extents):.2f}); assumed inches, scaled ×25.4 — confirm")
    elif a.scale == "inch":
        factor = 25.4
    elif a.scale == "cm":
        factor = 10.0
    elif a.scale != "none":
        factor = float(a.scale)
    if factor and a.scale != "auto":
        log.append(f"scaled ×{factor}")
    if factor:
        mesh.apply_scale(factor)


    n = len(mesh.faces)
    mesh.merge_vertices()
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.update_faces(mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    if len(mesh.faces) != n:
        log.append(f"removed {n - len(mesh.faces)} degenerate/duplicate faces")

    was = mesh.is_winding_consistent, mesh.volume if mesh.is_watertight else None
    trimesh.repair.fix_normals(mesh, multibody=True)
    if not was[0] or (was[1] is not None and was[1] < 0):
        log.append("fixed face winding / inverted normals")

    if not mesh.is_watertight:
        trimesh.repair.fill_holes(mesh)
        if mesh.is_watertight:
            log.append("filled holes")

    if not mesh.is_watertight:
        try:
            import pymeshlab  # noqa: PLC0415

            ms = pymeshlab.MeshSet()
            ms.add_mesh(pymeshlab.Mesh(mesh.vertices, mesh.faces))
            ms.meshing_repair_non_manifold_edges()
            ms.meshing_repair_non_manifold_vertices()
            ms.meshing_close_holes(maxholesize=1000)
            m = ms.current_mesh()
            mesh = trimesh.Trimesh(m.vertex_matrix(), m.face_matrix(), process=True)
            trimesh.repair.fix_normals(mesh, multibody=True)
            log.append("pymeshlab: repaired non-manifold edges/vertices and closed holes"
                       + ("" if mesh.is_watertight else " (still open)"))
        except ImportError:
            log.append("pymeshlab not installed: skipped the non-manifold repair (scripts/setup.sh --full installs it)")

    if a.drop_debris > 0:
        bodies = mesh.split(only_watertight=False)
        if len(bodies) > 1:
            keep = [b for b in bodies if not (b.is_watertight and abs(b.volume) < a.drop_debris)]
            if 0 < len(keep) < len(bodies):
                log.append(f"dropped {len(bodies) - len(keep)} debris bodies under {a.drop_debris} mm³")
                mesh = trimesh.util.concatenate(keep)

    if a.union:
        bodies = mesh.split(only_watertight=False)
        if len(bodies) > 1:
            if all(b.is_watertight for b in bodies):
                mesh = trimesh.boolean.union(bodies, engine="manifold")
                log.append(f"merged {len(bodies)} shells into {len(mesh.split())} solid(s)")
            else:
                log.append("--union skipped: some shells are still open")

    if a.voxel:
        vox = mesh.voxelized(pitch=a.voxel).fill()
        mesh = vox.marching_cubes
        mesh.apply_transform(vox.transform)
        log.append(f"VOXEL REMESH at {a.voxel} mm: closed, but every edge is now rounded to ~{a.voxel} mm")

    if a.to_bed:
        lo, hi = mesh.bounds
        mesh.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
        log.append("moved onto the bed (z=0), centred on XY")

    dst.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(dst)
    for line in log:
        print(f"- {line}")
    if not log:
        print("- nothing to repair")
    print(f"after:  {stats(mesh)}")
    print(f"wrote {dst}")
    return 0 if mesh.is_watertight else 1


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.exit(main())
