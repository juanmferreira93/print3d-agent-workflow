#!/usr/bin/env python3
"""Build a part folder: run its model.py, export every body, check each one.

    build.py <part-dir> [--set name=value ...] [--quick] [--render]

model.py contract (reference/model-contract.md):
    PARAMS = {...}                    # every dimension, in mm
    def build(p: dict) -> shape       # a build123d Part/Solid/Compound, a
                                      # trimesh.Trimesh, or a dict name -> one of those

Writes, under <part-dir>/out/:
    <slug>[-<name>].stl / .3mf        always
    <slug>[-<name>].step              when the body is a CAD shape (opens in Fusion)
    check.json                        check.py's result for every body
    renders/                          with --render

Exit status: 0 clean, 1 a check found an ERROR, 2 model.py failed to build.
--quick skips the wall-thickness ray cast and the layer-by-layer check (the
PostToolUse hook uses it).
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import p3d  # noqa: E402


def parse_value(raw: str):
    for cast in (int, float):
        with contextlib.suppress(ValueError):
            return cast(raw)
    return {"true": True, "false": False}.get(raw.lower(), raw)


def load_model(part: Path):
    model = part / "model.py"
    if not model.exists():
        p3d.die(f"{model} does not exist", 2)
    spec = importlib.util.spec_from_file_location(f"print3d_model_{part.name}", model)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "build"):
        p3d.die("model.py defines no build(p) function", 2)
    return module


def to_mesh(obj):
    import trimesh  # noqa: PLC0415

    if isinstance(obj, trimesh.Trimesh):
        return obj, None
    if hasattr(obj, "tessellate"):
        return p3d.shape_to_mesh(obj), obj
    if hasattr(obj, "part") and hasattr(obj.part, "tessellate"):  # a BuildPart context
        return p3d.shape_to_mesh(obj.part), obj.part
    raise TypeError(f"build() returned {type(obj).__name__}; expected a build123d shape, a trimesh.Trimesh or a dict of them")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()

    part = Path(a.part).resolve()
    slug = part.name
    out = part / "out"
    out.mkdir(exist_ok=True)

    old_cwd = os.getcwd()
    os.chdir(part)  # so model.py can open source/… by relative path
    try:
        module = load_model(part)
        params = dict(getattr(module, "PARAMS", {}))
        for item in a.set:
            key, _, raw = item.partition("=")
            if key not in params:
                p3d.die(f"--set {key}: model.py PARAMS has no '{key}' (has: {', '.join(params) or 'nothing'})", 2)
            params[key] = parse_value(raw)
        result = module.build(params)
        bodies = result if isinstance(result, dict) else {"": result}
        meshes = {name: to_mesh(obj) for name, obj in bodies.items()}
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001 — model.py is user code; report its traceback
        tb = traceback.format_exc().strip().splitlines()
        print("[print3d] model.py failed to build:\n" + "\n".join(tb[-15:]), file=sys.stderr)
        return 2
    finally:
        os.chdir(old_cwd)

    printer = p3d.printer_profile()
    checks = p3d.spec_checks(part)
    report = {"slug": slug, "params": params, "bodies": {}}
    worst = 0
    for name, (mesh, shape) in meshes.items():
        stem = f"{slug}-{name}" if name else slug
        mesh.export(out / f"{stem}.stl")
        with contextlib.suppress(Exception):  # 3MF needs lxml/networkx; STL is the must-have
            mesh.export(out / f"{stem}.3mf")
        if shape is not None:
            from build123d import export_step  # noqa: PLC0415

            export_step(shape, str(out / f"{stem}.step"))
        body_checks = {k: v for k, v in checks.items() if k != "parts"}
        body_checks.update((checks.get("parts") or {}).get(name, {}))
        if len(meshes) > 1 and not (checks.get("parts") or {}).get(name):
            body_checks.pop("bbox", None)  # a top-level bbox describes a single body
        res = check.analyze(mesh, printer, body_checks, thickness=not a.quick, built=True,
                            layer=p3d.layer_height(part))
        res["file"] = str(out / f"{stem}.stl")
        report["bodies"][name or slug] = res
        s = res["size_mm"]
        print(f"{stem}: {s[0]:.2f} × {s[1]:.2f} × {s[2]:.2f} mm, {res['volume_cm3']} cm³ → out/{stem}.stl")
        for f in res["findings"]:
            print(f"  {f['level']:5} {f['code']}: {f['msg']}")
            if f["level"] == "ERROR":
                worst = 1
    p3d.dump(report, out / "check.json")

    if a.render:
        import render  # noqa: PLC0415

        for name, (mesh, _) in meshes.items():
            stem = f"{slug}-{name}" if name else slug
            for path in render.render_views(mesh, out / "renders", stem):
                print(f"  render: {path}")
    return worst


if __name__ == "__main__":
    sys.exit(main())
