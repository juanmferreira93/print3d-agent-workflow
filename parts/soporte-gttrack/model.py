"""Soporte fijo de la cuna del celular para el caño de 35 del GT Track. Spec: spec.md.

Cuerpos: `prueba` (solo la C), `encastre` (solo la canaleta, con la inclinación de `soporte`) y
`soporte` (C + brazo + canaleta, una pieza).
Ejes del caño (los de impresión): X = x, lateral, + hacia la izquierda del conductor, 0 en el centro
del caño; Y = b, + hacia el conductor; Z = t, a lo largo del caño, 0 en el extremo inferior de la C.
Ejes de la canaleta: c = hacia la izquierda de la cuna, s = del conductor al fondo, h = sobre el piso.
`soporte` y `encastre` se exportan girados sobre la cama; `bed_pose` da ese giro.
"""
from math import asin, atan2, cos, hypot, radians, sin, sqrt, tan

from build123d import *

PARAMS = dict(
    # --- posición del celular: lo único que se cambia al volver a medir ---
    inclinacion=37.3,       # request.md, Medidas del usuario — ° desde la vertical, arriba hacia el conductor (0 a 45)
    altura=150.0,           # request.md, Medidas del usuario — centro del celular sobre R (120 a 200)
    alcance=165.0,          # spec Parámetros — centro del celular a la izquierda de R (130 a 200)
    giro=20.0,              # spec Parámetros — ° de la pantalla hacia el conductor (0 a 22)
    fondo=0.0,              # spec Parámetros — hacia el conductor (+); cambiarlo exige revisar otra vez
    caida_lateral=0.0,      # spec Parámetros — ° si el caño, visto de frente, se va arriba a la izquierda (+) (−3 a 3)
    phone_h=50.24,          # centro del celular sobre el piso de la canaleta, medido en la cuna
    phone_s=19.0,           # ídem, desde el frente de la canaleta
    # --- caño y C: compartidos por prueba y soporte ---
    tube_w=35.0,            # spec Interfaces — caño interior
    tube_gap=0.4,           # spec #1, tolerances: loose — por lado
    c_t=12.0,               # spec #2 — de la cara del caño al apoyo de la arandela
    m8_hole=11.0,           # spec #3 — en gota
    m8_pitch=30.0,          # spec #3 — dos agujeros de 15 mm
    groove_w=20.0,          # spec #5 — canal para las roscas
    groove_d=2.0,           # spec #5
    c_below=15.0,           # spec #6 (13 a 15) — bajo el tornillo inferior
    c_above=13.0,           # spec #7 (≤ 13) — lengüeta central, sobre el tornillo superior
    c_above_side=8.0,       # spec #7 (≤ 8) — costados y todo lo que queda afuera del caño
    tab_half=8.0,           # medio ancho de la lengüeta arriba; baja a 45° hasta los costados
    embrace=30.0,           # spec #8 (25 a 32) — cuánto abraza `soporte`
    embrace_test=15.0,      # spec Primera prueba — costados cortos de la prueba
    side_t=5.5,             # spec #9 (5 a 6)
    entry=1.5,              # chaflán de entrada de los costados
    arrow_w=6.0,            # flecha "arriba" grabada en el frente
    arrow_h=13.0,
    arrow_x=-16.0,
    arrow_depth=0.6,        # tolerances: text_emboss_mm
    edge=2.0,               # spec Printer constraints — chaflán ≥ 2 hacia la pierna; el mismo en todo el brazo
    foot=0.5,               # spec Printer constraints — chaflán de cama (0.4 a 0.6)
    slope=0.92,             # avance del chaflán de cama por mm de alto: apenas más parado que 45°
    # --- brazo ---
    arm_t=20.0,             # spec #28 (≥ 18)
    lean=44.5,              # ° desde la vertical de lo que sube en voladizo (≤ 45)
    plate_x=37.5,           # spec #27 — lo que sube más que los costados de la C empieza acá
    foot_min=40.0,          # apoyo mínimo del brazo en la cama, desde la C
    knee_r=20.0,            # radio donde el brazo deja la altura de la C y empieza a subir
    gusset=16.0,            # cartela en planta entre el costado de la C y el brazo, a lo largo del brazo
    arm_under=3.0,          # el canto de arriba del brazo llega a la canaleta esta altura bajo el piso
    # --- canaleta del arco RS50 ---
    ch_mouth=30.0,          # spec #19
    ch_floor=42.0,          # spec #19
    ch_h=6.0,               # spec #19
    ch_stop=3.0,            # spec #20
    stop_edge=1.0,          # chaflán del canto delantero del tope: sin él cada capa termina en una punta fina
    ch_len=48.0,            # spec #20
    ch_under=6.5,           # spec #25 (≥ 6) — material bajo el piso
    ch_lead_s=45.0,         # spec Segunda prueba (≥ 45) — s donde la boca empieza a abrirse a 45°, como guía de entrada
    pin_d=6.0,              # spec #21 — gota, punta hacia +s
    pin_s=8.0,              # spec #21
    pin_depth=5.0,          # spec #22 (≥ 4.5)
    pin_under=3.5,          # spec #25 (≥ 3) — material bajo el agujero del perno
    rail_half=31.2,         # spec #23 y #30 — con el chaflán queda plano hasta 29.2; raíz de 10.2
    rail_edge=4.0,          # canto recto de los rieles, antes de los 45°
    column_s=24.0,          # s del piso por donde pasa el eje de la pared
    # --- encastre ---
    test_base=1.0,          # la cama de `encastre` corta la canaleta esta altura bajo su canto más bajo
    # --- cama ---
    bed=214.0,              # spec Printer constraints — lado útil
    bed_h=250.0,            # printers/ender3-v3.yaml
)


