"""Cuna 15° para Galaxy S23 Ultra sobre el arco RS50, con perno de traba. Spec: spec.md.

Ejes montados (spec): x a lo ancho, h altura sobre el piso de la canaleta, s hacia el fondo.
Ejes de impresión de la cuna: la pantalla contra la cama. X = x, Y = hacia arriba por la
pantalla, Z = perpendicular a la pantalla hacia atrás. Es el conjunto montado girado
`tilt` sobre x, con la cara delantera en z=0. `to_print` pasa de (s, h) a (y, z).
"""
from math import cos, radians, sin, sqrt, tan

from build123d import *

PARAMS = dict(
    # --- celular ---
    phone_l=163.4,          # spec #11 — largo
    phone_t=8.9,            # spec #10 — espesor
    tilt=15.0,              # spec #9 — grados hacia atrás
    # --- cola de milano (spec #1, #2, #3: copia del ajuste original) ---
    rail_h=6.0,             # spec Interfaces — altura de los rieles = hombro de la cuna
    tail_w_base=41.13,      # spec #1 — ancho abajo
    tail_w_top=29.43,       # spec #1 — ancho en el hombro
    tail_h=5.85,            # spec #2 — alto
    tail_s0=3.2,            # spec #3 — frente de la cola
    tail_s1=48.0,           # spec #3 — fondo de la cola
    ramp_deg=45.0,          # spec Printer constraints — rampa del frente de la cola, en impresión
    # --- apoyo, labios y respaldo ---
    rest_y=14.4,            # altura del apoyo del celular sobre el eje de la pantalla; da spec #17 (≥ 4 mm)
    lip_t=2.4,              # spec Printer constraints — espesor de los labios (raíz ≥ 2.4)
    lip_side=2.8,           # spec #12 (≤ 3.0) — cuánto tapan los labios laterales, desde la pared
    lip_bottom=2.5,         # spec #12 (≤ 3.0) — ídem, labio inferior
    lip_gap_half=30.0,      # sin labio al centro: deja pasar el perno
    lip_edge=0.5,           # borde sin filo contra la pantalla
    back_reach=2.8,         # spec #13 (≤ 3.0) — cuánto entran los apoyos traseros
    back_gap_rest=0.6,      # spec #10 — juego contra el apoyo trasero de abajo
    back_gap_right=0.4,     # spec #10 — la rampa a 45° suma la holgura lateral: 0.4 apoyado, 0.8 centrado
    back_gap_left=0.0,      # spec #10 — ídem, lado del resorte: 0.4 centrado, 0.8 empujado a la derecha
    body_z=16.4,            # fondo de travesaño y brazos: rampa de 2.8 más un borde recto
    side_gap=0.4,           # spec #11, tolerances: loose
    # --- brazos ---
    right_wall=4.0,         # pared del lado USB-C (−x)
    right_h=26.0,           # spec #14 — ≤ 28
    left_wall=4.5,          # brazo del lado opuesto (+x)
    left_h=57.0,            # spec #15 — 55 a 60
    left_grip_from=34.0,    # desde acá hacia arriba el brazo izquierdo tiene labio y apoyo trasero
    corner=4.0,             # chaflán de las esquinas exteriores de los brazos
    entry=1.5,              # chaflán de entrada para el celular
    # --- resorte: 1.6 mm × 11 mm en voladizo, flexa en el plano de las capas ---
    leaf_t=1.6,             # espesor; ≈ 1.9 N/mm con E = 3000 MPa
    leaf_z=11.0,            # alto (z de impresión)
    leaf_bump_y=25.0,       # altura del contacto sobre el apoyo
    leaf_root=1.6,          # la raíz baja esto respecto del apoyo, para redondearla
    leaf_offset=0.8,        # cara de la hoja respecto del borde nominal del celular
    leaf_preload=1.5,       # spec #11 — invasión en reposo (1 a 2)
    leaf_overtravel=0.4,    # spec #11 — cede hasta esto más allá del borde
    # --- lengua trasera ---
    tongue_rear_h=10.5,     # altura de la lengua en su extremo trasero
    tongue_w_beam=90.0,     # ancho donde nace del travesaño (transición gradual)
    tongue_w_mid=56.0,      # ancho en tongue_mid_z; rieles planos hasta |x| = 29
    tongue_mid_z=32.0,
    tongue_w_rear=44.0,     # ancho en el extremo trasero
    # --- perno ---
    hole_d=6.0,             # spec #4
    hole_s=8.0,             # spec #4
    pin_d=5.5,              # spec #5
    pin_depth=3.5,          # spec #7 — bajo el piso de la canaleta; nunca más de 3.9
    pin_flat=1.9,           # cara plana a esta distancia del eje: quedan 267° de contacto
    pin_tip=0.8,            # chaflán de la punta
    head_seat_h=8.5,        # altura donde asienta la cabeza
    head_half_s=3.8,        # media cabeza a lo largo de s
    head_x=4.3,             # la cabeza llega hasta acá en +x (en −x es la cara plana)
    head_sink=0.4,          # spec #8 (0.2 a 0.8)
    head_gap=0.25,          # tolerances: sliding
    head_interference=0.15, # spec #6 (0.1 a 0.2) — entre los nervios y el alojamiento
    rib_h=0.4,              # nervios de la cabeza
    rib_w=0.8,
    rib_s=(-3.2, 3.2),      # posición de los nervios respecto del eje
    notch_h=1.4,            # muesca para la uña o el destornillador
    notch_x=1.3,
    notch_s=(-2.5, 2.3),    # tramo de la muesca y del hueco de acceso
    pry_x=3.8,              # hueco de acceso junto a la cabeza
    foot=0.5,               # chaflán contra la cama (spec: 0.4–0.6)
)


