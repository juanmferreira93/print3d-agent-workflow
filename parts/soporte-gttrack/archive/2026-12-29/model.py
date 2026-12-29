"""Soporte regulable de la cuna del celular para el caño de 35 del GT Track. Spec: spec.md.

Ejes del caño (los de impresión de `prueba` y `acople`): X = x, lateral, + hacia la izquierda del
conductor, 0 en el centro del caño; Y = b, + hacia el conductor; Z = t, a lo largo del caño, 0 en el
extremo inferior de la C. Las posiciones x de todos los cuerpos se calculan una sola vez, en `stack`.
Tornillos de U1, U2 y U3: M6 × 40.
"""
from math import cos, pi, radians, sin, sqrt

from build123d import *

PARAMS = dict(
    # --- caño y C: compartidos por prueba y acople ---
    tube_w=35.0,            # spec Interfaces — caño interior
    tube_gap=0.4,           # spec #1, tolerances: loose — por lado
    c_t=12.0,               # spec #2 — de la cara del caño al apoyo de la arandela
    m8_hole=11.0,           # spec #3 — en gota
    m8_pitch=30.0,          # spec #3 — dos agujeros de 15 mm
    m8_seat_d=25.0,         # spec #4 — asiento plano
    groove_w=20.0,          # spec #5 — canal para las roscas
    groove_d=2.0,           # spec #5
    c_below=15.0,           # spec #6 (13 a 15) — bajo el tornillo inferior
    c_above=13.0,           # spec #7 (≤ 13) — lengüeta central, sobre el tornillo superior
    c_above_side=8.0,       # spec #7 (≤ 8) — costados y todo lo que queda afuera del caño
    tab_half=8.0,           # medio ancho de la lengüeta arriba; baja a 45° hasta los costados
    embrace=30.0,           # spec #8 (25 a 32) — cuánto abraza el acople
    embrace_test=15.0,      # spec Primera prueba — costados cortos de la prueba
    side_t=5.5,             # spec #9 (5 a 6)
    entry=1.5,              # chaflán de entrada de los costados
    arrow_w=6.0,            # flecha "arriba" grabada en el frente
    arrow_h=13.0,
    arrow_x=-16.0,
    arrow_depth=0.6,        # tolerances: text_emboss_mm
    # --- barras: mismas medidas en acople, eslabon y brazo ---
    bar_w=45.0,             # ancho de barras y uniones (spec #14: ≥ 40)
    slope=0.92,             # avance de conos y chaflanes redondos por mm de alto: el facetado no pasa de 45°
    edge=2.0,               # spec Printer constraints — chaflán ≥ 2 hacia la pierna
    foot=0.5,               # spec Printer constraints — chaflán de cama (0.4 a 0.6)
    # --- dentado de U1 y U2 ---
    joint_d=41.0,           # spec #11 (≥ 40)
    teeth_u1=40,            # spec #11 — paso 9°
    teeth_u2=36,            # spec #11 — paso 10°; con U1 a 9° se nivela de a 1°
    tooth_in=15.0,          # radio interior del dentado, a la altura del centro de la otra pieza
    tooth_c=0.4,            # crestas truncadas a esta altura del plano medio
    hub_gap=0.4,            # aire entre los centros, dentro del dentado
    ef_relief=0.3,          # alivio de pie de elefante: ensancha el fondo de los valles del brazo
    ef_from=0.1,            # el alivio empieza a esta profundidad bajo el plano medio
    u1_clear=20.5,          # spec #10 (≥ 20) — de la cara exterior del caño al eslabon
    # --- tornillos M6 ---
    m6_len=40.0,            # spec Tornillería — un solo largo
    m6_hole_v=6.6,          # spec #16, tolerances: 6 + 0.4 + 0.2
    m6_hole_h=6.7,          # spec #16, tolerances: 6 + 0.4 + 0.3, en gota
    m6_washer_t=1.6,        # arandela ancha DIN 9021
    m6_washer_r=9.0,
    nut_af=10.0,            # spec #17
    nut_gap=0.2,            # spec #17 (0.15 a 0.25) — por lado
    nut_h=6.0,              # spec #17 — autofrenante
    nut_past=1.2,           # cuánto asoma la punta después de la tuerca
    # --- eslabon ---
    link_l=110.0,           # spec #12
    link_t=20.0,            # spec #14 (≥ 16)
    # --- brazo ---
    arm_t=24.0,             # espesor del tramo horizontal
    arm_flange=18.8,        # espesor de la brida de U2: la punta del M6 queda dentro del eslabon
    arm_drop=10.5,          # del lado de abajo del tramo al eje de U2: entran arandela, cabeza y llave
    arm_rib=20.0,           # cartelas a 45° entre brida y tramo
    reach0=130.0,           # spec #15 — primer agujero de U3
    reach1=200.0,           # spec #15 — último
    reach_n=5,              # spec #15 — paso de 17.5 mm (≤ 20)
    lateral_deg=0.0,        # spec pregunta 2 — corrección si el caño no está vertical visto de frente
    # --- cabezal: canaleta del arco RS50 ---
    ch_mouth=30.0,          # spec #19
    ch_floor=42.0,          # spec #19
    ch_h=6.0,               # spec #19
    ch_stop=3.0,            # spec #20
    ch_len=48.0,            # spec #20
    pin_d=6.0,              # spec #21 — gota, punta hacia +s
    pin_s=8.0,              # spec #21
    pin_depth=5.0,          # spec #22 (≥ 4.5)
    rail_half=29.6,         # spec #23 (≥ 29)
    rail_edge=4.0,          # canto vertical de los rieles
    u3_s=24.0,              # spec #24 (20 a 28)
    floor_z=22.0,           # altura del piso de la canaleta sobre el brazo; da spec #25
    head_seat=7.0,          # material bajo la tuerca de U3
    nut_slot_gap=0.5,       # altura libre sobre la tuerca de U3, antes del techo a 45°
    # --- separador ---
    sp_d=24.0,              # spec #26
    sp_h=12.0,              # spec #26
    sp_hole=9.0,            # spec #26
    sp_edge=0.4,            # chaflán de cama
)


