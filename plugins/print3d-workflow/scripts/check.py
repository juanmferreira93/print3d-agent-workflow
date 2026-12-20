#!/usr/bin/env python3
"""Printability check of one mesh: is it a closed solid, does it sit on the
bed and fit the printer, where does it overhang, where are its walls thin, and
does it meet the `## Checks` block of the part's spec.md.

The layer-by-layer pass cuts the mesh as the slicer will and finds walls
narrower than one line or than `min_wall_mm` (ERROR when they are taller than
a detail) and islands that start in mid-air: the faults curved walls hide.

    check.py <mesh|step> [--part <part-dir>] [--printer <name>] [--material <name>]
             [--json <out.json>] [--no-thickness]   (no ray cast, no layer pass)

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
SLOPED_DEG = 50.0  # a sloped underside steeper than this …
SLOPED_RISE_MM = 3.0  # … climbing more than this is a design flaw, not a detail
STRUCTURAL_MM = 2.0  # a thin stretch taller than this is a wall, not a detail (text, a ridge)


def analyze(mesh, printer: dict, checks: dict | None = None, *, thickness: bool = True,
            nozzle: float | None = None, built: bool = False, layer: float = 0.2) -> dict:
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
    limit = -math.sin(math.radians(OVERHANG_DEG + 0.5))  # a 45° chamfer is fine, not "steeper"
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
                            "z_min_mm": round(float(mesh.vertices[mesh.faces[g]][:, :, 2].min()), 2),
                            "z_max_mm": round(float(mesh.vertices[mesh.faces[g]][:, :, 2].max()), 2),
                            # steepest face, degrees from vertical (90 = flat ceiling)
                            "max_deg": round(math.degrees(math.asin(min(1.0, float(-normals[g, 2].min())))), 1),
                            "center": [round(float(c), 1) for c in centroids[g].mean(axis=0)]})
        regions.sort(key=lambda r: -r["area_mm2"])
    max_over = checks.get("max_overhang_mm2")
    declared = checks.get("supports") is True  # the spec says this part prints with supports
    needs: list[dict] = []  # every surface that needs them, for print-setup.md and the user
    if regions:
        level = "ERROR" if (max_over is not None and over_area > float(max_over)) else "WARN"
        flat = sum(r["area_mm2"] for r in regions if r["horizontal"])
        curved = [r for r in regions if not r["horizontal"] and r["max_deg"] >= 60]
        add(level, "overhang", f"{over_area:.0f} mm² steeper than {OVERHANG_DEG:.0f}° in {len(regions)} region(s)"
            + (f", {flat:.0f} mm² of it flat ceilings (bridges if both ends are supported)" if flat else "")
            + (f", {len(curved)} curved surface(s) leaning out to {max(r['max_deg'] for r in curved):.0f}°"
               " (they start almost flat: chamfer them or support them)" if curved else "")
            + (f"; spec allows {max_over}" if max_over is not None else "")
            + " — supports, chamfers or reorientation")
        # A sloped or curved underside that climbs for millimetres needs supports: without
        # them its strands droop and drag. Hole roofs, small fillets and the 45° start of a
        # teardrop climb less. Supports are allowed only when the spec declares them.
        sloped = [r for r in regions if not r["horizontal"] and r["max_deg"] >= SLOPED_DEG
                  and r["z_max_mm"] - r["z_min_mm"] >= SLOPED_RISE_MM]
        for r in sloped:
            needs.append({"kind": "sloped-overhang", "z_min": r["z_min_mm"], "z_max": r["z_max_mm"],
                          "center": r["center"][:2], "area_mm2": r["area_mm2"], "max_deg": r["max_deg"]})
        for r in sloped[:5]:
            msg = (f"a sloped or curved underside leaning out up to {r['max_deg']:.0f}° from vertical, "
                   f"z={r['z_min_mm']:.1f}–{r['z_max_mm']:.1f} mm near x={r['center'][0]}, y={r['center'][1]} "
                   f"({r['area_mm2']:.0f} mm²)")
            if declared:
                add("WARN", "sloped-overhang", msg + ": it prints on supports (declared in the spec), which mark it")
            else:
                add("ERROR", "sloped-overhang", msg + ": in this orientation it needs supports, and the spec does "
                    "not declare any. Reshape it (lean it 45° at most, bend it inwards, end it in a 45° chamfer) "
                    "or declare them in the spec (`supports: true` in Checks, and where)")
        at_bed = [r for r in regions if not r["horizontal"] and r["z_min_mm"] - lo[2] < 0.5]
        if at_bed:
            r = at_bed[0]
            add("WARN", "bed-edge-overhang",
                f"{len(at_bed)} rounded or undercut edge(s) at the bed (largest {r['area_mm2']:.0f} mm² near "
                f"x={r['center'][0]}, y={r['center'][1]}): the first layers have nothing under their edge and curl "
                "up — use a 45° chamfer or a flat foot")

    # --- orientation: would another side on the bed avoid the overhangs? -------------
    options = orientations(mesh, limit, float(vol.get("z", 1e9)))
    here = options[0]
    if over_area >= 50:
        better = [o for o in options[1:] if o["bed_contact_mm2"] >= 50 and o["fits_height"]
                  and o["overhang_mm2"] <= 0.25 * over_area]
        if better:
            b = min(better, key=lambda o: (o["overhang_mm2"], -o["bed_contact_mm2"]))
            add("WARN", "orientation",
                f"with its {b['side']} side on the bed it would have {b['overhang_mm2']:.0f} mm² of overhang instead "
                f"of {here['overhang_mm2']:.0f} mm² ({b['bed_contact_mm2']:.0f} mm² on the bed): curves and slopes "
                "that overhang standing up become walls lying down. Use it unless other faces, accuracy or the "
                "load need this one; then reshape the overhangs for this orientation instead")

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

    # --- layer by layer: thin stretches and islands, as the slicer sees them -----------
    layers = {}
    if thickness and watertight:
        min_wall = float(checks.get("min_wall_mm", 2 * nozzle))
        layers = layer_check(mesh, nozzle, min_wall, layer=layer)
        details = []
        for r in layers.get("thin", []):
            if r["z_max"] - r["z_min"] < STRUCTURAL_MM:
                details.append(r)  # a few layers: text, a ridge, the lip of a chamfer
                continue
            where = (f"z={r['z_min']:.1f}–{r['z_max']:.1f} mm near x={r['center'][0]}, y={r['center'][1]}, "
                     f"{r['length_mm']} mm long")
            if r["kind"] == "line":
                add("ERROR", "thin-line",
                    f"wall {r['width_mm']:.2f} mm wide at {where}: narrower than one {nozzle} mm line — the slicer "
                    f"drops it or prints a weak single bead; make it at least {min_wall:.2f} mm "
                    "(check with render.py --section z=…)")
            else:
                add("ERROR", "thin-layer-wall",
                    f"wall about {r['width_mm']:.2f} mm wide at {where}: under {min_wall:.2f} mm "
                    f"({min_wall / nozzle:.0f} lines) — it prints as one line plus gap fill, weak and gappy; "
                    "keep curved walls at a constant thickness of at least that (check with render.py --section z=…)")
        if details:
            spots = "; ".join(f"z={r['z_min']:.1f}–{r['z_max']:.1f} near x={r['center'][0]}, y={r['center'][1]} "
                              f"({r['width_mm']:.2f} mm)" for r in details[:3])
            add("WARN", "thin-detail",
                f"{len(details)} short stretch(es) under {min_wall:.2f} mm, less than {STRUCTURAL_MM:.0f} mm tall: "
                f"{spots}{' …' if len(details) > 3 else ''} — fine for text or a cosmetic edge, "
                "thicken it if it carries load or must look crisp")
        for r in layers.get("islands", []):
            needs.append({"kind": "island", "z_min": r["z_min"], "z_max": r["z_min"], "center": r["center"],
                          "area_mm2": r["area_mm2"]})
            msg = (f"a piece starts in mid-air at z={r['z_min']:.1f} mm near x={r['center'][0]}, "
                   f"y={r['center'][1]} (nothing under it in the layer below)")
            if declared:
                add("WARN", "island", msg + ": it prints on a support (declared in the spec)")
            else:
                add("ERROR", "island", msg + ": it needs a support the spec does not declare — add a 45° ramp "
                    "from below, change the orientation, or declare supports in the spec (`supports: true`, "
                    "and where)")
    if needs and declared:
        add("INFO", "supports", f"supports needed at {len(needs)} place(s): " + "; ".join(
            f"z={n['z_min']:.1f}–{n['z_max']:.1f} near x={n['center'][0]}, y={n['center'][1]}" for n in needs[:4])
            + (" …" if len(needs) > 4 else "") + " — say so in print-setup.md and to the user")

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
        "orientations": options,
        "supports_needed": needs,
        "thickness": thick,
        "layers": layers,
        "printer": printer.get("name"),
    }


def orientations(mesh, limit: float, max_height: float) -> list[dict]:
    """The six ways to lay the part on a side of its bounding box, the current
    one (its -Z side down) first: overhang area, bed contact and height of each.
    Laying side `d` on the bed maps a point p to z' = -p·d."""
    normals, areas, centers = mesh.face_normals, mesh.area_faces, mesh.triangles_center
    out = []
    for side, d in (("-Z", (0, 0, -1)), ("+Z", (0, 0, 1)), ("-X", (-1, 0, 0)),
                    ("+X", (1, 0, 0)), ("-Y", (0, -1, 0)), ("+Y", (0, 1, 0))):
        d = np.array(d, float)
        nz = -(normals @ d)
        z = -(centers @ d)
        zv = -(mesh.vertices @ d)
        bed = (z - zv.min() < 0.05) & (nz < -0.99)
        over = (nz < limit) & ~bed
        out.append({"side": side, "overhang_mm2": round(float(areas[over].sum()), 1),
                    "bed_contact_mm2": round(float(areas[bed].sum()), 1),
                    "height_mm": round(float(zv.max() - zv.min()), 2),
                    "fits_height": bool(zv.max() - zv.min() <= max_height)})
    return out


