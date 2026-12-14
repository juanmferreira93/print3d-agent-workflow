"""Photorealistic cover of a part, rendered by Blender (Cycles). Run by
Blender, not by the plugin's venv:

    blender -b -P render_photo.py -- <stl>[,<stl>…] <out.png> <W> <H> <samples>
        [--setting wall|table] [--color #RRGGBB] [--layer 0.2]
        [--up +Z] [--back +Y] [--props <part>/render/props.py] [--keep-samples]

(`python render_photo.py -- …` works too where `bpy` is installed as a module.)

- The STL is in print orientation (model-contract.md). `--up` and `--back`
  name the model axes that point up and toward the wall/back in the photo.
  Defaults: table → up +Z, back +Y (as printed); wall → back −Z (the face
  printed on the bed goes against the wall), up +Y.
- wall: the part's back face against a painted wall (roller texture lit
  almost grazing, so the wall's grain casts shadow). table: the part on a
  wooden shelf, a wall behind it out of focus.
- PLA: Principled BSDF, varied roughness, a little subsurface, and layer
  lines as a bump of |sin(2π·(z + 0.03·noise)/layer)| (mm).
- Camera 3/4 from the upper left, framed so the whole part fits at any
  aspect (4:3 web cover, 3:4 app cover); f/3.2, focus on the front face.
- GPU: OptiX, then CUDA, HIP, Metal, oneAPI; else CPU (where samples above
  256 are capped at 256 unless --keep-samples). It prints what it used.
- Writes a 16-bit PNG; scripts/postfx.py turns it into the JPG to upload.
  Cycles' progress goes to <out>.log, not to the terminal.

Props: when --props names a file defining `add_props(ctx)`, it is called
once the scene is built. ctx has: bpy, scene, part (the object), bounds
(min, max: world Vectors in metres), setting, wall and table (objects or
None), mm (0.001), and pla(hex) / matte(rgb, roughness) material factories.
"""
from __future__ import annotations

import glob
import warnings
import math
import os
import sys
import time
from types import SimpleNamespace

import bpy
from mathutils import Matrix, Vector

AXES = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
MM = 0.001
warnings.filterwarnings("ignore", category=DeprecationWarning)  # use_nodes: gone in Blender 6, harmless in 4–5


def die(msg: str) -> None:
    print(f"[print3d] render_photo: {msg}", file=sys.stderr)
    sys.exit(2)


def parse_args(argv: list[str]) -> SimpleNamespace:
    args = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    pos, opt = [], {"setting": "table", "color": "#E8833A", "layer": "0.2", "up": None, "back": None,
                    "props": None, "keep-samples": False}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--keep-samples":
            opt["keep-samples"] = True
        elif a.startswith("--") and a[2:] in opt:
            if i + 1 >= len(args):
                die(f"{a} needs a value")
            opt[a[2:]] = args[i + 1]
            i += 1
        elif a.startswith("--"):
            die(f"unknown option {a}")
        else:
            pos.append(a)
        i += 1
    if len(pos) != 5:
        die("usage: -- <stl>[,<stl>…] <out.png> <W> <H> <samples> [--setting wall|table] [--color #hex] "
            "[--layer mm] [--up AXIS] [--back AXIS] [--props file] [--keep-samples]")
    if opt["setting"] not in ("wall", "table"):
        die("--setting is wall or table")
    wall = opt["setting"] == "wall"
    up = (opt["up"] or ("+Y" if wall else "+Z")).upper()
    back = (opt["back"] or ("-Z" if wall else "+Y")).upper()
    if up not in AXES or back not in AXES:
        die("--up and --back are one of +X -X +Y -Y +Z -Z")
    if abs(Vector(AXES[up]).dot(Vector(AXES[back]))) > 0.5:
        die(f"--up {up} and --back {back} must be perpendicular")
    return SimpleNamespace(stls=pos[0].split(","), out=os.path.abspath(pos[1]), width=int(pos[2]),
                           height=int(pos[3]), samples=int(pos[4]), setting=opt["setting"],
                           color=opt["color"], layer=float(opt["layer"]), up=up, back=back,
                           props=opt["props"], keep_samples=opt["keep-samples"])


