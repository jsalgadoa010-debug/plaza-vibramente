// Renderiza cada cuadro del recorrido y lo envía al servidor local como JPEG.
(function () {
  const W = 1280, H = 720;
  const post = (url, body) => fetch(url, { method: "POST", body });
  window.addEventListener("error", (e) => post("/log", "ERR " + e.message));
  const FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif';
  const GREEN = "#3fbf8a";

  function rr(g, x, y, w, h, r) {
    g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }
  const clamp = (v) => Math.max(0, Math.min(1, v));

  function overlay(g, t, P) {
    // marca
    g.save(); g.font = `700 13px ${FONT}`; g.letterSpacing = "2px"; g.fillStyle = "rgba(255,255,255,0.95)";
    g.shadowColor = "rgba(0,0,0,0.55)"; g.shadowBlur = 8; g.fillText("VIBRAMENTE  ·  VISITA GUIADA", 40, 46); g.restore();

    const s = P.segments.find((s) => t >= s.start && t < s.end);
    if (s && s.title) {
      const a = Math.min(clamp((t - s.show) / 0.6), clamp((s.end - t - 0.2) / 0.5));
      if (a > 0) {
        g.save(); g.globalAlpha = a;
        g.font = `800 24px ${FONT}`; g.letterSpacing = "1px"; const w1 = g.measureText(s.title).width;
        g.font = `500 16px ${FONT}`; g.letterSpacing = "0px"; const w2 = g.measureText(s.sub).width;
        const pw = Math.max(w1, w2) + 52, px = 40, py = 566;
        rr(g, px, py, pw, 72, 8); g.fillStyle = "rgba(12,18,16,0.74)"; g.fill();
        g.fillStyle = GREEN; g.fillRect(px, py + 12, 4, 48);
        g.fillStyle = "#ffffff"; g.font = `800 24px ${FONT}`; g.letterSpacing = "1px"; g.fillText(s.title, px + 24, py + 32);
        g.fillStyle = "rgba(255,255,255,0.82)"; g.font = `500 16px ${FONT}`; g.letterSpacing = "0px"; g.fillText(s.sub, px + 24, py + 56);
        // descripción
        g.font = `500 22px ${FONT}`; g.textAlign = "center"; g.fillStyle = "#ffffff";
        g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 10; g.lineWidth = 4; g.strokeStyle = "rgba(0,0,0,0.45)";
        g.strokeText(s.txt, W / 2, 684); g.fillText(s.txt, W / 2, 684);
        g.restore();
      }
    }
    // portada
    if (t < P.introEnd) {
      const a = Math.min(clamp((t - 0.5) / 0.8), clamp((P.introEnd - t) / 0.8));
      g.save(); g.globalAlpha = a * 0.55; g.fillStyle = "#08100d"; g.fillRect(0, 0, W, H); g.globalAlpha = a;
      g.textAlign = "center"; g.fillStyle = "#ffffff"; g.font = `900 84px ${FONT}`; g.letterSpacing = "6px";
      g.fillText("VIBRAMENTE", W / 2, 340);
      g.fillStyle = GREEN; g.fillRect(W / 2 - 40, 366, 80, 4);
      g.fillStyle = "rgba(255,255,255,0.9)"; g.font = `500 24px ${FONT}`; g.letterSpacing = "1px";
      g.fillText("Plaza comercial deportiva · Puembo, Quito", W / 2, 412); g.restore();
    }
    // cierre
    if (t > P.outroStart) {
      const a = clamp((t - P.outroStart) / 1.2);
      g.save(); g.globalAlpha = a * 0.62; g.fillStyle = "#08100d"; g.fillRect(0, 0, W, H); g.globalAlpha = a;
      g.textAlign = "center"; g.fillStyle = "#ffffff"; g.font = `900 72px ${FONT}`; g.letterSpacing = "6px";
      g.fillText("VIBRAMENTE", W / 2, 320);
      g.fillStyle = GREEN; g.fillRect(W / 2 - 40, 344, 80, 4);
      g.fillStyle = "rgba(255,255,255,0.92)"; g.font = `600 26px ${FONT}`; g.letterSpacing = "1px";
      g.fillText("Deporte · bienestar · comunidad", W / 2, 392);
      g.fillStyle = "rgba(255,255,255,0.65)"; g.font = `500 16px ${FONT}`;
      g.fillText("Anteproyecto · Puembo, Quito · 2026 · modelo a escala del plano A-01", W / 2, 432); g.restore();
    }
    // fundidos
    const fin = clamp(1 - t / 0.8), fout = clamp((t - (P.T - 1.0)) / 1.0), f = Math.max(fin, fout);
    if (f > 0) { g.fillStyle = `rgba(0,0,0,${f})`; g.fillRect(0, 0, W, H); }
  }

  async function run() {
    const P = await (await fetch("path.json")).json();
    const V = window.__vib;
    document.getElementById("start").click();
    V.scene.traverse((o) => { if (o.isSprite) o.visible = false; });
    V.renderer.setPixelRatio(1); V.renderer.setSize(W, H, false);
    V.camera.aspect = W / H; V.camera.fov = 66; V.camera.updateProjectionMatrix();
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const g = cv.getContext("2d");
    await new Promise((r) => setTimeout(r, 1500));
    for (let i = 0; i < P.frames.length; i++) {
      const [x, h, y, yaw, pitch] = P.frames[i];
      V.camera.position.set(x - 45, h, y - 50);
      V.camera.rotation.set(pitch, yaw, 0, "YXZ");
      V.renderer.render(V.scene, V.camera);
      g.drawImage(V.canvas, 0, 0, W, H);
      overlay(g, i / P.fps, P);
      const blob = await new Promise((r) => cv.toBlob(r, "image/jpeg", 0.9));
      await post("/frame/" + i, blob);
    }
    await post("/done", "ok");
  }
  window.addEventListener("load", () => setTimeout(() => run().catch((e) => post("/log", "RUN " + e.message)), 800));
})();
