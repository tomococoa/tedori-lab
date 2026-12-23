// 早見表を静的HTMLに焼き込み、index.html を生成する
const fs = require("fs");
const { calc } = require("./calc.js");
const parts = require("./parts.js");
const PAGES = JSON.parse(fs.readFileSync("pages/pages.json", "utf8"));
const f = v => Math.round(v).toLocaleString("ja-JP");
let rows = "";
for (let y = 150; y <= 1500; y += (y < 1000 ? 50 : 100)) {
  const r = calc({ income: y * 10000, age: 30, pref: "東京都" });
  // 年収別の解説ページがある年収は、そのページにリンクする
  rows += `<tr><td><a href="${PAGES["nenshu-"+y]?`nenshu-${y}/`:`?y=${y}`}"${PAGES["nenshu-"+y]?"":' rel="nofollow"'}>${y}万円</a></td><td>${(r.tedori / 10000).toFixed(1)}万円</td><td>${f(r.monthly)}円</td><td>${f(r.furusato)}円</td></tr>\n`;
}
const table = `<table><thead><tr><th>年収</th><th>手取り(年)</th><th>手取り(月)</th><th>ふるさと納税上限</th></tr></thead><tbody id="hayami">\n${rows}</tbody></table>`;

// 目印(<!--NAME-->)を部品に置き換える。部品の中身は parts.js、見た目は style.css
const put = { STYLE: parts.style, HEAD: parts.head, HEADER: parts.header, TABLE: table, TOOLS: parts.tools, AD_RESULT: parts.adFurusato, AD_TABLE: parts.adFurusatoSlim,
  PROMO: parts.promoFukugyo + parts.promoIryohi, FOOTER: parts.footer, SBAR: parts.sbarTop, TAIL: parts.tail, UPDATED: PAGES[""].replace(/-/g, "/") };
const html = fs.readFileSync("template.html", "utf8").replace(/<!--([A-Z_]+)-->/g, (m, k) => { if (!(k in put)) throw new Error("template.html に知らない目印: " + m); return put[k]; })
  .replace(/@R@(?=")/g, "./").replace(/@R@/g, "").replace(/ data-s=""/g, ' aria-current="page"').replace(/ data-s="[^"]*"/g, "");

fs.writeFileSync("../index.html", html);
fs.copyFileSync("calc.js", "../calc.js");
fs.writeFileSync("../robots.txt", "User-agent: *\nAllow: /\nSitemap: https://tedorilabo.com/sitemap.xml\n");
// サイトマップ: pages/pages.json(ページ→更新日)から作る。ページを追加したら pages.json に1行足す
fs.writeFileSync("../sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${Object.entries(PAGES).map(([p,d])=>`<url><loc>https://tedorilabo.com/${p?p+"/":""}</loc><lastmod>${d}</lastmod></url>`).join("")}</urlset>
`);
console.log("built", html.length);