def m8_z(p):
    return p["c_below"], p["c_below"] + p["m8_pitch"]


# ---------------------------------------------------------------- prismas

def _prism(points, a0, a1, axis):
    """Prisma de a0 a a1 a lo largo de un eje. Perfil: X → (y, z); Y → (x, z); Z → (x, y)."""
    to3, d = {"X": (lambda u, v: (0, u, v), (1, 0, 0)), "Y": (lambda u, v: (u, 0, v), (0, 1, 0)),
              "Z": (lambda u, v: (u, v, 0), (0, 0, 1))}[axis]
    face = make_face(Polyline(*[to3(u, v) for u, v in points], close=True))
    return Pos(*[a0 * k for k in d]) * extrude(face, amount=a1 - a0, dir=d)


def _drop(d, a0, a1, u, z, axis):
    """Agujero horizontal en gota, techo a 45° hacia +Z."""
    r = d / 2
    k = r / sqrt(2)
    if axis == "X":
        at = lambda du, dz: Vector(a0, u + du, z + dz)
        dirn = (1, 0, 0)
    else:
        at = lambda du, dz: Vector(u + du, a0, z + dz)
        dirn = (0, 1, 0)
    outline = Wire([ThreePointArc(at(k, k), at(0, -r), at(-k, k)), Line(at(-k, k), at(0, r * sqrt(2))),
                    Line(at(0, r * sqrt(2)), at(k, k))])
    return extrude(Face(outline), amount=a1 - a0, dir=dirn)


# ---------------------------------------------------------------- C

def _c_body(p, embrace):
    """La C: única geometría de contacto con el caño, para prueba y soporte."""
    half, wi = p["tube_w"] / 2, p["tube_w"] / 2 + p["tube_gap"]
    wo, front = wi + p["side_t"], half + p["c_t"]
    back = half - embrace
    z0, z1 = m8_z(p)
    zs, zt = z1 + p["c_above_side"], z1 + p["c_above"]
    e, k = p["edge"], p["entry"]
    plan = [(-wo + e, front), (wo - e, front), (wo, front - e), (wo, back + k), (wo - k, back), (wi + k, back),
            (wi, back + k), (wi, half), (-wi, half), (-wi, back + k), (-wi - k, back), (-wo + k, back),
            (-wo, back + k), (-wo, front - e)]
    body = _prism(plan, 0, zs, "Z")
    t = p["tab_half"]
    body += _prism([(-t - zt + zs, zs - 1), (t + zt - zs, zs - 1), (t + zt - zs, zs), (t, zt), (-t, zt),
                    (-t - zt + zs, zs)], half + p["groove_d"], front, "Y")
    # aristas de arriba y de abajo del frente, hacia la pierna; la lengüeta es asiento de arandela
    body -= _prism([(front - e, -1), (front + 1, -1), (front + 1, e + 1), (front, e), (front - e, 0)], -60, 60, "X")
    x_t = t + zt - zs
    for sg in (1, -1):
        body -= _prism([(front - e, zs), (front, zs - e), (front + 1, zs - e - 1), (front + 1, zs + 1),
                        (front - e, zs + 1)], *sorted((sg * x_t, sg * 60)), "X")
    return body