def srgb(hexcolor: str) -> tuple[float, float, float, float]:
    c = hexcolor.lstrip("#")
    if len(c) != 6:
        die(f"--color {hexcolor}: use #RRGGBB")
    lin = []
    for i in (0, 2, 4):
        v = int(c[i:i + 2], 16) / 255
        lin.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (*lin, 1.0)


# --- nodes ----------------------------------------------------------------------

class Graph:
    """A thin helper over a material's node tree."""

    def __init__(self, name: str):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nodes = self.mat.node_tree.nodes
        self.links = self.mat.node_tree.links
        self.nodes.clear()
        self.out = self.node("ShaderNodeOutputMaterial")
        self.bsdf = self.node("ShaderNodeBsdfPrincipled")
        self.link(self.bsdf.outputs["BSDF"], self.out.inputs["Surface"])

    def node(self, kind: str, **props):
        n = self.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.links.new(a, b)

    def math(self, op: str, a, b=None):
        n = self.node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.link(v, n.inputs[i])
        return n.outputs[0]

    def noise(self, vector, scale: float, detail: float = 2.0, roughness: float = 0.5):
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = roughness
        self.link(vector, n.inputs["Vector"])
        return n.outputs["Fac"]

    def map_range(self, value, lo: float, hi: float):
        n = self.node("ShaderNodeMapRange")
        self.link(value, n.inputs["Value"])
        n.inputs["To Min"].default_value = lo
        n.inputs["To Max"].default_value = hi
        return n.outputs["Result"]

    def coords(self, kind: str = "Object"):
        return self.node("ShaderNodeTexCoord").outputs[kind]

    def bump(self, height, strength: float, distance: float):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = distance
        self.link(height, n.inputs["Height"])
        self.link(n.outputs["Normal"], self.bsdf.inputs["Normal"])

    def set(self, name: str, value):
        if name in self.bsdf.inputs:
            self.bsdf.inputs[name].default_value = value


def pla_material(hexcolor: str, layer_mm: float, name: str = "PLA"):
    g = Graph(name)
    g.set("Base Color", srgb(hexcolor))
    g.set("Specular IOR Level", 0.55)
    g.set("Subsurface Weight", 0.12)
    g.set("Subsurface Radius", (1.2, 0.45, 0.2))
    g.set("Subsurface Scale", 0.002)
    obj = g.coords("Object")
    g.link(g.map_range(g.noise(obj, 40.0, 3.0), 0.34, 0.48), g.bsdf.inputs["Roughness"])
    # Layer lines along Z, in mm, with a little wobble from one layer to the next.
    sep = g.node("ShaderNodeSeparateXYZ")
    g.link(obj, sep.inputs["Vector"])
    z_mm = g.math("MULTIPLY", sep.outputs["Z"], 1000.0)
    scaled = g.node("ShaderNodeVectorMath", operation="SCALE")
    g.link(obj, scaled.inputs[0])
    scaled.inputs["Scale"].default_value = 1000.0  # noise in mm space
    wobble = g.math("MULTIPLY", g.noise(scaled.outputs["Vector"], 0.5, 2.0), 0.03)
    phase = g.math("DIVIDE", g.math("ADD", z_mm, wobble), max(layer_mm, 0.01))
    height = g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", phase, 2 * math.pi)))
    g.bump(height, 0.45, 0.00005)
    return g.mat


def matte_material(rgb, roughness: float = 0.7, name: str = "Matte"):
    g = Graph(name)
    g.set("Base Color", (*rgb, 1.0))
    g.set("Roughness", roughness)
    return g.mat


