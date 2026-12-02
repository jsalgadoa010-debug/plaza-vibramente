# -*- coding: utf-8 -*-
"""Genera el recorrido de cámara (visita guiada) de la Plaza Vibramente sobre el modelo 3D.
Salida: <work>/path.json (cámara por cuadro + textos) y <work>/tour.html (página que renderiza los cuadros).
Coordenadas del plano: x oeste→este, y norte(calle)→sur, h altura; todo en metros.
Uso: python3 tour.py <work_dir>
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[1]
FPS = 24

# Segmentos: duración (s), título, dato, texto en pantalla
SEGS = [
    (10, "PUEMBO · QUITO · ECUADOR", "Terreno de 90 × 100 m · 9,000 m²", "Plaza comercial deportiva frente a la Calle Antonio Arias"),
    (7, "01 · INGRESO", "Calle Antonio Arias · vía de 6 m", "Tótem de bienvenida, ingreso vehicular y acceso peatonal"),
    (8, "02 · PIZZERÍA", "160 m² · terraza con pérgola curva", "A la derecha la pizzería; a la izquierda, la cancha"),
    (9, "03 · PLAZA COMERCIAL", "2 pisos · 8 locales · galería de 3 m", "Locales de 70 y 120 m² con vitrinas hacia la galería"),
    (8, "04 · PLANTA ALTA", "Vibramente Studio · 120 m²", "Balcón con vista directa a la cancha"),
    (9, "05 · CANCHA FÚTBOL 7", "3,024 m² · juego 52 × 38 m", "Césped sintético, graderío, bancas e iluminación nocturna"),
    (8, "06 · PARQUEADEROS Y CAFÉ", "71 puestos · container café 119 m²", "Deck de madera de 210 m² con mesas y sombrillas"),
    (7, "07 · JARDÍN VIBRA", "576 m² al aire libre", "Yoga y entrenamiento funcional entre árboles"),
    (9, "", "", ""),
]
starts = []
t = 0.0
for d, *_ in SEGS:
    starts.append(t); t += d
TOTAL = t

# Fotogramas clave: (segmento, fracción u, posición (x, y, h), punto mirado (x, y, h))
K = [
    (0, 0.00, (-45, -70, 75), (45, 45, 0)),
    (0, 1.00, (16, -30, 22), (32, 20, 1)),
    (1, 0.55, (29, -9, 1.7), (29, 30, 1.6)),
    (1, 1.00, (29, 3, 1.65), (29, 40, 1.6)),
    (2, 0.45, (28.6, 12, 1.65), (16, 15, 1.8)),
    (2, 1.00, (28.6, 20, 1.65), (55, 28, 1.5)),
    (3, 0.30, (25.2, 27, 1.65), (24.6, 45, 1.6)),
    (3, 1.00, (24.6, 46, 1.65), (24.6, 66, 1.6)),
    (4, 0.35, (28.6, 46, 3.6), (24, 36, 5)),
    (4, 0.70, (25.0, 41, 5.25), (24, 30, 5.2)),
    (4, 1.00, (24.9, 40, 5.3), (60, 33, 0)),
    (5, 0.45, (42, 46, 9), (60, 33, 0)),
    (5, 1.00, (60, 57, 1.8), (60, 25, 1.2)),
    (6, 0.15, (60, 59, 2.0), (80, 62, 1.5)),
    (6, 0.35, (60, 61, 2.4), (55, 85, 1.2)),
    (6, 0.65, (56, 71, 2.6), (51, 92, 1.5)),
    (6, 1.00, (51, 79.8, 1.85), (51, 92, 1.6)),
    (7, 1.00, (34, 80.6, 1.75), (18, 89, 0.6)),
    (8, 0.60, (40, 112, 30), (45, 50, 0)),
    (8, 1.00, (45, 140, 60), (45, 45, 0)),
]

keys = []
prev_yaw = None
for seg, u, p, tg in K:
    tk = starts[seg] + u * SEGS[seg][0]
    dx, dy, dz = tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]
    yaw = math.atan2(-dx, -dy)
    if prev_yaw is not None:
        while yaw - prev_yaw > math.pi: yaw -= 2 * math.pi
        while yaw - prev_yaw < -math.pi: yaw += 2 * math.pi
    prev_yaw = yaw
    pitch = math.atan2(dz, math.hypot(dx, dy))
    keys.append((tk, [p[0], p[1], p[2], yaw, pitch]))

def tangent(i):
    if i == 0 or i == len(keys) - 1:
        return [0.0] * 5
    (t0, a), (t1, b) = keys[i - 1], keys[i + 1]
    m = [(b[k] - a[k]) / (t1 - t0) for k in range(5)]
    if keys[i][1][2] < 3:  # a nivel del suelo: sin pendiente vertical, evita que la cámara baje del piso
        m[2] = 0.0
    return m

TAN = [tangent(i) for i in range(len(keys))]

def sample(t):
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, p0 = keys[i]; t1, p1 = keys[i + 1]
        if t0 <= t <= t1:
            h = t1 - t0; s = (t - t0) / h
            h00 = 2 * s**3 - 3 * s**2 + 1; h10 = s**3 - 2 * s**2 + s
            h01 = -2 * s**3 + 3 * s**2; h11 = s**3 - s**2
            m0, m1 = TAN[i], TAN[i + 1]
            return [h00 * p0[k] + h10 * h * m0[k] + h01 * p1[k] + h11 * h * m1[k] for k in range(5)]

N = int(round(TOTAL * FPS))
frames = []
for i in range(N):
    x, y, hgt, yaw, pitch = sample(i / FPS)
    hgt = max(hgt, 1.6)
    frames.append([round(x, 4), round(hgt, 4), round(y, 4), round(yaw, 5), round(pitch, 5)])

segments = []
for i, (d, title, sub, txt) in enumerate(SEGS):
    s0 = starts[i]
    segments.append({"start": s0, "end": s0 + d, "title": title, "sub": sub, "txt": txt,
                     "show": s0 + (4.6 if i == 0 else 0.4)})
data = {"fps": FPS, "T": TOTAL, "frames": frames, "segments": segments,
        "introEnd": 4.4, "outroStart": starts[-1] + 2.5}
os.makedirs(WORK, exist_ok=True)
json.dump(data, open(os.path.join(WORK, "path.json"), "w"))

# página de render: el modelo 3D + script que dibuja cada cuadro con sus textos
src = open(os.path.join(HERE, "..", "vibramente-3d.html"), encoding="utf-8").read()
src = src.replace("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "three.min.js")
src = src.replace("window.__vib = { segs,", "window.__vib = { camera, renderer, canvas, segs,")
assert "camera, renderer, canvas" in src
inj = open(os.path.join(HERE, "render.js"), encoding="utf-8").read()
open(os.path.join(WORK, "tour.html"), "w", encoding="utf-8").write(
    '<!doctype html><meta charset="utf-8">' + src + "<script>" + inj + "</script>")
print(f"segundos {TOTAL:.1f} · cuadros {N}")