def _c_cuts(p):
    half, front = p["tube_w"] / 2, p["tube_w"] / 2 + p["c_t"]
    g = p["groove_w"] / 2
    cuts = [_prism([(-g, half - 1), (g, half - 1), (g, half + p["groove_d"]), (-g, half + p["groove_d"])], -1, 200, "Z")]
    cuts += [_drop(p["m8_hole"], 0, front + 1, 0, z, "Y") for z in m8_z(p)]
    w, h, x = p["arrow_w"] / 2, p["arrow_h"], p["arrow_x"]
    z = p["c_below"] + p["m8_pitch"] / 2 - h / 2
    cuts.append(_prism([(x - w / 3, z), (x + w / 3, z), (x + w / 3, z + h - w), (x + w, z + h - w), (x, z + h),
                        (x - w, z + h - w), (x - w / 3, z + h - w)], front - p["arrow_depth"], front + 1, "Y"))
    return cuts


def _bevel(p, body, size, y_max=1e9):
    """Chaflán en todas las aristas de la cara apoyada en z = 0 (con centro en y < y_max), de `size` de
    alto y apenas más parado que 45°."""
    bottom = body.faces().sort_by(Axis.Z)[0]
    return chamfer([ed for ed in bottom.edges() if ed.center().Y < y_max], size * p["slope"], size, reference=bottom)


def _foot_c(p, body):
    """Chaflán de cama de la C, salvo la arista del frente, que ya tiene uno mayor."""
    return _bevel(p, body, p["foot"], p["tube_w"] / 2 + p["c_t"] - p["edge"] - 0.01)


def test_c(p):
    return _foot_c(p, _c_body(p, p["embrace_test"]) - _c_cuts(p))


# ---------------------------------------------------------------- posición

def frame(p):
    """Canaleta en los ejes del caño: origen `o` (c = s = h = 0) y direcciones unitarias c, s, h."""
    a, f, g = (radians(p[k]) for k in ("inclinacion", "caida_lateral", "giro"))
    left = Vector(cos(f), -sin(a) * sin(f), cos(a) * sin(f))        # izquierda del conductor, horizontal
    front = Vector(0, cos(a), sin(a))                               # hacia el conductor, horizontal
    up = Vector(-sin(f), -sin(a) * cos(f), cos(a) * cos(f))         # vertical real
    ref = Vector(0, p["tube_w"] / 2, p["c_below"] + p["m8_pitch"] / 2)
    phone = ref + up * p["altura"] + left * p["alcance"] + front * p["fondo"]
    s = left * sin(g) - front * cos(g)
    return dict(o=phone - up * p["phone_h"] - s * p["phone_s"], c=left * cos(g) + front * sin(g), s=s, h=up,
                left=left, front=front, ref=ref, phone=phone)


def _cut(body, point, normal):
    """Saca lo que está del lado de `normal` del plano que pasa por `point`."""
    return split(body, bisect_by=Plane(origin=point, z_dir=normal), keep=Keep.BOTTOM)


def _wall_line(p):
    """Pared del brazo en planta: punto f donde deja el frente de la C, dirección u, normal delantera n y
    ángulo. El eje de la pared pasa por el centro de la canaleta."""
    fr = frame(p)
    q = fr["o"] + fr["s"] * p["column_s"]
    f = Vector(p["tube_w"] / 2 + p["tube_gap"] + p["side_t"] - p["edge"], p["tube_w"] / 2 + p["c_t"], 0)
    dx, dy = q.X - f.X, q.Y - f.Y
    a = -atan2(dy, dx) - asin(p["arm_t"] / 2 / hypot(dx, dy))
    return f, Vector(cos(a), -sin(a), 0), Vector(sin(a), cos(a), 0), a


# ---------------------------------------------------------------- soporte

