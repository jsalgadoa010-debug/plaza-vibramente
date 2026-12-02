#!/bin/bash
# Renderiza el recorrido y lo codifica en MP4. Uso: bash render.sh <work_dir> <salida.mp4>
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
W="$1"; OUT="$2"; PORT=8765
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
rm -rf "$W/frames" "$W/DONE" "$W/log.txt"; mkdir -p "$W/frames"
python3 "$HERE/tour.py" "$W" || exit 1
cp "$HERE/three.min.js" "$W/three.min.js" 2>/dev/null || cp "${TMPDIR}vib3d/three.min.js" "$W/three.min.js"
python3 "$HERE/server.py" "$W" $PORT & SP=$!
sleep 1
"$C" --headless=new --enable-gpu --use-angle=metal --user-data-dir="$W/profile" --no-first-run \
  --window-size=1280,720 "http://127.0.0.1:$PORT/tour.html" >/dev/null 2>&1 & CP=$!
for i in $(seq 1 1200); do [ -f "$W/DONE" ] && break; sleep 1; done
kill $CP $SP 2>/dev/null
echo "cuadros: $(ls "$W/frames" | wc -l)"; [ -f "$W/log.txt" ] && cat "$W/log.txt"
ffmpeg -loglevel error -y -framerate 24 -i "$W/frames/%05d.jpg" -c:v libx264 -preset slow -crf 19 \
  -pix_fmt yuv420p -movflags +faststart "$OUT" && ls -la "$OUT"