def layer_check(mesh, nozzle: float, min_wall: float, layer: float = 0.2, max_slices: int = 400) -> dict:
    """What the slicer sees, layer by layer: cut the mesh in horizontal
    sections and find (a) wall stretches narrower than one line or than
    `min_wall` — a morphological opening by half the width removes exactly
    what is narrower, which is how curved walls that taper, knife edges where
    two curves meet and thin ribs show up — and (b) islands: section pieces
    with nothing under them in the layer below, which start in mid-air.

    Returns {"thin": [...], "islands": [...], "step_mm": s}, each region with
    its z range and centre, merged across consecutive layers."""
    from shapely.geometry import MultiPolygon, Polygon  # noqa: PLC0415
    from shapely.ops import unary_union  # noqa: PLC0415

    lo, hi = mesh.bounds
    height = float(hi[2] - lo[2])
    if height < layer:
        return {}
    step = max(layer, height / max_slices)
    zs = np.arange(lo[2] + layer / 2, hi[2], step)
    try:
        sections = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs)
    except Exception:  # noqa: BLE001 — a section failure must not hide the other checks
        return {}

    def pieces(g):
        if g.is_empty:
            return []
        return list(g.geoms) if hasattr(g, "geoms") else [g]

    # The thinnest stretch the opening can miss is the corner rounding of a
    # thick wall: keep pieces that are long enough to be a wall or a rib.
    min_len = max(2.0, 4 * nozzle)
    thin_frag, island_frag = [], []
    prev = None
    for z, sec in zip(zs, sections):
        polys = [p for p in (sec.polygons_full if sec is not None else []) if p.is_valid and p.area > 1e-4]
        geom = unary_union(polys).simplify(0.005) if polys else Polygon()
        if geom.is_empty:
            prev = geom
            continue
        for width, kind in ((nozzle, "line"), (min_wall, "wall")):
            if kind == "wall" and min_wall <= nozzle:
                continue
            r = width / 2 * 0.98
            opened = geom.buffer(-r, quad_segs=4).buffer(r, quad_segs=4)
            for piece in pieces(geom.difference(opened)):
                if piece.area < 0.25 * width * min_len:
                    continue
                length = piece.length / 2  # a thin strip: perimeter ≈ 2 × length
                if length < min_len:
                    continue
                c = piece.centroid
                thin_frag.append({"z": float(z), "x": c.x, "y": c.y, "kind": kind,
                                  "width": min(width, 2 * piece.area / max(piece.length, 1e-9)),
                                  "area": piece.area, "len": length})
        # islands: a piece that touches nothing of the layer below (the first layer sits on the bed)
        if prev is not None and z > lo[2] + layer:
            below = prev.buffer(step + 0.05, quad_segs=4) if not prev.is_empty else prev
            for piece in pieces(geom):
                if piece.area < 0.05:
                    continue
                if below.is_empty or not piece.intersects(below):
                    c = piece.centroid
                    island_frag.append({"z": float(z), "x": c.x, "y": c.y, "area": piece.area})
        prev = geom

    def merge(frags, key=None, reach=5.0):
        """Join fragments of consecutive layers that are close in XY."""
        regions: list[dict] = []
        for f in sorted(frags, key=lambda f: f["z"]):
            for r in regions:
                if (key is None or r["kind"] == f["kind"]) and f["z"] - r["z_max"] <= 1.5 * step + 1e-6 \
                        and math.hypot(f["x"] - r["_x"], f["y"] - r["_y"]) <= reach:
                    r["z_max"] = f["z"]
                    r["layers"] += 1
                    r["_x"], r["_y"] = f["x"], f["y"]
                    if "width" in f:
                        r["width_mm"] = min(r["width_mm"], f["width"])
                    break
            else:
                r = {"z_min": f["z"], "z_max": f["z"], "layers": 1, "_x": f["x"], "_y": f["y"],
                     "center": [round(f["x"], 1), round(f["y"], 1)]}
                if key is not None:
                    r["kind"] = f["kind"]
                if "width" in f:
                    r["width_mm"] = f["width"]
                    r["length_mm"] = round(f["len"], 1)
                else:
                    r["area_mm2"] = round(f["area"], 2)
                regions.append(r)
        for r in regions:
            r.pop("_x")
            r.pop("_y")
            r["z_min"], r["z_max"] = round(r["z_min"], 2), round(r["z_max"], 2)
            if "width_mm" in r:
                r["width_mm"] = round(r["width_mm"], 2)
        return regions

    thin = merge(thin_frag, key="kind")
    # a "line" stretch is also narrower than min_wall: report it once, as the worse
    lines = [r for r in thin if r["kind"] == "line"]
    thin = lines + [r for r in thin if r["kind"] == "wall" and not any(
        abs(r["center"][0] - q["center"][0]) <= 5 and abs(r["center"][1] - q["center"][1]) <= 5
        and r["z_min"] <= q["z_max"] + step and q["z_min"] <= r["z_max"] + step for q in lines)]
    thin.sort(key=lambda r: (r["kind"] != "line", -(r["z_max"] - r["z_min"])))
    return {"thin": thin[:20], "islands": merge(island_frag)[:20], "step_mm": round(float(step), 3)}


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
    result = analyze(mesh, p3d.printer_profile(a.printer), checks, thickness=not a.no_thickness,
                     layer=p3d.layer_height(Path(a.part) if a.part else None))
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