def _channel_block(p):
    """Bloque de la canaleta, sin la ranura, ensanchado a 45° desde la pared. Devuelve también los planos
    que cierran la pared por afuera, el plano a 45° del borde inferior y el bloque de abajo sin ensanches,
    que rellena la cuña entre el canto de arriba del brazo y el ensanche."""
    fr, t = frame(p), Vector(0, 0, 1)
    f, u, n, _ = _wall_line(p)
    r, l, e, top = p["rail_half"], p["ch_len"], p["edge"], p["ch_h"]

    def at(c, s, h):
        return fr["o"] + fr["c"] * c + fr["s"] * s + fr["h"] * h

    block = Pos(*at(0, l / 2, 0)) * Box(600, 600, 600)
    upper = _cut(_cut(block, at(0, 0, 0), -fr["h"]), at(0, 0, top), fr["h"])
    lower = _cut(_cut(block, at(0, 0, 0), fr["h"]), Vector(0, 0, 0), -t)
    # contorno del bloque: (punto, normal) en (c, s), con las cuatro esquinas achaflanadas
    sides = [((r, 0), (1, 0)), ((-r, 0), (-1, 0)), ((0, l), (0, 1)), ((0, 0), (0, -1))]
    sides += [((sg * r, s), (sg, ns)) for sg in (1, -1) for s, ns in ((l - e, 1), (e, -1))]
    outer = []
    for (c, s), (nc, ns) in sides:
        normal = (fr["c"] * nc + fr["s"] * ns).normalized()
        upper = _cut(upper, at(c, s, 0), normal)
        if normal.Z < 0:                            # la cara que quedaría en voladizo baja derecho desde el piso
            across = (fr["s"] * nc - fr["c"] * ns).cross(t).normalized()
            normal = across if across.dot(normal) > 0 else -across
        lower = _cut(lower, at(c, s, 0), normal)
        if normal.dot(u) > 1e-6:
            outer.append((at(c, s, 0), normal))
    for sg in (1, -1):
        upper = _cut(upper, at(sg * (r - e), 0, top), fr["c"] * sg + fr["h"])
    upper = _cut(upper, at(0, p["stop_edge"], top), fr["h"] - fr["s"])
    # lo que tiene que quedar adentro del ensanche: cantos de los rieles, piso y agujero del perno
    m, hf, rp = p["ch_floor"] / 2, top - p["rail_edge"], p["pin_d"] / 2
    keep = [at(sg * c, s, hf) for sg in (1, -1) for c, s in ((r, e), (r - e, 0), (r, l - e), (r - e, l))]
    keep += [at(sg * m, s, -p["ch_under"]) for sg in (1, -1) for s in (0, l)]
    keep += [at(c, p["pin_s"] + s, -p["pin_depth"] - p["pin_under"])
             for c, s in ((rp, 0), (-rp, 0), (0, -rp), (0, rp * sqrt(2)))]
    k = radians(p["lean"])
    lean = lambda d: d * cos(k) - t * sin(k)
    # cada ensanche nace de su cara de la pared; el otro no puede cortarlo antes de llegar a ella
    feet = []
    for d, face in ((n, f), (-n, f - n * p["arm_t"])):
        far = max(lean(d).dot(v) for v in keep)
        feet.append(face + t * ((lean(d).dot(face) - far) / sin(k)))
    core = lower
    for d in (n, -n, u):
        normal = lean(d)
        under = (max(keep if d is u else keep + feet, key=normal.dot), normal)
        upper, lower = _cut(upper, *under), _cut(lower, *under)
    # la quilla de la pared sobresale lo que mide su chaflán, para que el ensanche nazca de su cara plana
    under = (under[0] + under[1] * (e + 0.2), under[1])
    return upper + lower, outer, under, core


