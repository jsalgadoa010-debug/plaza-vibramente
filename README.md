# Plaza Vibramente

Anteproyecto de la **Plaza Comercial Deportiva "Vibramente"** en Puembo, Quito (Ecuador), frente a la Calle Antonio Arias. El proyecto partió de un boceto a mano. Aquí están el plano con las medidas comprobadas, un modelo 3D para recorrer, el modelo editable de SketchUp y un video de visita guiada.

![Implantación general](plano-vibramente-implantacion.png)

## Programa

| Componente | Medida |
|---|---|
| Terreno | 90 × 100 m = 9,000 m² |
| Cancha de fútbol 7 (área deportiva) | 56 × 54 m = 3,024 m² · juego 52 × 38 m |
| Plaza comercial, 2 pisos | 13 × 38 m por piso = 988 m² · 8 locales (6 de 70 m² y 2 de 120 m²) |
| Pizzería | 16 × 10 m = 160 m² + terraza con pérgola curva |
| Container café | 4 contenedores de 40' = 119 m² + deck de 210 m² |
| Jardín Vibra (yoga y funcional) | 576 m² |
| Parqueaderos | 71 puestos (3 para personas con discapacidad) |

## Archivos

| Archivo | Qué es |
|---|---|
| [`plano-vibramente.html`](plano-vibramente.html) · [`.pdf`](plano-vibramente.pdf) | Plano A-01 (implantación) y A-02 (plantas de la plaza), cuadro de áreas y comprobación del boceto |
| [`generar_plano.py`](generar_plano.py) · [`estilo.css`](estilo.css) | Generador del plano: todas las medidas están en este script |
| [`vibramente-3d.html`](vibramente-3d.html) | Modelo 3D interactivo para recorrer en primera persona (teclado, ratón o táctil) |
| [`Plaza_Vibramente.skp`](Plaza_Vibramente.skp) | Modelo editable de SketchUp, en metros, con 11 etiquetas y 4 escenas |
| [`recorrido/Vibramente_visita_guiada.mp4`](recorrido/Vibramente_visita_guiada.mp4) | Video de visita guiada (75 s, 1280×720, sin audio) |
| [`recorrido/`](recorrido/) | Tomas del recorrido a la altura de los ojos |
| [`video_tour/`](video_tour/) | Scripts que generan el video a partir del modelo 3D |

## Cómo regenerar

```bash
# Plano (HTML)
python3 generar_plano.py

# Video de visita guiada (necesita Google Chrome y ffmpeg)
bash video_tour/render.sh /tmp/vibtour recorrido/Vibramente_visita_guiada.mp4
```

## Supuestos

- Lote asumido rectangular de 90 × 100 m. Hay que confirmarlo con un levantamiento topográfico.
- El retiro frontal de 5 m y las franjas verdes de 2 m son referenciales. Los retiros, COS, CUS, alturas y usos de suelo reales salen del IRM (Informe de Regulación Metropolitana) del predio.
- Es un plano esquemático de anteproyecto: no sustituye los planos firmados por un arquitecto registrado para el trámite municipal.

`video_tour/three.min.js` es [three.js](https://threejs.org) r128 (licencia MIT).