def to_print(p, s, h):
    """(s, h) montado -> (y, z) de impresión; la cara delantera (s=0 en h=rail_h) queda en z=0."""
    a = radians(p["tilt"])
    return s * sin(a) + h * cos(a), s * cos(a) - (h - p["rail_h"]) * sin(a)


def y_shift(p):
    """Corrimiento final en Y para centrar la cuna en la cama."""
    return -(p["rest_y"] + p["left_h"]) / 2


def _yz(points, x0, x1):
    """Prisma a lo largo de X con perfil (y, z)."""
    face = make_face(Polyline(*[(0, y, z) for y, z in points], close=True))
    return Pos(x0, 0, 0) * extrude(face, amount=x1 - x0, dir=(1, 0, 0))


def _xz(points, y0, y1):
    """Prisma a lo largo de Y con perfil (x, z)."""
    face = make_face(Polyline(*[(x, 0, z) for x, z in points], close=True))
    return Pos(0, y0, 0) * extrude(face, amount=y1 - y0, dir=(0, 1, 0))


def _xy(points, z0, z1):
    """Prisma a lo largo de Z con perfil (x, y)."""
    face = make_face(Polyline(*[(x, y, 0) for x, y in points], close=True))
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def _vertical(p, points, h0, h1):
    """Prisma a lo largo de h (montado) con perfil (x, s), ya en ejes de impresión."""
    def at(x, s, h):
        y, z = to_print(p, s, h)
        return (x, y, z)
    a = radians(p["tilt"])
    face = make_face(Polyline(*[at(x, s, h0) for x, s in points], close=True))
    return extrude(face, amount=h1 - h0, dir=(0, cos(a), -sin(a)))


