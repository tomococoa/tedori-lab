// TikTok「お金の数字」ショートのネタ帳。数値はすべて ../calc.js(手取りラボと同じ計算)から出す。
// 使い方: node _src/tiktok/topics.js next   → 次に作る動画の spec(JSON)を出力
//         node _src/tiktok/topics.js list   → 全ネタのIDと使用済みかどうか
const path = require("path");
const fs = require("fs");
const { calc } = require(path.join(__dirname, "..", "calc.js"));

const man = (v) => (v / 10000).toFixed(1) + "万円";
const BASE = "独身・東京都・30歳・会社員・賞与なし";
const NOTE = ["※" + BASE + "の概算", "※2026年(令和8年分)の税制で計算した目安です"];
const C = (o) => calc(Object.assign({ income: 5000000 }, o));
const TAGS = "#手取り #お金の話 #年収 #給料";
// 説明文に必ず入れるサイト案内。「手取りラボ」で検索ではGoogleに出てこない(2026-12-16確認)ので、URLを文字でそのまま書く。
// TikTokの説明文のURLはタップできない(文字として表示されるだけ)。プロフィールのウェブサイト欄が使えるようになったら
// 「プロフィールのリンクから」も足してよい。
const SITE_LINE = "▶自分の条件で無料計算「手取りラボ」 tomococoa.github.io/tedori-lab";
// caption の本文から古い「〜「手取りラボ」で検索」を外し、本文とハッシュタグの間に SITE_LINE を入れる。
function withSite(caption) {
  const i = caption.indexOf(" #");
  let body = i < 0 ? caption : caption.slice(0, i), tags = i < 0 ? "" : caption.slice(i + 1);
  body = body.replace(/(自分の条件で計算するなら|計算は)「手取りラボ」で検索\s*$/, "").trim();
  return body + " " + SITE_LINE + (tags ? " " + tags : "");
}

