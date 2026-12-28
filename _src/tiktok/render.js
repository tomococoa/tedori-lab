// ブラウザ(TikTok Studio のアップロード画面)で実行する動画レンダラー(2026-12-22 作り直し、12-24 に明るい配色と早見表を追加)。
// 使い方: `node build.js next`(または build.js <ネタID>)が、使う型だけを残してデータを入れた短いコードを出すので、それを javascript_tool で実行する。
// 結果: window.__TTfile に mp4 の File(1080x1920、約9〜11秒、無音)。戻り値は「ID サイズ fps=実測」。
//   fps が 20 未満なら、タブを前面に出して(screenshot を1回撮って)やり直す。実行は約12秒。1回の呼び出しで1本だけ。
// 型: table(早見表。最初から全部の行が見える。主力) / guess(3択→答え→内訳) / cut(額面から順に引かれる) / bars(全部の行が最初から見えて棒が伸びる)
// 決まり: 1コマ目から問いと図が見えること。文字は x80〜960・y250〜1500 に収める(TikTokのボタンと一覧の切り抜きを避ける)。
(async function (S) {
  const W = 1080, H = 1920, L = 80, R = 960, CW = R - L, M = (L + R) / 2;
  const C = { card: "#ffffff", ln: "#4a2c17", fg: "#24160c", sub: "#6b5744", r: "#dc1f2e", y: "#ffd43b", pale: "#fff1a8", g: "#16a34a", p: ["#ef4444", "#f59e0b", "#8b5cf6", "#3b82f6", "#ec4899"] };
  const F = '"Yu Gothic UI","Yu Gothic","YuGothic","Meiryo","IPAPGothic",sans-serif', URLT = "tedorilabo.com/t";
  const cl = (v) => Math.max(0, Math.min(1, v)), ease = (v) => 1 - Math.pow(1 - cl(v), 3);
  const back = (v) => { v = cl(v) - 1; return 1 + 2.7 * v * v * v + 1.7 * v * v; };
  let x; const D0 = 8.5;
  // o: 縁取りの色(白フチ文字)
  function T(s, px, py, size, col, al, max, w, o) {
    x.font = (w || 900) + " " + size + "px " + F;
    const m = x.measureText(s).width; if (max && m > max) { size = Math.floor(size * max / m); x.font = (w || 900) + " " + size + "px " + F; }
    x.textAlign = al || "center"; x.textBaseline = "middle"; if (o) { x.lineJoin = "round"; x.lineWidth = size * 0.2; x.strokeStyle = o; x.strokeText(s, px, py); }
    if (!w) { x.lineJoin = "round"; x.lineWidth = size * 0.035; x.strokeStyle = col; x.strokeText(s, px, py); }
    x.fillStyle = col; x.fillText(s, px, py); return x.measureText(s).width;
  }
  function box(a, b, w, h, r, col) { if (w <= 0 || h <= 0) return; x.fillStyle = col; x.beginPath(); x.roundRect(a, b, w, h, Math.min(r, w / 2, h / 2)); x.fill(); }
  function rim(a, b, w, h, r, col, lw) { x.lineWidth = lw || 5; x.strokeStyle = col || C.ln; x.beginPath(); x.roundRect(a, b, w, h, r); x.stroke(); }
  // 手取りラボのキャラクター(フラスコ。自前の図形だけ)
  function lab(cx, cy, t) {
    x.save(); x.translate(cx, cy + 6 * Math.sin(t * 5)); x.rotate(0.06 * Math.sin(t * 2.5)); x.lineJoin = x.lineCap = "round"; x.lineWidth = 8; x.strokeStyle = C.ln;
    const body = () => { x.beginPath(); x.moveTo(-24, -92); x.lineTo(-24, -36); x.lineTo(-82, 58); x.quadraticCurveTo(-94, 88, -58, 88); x.lineTo(58, 88); x.quadraticCurveTo(94, 88, 82, 58); x.lineTo(24, -36); x.lineTo(24, -92); };
    body(); x.fillStyle = "#fff"; x.fill(); x.save(); body(); x.clip(); x.fillStyle = C.y; x.beginPath(); x.moveTo(-110, 6 + 5 * Math.sin(t * 6)); x.quadraticCurveTo(0, -14, 110, 6 - 5 * Math.sin(t * 6)); x.lineTo(110, 100); x.lineTo(-110, 100); x.fill(); x.restore(); body(); x.stroke();
    box(-34, -106, 68, 20, 8, C.r); rim(-34, -106, 68, 20, 8, C.ln, 6);
    x.fillStyle = C.ln; const bl = t % 3 > 2.85 ? 2 : 9; for (const e of [-24, 24]) { x.beginPath(); x.ellipse(e, 30, 7, bl, 0, 0, 7); x.fill(); } x.lineWidth = 6; x.beginPath(); x.arc(0, 42, 11, 0.2, 2.94); x.stroke(); x.restore();
  }
  const num = (v, f) => (f.pre || "") + (f.d ? v.toFixed(f.d) : Math.round(v).toLocaleString("ja-JP")) + (f.suf || "");
  function head(t) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#ffe27a"); g.addColorStop(0.5, "#fff6d9"); g.addColorStop(1, "#ffe9a6"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const k = 1 + 0.04 * (1 - ease(t / 0.4)), hw = CW - 190, hx = L + hw / 2;
    if (S.tag) { x.font = "900 38px " + F; const w = x.measureText(S.tag).width + 56; box(hx - w / 2, 218, w, 60, 30, C.ln); T(S.tag, hx, 250, 38, C.y); }
    T(S.h[0], hx, 340, 100 * k, C.fg, "center", hw, 0, "#fff"); T(S.h[1], hx, 450, 108 * k, C.r, "center", hw, 0, "#fff");
    if (S.s) T(S.s, hx, 535, 38, C.sub, "center", hw, 700);
    lab(R - 88, 420, t);
  }
  const bar = (s1, y, k) => { box(L, y, CW, 96, 48, C.ln); T(s1, M, y + 50, 46 * (k || 1), C.y, "center", CW - 60); };
  function foot(t, from) {
    (S.n || []).forEach((l, i) => T(l, M, 1545 + i * 38, 26, C.sub, "center", CW, 700));
    const k = ease((t - from) / 0.4); if (k <= 0) return; x.globalAlpha = k; bar("自分の年収で計算 ▶ " + URLT, 1405 + 30 * (1 - k)); x.globalAlpha = 1;
  }
  const FM = {
    table: { D: 8.5, draw(t) {
      head(t); const g = S.g || 1, n = Math.ceil(S.rows.length / g), y0 = 575, hh = 58, y1 = S.p ? 1290 : 1385, rh = (y1 - y0 - hh - 4) / n, gw = CW / g, tot = S.cols.reduce((a, c) => a + c[1], 0);
      box(L, y0, CW, y1 - y0, 18, "#fff"); x.save(); x.beginPath(); x.roundRect(L, y0, CW, y1 - y0, 18); x.clip(); x.fillStyle = C.ln; x.fillRect(L, y0, CW, hh);
      const at = Math.floor((t - 0.6) / (D0 - 2) * n);
      S.rows.forEach((row, i) => {
        const gi = Math.floor(i / n), ri = i % n, a = L + gi * gw, b = y0 + hh + ri * rh, hot = (S.hl || []).includes(i);
        x.fillStyle = hot ? C.y : ri === at ? C.pale : ri % 2 ? "#fff9e6" : "#fff"; x.fillRect(a, b, gw, rh); if (hot && ri === at) { x.fillStyle = "#ffc400"; x.fillRect(a, b, gw, rh); }
        let cx = a; S.cols.forEach((c, k) => { const w = gw * c[1] / tot; T(row[k], cx + w / 2, b + rh / 2 + 1, Math.min(rh * 0.78, c[2] === 2 ? 40 : 54), c[2] === 1 ? C.r : c[2] === 2 ? C.sub : C.fg, "center", w - 14, c[2] === 2 ? 700 : 0); cx += w; });
      });
      x.lineWidth = 2; x.strokeStyle = "#d9c7a8"; for (let k = 1; k < n; k++) { x.beginPath(); x.moveTo(L, y0 + hh + k * rh); x.lineTo(R, y0 + hh + k * rh); x.stroke(); }
      for (let gi = 0; gi < g; gi++) { let cx = L + gi * gw; S.cols.forEach((c, k) => { const w = gw * c[1] / tot; T(c[0], cx + w / 2, y0 + hh / 2 + 2, 36, "#fff", "center", w - 10); if (k || gi) { x.lineWidth = k ? 2 : 6; x.strokeStyle = k ? "#d9c7a8" : C.ln; x.beginPath(); x.moveTo(cx, y0 + (k ? hh : 0)); x.lineTo(cx, y1); x.stroke(); } cx += w; }); }
      x.restore(); rim(L, y0, CW, y1 - y0, 18);
      if (S.p) { box(L, 1305, CW, 84, 16, "#fff"); rim(L, 1305, CW, 84, 16, C.r, 6); T(S.p, M, 1349, 48, C.r, "center", CW - 40); }
      const z = t < 4.6 ? "保存して、給料日に見返す" : "自分の年収で計算 ▶ " + URLT, q = t < 4.6 ? 1 : 1 + 0.05 * Math.sin(cl((t - 4.6) / 0.5) * Math.PI); bar(z, 1405, q);
      (S.n || []).forEach((l, i) => T(l, M, 1545 + i * 38, 26, C.sub, "center", CW, 700));
    } },
    guess: { D: 10.5, draw(t) {
      head(t); const A = 3, n = S.c.length, ch = 196, gap = 26, y0 = 625, mv = ease((t - A - 0.9) / 0.5);
      S.c.forEach((c, i) => {
        const ok = i === S.a, on = t >= A, y = y0 + i * (ch + gap) * (ok ? 1 - mv : 1), al = on && !ok ? 1 - ease((t - A) / 0.5) * 0.75 : 1;
        x.globalAlpha = ok ? 1 : al * (1 - mv); if (x.globalAlpha <= 0.01) return;
        const z = ok && on ? 1 + 0.05 * Math.sin(cl((t - A) / 0.5) * Math.PI) : 1, w = CW * z, h = ch * z;
        box(M - w / 2, y + ch / 2 - h / 2, w, h, 36, ok && on ? C.g : C.card); rim(M - w / 2, y + ch / 2 - h / 2, w, h, 36);
        x.fillStyle = ok && on ? "#ffffff" : C.y; x.beginPath(); x.arc(L + 95, y + ch / 2, 58, 0, 7); x.fill();
        T(ok && on ? "○" : "ABC"[i], L + 95, y + ch / 2 + 4, 72, ok && on ? "#0b8f5a" : "#111827");
        T(c, L + 180 + (CW - 220) / 2, y + ch / 2 + 4, 104, ok && on ? "#fff" : C.fg, "center", CW - 230);
      });
      x.globalAlpha = 1;
      if (t < A) { const y = y0 + n * (ch + gap) + 45, k = 1 - t / A; box(L, y, CW, 34, 17, C.card); box(L, y, CW * k, 34, 17, C.r); rim(L, y, CW, 34, 17); T("答えまで " + Math.max(1, Math.ceil(A - t)), M, y + 90, 56, C.fg); }
      const b = S.b, q = ease((t - A - 1.4) / 0.9);
      if (b && q > 0) {
        const tot = b.p.reduce((a, p) => a + p[1], 0); x.globalAlpha = cl(q * 2); T(b.t, M, 905, 54, C.fg, "center", CW); let px = L;
        if (b.cmp) { const mx = Math.max(...b.p.map((p) => p[1])); b.p.forEach((p, i) => { const y = 965 + i * 150; box(L, y, CW, 128, 24, C.card); box(L, y, CW * p[1] / mx * q, 128, 24, i ? "#bfdbfe" : C.y); rim(L, y, CW, 128, 24); T(p[0], L + 34, y + 67, 52, C.fg, "left", 420); T(p[2], R - 30, y + 67, 68, C.fg, "right", 380); }); x.globalAlpha = 1; return foot(t, 7.4); }
        x.save(); x.beginPath(); x.roundRect(L, 955, CW, 96, 24); x.clip();
        b.p.forEach((p, i) => { const w = CW * p[1] / tot * q; x.fillStyle = i ? C.p[i - 1] : C.g; x.fillRect(px, 955, w + 1, 96); px += w; }); x.restore();
        const rh = Math.min(82, 310 / b.p.length);
        b.p.forEach((p, i) => { const k = ease((t - A - 1.7 - i * 0.3) / 0.35), y = 1100 + i * rh; x.globalAlpha = k; box(L + 10, y - 17, 34, 34, 8, i ? C.p[i - 1] : C.g); T(p[0], L + 66, y, 46, C.fg, "left", 380, 700); T(p[2], R - 10, y, 54, i ? C.fg : C.g, "right", 400); }); x.globalAlpha = 1;
      }
      foot(t, 7.4);
    } },
    cut: { D: 10.5, draw(t) {
      head(t); const x0 = L, w = 400, top = 625, h = 740, n = S.k.length, st = 0.7, dt = 5 / n; let y = top, left = S.v;
      const seg = (v) => h * v / S.v;
      S.k.forEach((k, i) => {
        const s = st + i * dt, q = ease((t - s) / 0.45), hh = seg(k[1]);
        if (q < 1) { x.globalAlpha = 1 - q; box(x0 + q * 260, y, w, hh, 6, q > 0 ? C.p[i % 5] : C.y); if (hh > 6) rim(x0 + q * 260, y, w, hh, 6, C.ln, 4); x.globalAlpha = 1; }
        left -= k[1] * q; y += hh;
        if (q < 1) { const yy = top + 10 + i * (560 / n); x.globalAlpha = 0.75 * (1 - q); box(x0 + w + 36, yy + 8, 16, 92, 8, "#cbb998"); T(k[0], x0 + w + 72, yy + 28, 42, C.sub, "left", 340, 700); T("− ?", x0 + w + 72, yy + 80, 52, C.sub, "left", 350); x.globalAlpha = 1; }
        if (q > 0) { x.globalAlpha = q; const yy = top + 10 + i * (560 / n); box(x0 + w + 36, yy + 8, 16, 92, 8, C.p[i % 5]); T(k[0], x0 + w + 72, yy + 28, 42, C.fg, "left", 340, 700); T("−" + num(k[1], S.f), x0 + w + 72, yy + 80, 52, C.p[i % 5], "left", 350); x.globalAlpha = 1; }
      });
      const fin = ease((t - st - 5) / 0.4), hh = seg(S.v - S.k.reduce((a, k) => a + k[1], 0));
      box(x0, y, w, hh, 14, fin > 0 ? C.g : C.y); rim(x0, y, w, hh, 14); const ink = fin > 0 ? "#fff" : C.fg;
      const cy = y + hh / 2, z = 1 + 0.08 * Math.sin(cl((t - st - 5) / 0.5) * Math.PI);
      T(fin > 0 ? "手元に残る" : t < st ? S.v0 : "残り", x0 + w / 2, cy - 72, 48, ink, "center", w - 40); T(num(left, S.f), x0 + w / 2, cy + 14, 92 * z, ink, "center", w - 36);
      if (fin > 0) { x.globalAlpha = fin; T("引かれる割合 " + ((1 - left / S.v) * 100).toFixed(1) + "%", x0 + w + 36, top + h - 60, 48, C.r, "left", CW - w - 40); x.globalAlpha = 1; }
      foot(t, 7.6);
    } },
    bars: { D: 9.5, draw(t) {
      head(t); const n = S.r.length, y0 = 610, rh = Math.min(150, 770 / n), mx = Math.max(...S.r.map((r) => r[1])), st = 0.4, dt = 4 / n;
      S.r.forEach((r, i) => {
        const s = st + i * dt, q = ease((t - s) / 0.7), y = y0 + i * rh, h = rh - 16, hot = t >= 5.2 && i === S.hi, on = t >= s;
        box(L, y, CW, h, 20, C.card); const full = CW * (0.2 + 0.36 * r[1] / mx), w0 = CW * (0.1 + 0.03 * Math.sin(t * 5 + i));
        box(L, y, on ? w0 + (full - w0) * q : w0, h, 20, hot ? C.y : on ? "#ffe9a0" : "#eadfca"); x.globalAlpha = 1; rim(L, y, CW, h, 20, C.ln, 4);
        T(r[0], L + 30, y + h / 2 + 3, 50, C.fg, "left", 400); T(on ? num(r[1] * q, S.f) : "?", R - 28, y + h / 2 + 3, hot ? 70 : 62, on ? C.r : C.sub, "right", 400);
      });
      foot(t, 6.4);
    } },
  };
  const { D, draw } = FM[S.fmt], paint = (t) => { x.globalAlpha = 1; draw(t); };
  if (typeof document === "undefined") return { D, paint, setCtx: (c) => (x = c) }; // preview.js 用
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H; x = cv.getContext("2d"); paint(0);
  const mime = MediaRecorder.isTypeSupported("video/mp4;codecs=avc1.640028") ? "video/mp4;codecs=avc1.640028" : "video/webm;codecs=vp9";
  const rec = new MediaRecorder(cv.captureStream(30), { mimeType: mime, videoBitsPerSecond: 8000000 }), chunks = [];
  rec.ondataavailable = (e) => e.data.size && chunks.push(e.data); const done = new Promise((r) => (rec.onstop = r)); rec.start(500);
  // 裏のタブでも間引かれないよう setTimeout ではなく MessageChannel で回す
  const mc = new MessageChannel(), t0 = performance.now(); let n = 0;
  await new Promise((ok) => { mc.port1.onmessage = () => { const t = (performance.now() - t0) / 1000; if (t >= D) return ok(); if (t >= n / 30) { paint(t); n = Math.floor(t * 30) + 1; cv.__c = (cv.__c || 0) + 1; } mc.port2.postMessage(0); }; mc.port2.postMessage(0); });
  mc.port1.close(); rec.stop(); await done;
  const type = mime.split(";")[0]; window.__TTfile = new File([new Blob(chunks, { type })], S.id + (type === "video/mp4" ? ".mp4" : ".webm"), { type });
  return S.id + " " + window.__TTfile.size + " " + type + " fps=" + (cv.__c / D).toFixed(1);
})(__SPEC__);
