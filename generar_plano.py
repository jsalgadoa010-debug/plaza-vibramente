# -*- coding: utf-8 -*-
"""Genera el plano de implantación de la Plaza Comercial Deportiva "Vibramente".
Todas las coordenadas están en METROS. x = oeste→este, y = norte(calle)→sur.
Ejecutar:  python3 generar_plano.py   → crea plano-vibramente.html
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- utilidades
def n(v, d=1):
    """Número con punto decimal y coma de miles (uso común en Ecuador)."""
    s = f"{v:,.{d}f}"
    if d and s.endswith("0" * d):
        s = s[: -(d + 1)]
    return s

def rect(x0, y0, x1, y1, cls="", extra=""):
    return f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" class="{cls}" {extra}/>'

def line(x0, y0, x1, y1, cls=""):
    return f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" class="{cls}"/>'

def text(x, y, s, cls="", size=1.6, anchor="middle", rot=None, weight=None):
    tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" '
            f'text-anchor="{anchor}" dominant-baseline="middle"{tr}{w}>{s}</text>')

def tree(x, y, r=1.6):
    return f'<circle cx="{x}" cy="{y}" r="{r}" class="tree"/><circle cx="{x}" cy="{y}" r="0.25" class="trunk"/>'

def dim_h(x0, x1, y, label=None, size=1.3, tick=0.8):
    """Cota horizontal con marcas de arquitecto (diagonales)."""
    lab = label if label is not None else n(x1 - x0)
    out = [line(x0, y, x1, y, "dim")]
    for x in (x0, x1):
        out.append(line(x, y - tick, x, y + tick, "dimext"))
        out.append(line(x - 0.6, y + 0.6, x + 0.6, y - 0.6, "dimtick"))
    out.append(text((x0 + x1) / 2, y - 1.0, lab, "dimtxt", size))
    return "".join(out)

def dim_v(y0, y1, x, label=None, size=1.3, tick=0.8):
    lab = label if label is not None else n(y1 - y0)
    out = [line(x, y0, x, y1, "dim")]
    for y in (y0, y1):
        out.append(line(x - tick, y, x + tick, y, "dimext"))
        out.append(line(x - 0.6, y + 0.6, x + 0.6, y - 0.6, "dimtick"))
    out.append(text(x - 1.0, (y0 + y1) / 2, lab, "dimtxt", size, rot=-90))
    return "".join(out)

# ---------------------------------------------------------------- geometría
LOT_W, LOT_H = 90, 100
E = {  # x0, y0, x1, y1
    "retiro":     (0, 0, 90, 5),
    "cancha":     (32, 6, 88, 60),
    "campo":      (34, 14, 86, 52),          # superficie de juego F7 52 x 38
    "graderio":   (45, 7.5, 75, 12),
    "pizzeria":   (8, 10, 24, 20),
    "terraza_pz": (8, 5.5, 24, 10),
    "plaza":      (13, 29, 26, 67),          # 13 x 38 = 494 m² por piso
    "galeria":    (23, 29, 26, 67),
    "ingreso":    (26, 0, 32, 67),           # vía de ingreso/salida 6 m
    "peatonal":   (24, 0, 26, 29),           # acceso peatonal 2 m
    "conector":   (7, 22, 26, 28),
    "via_oeste":  (7, 28, 13, 67),
    "via_sur":    (7, 67, 88, 73),
    "acera_pz":   (7, 20, 24, 22),
    "acera_cn":   (32, 60, 88, 62),
    "andador":    (2, 78, 88, 80),
    "jardin":     (2, 80, 34, 98),
    "deck":       (36, 81, 66, 88),
    "cafe":       (39, 88.5, 63.4, 93.38),   # 4 contenedores 40' (2 x 2) = 24.4 x 4.88
    "servicios":  (74, 88, 86, 94),
}
STALL_W, STALL_D = 2.5, 5.0
P_OESTE = dict(x0=2, x1=7, y0=29, count=15)        # perpendiculares, en columna
P_A = dict(y0=62, y1=67, x0=32, count=22)          # bajo la cancha
P_B = dict(y0=73, y1=78, x0=2, count=34)           # fila sur
PCD = {5, 6, 7}                                    # índices accesibles en fila B (frente a la plaza)

def area(k):
    x0, y0, x1, y1 = E[k]
    return (x1 - x0) * (y1 - y0)

n_park = P_OESTE["count"] + P_A["count"] + P_B["count"]
a_park = n_park * STALL_W * STALL_D
a_vehic = sum(area(k) for k in ("ingreso", "conector", "via_oeste", "via_sur"))
a_peat = sum(area(k) for k in ("peatonal", "acera_pz", "acera_cn", "andador"))
a_plaza_pb = area("plaza")
a_cafe = area("cafe")
AREAS = [
    ("Área deportiva (cancha F7 + bandas y graderío)", area("cancha"), "dep"),
    ("Plaza comercial · huella (2 pisos)", a_plaza_pb, "plaza"),
    ("Pizzería", area("pizzeria"), "pz"),
    ("Terraza pizzería (pérgola curva)", area("terraza_pz"), "pzt"),
    ("Container café (4 contenedores 40')", a_cafe, "cafe"),
    ("Deck / terraza del café", area("deck"), "deck"),
    ("Servicios (basura, cisterna, tableros)", area("servicios"), "serv"),
    (f"Parqueaderos ({n_park} puestos de 2.5 × 5.0 m)", a_park, "park"),
    ("Circulación vehicular (vías de 6 m)", a_vehic, "via"),
    ("Circulación peatonal", a_peat, "peat"),
]
used = sum(a for _, a, _ in AREAS)
a_verde = LOT_W * LOT_H - used
AREAS.append(("Áreas verdes, retiros y jardín", a_verde, "verde"))
assert abs(sum(a for _, a, _ in AREAS) - 9000) < 1e-6

# ---------------------------------------------------------------- dibujo implantación
def site_svg():
    s = []
    # calle
    s.append(rect(-12, -12, 102, -1.5, "street"))
    s.append(line(-12, -6.75, 102, -6.75, "laneline"))
    s.append(text(45, -9.2, "CALLE ANTONIO ARIAS", "streettxt", 2.0, weight=700))
    s.append(text(45, -4.2, "sentido →  ·  ref. Vía Arrayanes · Puembo", "streetsub", 1.3))
    s.append(f'<path d="M 74 -4.2 h 8 m -1.6 -1 l 1.6 1 l -1.6 1" class="arrow"/>')

    # lote: fondo verde general (todo lo no construido)
    s.append(rect(0, 0, LOT_W, LOT_H, "green"))
    # retiro frontal (línea)
    s.append(line(0, 5, 90, 5, "retiroline"))
    s.append(text(12, 2.5, "RETIRO FRONTAL 5.0 m", "smallcap", 1.1))

    # circulación vehicular
    for k in ("ingreso", "conector", "via_oeste", "via_sur"):
        s.append(rect(*E[k], "asphalt"))
    # ejes de vía
    s.append(line(29, 0.5, 29, 66.5, "axis"))
    s.append(line(7.5, 70, 87.5, 70, "axis"))
    s.append(line(10, 28.5, 10, 66.5, "axis"))
    s.append(line(7.5, 25, 25.5, 25, "axis"))
    # flechas de sentido
    s.append('<path d="M 30.5 8 v 6 m -0.8 -1.4 l 0.8 1.4 l 0.8 -1.4" class="arrowW"/>')
    s.append('<path d="M 27.5 14 v -6 m -0.8 1.4 l 0.8 -1.4 l 0.8 1.4" class="arrowW"/>')
    s.append(text(29, 2.6, "INGRESO", "smallcapW", 0.85))

    # peatonal
    for k in ("peatonal", "acera_pz", "acera_cn", "andador"):
        s.append(rect(*E[k], "paving"))

    # parqueaderos
    def stalls_row(x0, y0, y1, count, pcd=set()):
        out = [rect(x0, y0, x0 + count * STALL_W, y1, "parkfill")]
        for i in range(count):
            if i in pcd:
                out.append(rect(x0 + i * STALL_W, y0, x0 + (i + 1) * STALL_W, y1, "pcd"))
                out.append(text(x0 + (i + .5) * STALL_W, (y0 + y1) / 2, "PcD", "pcdtxt", 0.8))
        for i in range(count + 1):
            out.append(line(x0 + i * STALL_W, y0, x0 + i * STALL_W, y1, "stall"))
        return "".join(out)
    s.append(stalls_row(P_A["x0"], P_A["y0"], P_A["y1"], P_A["count"]))
    s.append(stalls_row(P_B["x0"], P_B["y0"], P_B["y1"], P_B["count"], PCD))
    po = P_OESTE
    s.append(rect(po["x0"], po["y0"], po["x1"], po["y0"] + po["count"] * STALL_W, "parkfill"))
    for i in range(po["count"] + 1):
        y = po["y0"] + i * STALL_W
        s.append(line(po["x0"], y, po["x1"], y, "stall"))
    s.append(text(60, 64.5, f"{P_A['count']} PUESTOS", "parktxt", 1.15))
    s.append(text(60, 75.5, f"{P_B['count']} PUESTOS (3 PcD)", "parktxt", 1.15))
    s.append(text(4.5, 48, f"{po['count']} PUESTOS", "parktxt", 1.1, rot=-90))

    # cancha
    s.append(rect(*E["cancha"], "sportzone"))
    s.append(rect(*E["campo"], "turf"))
    cx0, cy0, cx1, cy1 = E["campo"]
    mx, my = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    s.append(rect(cx0, cy0, cx1, cy1, "fieldline", 'fill="none"'))
    s.append(line(mx, cy0, mx, cy1, "fieldline"))
    s.append(f'<circle cx="{mx}" cy="{my}" r="6" class="fieldline" fill="none"/>')
    s.append(f'<circle cx="{mx}" cy="{my}" r="0.35" class="fielddot"/>')
    for side in (0, 1):
        x = cx0 if side == 0 else cx1
        d = 1 if side == 0 else -1
        s.append(rect(min(x, x + d * 10), my - 12, max(x, x + d * 10), my + 12, "fieldline", 'fill="none"'))
        s.append(rect(min(x, x + d * 4), my - 5, max(x, x + d * 4), my + 5, "fieldline", 'fill="none"'))
        s.append(rect(min(x, x - d * 1.2), my - 3, max(x, x - d * 1.2), my + 3, "goal"))
        s.append(f'<circle cx="{x + d*8}" cy="{my}" r="0.3" class="fielddot"/>')
    s.append(rect(*E["graderio"], "bleacher"))
    gx0, gy0, gx1, gy1 = E["graderio"]
    for i in range(1, 4):
        yy = gy0 + i * (gy1 - gy0) / 4
        s.append(line(gx0, yy, gx1, yy, "bleachline"))
    s.append(text(60, 9.75, "GRADERÍO 30 × 4.5 m", "smallcap", 1.0))
    s.append(rect(50, 54.5, 56, 56, "bench")); s.append(rect(64, 54.5, 70, 56, "bench"))
    s.append(text(60, 57.6, "BANCAS", "smallcap", 0.85))
    s.append(text(60, 21.5, "CANCHA FÚTBOL 7", "label", 2.4, weight=800))
    s.append(text(60, 24.6, "Área deportiva 56.0 × 54.0 m = 3,024 m²", "labelsub", 1.25))
    s.append(text(60, 26.6, "Juego 52 × 38 m · césped sintético", "labelsub", 1.1))
    s.append(rect(*E["cancha"], "fence", 'fill="none"'))

    # pizzería + terraza curva
    x0, y0, x1, y1 = E["terraza_pz"]
    s.append(f'<path d="M {x0} {y1} Q {(x0+x1)/2} {y0-4.2} {x1} {y1} Z" class="pergola"/>')
    for i in range(1, 8):
        xx = x0 + i * 2
        s.append(line(xx, y1, xx, y1 - 1.6 - 2.2 * math.sin(math.pi * i / 8), "pergolaline"))
    s.append(text(16, 8.6, "TERRAZA", "smallcap", 0.9))
    s.append(rect(*E["pizzeria"], "bldg"))
    s.append(text(16, 14.2, "PIZZERÍA", "bldgtxt", 1.7, weight=800))
    s.append(text(16, 16.6, "16.0 × 10.0 = 160 m²", "bldgsub", 1.1))

    # plaza comercial
    x0, y0, x1, y1 = E["plaza"]
    s.append(rect(x0, y0, x1, y1, "bldg2"))
    s.append(rect(*E["galeria"], "gallery"))
    # divisiones de locales (PB) y núcleo
    cuts = [34, 46, 53, 60]
    for c in cuts:
        s.append(line(x0, c, 23, c, "partition"))
    s.append(rect(x0, y0, 23, 34, "core"))
    s.append(text(18, 31.5, "NÚCLEO", "coretxt", 0.85))
    s.append(text(18.0, 50.5, "PLAZA COMERCIAL", "bldgtxt", 1.45, rot=-90, weight=800))
    s.append(text(20.6, 50.5, "2 pisos · 13 × 38 m · 988 m²", "bldgsub", 1.0, rot=-90))
    s.append(text(24.5, 48, "GALERÍA 3 m", "smallcap", 0.75, rot=-90))

    # café + deck
    s.append(rect(*E["deck"], "deckfill"))
    dx0, dy0, dx1, dy1 = E["deck"]
    for i in range(1, 14):
        s.append(line(dx0, dy0 + i * 0.5, dx1, dy0 + i * 0.5, "deckline"))
    s.append(text(51, 84.4, "DECK / TERRAZA CAFÉ · 210 m²", "smallcap", 1.0))
    x0, y0, x1, y1 = E["cafe"]
    s.append(rect(x0, y0, x1, y1, "container"))
    for i in range(1, 2):
        s.append(line(x0 + i * 12.2, y0, x0 + i * 12.2, y1, "partition"))
    s.append(line(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, "partitionfine"))
    s.append(text((x0 + x1) / 2, y0 + 1.25, "CONTAINER CAFÉ", "bldgtxtW", 1.25, weight=800))
    s.append(text((x0 + x1) / 2, y0 + 3.6, "24.4 × 4.9 = 119 m²", "bldgsubW", 0.95))

    # jardín yoga + servicios
    s.append(text(18, 89, "JARDÍN VIBRA", "label", 1.6, weight=800))
    s.append(text(18, 91.3, "yoga · funcional al aire libre · 576 m²", "labelsub", 1.0))
    s.append(rect(*E["servicios"], "service"))
    s.append(text(80, 91, "SERVICIOS", "smallcap", 0.95))

    # árboles
    for (x, y) in [(3.5, 9), (3.5, 15), (3.5, 21), (40, 2.5), (50, 2.5), (60, 2.5), (70, 2.5), (80, 2.5),
                   (86.5, 2.5), (6, 83), (6, 95), (30, 83), (30, 95), (12, 96), (24, 96), (68, 83), (72, 96.5),
                   (67.5, 92)]:
        s.append(tree(x, y, 1.4))

    # límite del lote
    s.append(rect(0, 0, LOT_W, LOT_H, "lot", 'fill="none"'))
    for (x, y) in [(0, 0), (90, 0), (90, 100), (0, 100)]:
        s.append(f'<circle cx="{x}" cy="{y}" r="0.6" class="vertex"/>')
    s.append(text(-1.2, -0.3, "P1", "smallcap", 0.9, anchor="end"))
    s.append(text(91.2, -0.3, "P2", "smallcap", 0.9, anchor="start"))
    s.append(text(91.2, 100.6, "P3", "smallcap", 0.9, anchor="start"))
    s.append(text(-1.2, 100.6, "P4", "smallcap", 0.9, anchor="end"))

    # ---- cotas
    xs = [0, 2, 7, 13, 26, 32, 88, 90]
    for a, b in zip(xs, xs[1:]):
        s.append(dim_h(a, b, 103.5, n(b - a), 1.05 if b - a < 4 else 1.25))
    s.append(dim_h(0, 90, 108.5, "90.00 m — FRENTE", 1.6))
    ys = [0, 5, 6, 60, 62, 67, 73, 78, 80, 98, 100]
    for a, b in zip(ys, ys[1:]):
        lab = n(b - a)
        s.append(dim_v(a, b, 94, lab if b - a >= 2 else "", 1.05 if b - a < 4 else 1.25))
    s.append(dim_v(0, 100, 99.5, "100.00 m — FONDO", 1.6))
    # cotas secundarias izquierda
    yl = [0, 10, 20, 29, 67, 73, 78]
    for a, b in zip(yl, yl[1:]):
        s.append(dim_v(a, b, -4, n(b - a), 1.15))

    # norte
    s.append('<g transform="translate(-8.5 112)"><circle r="3.2" class="northc"/>'
             '<path d="M 0 -2.7 L 1.3 1.6 L 0 0.7 L -1.3 1.6 Z" class="northp"/>'
             '<text y="-4.4" font-size="1.6" text-anchor="middle" class="label" font-weight="800">N</text></g>')
    # escala gráfica
    g = ['<g transform="translate(4 113)">']
    for i in range(5):
        g.append(rect(i * 5, 0, (i + 1) * 5, 1, "scale" + ("a" if i % 2 == 0 else "b")))
    for i, v in enumerate([0, 5, 10, 15, 20, 25]):
        g.append(text(i * 5, 2.3, str(v), "scaletxt", 1.0))
    g.append(text(27.5, 0.6, "m", "scaletxt", 1.0, anchor="start"))
    g.append(text(34, 0.55, "ESCALA GRÁFICA (metros)", "smallcap", 1.0, anchor="start"))
    g.append("</g>")
    s.append("".join(g))

    return ('<svg class="plan" viewBox="-14 -14 120 132" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="Implantación general a escala">' + "".join(s) + "</svg>")

# ---------------------------------------------------------------- plantas plaza
LOCALES_PB = [("L-01", "Gym", 120, 5, 17), ("L-02", "Brunch", 70, 17, 24),
              ("L-03", "Fisioterapia", 70, 24, 31), ("L-04", "Biohacking", 70, 31, 38)]
LOCALES_PA = [("L-05", "Vibramente Studio", 120, 5, 17), ("L-06", "Yoga", 70, 17, 24),
              ("L-07", "Wellness", 70, 24, 31), ("L-08", "Longevity", 70, 31, 38)]

def plaza_plan(ox, title, locales, upper=False):
    s = [f'<g transform="translate({ox} 0)">']
    s.append(text(6.5, -3.2, title, "label", 1.35, weight=800))
    s.append(rect(0, 0, 13, 38, "bldg2"))
    s.append(rect(10, 0, 13, 38, "gallery" if not upper else "galleryUp"))
    s.append(text(11.5, 21, "GALERÍA 3.0 m" if not upper else "PASILLO / BALCÓN 3.0 m", "smallcap", 0.62, rot=-90))
    # núcleo
    s.append(rect(0, 0, 10, 5, "core"))
    s.append(rect(6, 0, 10, 5, "stair"))
    for i in range(1, 10):
        s.append(line(6, i * 0.5, 10, i * 0.5, "stepline"))
    s.append(line(8, 0, 8, 5, "partition"))
    s.append(rect(4, 0.2, 6, 2.4, "lift"))
    s.append(line(4, 0.2, 6, 2.4, "liftx")); s.append(line(6, 0.2, 4, 2.4, "liftx"))
    s.append(line(2, 0, 2, 5, "partitionfine")); s.append(line(4, 0, 4, 5, "partitionfine"))
    s.append(text(1, 2.5, "SS.HH H", "tiny", 0.42, rot=-90))
    s.append(text(3, 2.5, "SS.HH M", "tiny", 0.42, rot=-90))
    s.append(text(5, 3.7, "ASC.", "tiny", 0.5))
    s.append(text(7, 2.5, "ESC.", "tiny", 0.5, rot=-90))
    s.append(text(9, 2.5, "SUBE" if not upper else "BAJA", "tiny", 0.5, rot=-90))
    for code, use, a, y0, y1 in locales:
        s.append(line(0, y1, 10, y1, "partition"))
        s.append(line(0, y0, 10, y0, "partition"))
        # puerta hacia galería
        dy = (y0 + y1) / 2
        s.append(line(10, dy - 0.9, 10, dy + 0.9, "doorgap"))
        s.append(f'<path d="M 10 {dy-0.9} A 1.8 1.8 0 0 0 8.2 {dy+0.9-1.8+1.8}" class="doorarc" fill="none"/>')
        big = a >= 120
        s.append(text(5, dy - (1.3 if big else 1.0), code, "loccode", 0.9 if big else 0.8, weight=800))
        s.append(text(5, dy + (0.1 if big else 0.1), use, "locuse", 0.72 if big else 0.62))
        s.append(text(5, dy + (1.3 if big else 1.1), f"{a} m² · {n(y1-y0)}×10", "locarea", 0.58 if big else 0.52))
    # cotas
    s.append(dim_v(0, 5, -1.8, "5", 0.6, 0.5))
    for _, _, _, y0, y1 in locales:
        s.append(dim_v(y0, y1, -1.8, n(y1 - y0), 0.6, 0.5))
    s.append(dim_v(0, 38, -4.2, "38.00", 0.75, 0.5))
    s.append(dim_h(0, 10, 40, "10.00", 0.6, 0.5))
    s.append(dim_h(10, 13, 40, "3", 0.6, 0.5))
    s.append(dim_h(0, 13, 42.8, "13.00", 0.75, 0.5))
    s.append("</g>")
    return "".join(s)

def plaza_svg():
    body = plaza_plan(5, "PLANTA BAJA · N +0.00", LOCALES_PB) + plaza_plan(25, "PLANTA ALTA · N +3.60", LOCALES_PA, True)
    return ('<svg class="plan plaza" viewBox="-1 -6 41 52" xmlns="http://www.w3.org/2000/svg" role="img" '
            'aria-label="Plantas de la plaza comercial">' + body + "</svg>")

# ---------------------------------------------------------------- tablas
SWATCH = {"dep": "var(--turf)", "plaza": "var(--bldg2)", "pz": "var(--bldg)", "pzt": "var(--pergola)",
          "cafe": "var(--container)", "deck": "var(--deck)", "serv": "var(--service)", "park": "var(--parkfill)",
          "via": "var(--asphalt)", "peat": "var(--paving)", "verde": "var(--green)"}

def areas_table():
    rows = []
    for name, a, key in AREAS:
        rows.append(f'<tr><td><span class="sw" style="background:{SWATCH[key]}"></span>{name}</td>'
                    f'<td class="num">{n(a,0)}</td><td class="num">{a/90:.1f}%</td></tr>')
    rows.append(f'<tr class="tot"><td>Total terreno (90 × 100 m)</td><td class="num">9,000</td><td class="num">100.0%</td></tr>')
    return "".join(rows)

COS_PB = area("pizzeria") + a_plaza_pb + a_cafe + area("servicios")
CUS = area("pizzeria") + 2 * a_plaza_pb + a_cafe + area("servicios")

VERIF = [
    ("ok", "Terreno", "90 m × 100 m", "90.00 × 100.00 m = <b>9,000 m²</b>. Todo el programa cabe dentro del lote con 27 % de área verde."),
    ("ok", "8 locales comerciales", "6 × 70 m² + 2 × 120 m²", "420 + 240 = <b>660 m² útiles</b>. Locales de 7 × 10 m (70 m²) y 12 × 10 m (120 m²)."),
    ("ok", "Plaza comercial", "2 pisos · 1,000 m²", f"Huella 13 × 38 m = {n(a_plaza_pb)} m² × 2 pisos = <b>{n(2*a_plaza_pb)} m²</b>. Los 660 m² de locales + galería 3 m + núcleo de escalera, ascensor y baños suman casi exactamente los 1,000 m²."),
    ("ok", "Vibramente Studio", "1 local de 120 m²", "Es uno de los dos locales de 120 m² (L-05), no un noveno local. Si fuera adicional, la plaza subiría a ~1,240 m²."),
    ("ok", "Pizzería", "160 m²", "16.0 × 10.0 m = <b>160 m²</b>, más terraza curva de ~72 m² hacia la calle."),
    ("ok", "Cancha de fútbol", "3,000 m²", "En el boceto la cancha ocupa ~46 × 40 m (≈ 1,840 m²) en proporción al lote. Para tener 3,000 m² reales necesita <b>56 × 54 m = 3,024 m²</b>. Ese tamaño alcanza para <b>fútbol 7</b> (juego 52 × 38 m + graderío y bancas). Fútbol 11 no cabe junto al resto del programa. <b>Fútbol 7 confirmado.</b>"),
    ("warn", "Plaza en contenedores", "nota “container”", "Un contenedor 40' mide 12.19 × 2.44 m (29.7 m²). <b>120 m² = 4 contenedores ✓</b>, pero <b>70 m² no es modular</b> (2.4 contenedores). Opciones: locales de 60 m² (2 cont.) o 90 m² (3 cont.)."),
    ("info", "Container café", "sin medida", "Propuesto: 4 contenedores 40' (2 × 2) = 119 m² + deck de 210 m² con vista a la cancha."),
    ("info", "Parqueaderos", "sin cantidad", f"<b>{n_park} puestos</b> de 2.5 × 5.0 m (3 para personas con discapacidad) y vías de 6 m doble sentido en circuito."),
]

def verif_rows():
    icon = {"ok": "✓", "warn": "!", "info": "+"}
    lab = {"ok": "Cuadra", "warn": "Ajustar", "info": "Propuesto"}
    return "".join(
        f'<li class="v {k}"><span class="badge" title="{lab[k]}">{icon[k]}</span>'
        f'<div><div class="vh"><b>{t}</b><span class="sk">Boceto: {b}</span><span class="st {k}">{lab[k]}</span></div>'
        f'<p>{d}</p></div></li>' for k, t, b, d in VERIF)

# ---------------------------------------------------------------- HTML
CSS = open(os.path.join(HERE, "estilo.css"), encoding="utf-8").read()

html = f"""<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Plaza Vibramente · Plano A-01</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,400..900&family=IBM+Plex+Mono:wght@400;600&display=swap">
<style>{CSS}</style>
<main class="sheet">
  <header class="cajetin">
    <div class="c-proj">
      <span class="eyebrow">Plaza comercial deportiva</span>
      <h1>VIBRAMENTE</h1>
      <p>Puembo · Quito · Ecuador — Calle Antonio Arias, ref. Vía Arrayanes</p>
    </div>
    <dl class="c-meta">
      <div><dt>Lámina</dt><dd>A-01 / A-02</dd></div>
      <div><dt>Contenido</dt><dd>Implantación y plantas</dd></div>
      <div><dt>Terreno</dt><dd>9,000 m²</dd></div>
      <div><dt>Unidades</dt><dd>metros</dd></div>
      <div><dt>Fecha</dt><dd>01·12·2026</dd></div>
      <div><dt>Estado</dt><dd>Anteproyecto</dd></div>
    </dl>
  </header>

  <section class="kpis" aria-label="Resumen">
    <div><b>{n(area('cancha'))}</b><span>m² área deportiva</span></div>
    <div><b>8</b><span>locales · 660 m² útiles</span></div>
    <div><b>{n(CUS,0)}</b><span>m² construidos (CUS {CUS/90:.1f}%)</span></div>
    <div><b>{n_park}</b><span>parqueaderos</span></div>
    <div><b>{a_verde/90:.0f}%</b><span>área verde y retiros</span></div>
  </section>

  <section class="drawing">
    <div class="dhead"><span class="tag">A-01</span><h2>Implantación general</h2><span class="sc">Cotas en metros</span></div>
    <div class="scroll">{site_svg()}</div>
  </section>

  <div class="two">
    <section class="panel">
      <div class="dhead"><span class="tag">✓</span><h2>Comprobación del boceto</h2></div>
      <ul class="verif">{verif_rows()}</ul>
    </section>
    <section class="panel">
      <div class="dhead"><span class="tag">m²</span><h2>Cuadro de áreas</h2></div>
      <div class="scroll"><table class="areas"><thead><tr><th>Componente</th><th class="num">m²</th><th class="num">%</th></tr></thead>
      <tbody>{areas_table()}</tbody></table></div>
      <table class="areas idx"><tbody>
        <tr><td>COS planta baja (huella edificada)</td><td class="num">{n(COS_PB,0)} m²</td><td class="num">{COS_PB/90:.1f}%</td></tr>
        <tr><td>CUS total (área construida)</td><td class="num">{n(CUS,0)} m²</td><td class="num">{CUS/90:.1f}%</td></tr>
      </tbody></table>
    </section>
  </div>

  <div class="two">
    <section class="drawing">
      <div class="dhead"><span class="tag">A-02</span><h2>Plaza comercial · plantas</h2><span class="sc">misma orientación que A-01</span></div>
      <div class="scroll narrow">{plaza_svg()}</div>
    </section>
    <section class="panel">
      <div class="dhead"><span class="tag">≡</span><h2>Locales y asignación sugerida</h2></div>
      <table class="areas"><thead><tr><th>Local</th><th>Uso sugerido</th><th class="num">m²</th></tr></thead><tbody>
      {''.join(f'<tr><td class="mono">{c}</td><td>{u}<small>{"PB" if c in ("L-01","L-02","L-03","L-04") else "PA"}</small></td><td class="num">{a}</td></tr>' for c,u,a,_,_ in LOCALES_PB+LOCALES_PA)}
      <tr class="tot"><td colspan="2">Total útil (2 pisos)</td><td class="num">660</td></tr></tbody></table>
      <ul class="notes">
        <li><b>Gym en planta baja:</b> las máquinas y pesas cargan mucho; sobre el piso en contacto con el suelo es más barato y no transmite ruido.</li>
        <li><b>Fisioterapia en planta baja:</b> pacientes con lesiones entran sin escaleras.</li>
        <li><b>Vibramente Studio en planta alta:</b> local de 120 m² con vista directa a la cancha y más privacidad para clases.</li>
        <li><b>Ascensor:</b> necesario para que la planta alta sea accesible a personas con movilidad reducida.</li>
      </ul>
    </section>
  </div>

  <section class="panel">
    <div class="dhead"><span class="tag">!</span><h2>Supuestos y pendientes antes del proyecto definitivo</h2></div>
    <ol class="assume">
      <li>Lote asumido rectangular de 90 × 100 m con frente a la Calle Antonio Arias. Confirmar con levantamiento topográfico (linderos, ángulos y pendiente; Puembo suele tener desnivel).</li>
      <li>Retiro frontal de 5 m y franjas verdes de 2 m en linderos son referenciales. Retiros, COS, CUS, altura y uso de suelo reales deben salir del <b>IRM</b> (Informe de Regulación Metropolitana) del predio.</li>
      <li>Número mínimo de parqueaderos, anchos de vía y puestos para personas con discapacidad deben validarse con la normativa del Municipio de Quito vigente.</li>
      <li><b>Confirmado por el propietario:</b> cancha de fútbol 7 con orientación este–oeste, como en el boceto. Se recomienda iluminación LED perimetral y malla de cerramiento de 4–6 m de alto hacia la calle y los parqueaderos.</li>
      <li>Altura de entrepiso de la plaza asumida en 3.60 m.</li>
    </ol>
  </section>

  <footer class="foot">Anteproyecto elaborado a partir del boceto a mano del propietario. Plano esquemático: no sustituye planos firmados por arquitecto registrado para trámite municipal.</footer>
</main>
"""
out = os.path.join(HERE, "plano-vibramente.html")
open(out, "w", encoding="utf-8").write(html)
print("OK", out, "| parqueaderos", n_park, "| verde", round(a_verde, 1), "| COS", COS_PB, "| CUS", CUS)
for nm, a, _ in AREAS:
    print(f"  {nm:55s} {a:8.1f}")
