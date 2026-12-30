"""Cuna 15° para Galaxy S23 Ultra sobre el arco RS50, con perno de traba. Spec: spec.md.

v4 (v3 con los cantos cortos rectos): el celular apoya en una rampa que lo empuja contra los labios (z = lip_t); el brazo izquierdo
(+x) es macizo, llega arriba y encastra con una nariz. Brazo derecho (−x) con ventana USB-C abierta
hacia atrás. El cable va por detrás: canal en onda (−x) → por encima de la lengua → canal igual (+x) → PC.

Ejes montados (spec): x a lo ancho, h altura sobre el piso de la canaleta, s hacia el fondo.
Ejes de impresión de la cuna: la pantalla contra la cama. X = x, Y = hacia arriba por la
pantalla, Z = perpendicular a la pantalla hacia atrás. Es el conjunto montado girado
`tilt` sobre x, con la cara delantera en z=0. `to_print` pasa de (s, h) a (y, z).
"""
from math import cos, radians, sin, sqrt, tan

from build123d import *

PARAMS = dict(
    # --- celular (spec Interfaces) ---
    phone_l=163.4,          # largo
    phone_w=78.1,           # ancho: el alto del celular puesto
    phone_t=8.9,            # espesor, sin cámaras
    phone_r_back=2.2,       # canto largo trasero, medido en foto 6
    phone_r_short=0.2,      # spec #39 — cantos cortos, casi rectos: medido en cuna-v3-parcial.mp4; debe andar de 0 a 0.4
    phone_r_corner=2.0,     # esquina en el plano de la pantalla, estimado de foto 1
    tilt=15.0,              # spec #9 — grados hacia atrás
    # --- cola de milano (spec #1, #2, #3): interfaz, no se toca ---
    rail_h=6.0,             # altura de los rieles = hombro de la cuna
    tail_w_base=41.13,      # spec #1 — ancho abajo
    tail_w_top=29.43,       # spec #1 — ancho en el hombro
    tail_h=5.85,            # spec #2 — alto
    tail_s0=3.2,            # spec #3 — frente de la cola
    tail_s1=48.0,           # spec #3 — fondo de la cola
    ramp_deg=45.0,          # rampa del frente de la cola, en impresión
    # --- marco ---
    rest_y=14.4,            # spec Ejes — piso del asiento; da spec #17 (≥ 4 mm)
    body_over=5.1,          # travesaño y brazos: cuánto pasan la espalda del celular
    side_gap=0.35,          # spec #43 (0.3 a 0.4) — hueco lateral, por lado
    lean=40.0,              # spec #31 y Printer constraints — inclinación máxima de las rampas, desde la vertical
    brace_x=34.0,           # spec #29 — desde acá hacia afuera baja el travesaño
    brace_h=2.5,            # spec #29 — hasta esta altura; nunca menos
    bottom_r=2.0,           # radio de las esquinas de abajo
    corner=4.0,             # radio de las esquinas exteriores de arriba
    rear_edge=0.8,          # chaflán de las aristas traseras de afuera
    entry=1.2,              # chaflán de entrada del brazo derecho: cuánto abre
    entry_len=2.5,          # ... y en qué alto
    root_r=1.2,             # rincón entre piso y brazos; la esquina del celular (radio 1 a 3) no lo toca
    foot=0.5,               # chaflán contra la cama (0.4 a 0.6)
    # --- labios (spec #10, #12) ---
    lip_t=2.4,              # plano de referencia de la pantalla
    lip_side=2.85,          # spec #12 (≤ 3.0) — desde la pared; side_gap + 2.5 sobre la pantalla
    lip_bottom=3.0,         # spec #12 — sobre el piso
    lip_gap_half=14.0,      # sin labio al centro: deja pasar el perno
    lip_edge=0.3,           # borde sin filo contra la pantalla
    lip_r=2.5,              # punta de los labios laterales
    lip_lead=0.6,           # entrada: el labio baja esto ...
    lip_lead_y=4.0,         # ... en los últimos milímetros
    # --- asiento y apoyos traseros ---
    seat_in=2.25,           # spec #31 — la rampa cruza el piso esto por delante de la espalda
    back_bottom=2.5,        # spec #13 (≤ 2.5)
    back_right=1.5,         # spec #13 (≤ 2.5) y #40 — la cuña detrás del celular crece 1.2 mm por mm de apoyo
    back_left=1.5,          # spec #13 (≤ 1.5 por encima de 54 mm) y #40: igual en todo el brazo, sin escalón
    back_gap=0.65,          # spec #44 — holgura en el espesor de los tramos rígidos: con canto 0 y todas las caras 0.2 hacia adentro no toca
    grip=0.30,              # spec #41 — aprieto lateral, por lado, con phone_r_short
    grip_left_y=(68.0, 75.5),   # spec #32 y #41 (≥ 6 mm) — zona izquierda sobre el piso; la derecha es el tramo alto
    grip_ramp=2.0,          # la zona izquierda empieza con una rampa de este alto
    grip_ease=0.7,          # entrada suave del tramo alto derecho: cuánto abre en z ...
    grip_ease_len=1.6,      # ... y en qué alto, justo encima de su zona (≈ 20° en planta)
    grip_lead=1.8,          # entrada de los apoyos: cuánto abren en z en la punta ...
    grip_lead_len=2.5,      # ... y en qué alto, contando la entrada suave; deja la zona derecha en ≥ 6 mm
    # --- brazo derecho y ventana USB-C ---
    right_h=58.5,           # spec #14 (57 a 59)
    window_y0=29.5,         # spec #19 — sobre el piso
    window_y1=49.9,         # spec #19
    strip_w=14.0,           # spec #21 (≥ 13 netos) — franja delantera, labio incluido; da el borde exterior (spec #38)
    window_r=0.8,           # esquinas exteriores de la ventana
    window_root_r=0.8,      # radio donde la franja se une a los tramos; con 1.0 roza la ficha corrida
    # --- brazo izquierdo y nariz ---
    left_h=83.3,            # spec #15 (≤ 5 sobre el celular)
    left_wall=9.95,         # spec #34 (≥ 9 hasta 30 mm); con side_gap deja la cara exterior donde estaba
    left_wall_top=7.15,     # spec #34 (≥ 6.5 arriba)
    left_thick_h=32.0,      # desde acá se afina
    taper_r=60.0,           # radio del quiebre de la cara exterior
    nose_in=1.1,            # spec #42 (encastre) — cuánto pasa la punta del celular; del lado firme
    nose_grip=0.0,          # spec #42 — invasión lateral de la nariz sobre la esquina, en reposo; 0: el celular pasa por debajo sin forzarla
    nose_deg=55.0,          # spec #36 (50 a 60) — cara de abajo, desde la horizontal
    nose_entry_deg=25.0,    # spec #36 (≤ 25) — cara de entrada, desde la vertical
    nose_entry_min=0.35,    # la cara de entrada termina en la pared, al menos esto por debajo de la punta del brazo
    nose_r=1.2,             # spec #36 (≥ 1)
    nose_z=5.0,             # spec #37 (≥ 3.5 donde toca) — la nariz completa empieza acá
    nose_lean=38.0,         # su arranque desde la pared (≤ 40)
    # --- canal del cable (spec #22 a #27) ---
    chan_floor_w=3.1,       # spec #23 (3.2 ±0.1): lo más angosto, para que Ø3.6 apriete
    chan_slope=0.19,        # spec #23 — cuánto abre por mm; 5.4° por pared (≤ 6)
    chan_mouth_w=5.0,       # spec #23 — ancho en la boca: desde ahí las paredes siguen paralelas
    chan_depth=12.5,        # spec #24 (≥ 9) — en el eje; la pared de abajo queda ≈ 1 mm más corta
    chan_wall=3.0,          # spec #27 (≥ 3)
    wave_len=38.0,          # spec #25 — largo de la retención, desde el borde exterior derecho
    wave_n=4,               # curvas en ese largo
    wave_r=12.0,            # spec #25 (≥ 10) — radio del eje; con 4 curvas suman 186°
    exit_n=4,               # curvas de la salida: igual a la retención, para que el bloque también rigidice el brazo
    mouth_r=1.5,            # spec #26 (≥ 1.5)
    rim_r=0.6,              # borde del canal
    tie_w=4.5,              # pasaje para precinto: ancho
    tie_t=1.6,              # alto recto
    tie_roof=38.0,          # techo a dos aguas (≤ 40)
    tie_sink=0.8,           # baja esto respecto del piso del canal
    tie_notch=1.2,          # muesca en la pared de arriba, para que el precinto vuelva
    # --- lengua trasera ---
    tongue_rear_h=10.5,     # altura de la lengua en su extremo trasero
    tongue_w_beam=90.0,     # ancho donde nace del travesaño
    tongue_w_mid=60.0,      # ancho en tongue_mid_z: hasta ahí se abre a 45° para rigidizar el travesaño
    tongue_mid_z=30.0,
    tongue_w_rear=44.0,     # ancho en el extremo trasero
    tongue_edge=1.5,        # chaflán donde cruza el cable (spec #26)
    # --- perno (idéntico a v2) y su alojamiento ---
    hole_d=6.0,             # spec #4
    hole_s=8.0,             # spec #4
    pin_d=5.3,              # spec #5
    pin_depth=3.5,          # spec #7 — bajo el piso de la canaleta; nunca más de 3.9
    pin_flat=1.9,           # cara plana a esta distancia del eje: quedan 267° de contacto
    pin_tip=0.8,            # chaflán de la punta
    pin_foot=0.4,           # chaflán contra la cama
    head_seat_h=8.5,        # altura donde asienta la cabeza
    head_half_s=3.8,        # media cabeza a lo largo de s
    head_x=4.3,             # la cabeza llega hasta acá en +x (en −x es la cara plana)
    head_sink=0.4,          # spec #8
    head_gap=0.25,          # tolerances: sliding — lado −s
    head_gap_back=0.40,     # spec #28 — lado +s: el techo del alojamiento es un puente y cuelga
    head_interference=0.15, # spec #6 (0.1 a 0.2) — entre los nervios y el alojamiento
    rib_h=0.4,              # nervios de la cabeza
    rib_w=0.8,
    rib_lead=0.35,          # chaflán de entrada de los nervios
    rib_s=(-3.2, 3.2),      # posición de los nervios respecto del eje
    notch_h=1.4,            # muesca para la uña o el destornillador
    notch_x=1.3,
    notch_s=(-2.5, 2.3),    # tramo de la muesca y del hueco de acceso
    pry_x=3.8,              # hueco de acceso junto a la cabeza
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


def _plate(points, z0, z1):
    """Prisma a lo largo de Z; cada vértice es (x, y) o (x, y, radio) y sale redondeado."""
    pts = [(Vector(q[0], q[1]), q[2] if len(q) > 2 else 0.0) for q in points]
    ends, edges = [], []
    for i, (v, r) in enumerate(pts):
        a, b = (pts[i - 1][0] - v).normalized(), (pts[(i + 1) % len(pts)][0] - v).normalized()
        if r <= 0:
            ends.append((v, v))
            continue
        half = a.get_angle(b) / 2
        d = r / tan(radians(half))
        mid = v + (a + b).normalized() * (r / sin(radians(half)) - r)
        edges.append(ThreePointArc(v + a * d, mid, v + b * d))
        ends.append((v + a * d, v + b * d))
    for i, (_, out) in enumerate(ends):
        nxt = ends[(i + 1) % len(ends)][0]
        if (nxt - out).length > 1e-6:
            edges.append(Line(out, nxt))
    return Pos(0, 0, z0) * extrude(Face(Wire(edges)), amount=z1 - z0, dir=(0, 0, 1))


def _mounted(p):
    """Ejes (x, h, s) montados -> ejes de impresión: un perfil en (x, h) extruido en s."""
    return Pos(0, 0, p["rail_h"] * sin(radians(p["tilt"]))) * Rot(-p["tilt"], 0, 0)


def layout(p):
    """Medidas derivadas, para el modelo y para las comprobaciones."""
    half, rest, back = p["phone_l"] / 2, p["rest_y"], p["lip_t"] + p["phone_t"]
    k = radians(p["lean"])
    wall = half + p["side_gap"]
    x_out, x_r = wall + p["left_wall"], -(wall - p["lip_side"] + p["strip_w"])
    y_top = rest + p["left_h"]
    # altura del celular: el canto trasero, un círculo de radio r, apoya en la rampa
    r = p["phone_r_back"]
    rise = r / cos(k) - r + (p["seat_in"] - r) * tan(k)
    # z donde una rampa de `lean` toca el canto corto, medida en el borde nominal del celular
    r = p["phone_r_short"]
    side_z = back - r * (cos(k) + sin(k) - 1) / sin(k)
    # nariz: cara de abajo tangente a la esquina del celular, corrida nose_grip hacia él
    f, e, rt, r = radians(p["nose_deg"]), radians(p["nose_entry_deg"]), p["nose_r"], p["phone_r_corner"]
    n, m = (sin(f), cos(f)), (-cos(e), sin(e))      # normales: abajo (saliendo del celular) y entrada
    low = (half - r) * n[0] + (rest + rise + p["phone_w"] - r) * n[1] + r - p["nose_grip"] * n[0]
    cx = half - p["nose_in"] + rt
    cy = (low + rt - cx * n[0]) / n[1]
    ent = cx * m[0] + cy * m[1] + rt
    det = n[0] * m[1] - n[1] * m[0]
    tip = ((low * m[1] - n[1] * ent) / det, (n[0] * ent - m[0] * low) / det)
    entry_y = (ent - wall * m[0]) / m[1]
    if entry_y > y_top - p["nose_entry_min"]:
        raise ValueError(f"left_h={p['left_h']} no deja lugar a la nariz y su entrada: "
                         f"mínimo {entry_y - rest + p['nose_entry_min']:.2f}")
    # canal del cable, en (h, s) montados
    wave = p["wave_len"] / (2 * p["wave_n"] * p["wave_r"])          # seno del ángulo de cada curva
    amp = p["wave_r"] * (1 - sqrt(1 - wave ** 2))
    w1 = p["chan_mouth_w"]
    hc = p["brace_h"] + p["chan_wall"] + w1 / 2 + amp
    # el piso deja chan_wall hasta la rampa del asiento, en la cresta de la onda
    a, h_hi = radians(p["tilt"]), hc + p["chan_floor_w"] / 2 + amp
    y0, z0 = to_print(p, 0, h_hi)
    s_f = (back - p["seat_in"] + (y0 - rest) / tan(k) + p["chan_wall"] / sin(k) - z0) / (cos(a) - sin(a) / tan(k))
    zt = to_print(p, s_f + p["chan_depth"], hc)[1]
    h_up = hc + w1 / 2 + amp
    s_up = (zt + (h_up - p["rail_h"]) * sin(a)) / cos(a)
    y_pad = to_print(p, s_up, h_up)[0] + p["chan_wall"] / cos(a + p["chan_slope"] / 2)
    return dict(half=half, wall=wall, back=back, top=back + p["body_over"], x_out=x_out, x_r=x_r, y_top=y_top, rise=rise, side_z=side_z,
                nose_tip=tip, nose_wall_y=(low - wall * n[0]) / n[1], nose_y=cy,
                entry_y=entry_y, entry_x=(ent - y_top * m[1]) / m[0],
                wave=wave, amp=amp, hc=hc, s_f=s_f, zt=zt, y_pad=y_pad,
                pad_r=(x_r, x_r + p["wave_len"]), pad_l=(x_out - p["wave_len"] * p["exit_n"] / p["wave_n"], x_out))


def cradle(p):
    big = 200.0
    a = radians(p["tilt"])
    g = layout(p)
    half, wall, back, x_out, x_r, y_top = (g[k] for k in ("half", "wall", "back", "x_out", "x_r", "y_top"))
    rest, top, lt, ls = p["rest_y"], g["top"], p["lip_t"], p["lip_side"]
    y_w0, y_w1, y_r = rest + p["window_y0"], rest + p["window_y1"], rest + p["right_h"]
    c, e, ey, wr = p["corner"], p["entry"], p["entry_len"], p["window_r"]

    # Marco: travesaño, brazo izquierdo y tramo bajo del derecho, en una sola planta
    frame = _plate([(x_r, -20), (x_out, -20), (x_out, rest + p["left_thick_h"], p["taper_r"]),
                    (x_out - p["left_wall"] + p["left_wall_top"], y_top, c), (g["entry_x"], y_top),
                    (wall, g["entry_y"]), (wall, rest, p["root_r"]), (-wall, rest, p["root_r"]), (-wall, y_w0 - ey),
                    (-wall - e, y_w0), (x_r, y_w0)], 0, top)
    # Tramo alto del derecho, al ras del bajo y de la franja delantera que los une
    upper = _plate([(x_r, y_w1), (-wall, y_w1), (-wall, y_r - ey), (-wall - e, y_r), (x_r, y_r, c)], 0, top)
    # aristas traseras de afuera, con el mismo chaflán que los bloques del cable
    k = p["rear_edge"]
    frame = chamfer([ed for ed in frame.edges().group_by(Axis.Z)[-1] if ed.center().X > wall + 2 or ed.center().X < -wall - e - 1], k)
    upper = chamfer([ed for ed in upper.edges().group_by(Axis.Z)[-1] if ed.center().X < -wall - e - 1], k)
    strip = _plate([(x_r, rest), (-wall + ls, rest), (-wall + ls, y_r, p["lip_r"]), (x_r, y_r, c)], 0, lt)
    body = frame + upper + strip
    roots = [ed for ed in body.edges() if abs(ed.bounding_box().min.Z - lt) < 1e-4 and abs(ed.bounding_box().max.Z - lt) < 1e-4
             and ed.center().X < -wall and (ed.length > 5 and min(abs(ed.center().Y - y) for y in (y_w0, y_w1)) < 0.01
                                            or abs(ed.center().Y - y_w0 + ey / 2) < 0.01)]  # y al pie del chaflán de entrada
    body = fillet(roots, p["window_root_r"])
    corners = [ed for ed in body.edges().filter_by(Axis.Z) if ed.length > 5 and abs(ed.center().X - x_r) < 0.01
               and min(abs(ed.center().Y - y) for y in (y_w0, y_w1)) < 0.01]
    body = fillet(corners, wr)

    # Labios: todos terminan en z = lip_t, la referencia de la pantalla
    body += _plate([(wall - ls, rest), (wall + e, rest), (wall + e, y_top), (wall - ls, y_top, p["lip_r"])], 0, lt)
    for x0, x1 in ((-wall - 1, -p["lip_gap_half"]), (p["lip_gap_half"], wall + 1)):
        body += _yz([(rest - 1, 0), (rest + p["lip_bottom"], 0), (rest + p["lip_bottom"], lt), (rest - 1, lt)], x0, x1)
    inner = [ed for ed in body.edges() if abs(ed.bounding_box().min.Z - lt) < 1e-4 and abs(ed.bounding_box().max.Z - lt) < 1e-4
             and abs(ed.center().X) < wall - 0.5 and ed.center().Y > rest + 0.5]
    body = chamfer(inner, p["lip_edge"])
    d, y_l = p["lip_lead"], p["lip_lead_y"]
    for y1, x0, x1 in ((y_top, wall - ls - 1, wall + e), (y_r, -wall - e, -wall + ls + 1)):
        body -= _yz([(y1 - y_l, lt), (y1 + 1, lt - d * (y_l + 1) / y_l), (y1 + 1, back - 1), (y1 - y_l, back - 1)], x0, x1) \
            & _xz([(-half, 0), (half, 0), (half, big), (-half, big)], 0, big)

    # Asiento: la rampa trasera empuja el celular contra los labios
    t = tan(radians(p["lean"]))
    z_s = back - p["seat_in"]                       # donde la rampa cruza el piso
    ledge_y = rest + p["back_bottom"]
    body += _yz([(rest - 1, z_s - 1 / t), (ledge_y, z_s + p["back_bottom"] / t), (ledge_y, top), (rest - 1, top)],
                -wall - 1, wall + 1)
    # Apoyos de los brazos: tope con back_gap y, arriba, la zona de contacto con grip
    loose, tight, lead, n = p["back_gap"], -p["grip"] / t, p["grip_lead"], p["grip_lead_len"]
    zone0, zone1 = (rest + y for y in p["grip_left_y"])
    body += _ledge(p, +1, p["back_left"], [(rest, loose), (zone0 - p["grip_ramp"], loose), (zone0, tight), (zone1, tight), (y_top, lead)])
    body += _ledge(p, -1, p["back_right"], [(rest, loose), (y_w0 - n, loose), (y_w0, lead)])
    body += _ledge(p, -1, p["back_right"], [(y_w1, tight), (y_r - n, tight), (y_r - n + p["grip_ease_len"], tight + p["grip_ease"]), (y_r, lead)])

    # Nariz: nace de la pared con una rampa y encastra sobre la esquina del celular
    nose = _plate([(wall + 2, g["nose_wall_y"]), (wall, g["nose_wall_y"]), (*g["nose_tip"], p["nose_r"]),
                   (g["entry_x"], y_top), (wall + 2, y_top)], 0, top - p["rear_edge"])
    k = p["nose_in"] + p["side_gap"]
    z_n = p["nose_z"] - k / tan(radians(p["nose_lean"]))
    body += nose - _xz([(wall - big, 0), (wall + 3, 0), (wall + 3, z_n - 3 / tan(radians(p["nose_lean"]))),
                        (wall - k, p["nose_z"]), (wall - big, p["nose_z"])], 0, big)

    # Canal del cable: retención a la derecha y guía de salida a la izquierda, con la misma sección
    for (x0, x1), n, up in ((g["pad_r"], p["wave_n"], 1), (g["pad_l"], p["exit_n"], -1)):
        body = _cable_pad(p, g, body, x0, x1, n, up)

    # Cara de abajo: hombro sobre los rieles y travesaño reforzado, con la misma inclinación
    q, hb, hr, cr = p["brace_x"], p["brace_h"], p["rail_h"], p["bottom_r"]
    keep = _mounted(p) * _plate([(-q, hr), (q, hr), (q + hr - hb, hb), (x_out, hb, cr), (x_out, big), (x_r, big),
                                 (x_r, hb, cr), (-q - hr + hb, hb)], -60, 100)
    body &= keep
    k, y0 = p["rear_edge"], y_at(p, hb, g["zt"])
    body -= _yz([(y0 - 1, g["zt"] - k - 1), (y0 + k + 1, g["zt"] + 1), (y0 - 1, g["zt"] + 1)], -big, big)

    # Lengua trasera: un trapecio en planta
    z_end = 60.0
    wb, wm, wr_, zm = p["tongue_w_beam"] / 2, p["tongue_w_mid"] / 2, p["tongue_w_rear"] / 2, p["tongue_mid_z"]
    z_r = to_print(p, p["tail_s1"], p["rail_h"])[1]
    side = [to_print(p, 0, hr), (rest, 0), (rest, z_s), (ledge_y, z_s + p["back_bottom"] / t),
            (ledge_y, top), to_print(p, p["tail_s1"], p["tongue_rear_h"]), to_print(p, p["tail_s1"], hr)]
    tongue = _yz(side, -big, big) & _xz([(-wb, 0), (wb, 0), (wb, top), (wm, zm), (wr_, z_r), (wr_, z_end),
                                         (-wr_, z_end), (-wr_, z_r), (-wm, zm), (-wb, top)], -big, big)
    rim = [ed for ed in tongue.edges() if ed.center().Z > top + 1 and abs(ed.center().X) > wr_ - 0.01
           and ed.bounding_box().max.Z - ed.bounding_box().min.Z > 5 and ed.center().Y > ledge_y]
    body += chamfer(rim, p["tongue_edge"])

    # Cola de milano, con la rampa delantera a 45° de la impresión (interfaz: igual que v2)
    t0, t1 = p["tail_w_top"] / 2, p["tail_w_base"] / 2
    h0 = p["rail_h"] - p["tail_h"]
    over = 0.5                                      # solape dentro del cuerpo
    tail_sec = [(-t0, p["rail_h"] + over), (t0, p["rail_h"] + over), (t0, p["rail_h"]), (t1, h0),
                (-t1, h0), (-t0, p["rail_h"])]
    face = make_face(Polyline(*[(x, *to_print(p, 0, h)) for x, h in tail_sec], close=True))
    tail = extrude(face, amount=p["tail_s1"], dir=(0, sin(a), cos(a)))
    back_per_h = tan(radians(p["ramp_deg"]) - a)    # cuánto retrocede la rampa por mm que baja
    s0 = p["tail_s0"]
    body += tail & _yz([to_print(p, s0, hr + over), to_print(p, s0, hr), to_print(p, s0 + 10 * back_per_h, hr - 10),
                        to_print(p, big, hr - 10), to_print(p, big, hr + over)], -big, big)

    # Agujero del perno (gota con la punta hacia atrás) y alojamiento de la cabeza (igual que v2)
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

    body = body.clean()
    body = chamfer([ed for ed in body.edges() if ed.bounding_box().max.Z < 1e-4], p["foot"])
    return Pos(0, y_shift(p), 0) * body


def _ledge(p, sign, reach, stops):
    """Apoyo trasero de un brazo. `stops`: (y, separación en z entre la rampa y el canto del celular)."""
    g, t = layout(p), tan(radians(p["lean"]))
    x_in, x_w = g["half"] - reach, g["wall"] + p["entry"]
    z_at = lambda x, dz: g["side_z"] + dz + (g["half"] - x) / t
    secs = [make_face(Polyline(*[(sign * x, y, z) for x, z in (
        (x_w, z_at(x_w, dz)), (x_in, z_at(x_in, dz)), (x_in, g["top"]), (x_w, g["top"]))], close=True)) for y, dz in stops]
    out = loft(secs[:2], ruled=True)
    for i in range(1, len(secs) - 1):
        out += loft(secs[i:i + 2], ruled=True)
    # las puntas llevan el mismo chaflán trasero que el brazo
    top, k = g["top"], p["rear_edge"]
    for (y, _), d in ((stops[0], -1), (stops[-1], 1)):
        if y > p["rest_y"]:
            xs = sorted((sign * (x_in - 1), sign * (x_w + 1)))
            out -= _yz([(y - d * k, top), (y + d, top - k - 1), (y + d, top + 1), (y - d * k, top + 1)], *xs)
    return out


def _wave(p, g, x0, x1, n, up, w, s):
    """Contorno del canal a la profundidad s: n arcos iguales y alternados, con las bocas redondeadas.
    Ejes (x, h, s). `up`: +1 si la primera curva es una cresta."""
    r, sn, rm, hc = p["wave_r"], g["wave"], p["mouth_r"], g["hc"]
    cs, ext = sqrt(1 - sn ** 2), 3.0
    at = lambda q: Vector(q.X, q.Y, s)
    sides = []
    for side in (1, -1):
        arcs = []                                   # (centro, radio, cresta/valle, punto inicial, punto final)
        for i in range(n):
            u = up * (-1) ** i
            o, q = Vector(x0 + (2 * i + 1) * r * sn, hc - u * r * cs), r + u * side * w / 2
            arcs.append([o, q, u, o + Vector(-q * sn, u * q * cs), o + Vector(q * sn, u * q * cs)])
        flares = []
        for k, x, into in ((0, x0 - 0.01, 1), (-1, x1 + 0.01, -1)):
            o, q, u = arcs[k][:3]
            d, cx = q + u * side * rm, x + into * rm    # círculo de la boca, tangente al arco y a la cara
            c = Vector(cx, o.Y + u * sqrt(d ** 2 - (cx - o.X) ** 2))
            touch, face = o + (c - o).normalized() * q, Vector(x, c.Y)
            mid = c + ((touch - c) + (face - c)).normalized() * rm
            arcs[k][3 if k == 0 else 4] = touch
            flares.append((face, mid, touch, Vector(x - into * ext, c.Y)))
        a, b = flares
        path = [Line(at(a[3]), at(a[0])), ThreePointArc(at(a[0]), at(a[1]), at(a[2]))]
        for o, q, u, p0, p1 in arcs:
            path.append(ThreePointArc(at(p0), at(o + ((p0 - o) + (p1 - o)).normalized() * q), at(p1)))
        path += [ThreePointArc(at(b[2]), at(b[1]), at(b[0])), Line(at(b[0]), at(b[3]))]
        sides.append((path, a[3], b[3]))
    caps = [Line(at(sides[0][i]), at(sides[1][i])) for i in (1, 2)]
    return Face(Wire(sides[0][0] + sides[1][0] + caps))


def _cable_pad(p, g, body, x0, x1, n, up):
    """Agrega un bloque macizo que continúa la rampa del asiento y le corta el canal en onda, abierto hacia
    atrás. El corte es sobre todo el cuerpo: el fondo del canal entra en el travesaño."""
    rest, t, zt, y1 = p["rest_y"], tan(radians(p["lean"])), g["zt"], g["y_pad"]
    z_s = g["back"] - p["seat_in"]
    pad = _yz([(-20, z_s), (rest, z_s), (y1, z_s + (y1 - rest) / t), (y1, zt), (-20, zt)], x0, x1)
    pad = chamfer([ed for ed in pad.edges().group_by(Axis.Z)[-1] if ed.center().Y > 0], p["rear_edge"])
    s1, w0, w1 = p["chan_depth"] + 4, p["chan_floor_w"], p["chan_mouth_w"]
    sm = (w1 - w0) / p["chan_slope"]                # hasta acá abre en cuña; después, paredes paralelas
    m = _mounted(p)
    at = lambda w, d: _wave(p, g, x0, x1, n, up, w, g["s_f"] + d)
    cut = loft([at(w0, 0), at(w1, sm)], ruled=True) + extrude(at(w1, sm), amount=s1 - sm, dir=(0, 0, 1))
    body = body + pad - (m * cut & Pos((x0 + x1) / 2, 0, 0) * Box(x1 - x0, 400, 400))
    rim = [ed for ed in body.edges() if abs(ed.bounding_box().min.Z - zt) < 1e-4 and x0 < ed.center().X < x1 and _in_channel(p, g, ed)]
    body = fillet(rim, p["rim_r"])
    if up > 0:                                      # pasaje para precinto, en el primer valle de la retención
        r, sn = p["wave_r"], g["wave"]
        xt, w, d = x0 + 3 * r * sn, p["tie_w"] / 2, p["tie_t"]
        s0, h1 = g["s_f"] - p["tie_sink"], g["hc"] - g["amp"] + w1 / 2 + p["tie_notch"]
        prof = [(xt - w, s0), (xt + w, s0), (xt + w, s0 + d), (xt, s0 + d + w / tan(radians(p["tie_roof"]))), (xt - w, s0 + d)]
        hole = extrude(make_face(Polyline(*[(x, -20, s) for x, s in prof], close=True)), amount=20 + g["hc"], dir=(0, 1, 0))
        slot = Pos(xt, (g["hc"] + h1) / 2 - 1, s0 + 20) * Box(2 * w, h1 - g["hc"] + 2, 40)
        body -= m * (hole + slot)
    return body


def _in_channel(p, g, ed):
    """El centro de la arista está cerca del eje del canal."""
    a, c = radians(p["tilt"]), ed.center()
    h = c.Y * cos(a) - (c.Z - p["rail_h"] * sin(a)) * sin(a)
    return abs(h - g["hc"]) < g["amp"] + 0.5 + p["chan_mouth_w"] / 2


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
