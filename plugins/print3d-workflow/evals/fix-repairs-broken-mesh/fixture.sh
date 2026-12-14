#!/usr/bin/env bash
# A 40 × 20 × 10 mm block exported in inches, with one face missing and one
# face flipped: open, inconsistent winding, and 1.6 mm wide.
set -eu
python3 - <<'PY'
s = 1 / 25.4
v = [(0,0,0),(40,0,0),(40,20,0),(0,20,0),(0,0,10),(40,0,10),(40,20,10),(0,20,10)]
f = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4)]  # (3,4,7) missing
f[2] = f[2][::-1]  # flipped
with open("bloque.stl", "w") as out:
    out.write("solid bloque\n")
    for t in f:
        out.write("facet normal 0 0 0\nouter loop\n")
        for i in t:
            out.write("vertex %g %g %g\n" % tuple(c * s for c in v[i]))
        out.write("endloop\nendfacet\n")
    out.write("endsolid bloque\n")
PY
sha256sum bloque.stl > .original.sha256