def wall_material():
    """Roller-painted wall: grains, grit and trowel waviness, light tone patches."""
    g = Graph("Wall")
    obj = g.coords("Object")
    vor = g.node("ShaderNodeTexVoronoi", feature="SMOOTH_F1")
    vor.inputs["Scale"].default_value = 650.0  # ~1.5 mm grains (object space is metres)
    g.link(obj, vor.inputs["Vector"])
    grit = g.noise(obj, 2200.0, 1.0)
    wave = g.noise(obj, 7.0, 2.0)
    height = g.math("ADD", g.math("MULTIPLY", vor.outputs["Distance"], 0.6),
                    g.math("ADD", g.math("MULTIPLY", grit, 0.25), g.math("MULTIPLY", wave, 0.35)))
    g.bump(height, 0.55, 0.0007)
    mix = g.node("ShaderNodeMix", data_type="RGBA")
    g.link(g.map_range(g.noise(obj, 2.2, 2.0), 0.0, 0.10), mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.80, 0.78, 0.74, 1.0)
    mix.inputs["B"].default_value = (0.66, 0.62, 0.56, 1.0)
    g.link(mix.outputs["Result"], g.bsdf.inputs["Base Color"])
    g.link(g.map_range(g.noise(obj, 9.0, 2.0), 0.80, 0.94), g.bsdf.inputs["Roughness"])
    return g.mat


def wood_material():
    """An oak shelf: grain lines a few mm apart along X, distorted, satin."""
    g = Graph("Wood")
    obj = g.coords("Object")
    stretch = g.node("ShaderNodeMapping")  # long fibres: squash Y, so grain runs along X
    stretch.inputs["Scale"].default_value = (0.08, 1.0, 1.0)
    g.link(obj, stretch.inputs["Vector"])
    wave = g.node("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y")
    wave.inputs["Scale"].default_value = 120.0  # about 5 mm from line to line
    wave.inputs["Distortion"].default_value = 14.0
    wave.inputs["Detail"].default_value = 5.0
    wave.inputs["Detail Scale"].default_value = 2.5
    g.link(stretch.outputs["Vector"], wave.inputs["Vector"])
    mix = g.node("ShaderNodeMix", data_type="RGBA")
    figure = g.math("MULTIPLY", wave.outputs["Fac"], g.map_range(g.noise(stretch.outputs["Vector"], 18.0, 3.0), 0.55, 1.0))
    g.link(figure, mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.20, 0.11, 0.05, 1.0)
    mix.inputs["B"].default_value = (0.36, 0.22, 0.11, 1.0)
    g.link(mix.outputs["Result"], g.bsdf.inputs["Base Color"])
    g.link(g.map_range(g.noise(obj, 30.0, 2.0), 0.45, 0.6), g.bsdf.inputs["Roughness"])
    g.bump(g.noise(obj, 900.0, 1.0), 0.15, 0.0002)
    return g.mat


# --- scene ----------------------------------------------------------------------

def import_part(stls: list[str], up: str, back: str):
    objs = []
    for path in stls:
        if not os.path.exists(path):
            die(f"no such STL: {path}")
        before = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=os.path.abspath(path), global_scale=MM)
        objs += [o for o in bpy.data.objects if o not in before]
    # The importer may keep the mm→m scale on the object: bake it into the mesh.
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # Several bodies stand side by side along the model's X, as on the bed.
    x = 0.0
    for o in objs:
        lo = min(v.co.x for v in o.data.vertices)
        hi = max(v.co.x for v in o.data.vertices)
        o.location.x += x - lo
        x += (hi - lo) * 1.12
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    part = bpy.context.view_layer.objects.active
    part.name = "Part"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # Model axes → world: up → +Z, back → +Y (toward the wall). The rotation
    # stays on the object, so its Object coordinates are the print axes and
    # the layer lines run where the printer laid them.
    u, b = Vector(AXES[up]), Vector(AXES[back])
    part.rotation_mode = "QUATERNION"
    part.rotation_quaternion = Matrix((b.cross(u), b, u)).to_quaternion()
    bpy.context.view_layer.update()
    bpy.ops.object.shade_smooth()
    split = part.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    split.split_angle = math.radians(35)
    return part


