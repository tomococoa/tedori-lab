// 開発用: 動画の見た目を手元で確かめる(投稿には使わない)。@napi-rs/canvas と ffmpeg が要る。
// 使い方: NODE_PATH=<node_modules> node preview.js <ネタID> <出力フォルダ> [mp4]   → 0/1/2/…秒の静止画の一覧(と mp4)
const fs = require("fs"), path = require("path"), { spawnSync } = require("child_process");
const { createCanvas } = require("@napi-rs/canvas");
const [id, out, mp4] = process.argv.slice(2);
const spec = require("./topics.js").spec(id);
const src = fs.readFileSync(path.join(__dirname, "render.js"), "utf8").replace(/__SPEC__\);\s*$/, JSON.stringify(spec) + ")");
(async () => {
  const { D, paint, setCtx } = await (0, eval)(src);
  fs.mkdirSync(out, { recursive: true });
  const cv = createCanvas(1080, 1920), c = cv.getContext("2d"); setCtx(c);
  const ts = [0, 0.8, 1.8, 3, 3.8, 5, 6.5, D - 0.1], sh = createCanvas(270 * ts.length, 480), s = sh.getContext("2d");
  ts.forEach((t, i) => { paint(t); if (!i) fs.writeFileSync(path.join(out, id + "_first.png"), cv.toBuffer("image/png")); s.drawImage(cv, i * 270, 0, 268, 480); });
  fs.writeFileSync(path.join(out, id + "_sheet.png"), sh.toBuffer("image/png"));
  if (mp4) {
    const d = path.join(out, id + "_f"); fs.mkdirSync(d, { recursive: true });
    for (let k = 0; k < D * 30; k++) { paint(k / 30); fs.writeFileSync(path.join(d, String(k).padStart(4, "0") + ".jpg"), cv.toBuffer("image/jpeg", 92)); }
    spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", "30", "-i", path.join(d, "%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", path.join(out, id + ".mp4")], { stdio: "inherit" });
    fs.rmSync(d, { recursive: true });
  }
  console.log(id, D + "s", "ok");
})();
