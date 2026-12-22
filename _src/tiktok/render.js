// ブラウザ(TikTok Studio のアップロード画面)で実行する動画レンダラー(2026-12-22 作り直し)。
// 使い方: 末尾の __SPEC__ を `node topics.js next` の出力(JSON)に置き換えて javascript_tool で実行する。
// 結果: window.__TTfile に mp4 の File(1080x1920、約9〜11秒、無音)。戻り値は「ID サイズ fps=実測」。
//   fps が 20 未満なら、タブを前面に出して(screenshot を1回撮って)やり直す。実行は約12秒。1回の呼び出しで1本だけ。
// 型: guess(3択→答え→内訳) / cut(額面から順に引かれる) / bars(全部の行が最初から見えて棒が伸びる)
// 決まり: 1コマ目から問いと図が見えること。文字は x120〜960・y260〜1500 に収める(TikTokのボタンと一覧の切り抜きを避ける)。
(async function (S) {
  const W = 1080, H = 1920, L = 120, R = 960, CW = R - L, M = W / 2;
  const C = { bg: "#0b1224", card: "#1e293b", fg: "#ffffff", sub: "#a8b5c8", y: "#ffd60a", g: "#22d38a", p: ["#ff6b6b", "#ff9f43", "#a78bfa", "#54a0ff", "#f472b6"] };
  const F = '"Yu Gothic UI","Yu Gothic","YuGothic","Meiryo","IPAPGothic",sans-serif', URLT = "tedorilabo.com";
  const cl = (v) => Math.max(0, Math.min(1, v)), ease = (v) => 1 - Math.pow(1 - cl(v), 3);
  const back = (v) => { v = cl(v) - 1; return 1 + 2.7 * v * v * v + 1.7 * v * v; };
  let x;
  function T(s, px, py, size, col, al, max, w) {
    x.font = (w || 900) + " " + size + "px " + F;
    const m = x.measureText(s).width; if (max && m > max) { size = Math.floor(size * max / m); x.font = (w || 900) + " " + size + "px " + F; }
    x.textAlign = al || "center"; x.textBaseline = "middle"; x.fillStyle = col; x.fillText(s, px, py); return x.measureText(s).width;
  }
  function box(a, b, w, h, r, col) { if (w <= 0 || h <= 0) return; x.fillStyle = col; x.beginPath(); x.roundRect(a, b, w, h, Math.min(r, w / 2, h / 2)); x.fill(); }
  const num = (v, f) => (f.pre || "") + (f.d ? v.toFixed(f.d) : Math.round(v).toLocaleString("ja-JP")) + (f.suf || "");
  function head(t) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#14224a"); g.addColorStop(0.55, C.bg); g.addColorStop(1, "#060a16");
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    const k = 1 + 0.05 * (1 - ease(t / 0.45));
    T(S.h[0], M, 325, 108 * k, C.y, "center", CW + 40); T(S.h[1], M, 455, 92 * k, C.fg, "center", CW + 40);
    if (S.s) T(S.s, M, 548, 38, C.sub, "center", CW, 700);
  }
  function foot(t, from) {
    (S.n || []).forEach((l, i) => T(l, M, 1540 + i * 40, 27, C.sub, "center", CW, 700));
    const k = ease((t - from) / 0.4); if (k <= 0) return;
    x.globalAlpha = k; box(L, 1395 + 30 * (1 - k), CW, 112, 56, C.y);
    T("自分の年収で計算 ▶ " + URLT, M, 1452 + 30 * (1 - k), 46, "#111827", "center", CW - 60); x.globalAlpha = 1;
  }
  const FM = {
    guess: { D: 10.5, draw(t) {
      head(t); const A = 3, n = S.c.length, ch = 196, gap = 26, y0 = 625, mv = ease((t - A - 0.9) / 0.5);
      S.c.forEach((c, i) => {
        const ok = i === S.a, on = t >= A, y = y0 + i * (ch + gap) * (ok ? 1 - mv : 1), al = on && !ok ? 1 - ease((t - A) / 0.5) * 0.75 : 1;
        x.globalAlpha = ok ? 1 : al * (1 - mv); if (x.globalAlpha <= 0.01) return;
        const z = ok && on ? 1 + 0.05 * Math.sin(cl((t - A) / 0.5) * Math.PI) : 1, w = CW * z, h = ch * z;
        box(M - w / 2, y + ch / 2 - h / 2, w, h, 36, ok && on ? C.g : C.card);
        x.fillStyle = ok && on ? "#ffffff" : C.y; x.beginPath(); x.arc(L + 95, y + ch / 2, 58, 0, 7); x.fill();
        T(ok && on ? "○" : "ABC"[i], L + 95, y + ch / 2 + 4, 72, ok && on ? "#0b8f5a" : "#111827");
        T(c, L + 180 + (CW - 220) / 2, y + ch / 2 + 4, 104, ok && on ? "#06281b" : C.fg, "center", CW - 230);
      });
      x.globalAlpha = 1;
      if (t < A) { const y = y0 + n * (ch + gap) + 45, k = 1 - t / A; box(L, y, CW, 34, 17, C.card); box(L, y, CW * k, 34, 17, C.y); T("答えまで " + Math.max(1, Math.ceil(A - t)), M, y + 90, 56, C.fg); }
      const b = S.b, q = ease((t - A - 1.4) / 0.9);
      if (b && q > 0) {
        const tot = b.p.reduce((a, p) => a + p[1], 0); x.globalAlpha = cl(q * 2); T(b.t, M, 905, 54, C.fg, "center", CW); let px = L;
        if (b.cmp) { const mx = Math.max(...b.p.map((p) => p[1])); b.p.forEach((p, i) => { const y = 965 + i * 150; box(L, y, CW, 128, 24, C.card); box(L, y, CW * p[1] / mx * q, 128, 24, i ? C.p[3] : "#0f9d6b"); T(p[0], L + 34, y + 67, 52, C.fg, "left", 420); T(p[2], R - 30, y + 67, 68, C.fg, "right", 380); }); x.globalAlpha = 1; return foot(t, 7.4); }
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
        if (q < 1) { x.globalAlpha = 1 - q; box(x0 + q * 260, y, w, hh, 10, q > 0 ? C.p[i % 5] : C.y); x.globalAlpha = 1; }
        left -= k[1] * q; y += hh;
        if (q < 1) { const yy = top + 10 + i * (560 / n); x.globalAlpha = 0.75 * (1 - q); box(x0 + w + 36, yy + 8, 16, 92, 8, "#3b4b6b"); T(k[0], x0 + w + 72, yy + 28, 42, C.sub, "left", 340, 700); T("− ?", x0 + w + 72, yy + 80, 52, C.sub, "left", 350); x.globalAlpha = 1; }
        if (q > 0) { x.globalAlpha = q; const yy = top + 10 + i * (560 / n); box(x0 + w + 36, yy + 8, 16, 92, 8, C.p[i % 5]); T(k[0], x0 + w + 72, yy + 28, 42, C.fg, "left", 340, 700); T("−" + num(k[1], S.f), x0 + w + 72, yy + 80, 52, C.p[i % 5], "left", 350); x.globalAlpha = 1; }
      });
      const fin = ease((t - st - 5) / 0.4), hh = seg(S.v - S.k.reduce((a, k) => a + k[1], 0));
      box(x0, y, w, hh, 14, fin > 0 ? C.g : C.y);
      const cy = y + hh / 2, z = 1 + 0.08 * Math.sin(cl((t - st - 5) / 0.5) * Math.PI);
      T(fin > 0 ? "手元に残る" : t < st ? S.v0 : "残り", x0 + w / 2, cy - 72, 48, "#111827", "center", w - 40); T(num(left, S.f), x0 + w / 2, cy + 14, 92 * z, "#111827", "center", w - 36);
      if (fin > 0) { x.globalAlpha = fin; T("引かれる割合 " + ((1 - left / S.v) * 100).toFixed(1) + "%", x0 + w + 36, top + h - 60, 48, C.y, "left", CW - w - 40); x.globalAlpha = 1; }
      foot(t, 7.6);
    } },
    bars: { D: 9.5, draw(t) {
      head(t); const n = S.r.length, y0 = 610, rh = Math.min(150, 770 / n), mx = Math.max(...S.r.map((r) => r[1])), st = 0.4, dt = 4 / n;
      S.r.forEach((r, i) => {
        const s = st + i * dt, q = ease((t - s) / 0.7), y = y0 + i * rh, h = rh - 16, hot = t >= 5.2 && i === S.hi, on = t >= s;
        box(L, y, CW, h, 20, C.card); const full = CW * (0.2 + 0.36 * r[1] / mx), w0 = CW * (0.1 + 0.03 * Math.sin(t * 5 + i));
        x.globalAlpha = hot ? 1 : 0.62; box(L, y, on ? w0 + (full - w0) * q : w0, h, 20, hot ? C.y : on ? "#0f9d6b" : "#3b4b6b"); x.globalAlpha = 1;
        T(r[0], L + 30, y + h / 2 + 3, 50, hot ? "#111827" : C.fg, "left", 400); T(on ? num(r[1] * q, S.f) : "?", R - 28, y + h / 2 + 3, hot ? 70 : 62, hot ? C.y : C.fg, "right", 400);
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