def stack(p):
    """Posiciones x (desde el centro del caño) de las caras que se apilan en U1 y U2."""
    c, w, n = p["tooth_c"], p["m6_washer_t"], p["nut_past"] + p["nut_h"]
    link_in = p["tube_w"] / 2 + p["u1_clear"]
    link_out = link_in + p["link_t"]
    u1, u2 = link_in + c, link_out - c              # planos medios de los dentados
    rise = p["edge"] * p["slope"]                   # cuánto sobresale el dentado de su pared
    arm_face = u2 - c + rise                        # cara de la brida
    arm_seat = arm_face + p["arm_flange"]
    return dict(link_in=link_in, link_out=link_out, u1=u1, u2=u2, ear_face=u1 + c - rise,
                arm_face=arm_face, arm_seat=arm_seat, arm_end=p["reach1"] + p["bar_w"] / 2,
                nut1=link_out + w - p["m6_len"] + n,     # asiento de la tuerca de U1, en el acople
                nut2=arm_seat + w - p["m6_len"] + n)     # asiento de la tuerca de U2, en el eslabon


def u1_yz(p):
    """(b, t) del eje de U1: la oreja queda al ras del frente de la C y a media altura entre los M8."""
    return p["tube_w"] / 2 + p["c_t"] - p["bar_w"] / 2, p["c_below"] + p["m8_pitch"] / 2


def m8_z(p):
    return p["c_below"], p["c_below"] + p["m8_pitch"]


def reaches(p):
    step = (p["reach1"] - p["reach0"]) / (p["reach_n"] - 1)
    return [p["reach0"] + step * i for i in range(p["reach_n"])]


# ---------------------------------------------------------------- prismas

def _prism(points, a0, a1, axis):
    """Prisma de a0 a a1 a lo largo de un eje. Perfil: X → (y, z); Y → (x, z); Z → (x, y)."""
    to3, d = {"X": (lambda u, v: (0, u, v), (1, 0, 0)), "Y": (lambda u, v: (u, 0, v), (0, 1, 0)),
              "Z": (lambda u, v: (u, v, 0), (0, 0, 1))}[axis]
    face = make_face(Polyline(*[to3(u, v) for u, v in points], close=True))
    return Pos(*[a0 * k for k in d]) * extrude(face, amount=a1 - a0, dir=d)


def _cyl_x(r, x0, x1, y, z, r1=None):
    """Cilindro o cono a lo largo de X."""
    pl = Plane(origin=(x0, y, z), z_dir=(1, 0, 0))
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    return pl * (Cylinder(r, x1 - x0, align=al) if r1 is None else Cone(r, r1, x1 - x0, align=al))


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