def cradle(p):
    big = 200.0
    a = radians(p["tilt"])
    rest, top = p["rest_y"], p["body_z"]
    half = p["phone_l"] / 2
    wall = half + p["side_gap"]                     # cara interna de las paredes
    back = p["lip_t"] + p["phone_t"]                # respaldo del celular apoyado en los labios
    x_leaf = half + p["leaf_offset"]                # cara interna de la hoja
    bump_rise = p["leaf_offset"] + p["leaf_preload"]
    tip_y = p["leaf_bump_y"] + 1 + 2 * bump_rise + 0.8   # punta de la hoja, sobre el apoyo
    # La punta se mueve más que el contacto (voladizo: giro = 1.5 × flecha / largo): la hoja
    # llega al tope, que es el brazo, justo cuando el contacto cedió todo su recorrido.
    travel = p["leaf_preload"] + p["leaf_overtravel"]
    x_arm = x_leaf + p["leaf_t"] + travel * (
        1 + 1.5 * (tip_y - p["leaf_bump_y"]) / (p["leaf_bump_y"] + p["leaf_root"]))
    x_out = x_arm + p["left_wall"]
    x_right = -(wall + p["right_wall"])

    # Travesaño + lengua: un perfil lateral, recortado en planta
    ledge_y = rest + p["back_reach"]
    ramp0 = back + p["back_gap_rest"]
    side = [to_print(p, 0, p["rail_h"]), (rest, 0), (rest, ramp0), (ledge_y, ramp0 + p["back_reach"]),
            (ledge_y, top), to_print(p, p["tail_s1"], p["tongue_rear_h"]),
            to_print(p, p["tail_s1"], p["rail_h"])]
    z_end = 60.0
    wb, wm, wr = p["tongue_w_beam"] / 2, p["tongue_w_mid"] / 2, p["tongue_w_rear"] / 2
    plan = [(x_right, 0), (x_out, 0), (x_out, top), (wb, top), (wm, p["tongue_mid_z"]),
            (wr, z_end - 12), (wr, z_end), (-wr, z_end), (-wr, z_end - 12),
            (-wm, p["tongue_mid_z"]), (-wb, top), (x_right, top)]
    body = _yz(side, x_right, x_out) & _xz(plan, -big, big)

    # Cola de milano, con la rampa delantera a 45° de la impresión
    t0, t1 = p["tail_w_top"] / 2, p["tail_w_base"] / 2
    h0 = p["rail_h"] - p["tail_h"]
    over = 0.5                                      # solape dentro del cuerpo
    tail_sec = [(-t0, p["rail_h"] + over), (t0, p["rail_h"] + over), (t0, p["rail_h"]), (t1, h0),
                (-t1, h0), (-t0, p["rail_h"])]
    face = make_face(Polyline(*[(x, *to_print(p, 0, h)) for x, h in tail_sec], close=True))
    tail = extrude(face, amount=p["tail_s1"], dir=(0, sin(a), cos(a)))
    back_per_h = tan(radians(p["ramp_deg"]) - a)    # cuánto retrocede la rampa por mm que baja
    y0, z0 = to_print(p, p["tail_s0"], p["rail_h"] + over)
    y1, z1 = to_print(p, p["tail_s0"], p["rail_h"])
    y2, z2 = to_print(p, p["tail_s0"] + 10 * back_per_h, p["rail_h"] - 10)
    y3, z3 = to_print(p, big, p["rail_h"] - 10)
    y4, z4 = to_print(p, big, p["rail_h"] + over)
    body += tail & _yz([(y0, z0), (y1, z1), (y2, z2), (y3, z3), (y4, z4)], -big, big)

    # Apoyo rebajado alrededor de la raíz de la hoja
    slot_in = 1.4
    root = rest - p["leaf_root"]
    body -= _xy([(x_leaf - slot_in, root), (x_arm, root), (x_arm, rest + 9), (x_leaf - slot_in, rest + 9)], -1, big)

    # Brazo izquierdo (+x): tope de la hoja abajo, agarre arriba
    c, e = p["corner"], p["entry"]
    y_top, y_grip = rest + p["left_h"], rest + p["left_grip_from"]
    body += _xy([(x_arm, root - 1), (x_out, root - 1), (x_out, y_top - c), (x_out - c, y_top), (wall + e, y_top),
                 (wall, y_top - e), (wall, y_grip), (x_arm, y_grip)], 0, top)
    body += _grip(p, wall, y_grip, y_top, back + p["back_gap_left"], +1)

    # Pared derecha (−x), baja: el USB-C queda libre
    y_r = rest + p["right_h"]
    c_r = p["right_wall"] - p["entry"] - 1.0
    body += _xy([(-wall, rest - 1), (-wall, y_r - e), (-wall - e, y_r), (x_right + c_r, y_r), (x_right, y_r - c_r),
                 (x_right, rest - 1)], 0, top)
    body += _grip(p, wall, rest - 1, y_r, back + p["back_gap_right"], -1)

    # Labio inferior, en dos tramos; borde sin filo
    lt, lb, le = p["lip_t"], p["lip_bottom"], p["lip_edge"]
    lip = [(rest - 1, 0), (rest + lb, 0), (rest + lb, lt - le), (rest + lb - le, lt), (rest - 1, lt)]
    x_end = x_leaf - slot_in - 1.0
    body += _yz(lip, p["lip_gap_half"], x_end) + _yz(lip, -wall - 1, -p["lip_gap_half"])

    # El apoyo trasero inferior termina antes de la hoja
    body -= _xy([(x_end, rest), (x_arm, rest), (x_arm, rest + 9), (x_end, rest + 9)], lt + 1, big)

    # Resorte: hoja con un resalte que toca el lado corto del celular
    contact = half - p["leaf_preload"]
    yb, lt_ = rest + p["leaf_bump_y"], p["leaf_t"]
    rise, tip = bump_rise, rest + tip_y
    leaf = _xy([(x_leaf, root - 0.5), (x_leaf, yb - 1 - 1.5 * rise), (contact, yb - 1), (contact, yb + 1),
                (x_leaf, tip - 0.8), (x_leaf, tip), (x_leaf + lt_, tip), (x_leaf + lt_, root - 0.5)],
               0, p["leaf_z"])
    body += leaf
    edges = [ed for ed in body.edges().filter_by(Axis.Z)
             if abs(ed.center().Y - root) < 0.01 and x_leaf - 0.01 < ed.center().X < x_leaf + lt_ + 0.01]
    body = fillet(edges, 0.65)

    # Agujero del perno (gota con la punta hacia atrás) y alojamiento de la cabeza
    r, s0 = p["hole_d"] / 2, p["hole_s"]
    seat = p["head_seat_h"]
    hole = _teardrop(p, r, s0, h0 - 1, seat + 0.01)
    hs = p["head_half_s"] + p["head_gap"]
    x_pocket = p["head_x"] + p["rib_h"] - p["head_interference"]
    pocket = _vertical(p, [(-p["pin_flat"], s0 - hs), (x_pocket, s0 - hs), (x_pocket, s0 + hs),
                           (-p["pin_flat"], s0 + hs)], seat, seat + 15)
    n0, n1 = p["notch_s"]
    x_pry = x_pocket + p["pry_x"]                   # techo a 45°: sin puente
    pry = _vertical(p, [(x_pocket - 0.1, s0 + n0), (x_pry, s0 + n0), (x_pry, s0 + n1 - p["pry_x"]),
                        (x_pocket, s0 + n1), (x_pocket - 0.1, s0 + n1)], seat, seat + 15)
    body -= hole + pocket + pry

    body = body.clean()
    foot = [ed for ed in body.edges() if ed.bounding_box().max.Z < 1e-4
            and not (x_leaf - 2 * slot_in - 3 < ed.center().X < x_arm + 0.01 and root - 0.01 < ed.center().Y < y_grip - 0.01)]
    body = chamfer(foot, p["foot"])
    return Pos(0, y_shift(p), 0) * body


