// render.js から使う型だけを残し、データを入れて短くしたコードを出す。出力をそのまま javascript_tool で実行する。
// 使い方: node _src/tiktok/build.js next [投稿日] | node _src/tiktok/build.js <ネタID>
//   1行目に // ID・型・説明文 が出る(コードと一緒に貼ってもよい)。
const fs = require("fs"), path = require("path"), { spec, nextId } = require("./topics.js");
const a = process.argv[2] || "next", id = a === "next" ? nextId(process.argv[3]) : a;
if (!id) { console.log("NONE"); process.exit(0); }
const S = spec(id); let s = fs.readFileSync(path.join(__dirname, "render.js"), "utf8");
const i = s.indexOf("  const FM = {\n") + 15, j = s.indexOf("\n  };\n  const { D, draw }"), parts = s.slice(i, j).split(/\n(?=    (?:guess|cut|bars): \{ D:)/);
const use = parts.find((p) => p.trimStart().startsWith(S.fmt + ":")); if (i < 15 || j < 0 || parts.length !== 4 || !use) throw new Error("render.js の型の区切りが見つかりません");
s = s.slice(0, i) + use + s.slice(j);
if (S.fmt === "table") s = s.replace(/  function foot\([\s\S]*?\n  }\n/, "");
s = s.split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("//")).map((l) => l.replace(/ \/\/ .*$/, "")).filter((l) => !l.startsWith('if (typeof document === "undefined")')).join("\n");
const { caption, ...data } = S;
new Function("return async()=>{" + s.replace("__SPEC__", "{}") + "}"); // 書き方の間違いがあればここで止まる
console.log("// " + id + " [" + S.fmt + "] 説明文: " + caption + "\n" + s.replace("__SPEC__", () => JSON.stringify(data)));
