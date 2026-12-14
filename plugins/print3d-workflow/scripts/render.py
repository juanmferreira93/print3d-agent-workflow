#!/usr/bin/env python3
"""Look at a mesh without a GPU: shaded views and cross-sections as PNGs.

    render.py <mesh|step> [--out <dir>] [--stem <name>]
    render.py <mesh|step> --section z=5 [--section x=0 ...] [--out <dir>]

PNGs go to <part>/out/renders/ for a file inside a part folder (its source/
or out/), or to --out. Never next to the input: rendering an original must
not write into source/, and --out inside a source/ folder is refused.

Views: one PNG with six panels (two isometrics, front, right, top, bottom),
overhangs steeper than 45° painted red, axes in mm, the bed plane at z=0.
Sections: the outline at that plane, its size, and every closed loop's
equivalent diameter — the way to check a hole or a peg against the spec.

Agents read the PNGs with the Read tool; that is how a model is *looked at*.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

VIEWS = [  # (title, elev, azim)
    ("iso", 28, -55), ("iso back", 28, 125), ("front (−Y)", 0, -90),
    ("right (+X)", 0, 0), ("top", 90, -90), ("bottom", -90, -90),
]
MAX_FACES = 60_000
BASE = np.array([0.55, 0.68, 0.82])
OVER = np.array([0.86, 0.30, 0.25])


def _prepare(mesh):
    """Matplotlib sorts whole polygons by depth, so a long thin triangle is
    drawn in front of things it is behind. Small, even triangles sort right:
    split the big ones, and decimate meshes too heavy to draw."""
    if len(mesh.faces) > MAX_FACES:
        try:
            mesh = mesh.simplify_quadric_decimation(face_count=MAX_FACES)
        except Exception:  # noqa: BLE001 — fast_simplification missing: keep every face
            return mesh
    edge = float(max(mesh.extents)) / 40
    budget = MAX_FACES - len(mesh.faces)
    if budget <= 0:
        return mesh
    edge = max(edge, math.sqrt(mesh.area / (0.43 * budget)))
    import trimesh  # noqa: PLC0415
    from trimesh.remesh import subdivide_to_size  # noqa: PLC0415

    try:
        v, f = subdivide_to_size(mesh.vertices, mesh.faces, max_edge=edge, max_iter=10)
        return trimesh.Trimesh(v, f, process=False)
    except Exception:  # noqa: BLE001 — keep the original triangles
        return mesh


def render_views(mesh, out_dir: Path, stem: str) -> list[Path]:
    import matplotlib  # noqa: PLC0415

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: PLC0415

    mesh = _prepare(mesh)
    tris = mesh.triangles
    normals = mesh.face_normals
    lo, hi = mesh.bounds
    size = np.maximum(hi - lo, 1e-6)
    over = (normals[:, 2] < -math.sin(math.radians(45))) & (mesh.triangles_center[:, 2] - lo[2] > 0.05)

    out_dir.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(15, 10), dpi=110)
    for i, (title, elev, azim) in enumerate(VIEWS, 1):
        ax = fig.add_subplot(2, 3, i, projection="3d", proj_type="ortho")
        # Light from the camera, a little from above, so every view reads.
        e, z = math.radians(elev), math.radians(azim)
        light = np.array([math.cos(e) * math.cos(z), math.cos(e) * math.sin(z), math.sin(e)]) + [0, 0, 0.4]
        light /= np.linalg.norm(light)
        shade = 0.35 + 0.65 * np.clip(normals @ light, 0, 1)
        colors = np.where(over[:, None], OVER, BASE) * shade[:, None]
        fc = np.clip(colors, 0, 1)
        # Edges in the face colour hide the antialiasing seams between triangles.
        ax.add_collection3d(Poly3DCollection(tris, facecolors=fc, edgecolors=fc, linewidths=0.15))
        bx = [lo[0], hi[0], hi[0], lo[0], lo[0]]
        by = [lo[1], lo[1], hi[1], hi[1], lo[1]]
        ax.plot(bx, by, [lo[2]] * 5, color="0.6", lw=0.8)  # the bed footprint
        ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])  # noqa: E702
        ax.set_box_aspect(tuple(float(v) for v in size))  # a copy: matplotlib normalises in place
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("X mm", fontsize=7); ax.set_ylabel("Y mm", fontsize=7); ax.set_zlabel("Z mm", fontsize=7)  # noqa: E702
        ax.tick_params(labelsize=6)
    over_area = float(mesh.area_faces[over].sum())
    fig.suptitle(f"{stem} — {size[0]:.1f} × {size[1]:.1f} × {size[2]:.1f} mm"
                 + (f" — red: overhang >45° ({over_area:.0f} mm²)" if over.any() else " — no overhang >45°"),
                 fontsize=12)
    fig.tight_layout()
    path = out_dir / f"{stem}-views.png"
    fig.savefig(path)
    plt.close(fig)
    return [path]


def render_section(mesh, axis: str, value: float, out_dir: Path, stem: str) -> tuple[Path | None, list[dict]]:
    import matplotlib  # noqa: PLC0415

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415

    normal = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}[axis]
    origin = [0.0, 0.0, 0.0]
    origin["xyz".index(axis)] = value
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return None, []
    keep = [i for i in range(3) if i != "xyz".index(axis)]
    loops = []
    for pts in sec.discrete:
        xy = pts[:, keep]
        x, y = xy[:, 0], xy[:, 1]
        area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        perim = float(np.linalg.norm(np.diff(xy, axis=0), axis=1).sum())
        if perim <= 0:
            continue
        loops.append({
            "center": [round(float(x.mean()), 2), round(float(y.mean()), 2)],
            "size": [round(float(x.max() - x.min()), 2), round(float(y.max() - y.min()), 2)],
            "equiv_diameter_mm": round(4 * area / perim, 2),  # exact for a circle
            "circularity": round(4 * math.pi * area / perim ** 2, 3),  # 1.0 = circle
            "area_mm2": round(float(area), 2),
            "xy": xy,
        })
    loops.sort(key=lambda lp: -lp["area_mm2"])

    out_dir.mkdir(parents=True, exist_ok=True)
    allxy = np.vstack([lp["xy"] for lp in loops]) if loops else np.zeros((1, 2))
    w, h = np.ptp(allxy, axis=0) + 1e-6
    fig, ax = plt.subplots(figsize=(10, float(np.clip(10 * h / w, 3, 14)) + 1), dpi=110)
    names = "XYZ"
    for i, lp in enumerate(loops):
        ax.plot(lp["xy"][:, 0], lp["xy"][:, 1], lw=1.2, color="C0" if i == 0 else "C3")
        if i and lp["area_mm2"] < 4:
            continue  # engraved text and other small detail: drawn, not labelled
        label = f"Ø{lp['equiv_diameter_mm']}" if lp["circularity"] > 0.95 else f"{lp['size'][0]}×{lp['size'][1]}"
        ax.annotate(label, lp["center"], fontsize=8, ha="center", va="center")
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_xlabel(f"{names[keep[0]]} mm"); ax.set_ylabel(f"{names[keep[1]]} mm")  # noqa: E702
    ax.set_title(f"{stem} — section {axis}={value} mm")
    path = out_dir / f"{stem}-section-{axis}{value:g}.png"
    fig.savefig(path)
    plt.close(fig)
    for lp in loops:
        del lp["xy"]
    return path, loops


def part_of(path: Path) -> Path | None:
    """The part folder a file belongs to: the parent of the source/ or out/
    it sits in, or a folder directly under the parts folder."""
    path = path.resolve()
    parts = p3d.parts_dir()
    for d in path.parents:
        if d.name in ("source", "out"):
            return d.parent
        if d.parent == parts:
            return d
    return None


def out_dir(src: Path, out: str | None) -> Path:
    if out:
        dst = Path(out).resolve()
        if "source" in dst.parts:  # the same rule as repair.py
            p3d.die("refusing to write into a source/ folder: originals are read-only (use <part>/out/renders)")
        return dst
    part = part_of(src)
    if part is None:
        p3d.die(f"{src} is not in a part folder: pass --out <dir> (renders are never written next to the input)")
    return part / "out" / "renders"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mesh")
    ap.add_argument("--out")
    ap.add_argument("--stem")
    ap.add_argument("--section", action="append", default=[], metavar="AXIS=VALUE")
    a = ap.parse_args()

    src = Path(a.mesh)
    out = out_dir(src, a.out)
    mesh = p3d.load_mesh(src)
    stem = a.stem or src.stem
    if not a.section:
        for p in render_views(mesh, out, stem):
            print(p)
        return 0
    for item in a.section:
        axis, _, raw = item.partition("=")
        axis = axis.lower().strip()
        if axis not in ("x", "y", "z"):
            p3d.die(f"--section {item}: axis must be x, y or z")
        path, loops = render_section(mesh, axis, float(raw), out, stem)
        if path is None:
            print(f"section {axis}={raw}: the plane does not cut the mesh")
            continue
        print(path)
        for lp in loops:
            shape = f"Ø{lp['equiv_diameter_mm']} mm (circle)" if lp["circularity"] > 0.95 else \
                f"{lp['size'][0]} × {lp['size'][1]} mm"
            print(f"  loop at {lp['center']}: {shape}, area {lp['area_mm2']} mm², circularity {lp['circularity']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
