"""Shared helpers for the print3d-workflow scripts. Imported, not run.

Everything here is about *where things are* and *how to load them*; the
checks themselves live in check.py, the exports in build.py.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
MESH_SUFFIXES = {".stl", ".3mf", ".obj", ".ply", ".off", ".glb"}
CAD_SUFFIXES = {".step", ".stp", ".brep"}


# --- locations ---------------------------------------------------------------

def workshop_dir() -> Path:
    """The user's own data: printers, materials, tolerances, costs, profiles.

    Lives outside the plugin so an update never overwrites it.
    """
    return Path(os.environ.get("PRINT3D_HOME", Path.home() / ".print3d-workflow")).expanduser()


def project_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())).resolve()


def parts_dir() -> Path:
    """Same order as scripts/part.sh: PRINT3D_PARTS_DIR, config.yaml's
    parts_dir, $CLAUDE_PROJECT_DIR/parts, ./parts."""
    env = os.environ.get("PRINT3D_PARTS_DIR")
    if env:
        return Path(env).expanduser().resolve()
    cfg = workshop_dir() / "config.yaml"
    if cfg.exists():
        m = re.search(r"^parts_dir:[ \t]*([^#\n]*)", cfg.read_text(encoding="utf-8"), re.M)
        value = m.group(1).strip().strip("'\"") if m else ""
        if value:
            return Path(value).expanduser().resolve()
    return project_dir() / "parts"


# --- yaml (pyyaml when present; the scripts run in the plugin's venv) ---------

def load_yaml(path: Path) -> dict:
    import yaml  # noqa: PLC0415

    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def workshop_config() -> dict:
    cfg = workshop_dir() / "config.yaml"
    return load_yaml(cfg) if cfg.exists() else {}


def printer_profile(name: str | None = None) -> dict:
    name = name or workshop_config().get("printer") or "ender3-v3"
    path = workshop_dir() / "printers" / f"{name}.yaml"
    if not path.exists():
        path = PLUGIN_ROOT / "templates" / "workshop" / "printers" / f"{name}.yaml"
    if not path.exists():
        die(f"no printer profile '{name}' in {workshop_dir() / 'printers'}")
    data = load_yaml(path)
    data.setdefault("name", name)
    return data


def material_profile(name: str | None = None) -> dict:
    name = (name or workshop_config().get("default_material") or "pla").lower()
    for base in (workshop_dir() / "materials", PLUGIN_ROOT / "templates" / "workshop" / "materials"):
        path = base / f"{name}.yaml"
        if path.exists():
            data = load_yaml(path)
            data.setdefault("name", name)
            return data
    die(f"no material profile '{name}' in {workshop_dir() / 'materials'}")
    return {}


# --- spec checks ---------------------------------------------------------------

CHECKS_RE = re.compile(r"^##\s+Checks\s*$.*?^```ya?ml\s*$(.*?)^```", re.S | re.M)


def spec_checks(part: Path) -> dict:
    """The machine-readable `## Checks` block of spec.md, or {}.

    The part-analyst writes it; check.py verifies the model against it, so a
    critical dimension is checked by code, not by the reviewer's eye.
    """
    spec = part / "spec.md"
    if not spec.exists():
        return {}
    m = CHECKS_RE.search(spec.read_text(encoding="utf-8"))
    if not m:
        return {}
    import yaml  # noqa: PLC0415

    return yaml.safe_load(m.group(1)) or {}


# --- meshes --------------------------------------------------------------------

def load_mesh(path: Path):
    """A single trimesh.Trimesh from any mesh or CAD file."""
    import trimesh  # noqa: PLC0415

    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in CAD_SUFFIXES:
        from build123d import import_step  # noqa: PLC0415

        return shape_to_mesh(import_step(str(path)))
    if suffix not in MESH_SUFFIXES:
        die(f"unsupported file type: {path.name}")
    loaded = trimesh.load(str(path), force="mesh", process=True)  # merges STL's duplicated vertices
    if isinstance(loaded, trimesh.Scene):
        loaded = loaded.to_mesh()
    return loaded


def shape_to_mesh(shape, tolerance: float = 0.01, angular: float = 0.1):
    """Tessellate a build123d shape into a trimesh.Trimesh (mm)."""
    import numpy as np  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    verts, tris = shape.tessellate(tolerance, angular)
    v = np.array([[p.X, p.Y, p.Z] for p in verts], dtype=float)
    f = np.array(tris, dtype=np.int64)
    mesh = trimesh.Trimesh(vertices=v, faces=f, process=True)
    mesh.merge_vertices()
    return mesh


def die(msg: str, code: int = 2) -> None:
    print(f"[print3d] {msg}", file=sys.stderr)
    sys.exit(code)


def dump(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