def _post(p, x0, x1, y, z):
    """Placa parada en la cama, con ancho bar_w y cabeza semicircular de eje (y, z), a lo largo de X."""
    r = p["bar_w"] / 2
    return _prism([(y - r, 0), (y + r, 0), (y + r, z), (y - r, z)], x0, x1, "X") + _cyl_x(r, x0, x1, y, z)


# ---------------------------------------------------------------- dentado

def _grooves(p, n, first, r0, r1, relief=False, down=None):
    """Valles en V con vértice en el centro: flancos planos a 45°. Plano medio en z = 0, la pieza
    queda debajo de z = tooth_c. Con `relief`, el fondo es más ancho para el pie de elefante de la
    otra pieza; `r1` puede depender del ángulo; `down` es la dirección hacia la cama, para no crear techos."""
    s, q = sin(pi / n / 2), cos(pi / n / 2)
    top, lo = p["tooth_c"] + 0.6, -p["ef_from"]
    deep = -(p["tooth_c"] + 0.05)
    tools = []
    for i in range(n):
        a = first + 360.0 / n * i
        ta = (-sin(radians(a)), cos(radians(a)))    # dirección tangencial
        secs = []
        for rho in (r0, r1(a) if callable(r1) else r1):
            wt, wl = (top + rho * s) / q, (lo + rho * s) / q
            if not relief:
                pts = [(-wt, top), (0, -rho * s), (wt, top)]
            else:
                e, side = p["ef_relief"], {}
                for sg in (1, -1):
                    # la pared del lado sg mira hacia −sg·ta: es techo si eso apunta a la cama
                    faces_down = -sg * (ta[0] * down[0] + ta[1] * down[1]) > 0.6
                    side[sg] = ([(sg * (wt + e), top), (sg * (wl + e), lo), (sg * (wl + e - (lo - deep) / q), deep)]
                                if faces_down else [(sg * wt, top), (sg * wl, lo), (sg * wl, deep)])
                floor = 0.8 * min(abs(side[1][2][0]), abs(side[-1][2][0]))      # fondo más plano que 45°
                pts = side[-1] + [(0, deep - floor)] + side[1][::-1]
            secs.append(make_face(Polyline(*[(rho, y, z) for y, z in pts], close=True)))
        tools.append(Rot(0, 0, a) * loft(secs, ruled=True))
    return tools


def _joint_ring(p, n, crest, relief=False, down=None):
    """Dentado saliente para una pared vertical: cono a 45°, dientes y centro hundido. z = 0 es el
    plano medio; hacia +z está la otra pieza. Hay cresta en el ángulo `crest`."""
    c, r, e = p["tooth_c"], p["joint_d"] / 2, p["edge"]
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    rise = e * p["slope"]                           # en pared vertical, el cono va más plano que 45°
    ring = Pos(0, 0, c - rise) * Cone(r + e, r, rise, align=al)
    ring += Pos(0, 0, c - rise - 1) * Cylinder(r + e, 1, align=al)      # solape con la pared
    h = 2 * c + p["hub_gap"]                                        # centro hundido, paredes a 45°
    ring -= Pos(0, 0, c - h) * Cone(p["tooth_in"] - p["hub_gap"], p["tooth_in"] - p["hub_gap"] + h + 1, h + 1, align=al)
    return ring - _grooves(p, n, crest + 180.0 / n, p["tooth_in"] - 2.5, r + e + 1.5, relief, down)


# ---------------------------------------------------------------- C

def _c_body(p, embrace):
    """La C: única geometría de contacto con el caño, para prueba y acople."""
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


def _nut_poly(p, gable):
    """Hexágono con caras planas arriba y abajo; con gable, el techo sube a 45° y no hace puente."""
    a = p["nut_af"] / 2 + p["nut_gap"]
    k = a / sqrt(3)
    top = [(k, a), (0, a + k), (-k, a)] if gable else [(k, a), (-k, a)]
    return [(-k, -a), (k, -a), (2 * k, 0)] + top + [(-2 * k, 0)]