def _grip(p, wall, y0, y1, ramp0, sign):
    """Labio delantero y apoyo trasero (cara interna a 45°) de una pared lateral."""
    lt, ls, le, br, top = p["lip_t"], p["lip_side"], p["lip_edge"], p["back_reach"], p["body_z"]
    w = wall
    lip = [(w + 1, 0), (w - ls, 0), (w - ls, lt - le), (w - ls + le, lt), (w + 1, lt)]
    ledge = [(w, ramp0), (w - br, ramp0 + br), (w - br, top), (w + 1, top), (w + 1, ramp0)]
    grip = _xz([(sign * x, z) for x, z in lip], y0, y1) + _xz([(sign * x, z) for x, z in ledge], y0, y1 - p["entry"])
    # entrada: el labio baja 0.6 mm en los últimos 4 mm, y las puntas van achaflanadas
    grip -= _yz([(y1 - 4, lt), (y1 + 1, lt - 0.75), (y1 + 1, lt + 1), (y1 - 4, lt + 1)],
                min(sign * (w - 5), sign * (w + 2)), max(sign * (w - 5), sign * (w + 2)))
    e = p["entry"]
    for y, z0, z1 in ((y1, -1, lt + 1), (y1 - e, lt + 1, 100)):
        grip -= _xy([(sign * (w - ls - 0.01), y - e), (sign * (w - ls + e), y + 0.01), (sign * (w - ls - 0.01), y + 0.01)],
                    z0, z1)
    # la entrada de la pared no debe quedar tapada por el solape de 1 mm; el apoyo trasero termina antes
    grip -= _xy([(sign * w, y1 - e), (sign * (w + e), y1), (sign * w, y1)], lt, 100)
    return grip