def bounds(*objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def plane(name: str, size: float, location, rotation, material):
    bpy.ops.mesh.primitive_plane_add(size=size, location=location, rotation=rotation)
    p = bpy.context.active_object
    p.name = name
    p.data.materials.append(material)
    return p


def area_light(name, location, target, energy, size, size_y, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = size, size_y
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    return obj


def world_light(scene):
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    bg = nodes.get("Background") or nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.25
    hdri = None
    try:
        base = bpy.utils.system_resource("DATAFILES", path="studiolights/world")
        if base and os.path.exists(os.path.join(base, "interior.exr")):
            hdri = os.path.join(base, "interior.exr")
    except Exception:  # noqa: BLE001
        pass
    if hdri is None:
        root = os.path.dirname(bpy.app.binary_path or "")
        found = glob.glob(os.path.join(root, "*", "datafiles", "studiolights", "world", "interior.exr"))
        hdri = found[0] if found else None
    if hdri:
        env = nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri)
        links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1.0)
        print("[print3d] render_photo: no interior.exr in Blender's datafiles; a grey world instead")


def build_scene(a):
    scene = bpy.context.scene
    part = import_part(a.stls, a.up, a.back)
    part.data.materials.clear()
    part.data.materials.append(pla_material(a.color, a.layer))
    lo, hi = bounds(part)
    size = hi - lo
    wall = table = None
    if a.setting == "wall":
        # The back face against the wall (the plane y = 0), centred on x and z.
        part.location = (-(lo.x + hi.x) / 2, -hi.y, -(lo.z + hi.z) / 2)
        wall = plane("Wall", 6.0, (0, 0, 0), (math.pi / 2, 0, 0), wall_material())
    else:
        # On a shelf (z = 0), a wall well behind it.
        part.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
        table = plane("Shelf", 6.0, (0, 0, 0), (0, 0, 0), wood_material())
        back = size.y / 2 + max(0.25, 2.5 * max(size))
        wall = plane("Wall", 8.0, (0, back, 0), (math.pi / 2, 0, 0), wall_material())
    bpy.context.view_layer.update()
    lo, hi = bounds(part)
    center = (lo + hi) / 2

    world_light(scene)
    if a.setting == "wall":  # 16 cm off the wall (y = 0): the light grazes the paint
        win = Vector((center.x - 0.80, -0.16, center.z + 0.42))
    else:
        win = center + Vector((-0.80, -0.30, 0.60))
    energy = 70.0 if a.setting == "wall" else 40.0  # less on the shelf: it bounces warm light back
    area_light("Window", win, center, energy, 0.45, 0.9, (1.0, 0.91, 0.80))
    area_light("Fill", center + Vector((0.9, -0.9, 0.25)), center, 8.0, 1.0, 1.0, (0.84, 0.9, 1.0))
    return scene, part, (lo, hi), wall, table


def camera(scene, a, lo, hi, part_box):
    """Frames lo..hi (the part and its props); focuses on the part's front."""
    center = (lo + hi) / 2
    data = bpy.data.cameras.new("Camera")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 24.0
    aspect = a.width / a.height
    data.lens = 40.0 * min(1.0, aspect) + (2.0 if aspect < 1 else 0.0)
    cam = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    vfov = 2 * math.atan(12.0 / data.lens)
    hfov = 2 * math.atan(12.0 * aspect / data.lens)
    radius = (hi - lo).length / 2
    dist = radius / math.sin(min(vfov, hfov) / 2) * 1.02
    direction = Vector((-0.55, -1.0, 0.45 if a.setting == "wall" else 0.55)).normalized()
    cam.location = center + direction * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    data.clip_start, data.clip_end = 0.001, 100.0
    plo, phi = part_box
    front = Vector(((plo.x + phi.x) / 2, plo.y, (plo.z + phi.z) / 2))  # focus on the part's front face
    data.dof.use_dof = True
    data.dof.focus_distance = (front - cam.location).length
    data.dof.aperture_fstop = 3.2
    data.dof.aperture_blades = 7
    return cam