def coupling(p):
    s, e = stack(p), p["edge"]
    wi = p["tube_w"] / 2 + p["tube_gap"]
    r, (b, z) = p["bar_w"] / 2, u1_yz(p)
    face, back = s["ear_face"], p["tube_w"] / 2 - p["embrace"]
    front = b + r
    step = back - (b - r)                           # la oreja sigue detrás del costado, a 45°
    ear = _post(p, wi, face, b, z)
    ear &= _prism([(wi, front), (face - e, front), (face, front - e), (face, b - r + e), (face - e, b - r),
                   (wi + p["entry"] + step, b - r), (wi + p["entry"], back), (wi, back + p["entry"])], -1, 200, "Z")
    ear -= _prism([(front - e, -1), (front + 1, -1), (front + 1, e + 1), (front, e), (front - e, 0)], wi, 60, "X")
    body = _c_body(p, p["embrace"]) + ear
    # plano local: z hacia el eslabon, x hacia arriba por el caño
    pl = Plane(origin=(s["u1"], b, z), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
    body += pl * _joint_ring(p, p["teeth_u1"], 0)
    cuts = _c_cuts(p) + [_drop(p["m6_hole_h"], 0, 60, b, z, "X"),
                         _prism([(b + u, z + v) for u, v in _nut_poly(p, True)], 0, s["nut1"], "X")]
    return _foot_c(p, body - cuts)


# ---------------------------------------------------------------- eslabon

def link(p):
    """Cara exterior (U2) en la cama. U1 en −X, U2 en +X, los dos sobre el eje X."""
    s, r, e, t, h = stack(p), p["bar_w"] / 2, p["edge"], p["link_t"], p["link_l"] / 2
    c = p["tooth_c"]
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    body = Box(2 * h, 2 * r, t, align=al) + Pos(-h, 0, 0) * Cylinder(r, t, align=al) + Pos(h, 0, 0) * Cylinder(r, t, align=al)
    body = body.clean()
    body = chamfer(body.faces().sort_by(Axis.Z)[-1].edges(), e)
    body = _bevel(p, body, e)
    r0, past = p["tooth_in"] - 0.6, p["joint_d"] / 2 + 1.5

    def r1(out):
        """Hasta dónde llega cada valle: sale por el borde de la barra o termina lejos de él, para no
        dejar una lámina fina contra el chaflán. `out` es el lado de la punta redonda (+1 o −1 en X)."""
        def reach(a):
            side = abs(sin(radians(a)))
            if out * cos(radians(a)) > 0:
                return r + 1.5
            return (r + 1.5) / side if side > 0.8 else past
        return reach

    # U1: valles en la cara de arriba; U2: en la cara de abajo
    cuts = [Pos(-h, 0, t - c) * g for g in _grooves(p, p["teeth_u1"], 0, r0, r1(-1))]
    cuts += [Pos(h, 0, c) * Rot(180, 0, 0) * g for g in _grooves(p, p["teeth_u2"], 0, r0, r1(1))]
    cuts += [Pos(x, 0, -1) * Cylinder(p["m6_hole_v"] / 2, t + 2, align=al) for x in (-h, h)]
    seat = s["link_out"] - s["nut2"]                # la tuerca de U2 entra por la cara interior
    cuts.append(Pos(h, 0, 0) * _prism(_nut_poly(p, False), seat, t + 1, "Z"))
    return body - cuts


# ---------------------------------------------------------------- brazo

def arm(p):
    """Impreso con la cara de U3 en la cama: Z = hacia abajo en el cockpit, X = x."""
    s, r, e, t = stack(p), p["bar_w"] / 2, p["edge"], p["arm_t"]
    za, x0, x1, end = t + p["arm_drop"], s["arm_face"], s["arm_seat"], s["arm_end"]
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    # brida de U2 con sus cartelas; gira lateral_deg respecto del apoyo de U3
    pl = Plane(origin=(s["u2"], 0, za), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))
    flange = _post(p, x0, x1, 0, za)
    flange &= _prism([(x0 + e, -r), (x0, -r + e), (x0, r - e), (x0 + e, r), (x1 + 1, r), (x1 + 1, -r)], -1, 200, "Z")
    flange += pl * _joint_ring(p, p["teeth_u2"], 0, relief=True, down=(-1, 0))
    k, w = p["arm_rib"], p["m6_washer_r"] + 1.5
    rib = _prism([(x1 - 1, t - 1), (x1 + k + 1, t - 1), (x1, t + k), (x1 - 1, t + k)], e - r, r - e, "Y") & _post(p, x0, end, 0, za)
    flange += rib - Pos(x1, 0, t) * Box(200, 2 * w, 100, align=(Align.MIN, Align.CENTER, Align.MIN))
    flange -= _drop(p["m6_hole_h"], x0 - 10, x1 + 1, 0, za, "X")
    if p["lateral_deg"]:
        flange = Pos(s["u2"], 0, za) * Rot(0, p["lateral_deg"], 0) * Pos(-s["u2"], 0, -za) * flange
        flange &= Pos(100, 0, 0) * Box(400, 200, 200, align=al)
    # tramo: extremo redondo con centro en el último agujero
    xs, xe = (x0 + x1) / 2, end - r
    beam = Pos((xs + xe) / 2, 0, 0) * Box(xe - xs, 2 * r, t, align=al) + Pos(xe, 0, 0) * Cylinder(r, t, align=al)
    beam = beam.clean()
    beam = chamfer([ed for ed in beam.faces().sort_by(Axis.Z)[-1].edges() if ed.center().X > xs + 1], e)
    beam = _bevel(p, beam, e)
    # la brida también lleva el chaflán de cama a los costados y al frente
    flange -= _prism([(-r - 1, -1), (-r + e, -1), (-r + e, 0), (-r, e), (-r - 1, e + 1)], 0, 300, "X")
    flange -= _prism([(r + 1, -1), (r - e, -1), (r - e, 0), (r, e), (r + 1, e + 1)], 0, 300, "X")
    flange -= _prism([(x0 - 1, -1), (x0 + e, -1), (x0 + e, 0), (x0, e), (x0 - 1, e + 1)], -60, 60, "Y")
    body = flange + beam
    body -= [Pos(x, 0, -1) * Cylinder(p["m6_hole_v"] / 2, t + 2, align=al) for x in reaches(p)]
    return Pos(-arm_x0(p), 0, 0) * body