def _teardrop(p, r, s0, h0, h1):
    """Agujero a lo largo de h, con techo a 45° hacia +s."""
    def at(x, s, h):
        y, z = to_print(p, s, h)
        return Vector(x, y, z)
    a = radians(p["tilt"])
    k = r / sqrt(2)
    outline = Wire([ThreePointArc(at(k, s0 + k, h0), at(0, s0 - r, h0), at(-k, s0 + k, h0)),
                    Line(at(-k, s0 + k, h0), at(0, s0 + r * sqrt(2), h0)),
                    Line(at(0, s0 + r * sqrt(2), h0), at(k, s0 + k, h0))])
    return extrude(Face(outline), amount=h1 - h0, dir=(0, cos(a), -sin(a)))


def pin(p):
    """Perno acostado sobre su cara plana: X = h, Y = s − hole_s, Z = x + pin_flat."""
    a = radians(p["tilt"])
    d, seat, hs = p["pin_flat"], p["head_seat_h"], p["head_half_s"]
    r, tip = p["pin_d"] / 2, p["pin_tip"]
    shank = Pos(-p["pin_depth"], 0, d) * Rot(0, 90, 0) * Cylinder(
        r, seat + p["pin_depth"] + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    shank = chamfer(shank.edges().group_by(Axis.X)[0], tip)

    # cabeza: su cara superior es paralela al apoyo del celular, hundida head_sink
    def h_top(ds):
        return (p["rest_y"] - p["head_sink"] - (p["hole_s"] + ds) * sin(a)) / cos(a)

    def slab(y0, y1, z0, z1):
        return _xy([(seat, y0), (h_top(y0), y0), (h_top(y1), y1), (seat, y1)], z0, z1)

    head = slab(-hs, hs, 0, d + p["head_x"])
    n0, n1 = p["notch_s"]
    z_top = d + p["head_x"]
    head -= _xy([(seat - 1, n0), (seat + p["notch_h"], n0), (seat + p["notch_h"], n1), (seat - 1, n1)],
                z_top - p["notch_x"], z_top + 1)
    w = p["rib_w"] / 2
    for s in p["rib_s"]:
        head += slab(s - w, s + w, z_top - 0.1, z_top + p["rib_h"])
    part = (shank + head) & Pos(0, 0, 0) * Box(100, 100, 50, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = part.clean()
    edges = [ed for ed in part.edges() if ed.bounding_box().max.Z < 1e-4 and abs(ed.center().Y) > r - 0.1]
    part = chamfer(edges, 0.4)
    return Pos(-4, 0, 0) * part


def build(p):
    return {"cuna": cradle(p), "perno": pin(p)}
