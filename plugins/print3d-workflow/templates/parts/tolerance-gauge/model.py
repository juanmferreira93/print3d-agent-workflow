"""Tolerance gauge for /calibrate.

Two bodies, printed together in the material you want to calibrate:
- plate: a row of round holes, each NOMINAL + 2 × clearance (per side), with
  the clearance engraved next to it in hundredths of a mm (10 = 0.10 mm);
- peg:   a NOMINAL mm pin with a grip, to try in every hole.

Also a slot row for a square key, because vertical walls (the key) and round
holes shrink differently. Try the peg and the key in each opening and note,
for each kind of fit, the smallest clearance that works:
  press_fit (needs force, stays), snug (by hand, no play),
  sliding (turns or slides freely), loose (visible play).
"""
from build123d import Align, Box, BuildPart, BuildSketch, Cylinder, Hole, Locations, Mode, Plane, Text, extrude

PARAMS = dict(
    nominal=10.0,          # mm, peg diameter and key width
    clearances="0.05,0.10,0.15,0.20,0.25,0.30,0.40",  # per side, mm
    pitch=16.0,            # mm between openings
    plate_thick=5.0,
    label_depth=0.6,
)


def _clearances(p):
    return [float(c) for c in str(p["clearances"]).split(",")]


def build(p):
    cs = _clearances(p)
    n = p["nominal"]
    width = p["pitch"] * len(cs) + 6
    depth = 2 * p["pitch"] + 14
    with BuildPart() as plate:
        Box(width, depth, p["plate_thick"], align=(Align.MIN, Align.MIN, Align.MIN))
        for i, c in enumerate(cs):
            x = 3 + p["pitch"] * (i + 0.5)
            with Locations((x, 8 + p["pitch"] * 1.5, p["plate_thick"])):
                Hole(n / 2 + c)
            with Locations((x, 8 + p["pitch"] * 0.5, p["plate_thick"] / 2)):
                Box(n + 2 * c, n + 2 * c, p["plate_thick"], mode=Mode.SUBTRACT)
        # Labels: clearance in hundredths of a mm, engraved above each column.
        with BuildSketch(Plane.XY.offset(p["plate_thick"])):
            for i, c in enumerate(cs):
                with Locations((3 + p["pitch"] * (i + 0.5), depth - 3.2)):
                    Text(f"{round(c * 100):d}", font_size=3.6)
        extrude(amount=-p["label_depth"], mode=Mode.SUBTRACT)
    with BuildPart() as peg:
        with Locations((0, 0, 0)):
            Cylinder(n / 2 + 4, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(n / 2, p["plate_thick"] + 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((n + 12, 0, 0)):
            Box(n + 8, n + 8, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Box(n, n, p["plate_thick"] + 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return {"plate": plate.part, "peg": peg.part}