def arm_x0(p):
    """x del origen de impresión del brazo."""
    s = stack(p)
    return (s["arm_face"] + s["arm_end"]) / 2


# ---------------------------------------------------------------- cabezal

def head(p):
    """Base en la cama. X = −x (derecha del conductor), Y = s − u3_s, Z = arriba."""
    r, zf, top, rh = p["bar_w"] / 2, p["floor_z"], p["floor_z"] + p["ch_h"], p["rail_half"]
    y0, y1 = -p["u3_s"], p["ch_len"] - p["u3_s"]
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    corner = sqrt(rh ** 2 + max(-y0, y1) ** 2)      # el cono a 45° llega a las esquinas bajo el canto recto
    z1 = top - p["rail_edge"] - (corner - r) / p["slope"]
    pedestal = Cylinder(r, z1, align=al) + Pos(0, 0, z1) * Cone(r, r + (top - z1) * p["slope"], top - z1, align=al)
    pedestal &= Pos(0, (y0 + y1) / 2, 0) * Box(2 * rh, y1 - y0, top, align=al)
    m, f = p["ch_mouth"] / 2, p["ch_floor"] / 2
    o = 1.0                                         # la herramienta sigue el flanco por encima del riel
    channel = _prism([(-f, zf), (f, zf), (m, top), (m, top + o), (-m, top + o), (-m, top)], y0 + p["ch_stop"], y1 + 1, "Y")
    # agujero del perno: gota con la punta hacia +s
    rp, yp = p["pin_d"] / 2, p["pin_s"] - p["u3_s"]
    k = rp / sqrt(2)
    pin = Pos(0, 0, zf - p["pin_depth"]) * (
        Pos(0, yp, 0) * Cylinder(rp, top, align=al) + _prism([(-k, yp + k), (k, yp + k), (0, yp + rp * sqrt(2))], 0, top, "Z"))
    # tuerca de U3: ranura desde atrás, techo a 45°
    a = p["nut_af"] / 2 + p["nut_gap"]
    n0 = p["head_seat"]
    zw = n0 + p["nut_h"] + p["nut_slot_gap"]
    slot = _prism([(-a, n0), (a, n0), (a, zw), (0, zw + a), (-a, zw)], -20, y1 + 1, "Y")
    slot &= _prism([(-a, y1 + 1), (-a, -a / sqrt(3)), (0, -2 * a / sqrt(3)), (a, -a / sqrt(3)), (a, y1 + 1)], 0, top, "Z")
    bore = Pos(0, 0, -1) * Cylinder(p["m6_hole_v"] / 2, n0 + 2, align=al)
    return _bevel(p, pedestal - [channel, pin, slot, bore], p["foot"])


def spacer(p):
    al = (Align.CENTER, Align.CENTER, Align.MIN)
    body = Cylinder(p["sp_d"] / 2, p["sp_h"], align=al) - Cylinder(p["sp_hole"] / 2, p["sp_h"], align=al)
    return _bevel(p, body, p["sp_edge"])


def build(p):
    return {"prueba": test_c(p), "acople": coupling(p), "eslabon": link(p), "brazo": arm(p),
            "cabezal": head(p), "separador": spacer(p)}