def pick_device(scene) -> str:
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        scene.cycles.device = "CPU"
        return "CPU (Cycles preferences not found)"
    for backend in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        try:
            prefs.get_devices()
        except Exception:  # noqa: BLE001
            continue
        devices = [d for d in prefs.devices if d.type == backend]
        if not devices:
            continue
        for d in prefs.devices:
            d.use = d.type == backend
        scene.cycles.device = "GPU"
        return f"GPU {backend}: " + ", ".join(d.name for d in devices)
    scene.cycles.device = "CPU"
    return "CPU (no OptiX/CUDA/HIP/Metal/oneAPI device; inside Claude Code's sandbox /dev/nvidia* is hidden)"


def render_settings(scene, a, device: str) -> int:
    scene.render.engine = "CYCLES"
    samples = a.samples
    if device.startswith("CPU") and samples > 256 and not a.keep_samples:
        print(f"[print3d] render_photo: CPU render: {samples} samples capped at 256 (--keep-samples to keep them)")
        samples = 256
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.005
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = a.width, a.height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    vs = scene.view_settings
    for transform in ("Khronos PBR Neutral", "AgX", "Filmic"):
        try:
            vs.view_transform = transform
            break
        except TypeError:
            continue
    vs.look = "None"
    vs.exposure = 0.0
    vs.gamma = 1.0
    img = scene.render.image_settings
    img.file_format = "PNG"
    img.color_mode = "RGB"
    img.color_depth = "16"
    scene.render.filepath = a.out
    return samples


def run_props(a, scene, part, box, wall, table) -> list:
    """Runs the part's props script; returns the objects it added."""
    if not a.props:
        return []
    if not os.path.exists(a.props):
        die(f"--props {a.props} does not exist")
    ctx = SimpleNamespace(bpy=bpy, scene=scene, part=part, bounds=box, setting=a.setting, wall=wall, table=table,
                          mm=MM, pla=lambda hexcolor, name="PLA prop": pla_material(hexcolor, a.layer, name),
                          matte=lambda rgb, roughness=0.7, name="Matte prop": matte_material(rgb, roughness, name))
    namespace = {"__file__": a.props, "__name__": "print3d_props"}
    with open(a.props, encoding="utf-8") as fh:
        exec(compile(fh.read(), a.props, "exec"), namespace)  # noqa: S102 — the part's own props script
    if "add_props" not in namespace:
        die(f"{a.props} defines no add_props(ctx)")
    before = set(bpy.data.objects)
    namespace["add_props"](ctx)
    bpy.context.view_layer.update()
    added = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    print(f"[print3d] render_photo: props from {a.props} ({len(added)} objects)")
    return added


def render_quietly(log_path: str) -> None:
    """Cycles prints progress on fd 1: send it to a log file."""
    sys.stdout.flush()
    saved = os.dup(1)
    with open(log_path, "w") as log:
        os.dup2(log.fileno(), 1)
        try:
            bpy.ops.render.render(write_still=True)
        finally:
            sys.stdout.flush()
            os.dup2(saved, 1)
            os.close(saved)


def main() -> None:
    a = parse_args(sys.argv)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, part, box, wall, table = build_scene(a)
    props = run_props(a, scene, part, box, wall, table)
    camera(scene, a, *bounds(part, *props), box)  # frame the part and its props
    device = pick_device(scene)
    samples = render_settings(scene, a, device)
    print(f"[print3d] render_photo: Blender {bpy.app.version_string}, {device}, {samples} samples, "
          f"{a.width}×{a.height}, setting {a.setting}, up {a.up}, back {a.back}, "
          f"view {scene.view_settings.view_transform}")
    t0 = time.time()
    render_quietly(os.path.splitext(a.out)[0] + ".log")
    if not os.path.exists(a.out):
        die(f"Blender wrote no image; see {os.path.splitext(a.out)[0]}.log")
    print(f"[print3d] render_photo: {a.out} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