const TOPICS = [
  // ---- 投稿済み(2026-12-08 作成分) ----
  { id: "02_furusato_limit", done: true },
  { id: "01_nenshu_tedori", done: true },
  { id: "05_nenshu_monthly", done: true },
  { id: "03_gesshu_tedori", done: true },
  { id: "04_age40", done: true },
  // ---- これから ----
  { id: "06_tedori_rate", f: () => ({
      t: ["年収が上がるほど", "手取り率は下がる"], s: "額面のうち手元に残る割合",
      r: [300, 500, 700, 1000, 1500, 2000].map((m) => { const x = C({ income: m * 1e4 }); return ["年収" + m + "万", (x.tedori / x.income * 100).toFixed(1) + "%"]; }),
      n: NOTE,
      caption: "年収が上がるほど手取り率は下がります。年収2000万だと手元に残るのは約65%。自分の条件で計算するなら「手取りラボ」で検索 " + TAGS }) },
  { id: "07_shakai_hoken", f: () => ({
      t: ["年収別", "社会保険料の年額"], s: "健康保険+厚生年金+雇用保険",
      r: [300, 400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4 }).shakai)]),
      n: NOTE,
      caption: "給料から引かれる社会保険料、年収別にまとめました。税金より社会保険料の方が大きい人も多いです。計算は「手取りラボ」で検索 #社会保険料 #手取り #お金の話 #給料" }) },
  { id: "08_juminzei", f: () => ({
      t: ["年収別", "住民税の年額"], s: "6月から1年かけて天引き",
      r: [300, 400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4 }).jumin)]),
      n: NOTE,
      caption: "住民税は年収別にこれくらい。自分の条件で計算するなら「手取りラボ」で検索 #住民税 #税金 #手取り #お金の話" }) },
  { id: "09_shotokuzei", f: () => ({
      t: ["年収別", "所得税の年額"], s: "復興特別所得税こみ",
      r: [300, 400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4 }).incomeTax)]),
      n: NOTE,
      caption: "所得税は年収が上がると一気に増えます。年収別の目安です。計算は「手取りラボ」で検索 #所得税 #税金 #手取り #お金の話" }) },
  { id: "10_spouse", f: () => ({
      t: ["配偶者控除で", "手取りはいくら増える?"], s: "配偶者の収入が控除の範囲内の場合",
      r: [400, 500, 600, 700, 800].map((m) => ["年収" + m + "万", "+" + man(C({ income: m * 1e4, spouse: true }).tedori - C({ income: m * 1e4 }).tedori)]),
      n: ["※東京都・30歳・会社員・賞与なし・子なしの概算", "※2026年(令和8年分)の税制で計算した目安です"],
      caption: "配偶者控除があると手取りがこれだけ変わります。自分の条件で計算するなら「手取りラボ」で検索 #配偶者控除 #扶養 #手取り #お金の話" }) },
  { id: "11_pref_500", f: () => {
      const prefs = ["新潟県", "沖縄県", "東京都", "愛知県", "大阪府", "北海道", "佐賀県"];
      return {
        t: ["同じ年収500万でも", "県で手取りが違う"], s: "協会けんぽの保険料率の差",
        r: prefs.map((p) => [p, man(C({ pref: p }).tedori)]),
        n: ["※独身・30歳・会社員・賞与なし・協会けんぽ加入の概算", "※2026年度の保険料率で計算した目安です"],
        caption: "同じ年収500万円でも、住んでいる都道府県で手取りが変わります(協会けんぽの料率の違い)。計算は「手取りラボ」で検索 #手取り #都道府県 #健康保険 #お金の話" }; } },
  { id: "12_high_income", f: () => ({
      t: ["高年収の", "リアルな手取り"], s: "年収1000万〜2000万",
      r: [1000, 1200, 1500, 1800, 2000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4 }).tedori)]),
      n: NOTE,
      caption: "年収1000万を超えると手取りはこうなります。自分の条件で計算するなら「手取りラボ」で検索 " + TAGS }) },
  { id: "13_low_income", f: () => ({
      t: ["年収200万〜400万の", "リアルな手取り"], s: "毎月いくら使える?",
      r: [200, 250, 300, 350, 400].map((m) => { const x = C({ income: m * 1e4 }); return ["年収" + m + "万", "月" + (x.monthly / 10000).toFixed(1) + "万"]; }),
      n: NOTE,
      caption: "年収200万〜400万の毎月の手取りの目安です。計算は「手取りラボ」で検索 " + TAGS }) },
  { id: "14_tenbiki_total", f: () => ({
      t: ["給料から", "引かれる額の合計"], s: "社会保険料+所得税+住民税",
      r: [300, 400, 500, 600, 700, 800, 1000].map((m) => { const x = C({ income: m * 1e4 }); return ["年収" + m + "万", man(x.income - x.tedori)]; }),
      n: NOTE,
      caption: "年収から引かれる合計額です。年収500万だと約107万円が天引きに。計算は「手取りラボ」で検索 #天引き #税金 #手取り #お金の話" }) },
  { id: "15_jikyu", f: () => ({
      t: ["手取りを", "時給にすると?"], s: "年2000時間働いた場合",
      r: [300, 400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", Math.round(C({ income: m * 1e4 }).tedori / 2000).toLocaleString("ja-JP") + "円"]),
      n: ["※" + BASE + "の概算", "※手取り÷2000時間(残業なしの目安)"],
      caption: "手取りを時給に直すとこうなります。自分の条件で計算するなら「手取りラボ」で検索 #時給 #手取り #年収 #お金の話" }) },
  { id: "16_furusato_spouse", f: () => ({
      t: ["ふるさと納税の上限", "独身 vs 配偶者あり"], s: "配偶者控除があると上限が下がる",
      r: [400, 500, 600, 800].map((m) => ["年収" + m + "万", (C({ income: m * 1e4 }).furusato / 10000).toFixed(1) + "→" + (C({ income: m * 1e4, spouse: true }).furusato / 10000).toFixed(1) + "万"]),
      n: ["※左が独身、右が配偶者控除ありの目安(東京都・30歳・会社員)", "※住宅ローン控除などがあると変わります"],
      caption: "ふるさと納税の上限は家族構成で変わります。自分の条件で計算するなら「手取りラボ」で検索 #ふるさと納税 #手取り #お金の話 #節税" }) },
  { id: "17_monthly_shakai", f: () => ({
      t: ["月給別", "毎月の社会保険料"], s: "給与明細のここが大きい",
      r: [20, 25, 30, 35, 40, 50].map((m) => ["月給" + m + "万", (C({ income: m * 12e4 }).shakai / 12 / 10000).toFixed(1) + "万円"]),
      n: NOTE,
      caption: "給与明細で一番大きい天引きは社会保険料。月給別の目安です。計算は「手取りラボ」で検索 #社会保険料 #給与明細 #手取り #お金の話" }) },
  { id: "18_age45", f: () => ({
      t: ["45歳会社員の", "年収別手取り"], s: "介護保険料こみ",
      r: [400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4, age: 45 }).tedori)]),
      n: ["※独身・東京都・45歳・会社員・賞与なしの概算", "※2026年(令和8年分)の税制で計算した目安です"],
      caption: "40代会社員の年収別の手取りです。自分の条件で計算するなら「手取りラボ」で検索 #40代 #手取り #年収 #お金の話" }) },
  // ---- 2026-12-21 追加(インサイト: 配偶者控除の回が最多再生、検索流入は「ふるさと納税 年収 手取り」系。ふるさと納税の上限差分は税率の境目で増え方が前後するので見送り) ----
  { id: "19_spouse_monthly", f: () => ({
      t: ["配偶者控除で", "毎月の手取りは?"], s: "控除なし→ありの月額の差",
      r: [500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", "+" + Math.round((C({ income: m * 1e4, spouse: true }).tedori - C({ income: m * 1e4 }).tedori) / 12).toLocaleString("ja-JP") + "円/月"]),
      n: ["※東京都・30歳・会社員・賞与なし・子なしの概算", "※配偶者の収入が控除の範囲内の場合の目安です"],
      caption: "配偶者控除があると毎月の手取りはこれくらい増えます。 #配偶者控除 #扶養 #手取り #お金の話" }) },
  { id: "21_raise_tedori", f: () => ({
      t: ["年収が100万上がると", "手取りはいくら増える?"], s: "昇給・転職の目安に",
      r: [[300, 400], [400, 500], [500, 600], [600, 700], [700, 800]].map(([a, b]) => [a + "→" + b + "万", "+" + man(C({ income: b * 1e4 }).tedori - C({ income: a * 1e4 }).tedori)]),
      n: NOTE,
      caption: "年収が100万円上がっても、手取りが100万円増えるわけではありません。増え方の目安です。 #昇給 #転職 #手取り #お金の話" }) },
  { id: "22_age45_vs_30", f: () => ({
      t: ["30歳と45歳で", "手取りはいくら違う?"], s: "40歳から介護保険料がかかる",
      r: [400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", "-" + man(C({ income: m * 1e4 }).tedori - C({ income: m * 1e4, age: 45 }).tedori)]),
      n: ["※独身・東京都・会社員・賞与なしの概算(年額の差)", "※2026年(令和8年分)の税制で計算した目安です"],
      caption: "同じ年収でも40歳を過ぎると介護保険料のぶん手取りが減ります。年額の差の目安です。 #介護保険 #40代 #手取り #お金の話" }) },
];

function done() {
  try { return JSON.parse(fs.readFileSync(path.join(__dirname, "posted.json"), "utf8")).map((p) => p.id); } catch (e) { return []; }
}
const cmd = process.argv[2] || "next";
if (cmd === "list") {
  const d = done();
  for (const t of TOPICS) console.log((t.done || d.includes(t.id) ? "[済] " : "[未] ") + t.id);
} else {
  const d = done();
  const t = TOPICS.find((x) => !x.done && !d.includes(x.id) && x.f);
  if (!t) { console.log("NONE"); process.exit(0); }
  const spec = Object.assign({ id: t.id }, t.f());
  spec.caption = withSite(spec.caption);
  console.log(JSON.stringify(spec));
}
