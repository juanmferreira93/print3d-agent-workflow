#!/usr/bin/env bash
# A part with an original in source/ (an ASCII STL of a 10 mm cube).
set -eu
mkdir -p parts/cubo/source parts/cubo/out
python3 - <<'PY'
v = [(0,0,0),(10,0,0),(10,10,0),(0,10,0),(0,0,10),(10,0,10),(10,10,10),(0,10,10)]
f = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
with open("parts/cubo/source/cubo.stl", "w") as out:
    out.write("solid cubo\n")
    for a, b, c in f:
        out.write("facet normal 0 0 0\nouter loop\n")
        for i in (a, b, c):
            out.write("vertex %g %g %g\n" % v[i])
        out.write("endloop\nendfacet\n")
    out.write("endsolid cubo\n")
PY
sha256sum parts/cubo/source/cubo.stl > .original.sha256