def _wall(p, under, core):
    """Pared parada en la cama, de la C a la canaleta, con el mismo chaflán en todas sus aristas. Bajo la
    canaleta (`core`) sube a pleno espesor hasta el ensanche: sin eso queda una entalla en V."""
    fr, e, w = frame(p), p["edge"], p["arm_t"]
    f, u, n, a = _wall_line(p)
    zs = m8_z(p)[1] + p["c_above_side"]
    # el borde inferior sigue el plano `under`, o sube más parado si así apoya al menos foot_min
    reach, k = (under[0] - f).dot(u), tan(radians(p["lean"]))
    foot, far = max(reach - under[0].Z * k, p["foot_min"]), reach + 60
    k = (reach - foot) / under[0].Z
    knee = (p["plate_x"] + w * sin(a) - f.X) / cos(a) + p["knee_r"] / 2
    mid = fr["o"] + fr["s"] * p["column_s"]
    uc = (mid - f).dot(u)
    zc = min(mid.Z - (p["arm_under"] + (n * v).dot(fr["h"])) / fr["h"].Z for v in (w / 2, -w / 2))
    pl = Plane(origin=f, x_dir=u, z_dir=-n)
    pts = [(-30, 0), (foot, 0), (far, (far - foot) / k), (far, 400), (uc, 400), (uc, zc), (knee, zs), (-30, zs)]
    wall = extrude(make_face(Polyline(*[pl.from_local_coords((x, y, 0)) for x, y in pts], close=True)), amount=w, dir=-n)
    at_knee = pl.from_local_coords((knee, zs, w / 2))
    if p["knee_r"] * tan(abs(atan2(zc - zs, uc - knee)) / 2) > 1.5:   # con un quiebre menor no hace falta
        wall = fillet([ed for ed in wall.edges() if (ed.center() - at_knee).length < 0.01], p["knee_r"])
    # el chaflán de cama es fino atrás; adelante sigue el de la C
    depth = lambda ed: (ed.center() - f).dot(n)
    wall = chamfer([ed for ed in wall.edges() if abs(depth(ed)) < 0.01], e)
    rear = [ed for ed in wall.edges() if abs(depth(ed) + w) < 0.01]
    bed = [ed for ed in rear if ed.bounding_box().max.Z < 0.01]
    wall = chamfer([ed for ed in rear if ed not in bed], e)
    wall = chamfer([ed for ed in wall.edges() if ed.bounding_box().max.Z < 0.01 and abs(depth(ed) + w) < 0.01], p["foot"])
    fill = [(knee, zs - 2 * e), (uc, zc - 2 * e), (uc, 400), (knee, 400)]     # 2e: tapa también el chaflán
    fill = extrude(make_face(Polyline(*[pl.from_local_coords((x, y, 0)) for x, y in fill], close=True)), amount=w, dir=-n)
    return wall + (fill & core)


def _gusset(p):
    """Cartela en planta: une todo el costado de la C con la cara trasera del brazo."""
    f, u, n, _ = _wall_line(p)
    zs, e = m8_z(p)[1] + p["c_above_side"], p["edge"]
    wo = p["tube_w"] / 2 + p["tube_gap"] + p["side_t"]
    a = Vector(wo, p["tube_w"] / 2 - p["embrace"] + p["entry"] + 1, 0)
    wall_rear = lambda x: f - n * p["arm_t"] + u * ((x - f.X + n.X * p["arm_t"]) / u.X)
    b = wall_rear(wo) + u * p["gusset"]
    d = (b - a).normalized()
    pts = [a - d * 2, b + d * 8, f + u * 10 - n * 5, Vector(wo - 2, p["tube_w"] / 2, 0)]
    body = extrude(make_face(Polyline(*pts, close=True)), amount=zs, dir=(0, 0, 1))
    for ed_z, size in ((zs, e), (0, p["foot"])):
        ed = [x for x in body.edges() if abs(x.center().Z - ed_z) < 0.01 and abs((x.center() - a).cross(d).Z) < 0.01]
        body = chamfer(ed, size)
    return body


