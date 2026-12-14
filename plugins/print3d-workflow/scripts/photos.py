#!/usr/bin/env python3
"""Product photos of a part for a listing (Creality Cloud and the like):
square, shaded, on a studio backdrop with a soft shadow — not the technical
views of render.py.

    photos.py <part-dir> [--color "#E8833A"] [--size 1600] [--views cover,left,...]
    photos.py <mesh> --out <dir> [...]

Writes <part>/out/publish/photos/NN-<view>.png (cover first) and prints one
path per line. Bodies come from out/check.json (a built model), else every
out/*.stl (a repaired mesh); several bodies stand side by side as on the bed.

A small z-buffer rasterizer in numpy: no GPU, no display, deterministic.
Real photos of the printed part go in <part>/photos/ (publish.py adds them).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

VIEWS = {  # name: (azimuth°, elevation°) — azimuth from +X counter-clockwise; front is −Y
    "cover": (-58, 24),
    "left": (-128, 22),
    "back": (122, 26),
    "front": (-90, 6),
    "top": (-90, 72),
    "side": (-8, 10),
}
DEFAULT_COLOR = "#E8833A"
MAX_FACES = 80_000
SS = 2  # supersampling


# --- geometry -------------------------------------------------------------------

def load_bodies(target: Path) -> list:
    """Meshes to photograph: a part's built bodies, or one mesh file."""
    if target.is_file():
        return [p3d.load_mesh(target)]
    out = target / "out"
    files: list[Path] = []
    report = out / "check.json"
    if report.exists():
        data = json.loads(report.read_text(encoding="utf-8"))
        files = [Path(b["file"]) for b in data.get("bodies", {}).values() if b.get("file")]
        files = [f for f in files if f.exists()]
    if not files:
        files = sorted(out.glob("*-fixed.stl")) or sorted(out.glob("*.stl"))
    if not files:
        p3d.die(f"{out} has no meshes: build the model (build.py) or repair the mesh first")
    return [p3d.load_mesh(f) for f in files]


def arrange(meshes: list):
    """One mesh: every body on the bed (z=0), side by side along X."""
    import trimesh  # noqa: PLC0415

    placed, x = [], 0.0
    gap = 0.12 * max(float(max(m.extents)) for m in meshes)
    for m in meshes:
        m = m.copy()
        lo, hi = m.bounds
        m.apply_translation([x - lo[0], -(lo[1] + hi[1]) / 2, -lo[2]])
        x += float(hi[0] - lo[0]) + gap
        placed.append(m)
    mesh = trimesh.util.concatenate(placed)
    if len(mesh.faces) > MAX_FACES:
        try:
            mesh = mesh.simplify_quadric_decimation(face_count=MAX_FACES)
        except Exception:  # noqa: BLE001 — fast_simplification missing: draw every face
            pass
    return mesh


def smooth_normals(mesh, crease_deg: float = 32.0):
    """Per-corner normals: smooth across soft edges, sharp across creases."""
    fn = mesh.face_normals
    corner = np.repeat(fn[:, None, :], 3, axis=1).copy()
    # average the normals of the faces around each vertex whose normal is
    # within the crease angle of this face's normal
    vf = mesh.vertex_faces  # (n_verts, k) padded with -1
    cos_c = math.cos(math.radians(crease_deg))
    for c in range(3):
        v = mesh.faces[:, c]
        nb = vf[v]  # (n_faces, k)
        valid = nb >= 0
        nbn = fn[np.where(valid, nb, 0)]  # (n_faces, k, 3)
        w = (np.einsum("fkj,fj->fk", nbn, fn) >= cos_c) & valid
        s = (nbn * w[..., None]).sum(axis=1)
        norm = np.linalg.norm(s, axis=1, keepdims=True)
        corner[:, c] = np.where(norm > 1e-9, s / np.maximum(norm, 1e-9), fn)
    return corner


# --- camera ---------------------------------------------------------------------

