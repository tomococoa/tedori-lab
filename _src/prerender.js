// 各ページのスクリプトを簡易DOMで1回動かし、初期値の計算結果(早見表・結果欄)をHTMLに書き込む。外部パッケージ不要。
// build.js と pages/make.py のあとに実行する(make.py の最後から自動で呼ばれる)。何回実行しても結果は同じ。
const fs = require("fs"), vm = require("vm"), path = require("path");
const root = path.join(__dirname, "..");
const PAGES = Object.keys(JSON.parse(fs.readFileSync(path.join(__dirname, "pages/pages.json"), "utf8")));
const calcSrc = fs.readFileSync(path.join(__dirname, "calc.js"), "utf8");
const attr = (tag, name) => { const m = tag.match(new RegExp(`\\s${name}="([^"]*)"`)); return m ? m[1] : null; };
const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
let bad = 0;
for (const slug of PAGES) {
  const file = path.join(root, slug, "index.html");
  let html = fs.readFileSync(file, "utf8");
  const code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).filter(s => s.includes("TedoriCalc") || s.includes("function run("));
  if (!code.length) continue;
  const els = {};
  const get = id => {
    if (els[id]) return els[id];
    const m = html.match(new RegExp(`<(\\w+)[^>]*\\sid="${id}"[^>]*>`));
    if (!m) { if (id !== "pref") throw new Error(`${slug || "top"}: id="${id}" がHTMLにありません`); return null; }
    const e = { id, tag: m[1], set: {}, checked: /\schecked[\s>]/.test(m[0]), value: attr(m[0], "value") ?? "", style: {}, addEventListener() {},
      appendChild(o) { if (o.selected) this.value = o.value ?? o.textContent; } };
    if (m[1] === "select") {
      const inner = html.slice(m.index).match(/>([\s\S]*?)<\/select>/)[1];
      const ops = [...inner.matchAll(/<option([^>]*)>([^<]*)/g)], op = ops.find(o => /\sselected/.test(o[1])) || ops[0];
      if (op) e.value = attr(op[1], "value") ?? op[2].trim();
    }
    for (const k of ["innerHTML", "textContent"]) Object.defineProperty(e, k, { get() { return this.set[k] ?? ""; }, set(v) { this.set = { [k]: String(v) }; } });
    Object.defineProperty(e, "hidden", { get() { return this.hid; }, set(v) { this.hid = !!v; } });
    return (els[id] = e);
  };
  const ctx = vm.createContext({ console, URLSearchParams, location: { search: "" }, document: { getElementById: get, createElement: () => ({}), querySelectorAll: () => [], addEventListener() {} } });
  vm.runInContext(calcSrc, ctx);
  for (const c of code) vm.runInContext(c, ctx);
  for (const e of Object.values(els)) {
    if (e.hid !== undefined) html = html.replace(new RegExp(`<\\w+[^>]*\\sid="${e.id}"[^>]*>`), t => { t = t.replace(/\shidden(?=[\s>])/, ""); return e.hid ? t.replace(/>$/, " hidden>") : t; });
    const v = e.set.innerHTML ?? (e.set.textContent !== undefined ? esc(e.set.textContent) : null);
    if (v === null) continue;
    html = html.replace(new RegExp(`(<${e.tag}[^>]*\\sid="${e.id}"[^>]*>)([\\s\\S]*?)(</${e.tag}>)`), (_, a, b, c) => a + v + c);
    if (/NaN|undefined|Infinity/.test(v)) { bad++; console.error(`${slug}: #${e.id} がおかしな値: ${v.slice(0, 80)}`); }
  }
  fs.writeFileSync(file, html);
}
if (bad) process.exit(1);
console.log("prerendered", PAGES.length);
