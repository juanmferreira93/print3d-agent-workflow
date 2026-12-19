# model.py contract

`scripts/build.py` imports `parts/<slug>/model.py`, calls `build(PARAMS)` and
exports what it returns. The `validate-model` hook does this on every write.

```python
"""<one line: what the part is>. Spec: spec.md."""
from build123d import *

PARAMS = dict(
    width=120.0,        # mm — spec: Critical dimensions #1
    clearance=0.25,     # mm per side — tolerances.yaml: sliding
)

def build(p):
    ...
    return part                     # one body
    # or: return {"base": base, "lid": lid}   several bodies, one STL each
```

Rules:

- **Units are mm.** Every number that a person might want to change is in
  `PARAMS`, with a comment naming where it came from (the spec, a
  measurement, `tolerances.yaml`). No magic numbers inside `build`.
- **Built in print orientation**: Z up, the face that goes on the bed at
  z=0, centred near the origin. `check.py` warns when the lowest point is not
  at z=0. If the best print orientation is not the natural one, rotate inside
  `build()` at the end and say why in a comment.
- `build(p)` returns a build123d `Part`/`Solid`/`Compound`, a
  `trimesh.Trimesh`, or a dict of them. CAD shapes also export STEP (opens in
  Fusion 360); meshes export STL/3MF only.
- **Mating features use the workshop tolerances** (`tolerances.yaml`): a
  hole for a Ø10 peg that must slide is `10 + 2 × clearance.sliding`, not 10.
- Paths are relative to the part folder (`build.py` runs with it as cwd):
  `source/original.stl`.
- Pure: no network, no writing files, no `print()` noise. Deterministic.

## build123d patterns

```python
# Plate with rounded vertical edges and a chamfered bottom edge (prints clean on the bed)
with BuildPart() as bp:
    Box(80, 40, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    fillet(bp.edges().filter_by(Axis.Z), radius=4)
    chamfer(bp.edges().group_by(Axis.Z)[0], length=0.6)   # elephant's-foot relief

# Through holes from the top face, counterbored for M3 socket heads
with BuildPart() as bp:
    Box(60, 30, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((-20, 0, 8), (20, 0, 8)):
        CounterBoreHole(radius=(3 + 0.4) / 2, counter_bore_radius=(5.5 + 0.6) / 2, counter_bore_depth=3.2)

# Shell a box (open top), 2 mm walls
with BuildPart() as bp:
    Box(70, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    offset(amount=-2, openings=bp.faces().sort_by(Axis.Z)[-1])

# Sketch a profile and extrude it
with BuildPart() as bp:
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Polyline((0, 0), (40, 0), (40, 4), (4, 4), (4, 30), (0, 30), close=True)
        make_face()
    extrude(amount=25)

# Horizontal hole as a teardrop (prints without supports): a circle plus a 45° roof
# whose apex is r·√2 above the centre. Axis along Y, centred on the origin.
def teardrop(r, length):
    with BuildPart() as t:
        with BuildSketch(Plane.XZ):
            Circle(r)
            with Locations((0, r * 0.7071)):
                Rectangle(r, r, rotation=45)
        extrude(amount=length / 2, both=True)
    return t.part

with BuildPart() as bp:
    Box(30, 30, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, 0, 10)):
        add(teardrop(3.2 / 2 + 0.15, 40), mode=Mode.SUBTRACT)   # newer build123d: insert(...)

# Curved wall of constant thickness: offset ONE profile line, never draw the
# inner curve on its own (two separate splines or non-concentric arcs thin the
# wall on one side). Start and end the curve vertical, so the wall stands on a
# flat ring and ends in a flat rim (a leaning end has no bed contact and
# overhangs). Revolved here; extrude the sketch for a straight curved wall.
with BuildPart() as bp:
    with BuildSketch(Plane.XZ):
        with BuildLine():
            outer = Spline((30, 0), (38, 50), (30, 100), tangents=((0, 1), (0, 1)))  # lean ≤ 45°
            offset(outer, amount=1.6, side=Side.LEFT)   # inwards; wall ≥ min_wall_mm, from PARAMS
        make_face()
    revolve(axis=Axis.Z)
# or shell a solid: offset(amount=-wall, openings=...) as in the box above

# Embossed / engraved text on the top face
with BuildSketch(Plane.XY.offset(top_z)):
    Text("JM", font_size=8)
extrude(amount=0.6)                       # emboss; amount=-0.6 + mode=Mode.SUBTRACT to engrave

# Mirror a half
mirror(about=Plane.YZ)
```

## Editing an existing mesh (STL only, no CAD)

Load the original with trimesh and edit with booleans (manifold3d engine):

```python
import trimesh
from build123d import Box, Cylinder

def build(p):
    base = trimesh.load("source/original.stl", force="mesh")
    hole = trimesh.creation.cylinder(radius=p["hole_d"] / 2, height=50)
    hole.apply_translation((p["x"], p["y"], 0))
    return trimesh.boolean.difference([base, hole], engine="manifold")
```

`trimesh.creation` has box, cylinder, cone, capsule, icosphere; or tessellate
a build123d shape with `scripts/p3d.py: shape_to_mesh()` (import it with
`sys.path`) to cut a complex feature. Split a part too big for the bed with
`mesh.slice_plane(...)` (cap=True) into two bodies and return a dict. A STEP
original is a real CAD shape: `import_step("source/x.step")` and edit it with
build123d instead.

## Looking at the result

`scripts/py scripts/build.py <part> --render` and Read
`out/renders/<slug>-views.png`; overhangs >45° are red. For a hole or slot,
`scripts/py scripts/render.py out/<slug>.stl --section z=<h>` prints every
loop's size and equivalent diameter — that is how a dimension is verified.

The full build also cuts the part layer by layer (`layers` in
`out/check.json`): `thin-line` and `thin-layer-wall` give the height and
position of every wall stretch narrower than one line or than `min_wall_mm`,
`island` every piece that starts in mid-air. They are ERRORs for walls taller
than 2 mm; a section at the height they give shows the thin spot.

A check you write yourself also runs through `scripts/py`, which caps its
memory (`PRINT3D_MAX_MEM_GB`, 12 GB by default). `MemoryError` there means the
script asks for too much at once, not that the limit is wrong: query
`mesh.contains`, rays and proximity in batches of about 500 points, crop big
meshes to the area of interest, and prefer manifold booleans.