def camera(center, radius, az, el, fov_deg=28.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    dist = radius / math.sin(math.radians(fov_deg) / 2) * 1.05
    eye = center + d * dist
    f = center - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return eye, np.stack([r, u, -f])  # rows: camera x (right), y (up), z (toward the viewer)


def project(points, eye, rot):
    pc = (points - eye) @ rot.T
    depth = -pc[..., 2]
    return pc[..., 0] / depth, pc[..., 1] / depth, depth


# --- rasterizer -----------------------------------------------------------------

def rasterize(sx, sy, inv_z, attrs, size, want_id=False):
    """Z-buffered triangles. sx, sy, inv_z: (F,3) screen coords and 1/depth;
    attrs: (F,3,C) per-corner values interpolated across each triangle.
    Returns (inv-depth buffer, attribute buffer, face-id buffer or None)."""
    h = w = size
    zbuf = np.zeros((h, w), np.float32)  # 1/depth; 0 = background
    abuf = np.zeros((h, w, attrs.shape[2]), np.float32)
    ibuf = np.full((h, w), -1, np.int32) if want_id else None
    x0 = np.clip(np.floor(sx.min(1)), 0, w - 1).astype(int)
    x1 = np.clip(np.ceil(sx.max(1)), 0, w - 1).astype(int)
    y0 = np.clip(np.floor(sy.min(1)), 0, h - 1).astype(int)
    y1 = np.clip(np.ceil(sy.max(1)), 0, h - 1).astype(int)
    area = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
    order = np.argsort(-inv_z.mean(1))  # near first: later, farther faces fail the depth test early
    for f in order:
        if abs(area[f]) < 1e-9 or x1[f] < x0[f] or y1[f] < y0[f]:
            continue
        ys, xs = np.mgrid[y0[f]:y1[f] + 1, x0[f]:x1[f] + 1]
        px, py = xs + 0.5, ys + 0.5
        ax, ay = sx[f], sy[f]
        w0 = ((ax[1] - px) * (ay[2] - py) - (ax[2] - px) * (ay[1] - py)) / area[f]
        w1 = ((ax[2] - px) * (ay[0] - py) - (ax[0] - px) * (ay[2] - py)) / area[f]
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        iz = w0 * inv_z[f, 0] + w1 * inv_z[f, 1] + w2 * inv_z[f, 2]
        win = inside & (iz > zbuf[ys, xs])
        if not win.any():
            continue
        yy, xx = ys[win], xs[win]
        zbuf[yy, xx] = iz[win]
        b = np.stack([w0[win], w1[win], w2[win]], axis=1)
        abuf[yy, xx] = b @ attrs[f]
        if want_id:
            ibuf[yy, xx] = f
    return zbuf, abuf, ibuf


def coverage(sx, sy, size):
    """Union of triangles (no depth): a mask, for the shadow."""
    mask = np.zeros((size, size), bool)
    x0 = np.clip(np.floor(sx.min(1)), 0, size - 1).astype(int)
    x1 = np.clip(np.ceil(sx.max(1)), 0, size - 1).astype(int)
    y0 = np.clip(np.floor(sy.min(1)), 0, size - 1).astype(int)
    y1 = np.clip(np.ceil(sy.max(1)), 0, size - 1).astype(int)
    area = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
    for f in np.nonzero(np.abs(area) > 1e-9)[0]:
        if x1[f] < x0[f] or y1[f] < y0[f]:
            continue
        ys, xs = np.mgrid[y0[f]:y1[f] + 1, x0[f]:x1[f] + 1]
        px, py = xs + 0.5, ys + 0.5
        ax, ay = sx[f], sy[f]
        w0 = ((ax[1] - px) * (ay[2] - py) - (ax[2] - px) * (ay[1] - py)) / area[f]
        w1 = ((ax[2] - px) * (ay[0] - py) - (ax[0] - px) * (ay[2] - py)) / area[f]
        inside = (w0 >= 0) & (w1 >= 0) & (w0 + w1 <= 1)
        mask[ys[inside], xs[inside]] = True
    return mask


# --- a photo --------------------------------------------------------------------

def hex_rgb(color: str) -> np.ndarray:
    c = color.lstrip("#")
    if len(c) != 6:
        p3d.die(f"--color {color}: use #RRGGBB")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def photo(mesh, corner_n, az, el, size, color):
    from PIL import Image  # noqa: PLC0415 — a matplotlib dependency
    from scipy.ndimage import gaussian_filter  # noqa: PLC0415

    big = size * SS
    lo, hi = mesh.bounds
    center = (lo + hi) / 2
    radius = float(np.linalg.norm(hi - lo)) / 2
    eye, rot = camera(center, radius, az, el)

    tris = mesh.triangles  # (F,3,3)
    u, v, depth = project(tris, eye, rot)
    # Frame the part: 13 % margin around its projection, centred.
    umin, umax, vmin, vmax = u.min(), u.max(), v.min(), v.max()
    span = max(umax - umin, vmax - vmin)
    scale = big * (1 - 2 * 0.13) / span
    cu, cv = (umin + umax) / 2, (vmin + vmax) / 2
    to_x = lambda uu: (uu - cu) * scale + big / 2  # noqa: E731
    to_y = lambda vv: big / 2 - (vv - cv) * scale  # noqa: E731
    sx, sy = to_x(u), to_y(v)

    zbuf, nbuf, ibuf = rasterize(sx, sy, 1.0 / depth, corner_n.astype(np.float32), big, want_id=True)
    obj = zbuf > 0

    # Shadow on the bed plane, light nearly overhead from the key side.
    key_cam = np.array([-0.45, 0.75, 0.55])
    key = rot.T @ (key_cam / np.linalg.norm(key_cam))
    sdir = np.array([key[0] * 0.35, key[1] * 0.35, 1.0])
    sdir /= np.linalg.norm(sdir)
    ground = tris - sdir * ((tris[..., 2] - lo[2]) / sdir[2])[..., None]
    gu, gv, gd = project(ground, eye, rot)
    keep = (gd > 0).all(1)
    small = big // 4
    k = small / big
    smask = coverage(to_x(gu[keep]) * k, to_y(gv[keep]) * k, small).astype(np.float32)
    soft = 0.30 * gaussian_filter(smask, small * 0.035) + 0.28 * gaussian_filter(smask, small * 0.008)
    shadow = np.array(Image.fromarray(np.clip(soft, 0, 1)).resize((big, big), Image.BILINEAR))

    # Studio backdrop: a soft vertical gradient, darkened by the shadow.
    t = np.linspace(0, 1, big)[:, None, None]
    top, bottom = srgb_to_linear(np.array([0.965, 0.968, 0.975])), srgb_to_linear(np.array([0.86, 0.87, 0.885]))
    img = np.broadcast_to(top * (1 - t) + bottom * t, (big, big, 3)).copy()
    img *= (1 - shadow)[..., None]

    # Plastic: hemisphere ambient, key and fill diffuse, a soft highlight, a rim.
    n = nbuf[obj]
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    view = rot[2]  # toward the viewer (orthographic approximation for shading)
    flip = (n @ view) < 0
    n[flip] *= -1  # an inverted face still reads as a surface
    fill_cam = np.array([0.8, 0.15, 0.45])
    fill = rot.T @ (fill_cam / np.linalg.norm(fill_cam))
    rim_cam = np.array([0.1, 0.6, -0.8])
    rim_l = rot.T @ (rim_cam / np.linalg.norm(rim_cam))
    base = srgb_to_linear(color)
    hemi = 0.5 + 0.5 * n[:, 2]
    amb = (0.16 + 0.12 * hemi)[:, None]
    diff = 0.78 * np.clip(n @ key, 0, 1)[:, None] + 0.22 * np.clip(n @ fill, 0, 1)[:, None]
    half = key + view
    half /= np.linalg.norm(half)
    spec = 0.22 * np.clip(n @ half, 0, 1) ** 36
    fres = (1 - np.clip(n @ view, 0, 1)) ** 3
    rim = 0.25 * fres * np.clip(n @ rim_l, 0, 1) + 0.06 * fres
    shade = base * (amb + diff) + (spec + rim)[:, None]
    img[obj] = shade

    # Thin outline where depth jumps or faces meet at a crease.
    depth_buf = np.where(obj, 1.0 / np.maximum(zbuf, 1e-12), 0)
    edge = np.zeros_like(obj)
    for axis in (0, 1):
        d = np.abs(np.diff(depth_buf, axis=axis)) > radius * 0.02
        o = np.diff(obj.astype(np.int8), axis=axis) != 0
        nd = (nbuf * np.roll(nbuf, -1, axis=axis)).sum(-1)
        crease = (nd < 0.80)
        crease = np.delete(crease, -1, axis=axis)
        e = d | o | (crease & np.delete(obj, -1, axis=axis))
        if axis == 0:
            edge[:-1] |= e
        else:
            edge[:, :-1] |= e
    img[edge] *= 0.55

    out = (linear_to_srgb(img) * 255 + 0.5).astype(np.uint8)
    return Image.fromarray(out).resize((size, size), Image.LANCZOS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="a part folder, or a mesh file (then --out)")
    ap.add_argument("--out")
    ap.add_argument("--color", help=f"#RRGGBB of the filament (default: config.yaml publish.color, else {DEFAULT_COLOR})")
    ap.add_argument("--size", type=int, default=1600, help="square side in px (Creality Cloud: 1:1 covers)")
    ap.add_argument("--views", default=",".join(VIEWS), help=f"comma list from {', '.join(VIEWS)}")
    a = ap.parse_args()

    target = Path(a.target).resolve()
    if a.out:
        out = Path(a.out).resolve()
    elif target.is_dir():
        out = target / "out" / "publish" / "photos"
    else:
        p3d.die("a mesh file needs --out <dir>")
    if "source" in out.parts:
        p3d.die("refusing to write into a source/ folder: originals are read-only")
    names = [v.strip() for v in a.views.split(",") if v.strip()]
    unknown = [v for v in names if v not in VIEWS]
    if unknown:
        p3d.die(f"unknown view(s) {unknown}: use {', '.join(VIEWS)}")
    color = hex_rgb(a.color or (p3d.workshop_config().get("publish") or {}).get("color") or DEFAULT_COLOR)

    mesh = arrange(load_bodies(target))
    corner_n = smooth_normals(mesh)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("[0-9][0-9]-*.png"):
        old.unlink()  # out/ is regenerable; a dropped view must not linger
    for i, name in enumerate(names, 1):
        az, el = VIEWS[name]
        path = out / f"{i:02d}-{name}.png"
        photo(mesh, corner_n, az, el, a.size, color).save(path, optimize=True)
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
