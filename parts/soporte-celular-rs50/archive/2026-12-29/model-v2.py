"""Cuna 15° para Galaxy S23 Ultra sobre el arco RS50, con perno de traba. Spec: spec.md.

Brazo derecho (−x) con ventana USB-C abierta hacia atrás; el cable va por detrás: anclaje
en V (−x) → por encima de la lengua → gancho de salida (+x) → PC.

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
    right_h=57.0,           # spec #14 — 57 a 60; igual que el izquierdo
    window_y0=28.8,         # spec #19 (29 ±0.5) — la ventana USB-C empieza a esta altura sobre el apoyo
    window_y1=49.2,         # spec #19 (49 ±0.5) — y termina acá; 0.2 extra para la ficha corrida 3.5 mm
    strip_w=14.0,           # spec #21 (≥ 13) — franja delantera, labio incluido: 13 netos sin contar chaflanes
    window_root_r=0.8,      # revisión 1, hallazgo 4 — radio donde la franja se une a cada tramo del brazo;
                            # con 1.0 roza la ficha de 13 × 8 corrida 3.5 mm (spec #19)
    strip_below=10.0,      # la franja sigue ancha esto por debajo de la ventana y recién ahí vuelve a 45°
    back_lead=1.2,          # entrada de los apoyos traseros derechos, en el espesor del celular
    left_wall=4.5,          # brazo del lado opuesto (+x)
    left_h=57.0,            # spec #15 — 55 a 60
    left_grip_from=34.0,    # desde acá hacia arriba el brazo izquierdo tiene labio y apoyo trasero
    corner=4.0,             # chaflán de las esquinas exteriores de los brazos
    entry=1.5,              # chaflán de entrada para el celular
    # --- resorte: 1.8 mm × 11 mm en voladizo, flexa en el plano de las capas ---
    leaf_t=1.8,             # revisión, hallazgo 3 — espesor; ≈ 2.6 N/mm con E = 3000 MPa
    leaf_z=11.0,            # alto (z de impresión)
    leaf_bump_y=25.0,       # altura del contacto sobre el apoyo
    leaf_root=1.6,          # la raíz baja esto respecto del apoyo, para redondearla
    leaf_offset=0.8,        # cara de la hoja respecto del borde nominal del celular
    leaf_preload=1.5,       # spec #11 — invasión en reposo (1 a 2)
    leaf_overtravel=0.4,    # spec #11 — cede hasta esto más allá del borde
    leaf_root_r=0.65,       # radio en la raíz de la hoja (hallazgo 7)
    slot_in=1.4,            # ranura delante de la hoja (hallazgo 7): no se suelda en la cama
    # --- lengua trasera ---
    tongue_rear_h=10.5,     # altura de la lengua en su extremo trasero
    tongue_w_beam=90.0,     # ancho donde nace del travesaño (transición gradual)
    tongue_w_mid=56.0,      # ancho en tongue_mid_z; rieles planos hasta |x| = 29
    tongue_mid_z=32.0,
    tongue_w_rear=44.0,     # ancho en el extremo trasero
    # --- cable, por detrás del travesaño (z ≥ body_z, h ≥ rail_h) ---
    cable_d_max=5.0,        # spec #22 — el gancho se dibuja alrededor del cable más grueso
    cable_gap=0.15,         # holgura radial en el gancho de salida
    hook_h=12.0,            # spec #27 (≤ 12) — alto sobre la cara trasera
    hook_t=2.4,             # espesor, medido a 45°, donde nace cada pieza: 3.4 en la capa (spec #27: ≥ 3.0)
    hook_post=3.0,          # espesor de las paredes de arriba (en y)
    cable_r=1.5,            # aristas redondeadas donde el cable entra y sale (spec #26)
    mouth_r=0.5,            # ídem, bordes largos de las bocas y de las uñas
    # anclaje: ranura en V que traba por cuña; se abre hacia el fondo, en dirección s
    clamp_x=(-79.5, -58.0), # spec #24 — entre −80 y −50
    # Los tres números que siguen van juntos (spec #22, con ±0.2 de impresión): Ø2.8 no toca el
    # piso con menos de 0.3 de apriete y Ø5.2 apoya ≥ 1 mm antes de que termine la mordaza de abajo.
    clamp_axis_h=10.5,      # altura del eje de la ranura; más abajo, más profunda y mordaza más fina (≥ 3.0)
    clamp_floor_w=1.9,      # ancho en el piso, entre dientes: con Ø3 quedan 0.47 de apriete
    clamp_half_deg=13.3,    # medio ángulo; se traba sola si tan(13.3°) = 0.24 < fricción
    clamp_rib=0.3,          # cuánto sobresalen los dientes redondeados
    clamp_rib_r=1.2,        # radio de los dientes
    clamp_rib_pitch=5.0,
    clamp_rib_deg=30.0,     # inclinados hacia el piso en dirección a la PC: el tirón hunde el cable
    # gancho de salida: uña que baja por detrás del cable + poste que lo sostiene por debajo
    claw_x=(52.5, 60.5),    # spec #25 — uña
    post_x=(71.5, 79.5),    # spec #25 — poste
    post_support_h=10.6,    # altura del apoyo del cable en el poste; con esto Ø5 curva con R ≈ 15 (spec #26: ≥ 10)
    post_lip=3.6,           # labio trasero del poste, a 45°: montado sube 2.5, hasta el centro de Ø5
    claw_over=1.0,          # la uña baja hasta esto por encima del centro del cable más grueso
    hook_tip=1.4,           # espesor de las puntas (≥ 1.2)
    tongue_edge=1.0,        # chaflán de los bordes de la lengua donde apoya el cable (spec #26)
    # --- perno ---
    hole_d=6.0,             # spec #4
    hole_s=8.0,             # spec #4
    pin_d=5.3,              # spec #5
    pin_depth=3.5,          # spec #7 — bajo el piso de la canaleta; nunca más de 3.9
    pin_flat=1.9,           # cara plana a esta distancia del eje: quedan 267° de contacto
    pin_tip=0.8,            # chaflán de la punta
    pin_foot=0.4,           # chaflán contra la cama (hallazgo 7)
    head_seat_h=8.5,        # altura donde asienta la cabeza
    head_half_s=3.8,        # media cabeza a lo largo de s
    head_x=4.3,             # la cabeza llega hasta acá en +x (en −x es la cara plana)
    head_sink=0.4,          # spec #8 (0.2 a 0.8)
    head_gap=0.25,          # tolerances: sliding — lado −s
    head_gap_back=0.40,     # spec #28 — lado +s: el techo del alojamiento es un puente y cuelga
    head_interference=0.15, # spec #6 (0.1 a 0.2) — entre los nervios y el alojamiento
    rib_h=0.4,              # nervios de la cabeza
    rib_w=0.8,
    rib_lead=0.35,          # revisión, hallazgo 2 (0.3 a 0.4) — chaflán de entrada de los nervios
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


def y_at(p, h, z):
    """y de impresión de un punto a la altura montada h, en la capa z."""
    a = radians(p["tilt"])
    return (h - p["rail_h"] * sin(a) ** 2 + z * sin(a)) / cos(a)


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
    x_strip = -(wall - p["lip_side"] + p["strip_w"])    # borde exterior de la franja delantera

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
    slot_in = p["slot_in"]
    root = rest - p["leaf_root"]
    body -= _xy([(x_leaf - slot_in, root), (x_arm, root), (x_arm, rest + 9), (x_leaf - slot_in, rest + 9)], -1, big)

    # Brazo izquierdo (+x): tope de la hoja abajo, agarre arriba
    c, e = p["corner"], p["entry"]
    y_top, y_grip = rest + p["left_h"], rest + p["left_grip_from"]
    body += _xy([(x_arm, root - 1), (x_out, root - 1), (x_out, y_top - c), (x_out - c, y_top), (wall + e, y_top),
                 (wall, y_top - e), (wall, y_grip), (x_arm, y_grip)], 0, top)
    body += _grip(p, wall, (y_grip, y_top), [(y_grip, y_top)], back + p["back_gap_left"], +1)

    # Brazo derecho (−x): dos tramos y, entre ellos, la ventana USB-C abierta hacia atrás.
    # Los une solo la franja delantera (z = 0 a lip_t), que crece hacia afuera por delante de la ficha.
    lt = p["lip_t"]
    y_w0, y_w1, y_r = rest + p["window_y0"], rest + p["window_y1"], rest + p["right_h"]
    c_r = p["right_wall"] - e - 1.0                 # deja un filo recto de 1 mm
    for y0, y1, out in ((rest - 1, y_w0, c_r), (y_w1, y_r, c_r)):
        body += _xy([(-wall, y0), (-wall, y1 - e), (-wall - e, y1), (x_right + out, y1), (x_right, y1 - out),
                     (x_right, y0)], 0, top)
    y_s = y_w0 - p["strip_below"]
    body += _xy([(-wall - 1, y_s - (x_right - x_strip) - 1), (x_right, y_s - (x_right - x_strip)), (x_strip, y_s),
                 (x_strip, y_r - c), (x_strip + c, y_r), (-wall - e, y_r), (-wall - 1, y_r - e)], 0, lt)
    body += _grip(p, wall, (rest - 1, y_r), [(rest - 1, y_w0), (y_w1, y_r)], back + p["back_gap_right"], -1,
                  lead=p["back_lead"])
    # Rincones de la ventana redondeados (arco cóncavo en facetas, mira hacia arriba en la cama). Solo en
    # el ancho de la pared: no invaden el hueco del celular ni el chaflán de entrada del tramo de abajo.
    r_w, g45 = p["window_root_r"], sqrt(2) - 1      # g45: lo que corre una esquina a 45° al crecer 1
    arc = [(r_w * (1 - sin(radians(q))), r_w * (1 - cos(radians(q)))) for q in range(0, 91, 15)]

    def low_end(g):                                 # punta del tramo de abajo, crecida g
        return [(-wall, y_w0 - e - r_w), (-wall, y_w0 - e), (-wall - e - g, y_w0 + g), (x_right + c_r - g * g45, y_w0 + g),
                (x_right, y_w0 - c_r + g * (1 + g45)), (x_right, y_w0 - e - r_w)]

    def high_end(g):                                # pie del tramo de arriba, crecido g
        return [(-wall, y_w1 + r_w), (-wall, y_w1 - g), (x_right, y_w1 - g), (x_right, y_w1 + r_w)]

    for outline in (low_end, high_end):
        body += loft([make_face(Polyline(*[(x, y, z) for x, y in outline(g)], close=True))
                      for g, z in [(r_w, lt - r_w)] + [(g, lt + u) for g, u in arc]], ruled=True)

    # Labio inferior, en dos tramos; borde sin filo
    lb, le = p["lip_bottom"], p["lip_edge"]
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
    body = fillet(edges, p["leaf_root_r"])

    # Agujero del perno (gota con la punta hacia atrás) y alojamiento de la cabeza
    r, s0 = p["hole_d"] / 2, p["hole_s"]
    seat = p["head_seat_h"]
    hole = _teardrop(p, r, s0, h0 - 1, seat + 0.01)
    hs, hs_back = p["head_half_s"] + p["head_gap"], p["head_half_s"] + p["head_gap_back"]
    x_pocket = p["head_x"] + p["rib_h"] - p["head_interference"]
    pocket = _vertical(p, [(-p["pin_flat"], s0 - hs), (x_pocket, s0 - hs), (x_pocket, s0 + hs_back),
                           (-p["pin_flat"], s0 + hs_back)], seat, seat + 15)
    n0, n1 = p["notch_s"]
    x_pry = x_pocket + p["pry_x"]                   # techo a 45°: sin puente
    pry = _vertical(p, [(x_pocket - 0.1, s0 + n0), (x_pry, s0 + n0), (x_pry, s0 + n1 - p["pry_x"]),
                        (x_pocket, s0 + n1), (x_pocket - 0.1, s0 + n1)], seat, seat + 15)
    body -= hole + pocket + pry

    # Cable: la lengua sin filo donde apoya, y las tres piezas que lo guían
    body -= _tongue_relief(p, [(wb, top), (wm, p["tongue_mid_z"])], ledge_y)
    body += _cable_clamp(p, ledge_y) + _cable_claw(p, ledge_y) + _cable_post(p)

    body = body.clean()
    foot = [ed for ed in body.edges() if ed.bounding_box().max.Z < 1e-4
            and not (x_leaf - 2 * slot_in - 3 < ed.center().X < x_arm + 0.01 and root - 0.01 < ed.center().Y < y_grip - 0.01)]
    body = chamfer(foot, p["foot"])
    return Pos(0, y_shift(p), 0) * body


def _grip(p, wall, lip_y, ledges, ramp0, sign, lead=0.0):
    """Labio delantero (corrido) y apoyos traseros (cara interna a 45°) de una pared lateral."""
    lt, ls, le, br, top = p["lip_t"], p["lip_side"], p["lip_edge"], p["back_reach"], p["body_z"]
    w, e = wall, p["entry"]
    y0, y1 = lip_y
    in_wall = e + 0.5                               # solape con la pared: tapa el chaflán de entrada
    lip = [(w + in_wall, 0), (w - ls, 0), (w - ls, lt - le), (w - ls + le, lt), (w + in_wall, lt)]
    grip = _xz([(sign * x, z) for x, z in lip], y0, y1)
    # entrada: el labio baja 0.6 mm en los últimos 4 mm, y las puntas van achaflanadas
    grip -= _yz([(y1 - 4, lt), (y1 + 1, lt - 0.75), (y1 + 1, lt + 1), (y1 - 4, lt + 1)],
                min(sign * (w - 5), sign * (w + 2)), max(sign * (w - 5), sign * (w + 2)))

    def corner(y, z0, z1):
        return _xy([(sign * (w - ls - 0.01), y - e), (sign * (w - ls + e), y + 0.01),
                    (sign * (w - ls - 0.01), y + 0.01)], z0, z1)

    grip -= corner(y1, -1, lt + 1)
    ledge_sec = [(w, ramp0), (w - br, ramp0 + br), (w - br, top), (w + 1, top), (w + 1, ramp0)]
    for a, b in ledges:
        # el apoyo trasero termina antes que la pared, para no tapar su chaflán de entrada
        ledge = _xz([(sign * x, z) for x, z in ledge_sec], a, b - e) - corner(b - e, lt, 100)
        ledge -= _xy([(sign * w, b - e), (sign * (w + e), b), (sign * w, b)], lt, 100)
        if lead:                                    # entrada también en el espesor, a 45°
            xs = sorted((sign * w, sign * (w - br - 1)))
            ledge -= _yz([(b - e - lead, ramp0), (b, ramp0 + lead + e), (b, ramp0 - 1), (b - e - lead, ramp0 - 1)], *xs)
        grip += ledge
    return grip


def _round_ends(part, x0, x1, r, keep):
    """Redondea las aristas de las dos puntas (planos x0 y x1) cuyo centro cumple keep(y, z)."""
    edges = [ed for ed in part.edges()
             if (abs(ed.bounding_box().min.X - x0) < 1e-4 and abs(ed.bounding_box().max.X - x0) < 1e-4
                 or abs(ed.bounding_box().min.X - x1) < 1e-4 and abs(ed.bounding_box().max.X - x1) < 1e-4)
             and keep(ed.center().Y, ed.center().Z)]
    return fillet(edges, r)


def _long_edges(part, points):
    """Aristas a lo largo de X que pasan por alguno de los puntos (y, z)."""
    return [ed for ed in part.edges().filter_by(Axis.X)
            if any(abs(ed.center().Y - y) < 1e-3 and abs(ed.center().Z - z) < 1e-3 for y, z in points)]


def _tongue_relief(p, line, ledge_y):
    """Chaflán en los dos bordes de la lengua, sobre el tramo donde apoya el cable."""
    c = p["tongue_edge"]
    (xa, za), (xb, zb) = line
    y1, z1 = to_print(p, p["tail_s1"], p["tongue_rear_h"])
    slope = (y1 - ledge_y) / (z1 - p["body_z"])     # la cara de arriba sube con z
    f = c * sqrt(1 + ((xa - xb) / (zb - za)) ** 2)  # c medido perpendicular al borde, llevado a x
    cut = Part()
    for sg in (1, -1):
        secs = []
        for z, fade in ((za, 1.0), (zb - 3, 1.0), (zb, 0.02)):     # se desvanece: sin escalón en voladizo
            x, y = xa + (xb - xa) * (z - za) / (zb - za), ledge_y + slope * (z - za)
            secs.append(make_face(Polyline((sg * (x + 0.5), y + 0.5, z), (sg * (x - f * fade), y + 0.5, z),
                                           (sg * (x - f * fade), y, z), (sg * x, y - c * fade, z),
                                           (sg * (x + 0.5), y - c * fade, z), close=True)))
        cut += loft(secs, ruled=True)
    return cut


def _cable_clamp(p, ledge_y):
    """Anclaje: ranura en V a lo largo de x, abierta hacia el fondo. El cable se empuja con el pulgar."""
    a, half = radians(p["tilt"]), radians(p["clamp_half_deg"])
    top, zmax, t = p["body_z"], p["body_z"] + p["hook_h"], p["hook_t"]
    x0, x1 = p["clamp_x"]
    hc, w = p["clamp_axis_h"], p["clamp_floor_w"] / 2 + p["clamp_rib"]    # w: hasta la pared, sin dientes
    # piso: la esquina de arriba queda a hook_t de la rampa a 45°
    s_f = (t * sqrt(2) + top - ledge_y + (hc + w) * (sin(a) + cos(a)) - p["rail_h"] * sin(a)) / (cos(a) - sin(a))
    s_m = s_f + 20
    wm = w + 20 * tan(half)

    def mouth(side):                                # y de la boca, en la cara de atrás (z = zmax)
        k = side * tan(half)
        s = (zmax + (hc + side * w - k * s_f - p["rail_h"]) * sin(a)) / (cos(a) - k * sin(a))
        return to_print(p, s, hc + side * w + k * (s - s_f))[0]

    y_hi, y_lo = mouth(1), mouth(-1)
    y_o = y_hi + p["hook_post"]
    block = _yz([(y_at(p, p["rail_h"], top - 1), top - 1), (ledge_y, top - 1), (ledge_y, top),
                 (y_o, top + y_o - ledge_y), (y_o, zmax), (y_at(p, p["rail_h"], zmax), zmax)], x0, x1)

    def outline(grow, x):
        pts = [to_print(p, s_f - grow, hc - w - grow), to_print(p, s_f - grow, hc + w + grow),
               to_print(p, s_m, hc + wm + grow), to_print(p, s_m, hc - wm - grow)]
        return make_face(Polyline(*[(x, y, z) for y, z in pts], close=True))

    def groove(grow, xa, xb):
        return extrude(outline(grow, xa), amount=xb - xa, dir=(1, 0, 0))

    part = block - groove(0, x0 - 1, x1 + 1)
    # puntas redondeadas (arco de radio cable_r, en 4 facetas): más robusto que un fillet acá
    r = p["cable_r"]
    arc = [(r * (1 - sin(radians(q))), r * (1 - cos(radians(q)))) for q in (0, 22.5, 45, 67.5, 90)]
    for x, sg in ((x0, 1), (x1, -1)):
        part -= loft([outline(g, x + sg * u) for u, g in arc], ruled=True)
    part = fillet(_long_edges(part, [(y_hi, zmax), (y_lo, zmax)]), p["mouth_r"])

    # dientes redondeados en las dos caras, alternados e inclinados
    r, out, lean = p["clamp_rib_r"], p["clamp_rib"], radians(p["clamp_rib_deg"])
    n = int((x1 - x0 - 6) / p["clamp_rib_pitch"])
    mid = (x0 + x1) / 2
    ribs = Part()
    for side in (1, -1):
        for k in range(n + 1):
            x = mid + (k - n / 2) * p["clamp_rib_pitch"] + side * p["clamp_rib_pitch"] / 4
            # dirección sobre la cara de la ranura: hacia el fondo y hacia la ficha (−x)
            ds, dh = cos(lean) * cos(half), side * cos(lean) * sin(half)
            depth = r - out                         # eje del diente, por dentro de la pared
            s_c, h_c = s_f + 4 - depth * sin(half), hc + side * (w + 4 * tan(half) + depth * cos(half))
            y, z = to_print(p, s_c, h_c)
            d = (-sin(lean), ds * sin(a) + dh * cos(a), ds * cos(a) - dh * sin(a))
            ribs += Plane(origin=(x, y, z), z_dir=d) * Cylinder(r, 30)
    ribs &= groove(0.2, x0 + p["cable_r"], x1 - p["cable_r"]) & Pos((x0 + x1) / 2, 0, 0) * Box(
        x1 - x0, 200, 2 * (zmax - p["mouth_r"]))
    return part + ribs


def claw_axis(p):
    """(y, z) del centro del cable más grueso cuando está enganchado en la uña."""
    ledge_y, top = p["rest_y"] + p["back_reach"], p["body_z"]
    r = p["cable_d_max"] / 2 + p["cable_gap"]
    zc = top + p["hook_h"] - p["hook_tip"] - (r * sqrt(2) - p["claw_over"])
    return zc - top + ledge_y - sqrt(2) * (p["hook_t"] + r), zc


def _cable_claw(p, ledge_y):
    """Uña: sale del travesaño a 45°, pasa por encima del cable y baja por detrás, también a 45°."""
    top, zmax = p["body_z"], p["body_z"] + p["hook_h"]
    r = p["cable_d_max"] / 2 + p["cable_gap"]
    yc, zc = claw_axis(p)
    x0, x1 = p["claw_x"]
    k = p["hook_t"] * sqrt(2)                       # espesor de la rampa medido en la capa
    y_c, y_t, z_t = yc + r, yc + p["claw_over"], zmax - p["hook_tip"]
    y_o = y_c + p["hook_post"]
    part = _yz([(ledge_y - k - 1, top - 1), (ledge_y, top - 1), (ledge_y, top), (y_o, top + y_o - ledge_y),
                (y_o, zmax), (y_t, zmax), (y_t, z_t), (y_c, z_t - (y_c - y_t)), (y_c, top + y_c - ledge_y + k)],
               x0, x1)
    part = _round_ends(part, x0, x1, p["cable_r"], lambda y, z: top - 1 < z < z_t - 0.01 and y < y_c + 0.01
                       and y - ledge_y < z - top - k / 2)
    return fillet(_long_edges(part, [(y_t, zmax), (y_t, z_t)]), p["mouth_r"])


def _cable_post(p):
    """Poste: sostiene el cable por debajo y termina en un labio a 45°."""
    top, zmax = p["body_z"], p["body_z"] + p["hook_h"]
    x0, x1 = p["post_x"]
    hs, lip = p["post_support_h"], p["post_lip"]
    z_t = zmax - p["hook_tip"]
    y_a = y_at(p, hs, z_t - lip)
    part = _yz([(y_at(p, p["rail_h"], top - 1), top - 1), (y_at(p, hs, top - 1), top - 1), (y_a, z_t - lip),
                (y_a + lip, z_t), (y_a + lip, zmax), (y_at(p, p["rail_h"], zmax), zmax)], x0, x1)
    part = _round_ends(part, x0, x1, p["cable_r"], lambda y, z: top - 1 < z < z_t - 0.01 and y > y_at(p, hs, z) - 0.05)
    return fillet(_long_edges(part, [(y_a + lip, zmax), (y_a + lip, z_t)]), p["mouth_r"])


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
    ld = p["rib_lead"]
    head -= _xz([(seat - 1, z_top + p["rib_h"] - ld), (seat, z_top + p["rib_h"] - ld), (seat + ld, z_top + p["rib_h"]),
                 (seat + ld, z_top + 1), (seat - 1, z_top + 1)], -hs, hs)
    part = (shank + head) & Pos(0, 0, 0) * Box(100, 100, 50, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = part.clean()
    edges = [ed for ed in part.edges() if ed.bounding_box().max.Z < 1e-4 and abs(ed.center().Y) > r - 0.1]
    part = chamfer(edges, p["pin_foot"])
    return Pos(-4, 0, 0) * part


def build(p):
    return {"cuna": cradle(p), "perno": pin(p)}
