// 動画ごとの数字の記録と比べ方。記録は stats.json(1日1回、手順書の「数字の記録」で足す)。
// 使い方: node _src/tiktok/stats.js add <YYYY-MM-DD> '[["投稿日",再生,いいね,コメント,シェア,保存],…]'   (シェアと保存は省ける)
//         node _src/tiktok/stats.js site <始まりの日> <終わりの日> <セッション数>   → TikTokの目印つきアドレスからの訪問(Googleアナリティクスで読んだ数)
//         node _src/tiktok/stats.js report   → 投稿から3日以上たった動画を、型ごと・動画ごとに比べる
const fs = require("fs"), path = require("path");
const P = path.join(__dirname, "stats.json"), load = (f) => JSON.parse(fs.readFileSync(path.join(__dirname, f), "utf8"));
const st = load("stats.json"), posted = load("posted.json"), [cmd, day, json] = process.argv.slice(2);
const med = (a) => (a.length ? a.sort((x, y) => x - y)[Math.floor(a.length / 2)] : 0);
const save = () => fs.writeFileSync(P, "{\n \"about\": " + JSON.stringify(st.about) + ",\n \"studio\": " + JSON.stringify(st.studio) + ",\n \"site\": " + JSON.stringify(st.site || {}) + ",\n \"days\": {\n" + Object.keys(st.days).sort().map((k) => "  \"" + k + "\": " + JSON.stringify(st.days[k])).join(",\n") + "\n }\n}\n");
if (cmd === "site") {
  const [from, to, n] = [day, json, Number(process.argv[5])], ok = (d) => /^\d{4}-\d\d-\d\d$/.test(d || "");
  if (!ok(from) || !ok(to) || from > to || !/^\d+$/.test(process.argv[5] || "")) throw new Error("使い方: site <始まり YYYY-MM-DD> <終わり YYYY-MM-DD> <セッション数>");
  st.site = Object.assign({}, st.site, { [from + "〜" + to]: n }); save(); console.log("TikTokからの訪問 " + from + "〜" + to + ": " + n);
} else if (cmd === "add") {
  if (!/^\d{4}-\d\d-\d\d$/.test(day || "")) throw new Error("日付は YYYY-MM-DD");
  const rows = JSON.parse(json); if (!Array.isArray(rows) || !rows.length) throw new Error("動画の行がありません");
  const o = {}; for (const r of rows) { const [d, v, l, c, s = null, k = null] = r; if (!/^\d{4}-\d\d-\d\d$/.test(d) || [v, l, c, s, k].some((n, i) => !(i > 2 && n === null) && (!Number.isInteger(n) || n < 0))) throw new Error("読めない行: " + JSON.stringify(r)); o[d] = [v, l, c, s, k]; }
  st.days[day] = o; save();
  const t = Object.values(o).reduce((a, r) => a.map((n, i) => n + r[i]), [0, 0, 0, 0, 0]);
  const first = Object.keys(o).sort()[0], miss = posted.filter((p) => p.date < day && p.date >= first && !o[p.date]).map((p) => p.date);
  console.log("動画 " + rows.length + "本 再生 " + t[0] + " いいね " + t[1] + " コメント " + t[2] + (miss.length ? "\n【要確認】公開されていない日: " + miss.join(", ") : ""));
} else {
  const site = Object.entries(st.site || {}).sort(); console.log("TikTokからサイトへの訪問(目印つきアドレス tedorilabo.com/t。2027-01-02 の投稿から): " + (site.length ? site.map(([k, n]) => k + " " + n + "回").join(" / ") : "まだ記録なし"));
  const { TOPICS, spec } = require("./topics.js"), ks = Object.keys(st.days).sort(), now = ks[ks.length - 1];
  // posted.json の v で作りを分ける: なし=旧型 / 2=暗い画面の3つの型(12/24〜27) / 3=明るい画面と早見表(12/28〜)
  const fmt = (p) => { if (!(p.v >= 2)) return "旧型"; try { return "v" + p.v + " " + spec(p.id).fmt; } catch (e) { return "v" + p.v + " ?"; } };
  const rows = posted.filter((p) => st.days[now][p.date]).map((p) => {
    const lim = new Date(Date.parse(p.date) + 3 * 864e5).toISOString().slice(0, 10), at = ks.find((k) => k >= lim && st.days[k][p.date]);
    return { id: p.id, d: p.date, f: fmt(p), at, r: at && st.days[at][p.date] };
  });
  const ok = rows.filter((r) => r.r); console.log("最新の記録 " + now + " / 投稿3日後以降の最初の記録で比べる");
  for (const f of [...new Set(ok.flatMap((r) => (r.f === "旧型" ? [r.f] : [r.f.slice(0, 2), r.f])))].sort()) { const g = ok.filter((r) => (f.length === 2 && f !== "旧型" ? r.f.startsWith(f) : r.f === f)), v = g.reduce((a, r) => a + r.r[0], 0), e = g.reduce((a, r) => a + r.r[1] + r.r[2], 0); console.log((f.length === 2 && f !== "旧型" ? f + " 全体" : f) + ": " + g.length + "本 再生の中央値 " + med(g.map((r) => r.r[0])) + " 反応率 " + (v ? (e / v * 100).toFixed(2) : 0) + "%"); }
  for (const r of ok.sort((a, b) => b.r[0] - a.r[0])) console.log("  " + r.r[0] + "回 " + r.d + " " + r.id + " [" + r.f + "] いいね" + r.r[1] + " コメント" + r.r[2]);
}
