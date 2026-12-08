// ブラウザ(TikTok Studio のアップロード画面)で実行する動画レンダラー。
// 使い方: このファイルの中身の末尾にある __SPEC__ を topics.js の出力(JSON)に置き換えて javascript_tool で実行する。
// 結果: window.__TTfile に mp4 の File が入る(1080x1920、約12〜16秒、無音。音楽はTikTokの編集画面で追加)。
// 注意: 実行に約20秒かかる。javascript_tool は45秒で打ち切られるので、1回の呼び出しで1本だけ作る。
(async function (S) {
  const W = 1080, H = 1920;
  const C = { BG: "#0f172a", CARD: "#1e293b", HL: "#334155", FG: "#f8fafc", SUB: "#94a3b8", ACC: "#facc15", ACC2: "#34d399" };
  const F = '"Yu Gothic","YuGothic","Meiryo",sans-serif';
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const x = cv.getContext("2d");
  function ct(s, y, size, col, w) { x.font = (w || 900) + " " + size + "px " + F; x.fillStyle = col; x.textAlign = "center"; x.textBaseline = "top"; x.fillText(s, W / 2, y); }
  function frame(shown, note, hl) {
    x.fillStyle = C.BG; x.fillRect(0, 0, W, H);
    let y = 200;
    for (const l of S.t) { ct(l, y, 84, C.ACC); y += 108; }
    ct(S.s, y + 10, 40, C.SUB, 700); y += 110;
    const rh = 128;
    S.r.slice(0, shown).forEach(([l, r], i) => {
      const top = y + i * rh;
      x.fillStyle = hl === i ? C.HL : C.CARD; x.beginPath(); x.roundRect(70, top, 860, rh - 18, 22); x.fill();
      x.textBaseline = "middle"; x.textAlign = "left"; x.font = "700 52px " + F; x.fillStyle = C.FG; x.fillText(l, 110, top + (rh - 18) / 2);
      x.textAlign = "right"; x.font = "900 60px " + F; x.fillStyle = C.ACC2; x.fillText(r, 890, top + (rh - 18) / 2);
    });
    if (note) { let ny = y + S.r.length * rh + 20; for (const l of S.n) { ct(l, ny, 34, C.SUB, 700); ny += 50; } }
  }
  function end() {
    x.fillStyle = C.BG; x.fillRect(0, 0, W, H);
    let y = 560;
    for (const [s, sz, c] of [["自分の条件で計算するなら", 58, C.FG], ["「手取りラボ」で検索", 76, C.ACC], ["年収・年齢・都道府県で", 44, C.SUB], ["無料ですぐ計算できます", 44, C.SUB], ["フォローで毎日お金の数字を", 50, C.ACC2]]) { ct(s, y, sz, c); y += sz + 50; }
  }
  const sc = [[() => frame(0, false), 1.2]];
  for (let k = 1; k <= S.r.length; k++) sc.push([() => frame(k, k === S.r.length, k - 1), 1.1]);
  sc.push([() => frame(S.r.length, true), 3.5]);
  sc.push([end, 3.0]);
  sc[0][0]();
  const stream = cv.captureStream(30);
  const mime = MediaRecorder.isTypeSupported("video/mp4;codecs=avc1.640028") ? "video/mp4;codecs=avc1.640028" : "video/webm;codecs=vp9";
  const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 4000000 });
  const chunks = []; rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  const done = new Promise((r) => (rec.onstop = r));
  rec.start(500);
  const tick = setInterval(() => { const g = x.getImageData(0, 0, 1, 1); x.putImageData(g, 0, 0); }, 33);
  for (const [draw, dur] of sc) { draw(); await new Promise((r) => setTimeout(r, dur * 1000)); }
  clearInterval(tick); rec.stop(); await done;
  const type = mime.split(";")[0];
  window.__TTfile = new File([new Blob(chunks, { type })], S.id + (type === "video/mp4" ? ".mp4" : ".webm"), { type });
  return S.id + " " + window.__TTfile.size;
})(__SPEC__);