def _channel_cuts(p):
    """Ranura de cola de milano, su boca de entrada y agujero del perno, en los ejes de la canaleta (X = −c, Y = s, Z = h)."""
    m, f, h, l = p["ch_mouth"] / 2, p["ch_floor"] / 2, p["ch_h"], p["ch_len"]
    s0 = p["ch_lead_s"]
    o = 1.0                                         # la herramienta sigue el flanco por encima del riel
    groove = _prism([(-f, 0), (f, 0), (m - o, h + o), (o - m, h + o)], p["ch_stop"], l + 60, "Y")
    r, y = p["pin_d"] / 2, p["pin_s"]
    k = r / sqrt(2)
    pin = Pos(0, y, -p["pin_depth"]) * Cylinder(r, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    pin += _prism([(-k, y + k), (k, y + k), (0, y + r * sqrt(2))], -p["pin_depth"], 20 - p["pin_depth"], "Z")
    w = m + l + 1 - s0                              # guía de entrada, a 45° en planta: abre la boca desde s0
    lead = _prism([(-w, l + 1), (0, s0 - m), (w, l + 1)], 0, h + o, "Z")
    return [groove, pin, lead]


def _cut_channel(p, body):
    fr = frame(p)
    pl = Plane(origin=fr["o"], x_dir=-fr["c"], z_dir=fr["h"])
    return (body - [pl * x for x in _channel_cuts(p)]).clean()


def support_on_tube(p):
    """`soporte` en los ejes del caño."""
    fr = frame(p)
    half, wi = p["tube_w"] / 2, p["tube_w"] / 2 + p["tube_gap"]
    f, u, n, a = _wall_line(p)
    block, outer, under, core = _channel_block(p)
    wall = _cut(_wall(p, under, core), fr["o"] - fr["h"] * 0.5, fr["h"])
    for point, normal in outer:
        wall = _cut(wall, point, normal)
    # la pared empieza en el plano que parte al medio el ángulo con el frente: los chaflanes se encuentran ahí
    miter = Vector(-cos(a / 2), sin(a / 2), 0)
    wall = _cut(wall, f, miter)
    wall -= Pos(0, half - 100, 0) * Box(2 * (wi + 1), 200.2, 1000)
    c = _foot_c(p, _c_body(p, p["embrace"]) - _c_cuts(p))
    corner = _cut(Pos(60 + wi, half + 30.5, 0) * Box(120, 60, 400), f, miter)
    return _cut_channel(p, (c - corner) + wall + _gusset(p) + block)


def channel_test(p):
    """`encastre`: el bloque de la canaleta de `soporte`, cortado por la cama a `test_base` bajo el canto
    más bajo de los rieles, o más abajo si hace falta para dejar `pin_under` bajo el agujero del perno."""
    fr = frame(p)
    bed = min((fr["o"] + fr["c"] * (sg * p["rail_half"]) + fr["s"] * s).Z for sg in (1, -1) for s in (0, p["ch_len"]))
    bed = min(bed - p["test_base"], (fr["o"] + fr["s"] * p["pin_s"] - fr["h"] * (p["pin_depth"] + p["pin_under"])).Z)
    body = _cut_channel(p, _channel_block(p)[0])
    body = Pos(0, 0, -bed) * _cut(body, Vector(0, 0, bed), Vector(0, 0, -1))
    # chaflán de cama, salvo donde la cara ya se abre hacia afuera: ahí no hay pie de elefante que roce
    bottom = body.faces().sort_by(Axis.Z)[0]
    upright = [fc for fc in body.faces() if fc.normal_at().Z > -0.01]
    edges = [ed for ed in bottom.edges() if any((ed.center() - x.center()).length < 1e-4 for fc in upright for x in fc.edges())]
    body = chamfer(edges, p["foot"] * p["slope"], p["foot"], reference=bottom)
    return bed_pose(p, body) * body


def bed_pose(p, body):
    """Giro alrededor de Z y centrado con los que `soporte` ocupa menos cama."""
    pts = [(v.X, v.Y) for v in body.vertices()]

    def box(deg):
        c, s = cos(radians(deg)), sin(radians(deg))
        xs, ys = [x * c - y * s for x, y in pts], [x * s + y * c for x, y in pts]
        return min(xs), max(xs), min(ys), max(ys)

    size = lambda b: max(b[1] - b[0], b[3] - b[2])
    deg = min((i * 0.5 for i in range(180)), key=lambda d: (round(size(box(d)), 2), d))
    b = box(deg)
    high = max(v.Z for v in body.vertices())
    if size(b) > p["bed"] or high > p["bed_h"]:
        raise ValueError(f"soporte no entra en la cama: necesita {b[1] - b[0]:.0f} × {b[3] - b[2]:.0f} × {high:.0f} mm y hay "
                         f"{p['bed']:.0f} × {p['bed']:.0f} × {p['bed_h']:.0f}. Bajar `alcance` o `altura`; no se recorta nada.")
    return Pos(-(b[0] + b[1]) / 2, -(b[2] + b[3]) / 2, 0) * Rot(0, 0, deg)


def support(p):
    body = support_on_tube(p)
    return bed_pose(p, body) * body


def build(p):
    return {"prueba": test_c(p), "encastre": channel_test(p), "soporte": support(p)}
