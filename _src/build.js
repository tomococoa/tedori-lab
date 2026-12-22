// 早見表を静的HTMLに焼き込み、index.html を生成する
const fs = require("fs");
const { calc } = require("./calc.js");
const f = v => Math.round(v).toLocaleString("ja-JP");
let rows = "";
for (let y = 150; y <= 1500; y += (y < 1000 ? 50 : 100)) {
  const r = calc({ income: y * 10000, age: 30, pref: "東京都" });
  rows += `<tr><td><a href="?y=${y}">${y}万円</a></td><td>${(r.tedori / 10000).toFixed(1)}万円</td><td>${f(r.monthly)}円</td><td>${f(r.furusato)}円</td></tr>\n`;
}
const table = `<table><thead><tr><th>年収</th><th>手取り(年)</th><th>手取り(月)</th><th>ふるさと納税上限</th></tr></thead><tbody>\n${rows}</tbody></table>`;

// 提携が承認されるまでリンクは出さない(承認後に links.json を埋めて再ビルド)
let links = {};
try { links = JSON.parse(fs.readFileSync("links.json", "utf8")); } catch (e) {}
let adsHtml = "";
try { adsHtml = fs.readFileSync("furusato_ads.html", "utf8"); } catch (e) {}
const furu = adsHtml ? adsHtml : Object.keys(links).length
  ? Object.entries(links).map(([name, url]) => `<a class="cta" href="${url}" rel="sponsored noopener" target="_blank">${name}で寄付先をさがす(PR)</a>`).join("")
  : `<span class="cta off">おすすめのふるさと納税サイト(準備中)</span>`;

const html = fs.readFileSync("template.html", "utf8").replace("<!--TABLE-->", table).replace("<!--FURUSATO_LINKS-->", furu);

fs.writeFileSync("../index.html", html);
fs.copyFileSync("calc.js", "../calc.js");
fs.writeFileSync("../robots.txt", "User-agent: *\nAllow: /\nSitemap: https://tomococoa.github.io/tedori-lab/sitemap.xml\n");
const pages=["","nenshu-up/","furusato/","genzei-2026/","gesshu/","shitsugyo/","nisa/","nenshu-kabe/","taishokukin/","fukugyo/","iryohi/","nenkin/","jutaku-loan/","nenshu-400/","nenshu-500/"];
fs.writeFileSync("../sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${pages.map(p=>`<url><loc>https://tomococoa.github.io/tedori-lab/${p}</loc><lastmod>2026-12-22</lastmod></url>`).join("")}</urlset>
`);
console.log("built", html.length);
