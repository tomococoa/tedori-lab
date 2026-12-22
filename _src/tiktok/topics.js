// TikTok「お金の数字」ショートのネタ帳。数値はすべて ../calc.js(手取りラボと同じ計算)から出す。
// 使い方: node _src/tiktok/topics.js next   → 次に作る動画の spec(JSON)を出力(投稿日に合わない期限切れのネタは飛ばす)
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
const SITE_LINE = "▶自分の条件で無料計算「手取りラボ」 tedorilabo.com";
// caption の本文から古い「〜「手取りラボ」で検索」を外し、本文とハッシュタグの間に SITE_LINE を入れる。
function withSite(caption) {
  const i = caption.indexOf(" #");
  let body = i < 0 ? caption : caption.slice(0, i), tags = i < 0 ? "" : caption.slice(i + 1);
  body = body.replace(/(自分の条件で計算するなら|計算は)「手取りラボ」で検索\s*$/, "").trim();
  return body + " " + SITE_LINE + (tags ? " " + tags : "");
}

// ---- 新しい型の組み立て(数字はすべて calc.js の結果から) ----
// 3択: 正解 ans の前後に step ずつずらした値を並べる。a は正解の位置(0〜2)
function guess(o) {
  return { fmt: "guess", h: o.h, s: o.s || BASE, c: [0, 1, 2].map((i) => o.fm(o.ans + (i - o.a) * o.step)), a: o.a, b: o.b, n: o.n || NOTE, caption: o.caption };
}
const parts = (x) => ({ t: "引かれる額の合計 " + man(x.income - x.tedori), p: [["手取り", x.tedori], ["社会保険料", x.shakai], ["所得税", x.incomeTax], ["住民税", x.jumin]].map(([l, v]) => [l, v, man(v)]) });
// 額面から順に引く: amount は月給(div=12)か年収(div=1)
function cut(amount, div, h, caption) {
  const x = C({ income: amount * div }), u = div === 12 ? 1 : 1e4, q = (v) => (div === 12 ? Math.round(v / div) : v / u);
  return { fmt: "cut", h, s: BASE, v: q(x.income), v0: div === 12 ? "額面の月給" : "額面の年収", f: div === 12 ? { suf: "円" } : { suf: "万円", d: 1 },
    k: [["厚生年金", x.pension], ["健康保険", x.health], ["雇用保険", x.koyo], ["所得税", x.incomeTax], ["住民税", x.jumin]].map(([l, v]) => [l, q(v)]),
    n: div === 12 ? ["※" + BASE + "の概算(税金は年額を12で割った額)", NOTE[1]] : NOTE, caption };
}
// 古い書き方(t と r の文字)のネタを bars 型に直す
function modern(s) {
  if (s.fmt) return s;
  const m = s.r.map(([l, v]) => [l, v.match(/^([^\d]*)([\d,.]+)(.*)$/)]);
  const d = (m[0][1][2].split(".")[1] || "").length;
  return { fmt: "bars", h: s.t, s: s.s, hi: m.length - 1, f: { pre: m[0][1][1], suf: m[0][1][3], d }, r: m.map(([l, v]) => [l, Number(v[2].replace(/,/g, ""))]), n: s.n, caption: s.caption };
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
  { id: "17_monthly_shakai", done: true, f: () => ({
      t: ["月給別", "毎月の社会保険料"], s: "給与明細のここが大きい",
      r: [20, 25, 30, 35, 40, 50].map((m) => ["月給" + m + "万", (C({ income: m * 12e4 }).shakai / 12 / 10000).toFixed(1) + "万円"]),
      n: NOTE,
      caption: "給与明細で一番大きい天引きは社会保険料。月給別の目安です。計算は「手取りラボ」で検索 #社会保険料 #給与明細 #手取り #お金の話" }) },
  { id: "18_age45", done: true, f: () => ({
      t: ["45歳会社員の", "年収別手取り"], s: "介護保険料こみ",
      r: [400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", man(C({ income: m * 1e4, age: 45 }).tedori)]),
      n: ["※独身・東京都・45歳・会社員・賞与なしの概算", "※2026年(令和8年分)の税制で計算した目安です"],
      caption: "40代会社員の年収別の手取りです。自分の条件で計算するなら「手取りラボ」で検索 #40代 #手取り #年収 #お金の話" }) },
  // ---- 2026-12-21 追加(インサイト: 配偶者控除の回が最多再生、検索流入は「ふるさと納税 年収 手取り」系。ふるさと納税の上限差分は税率の境目で増え方が前後するので見送り) ----
  { id: "19_spouse_monthly", done: true, f: () => ({
      t: ["配偶者控除で", "毎月の手取りは?"], s: "控除なし→ありの月額の差",
      r: [500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", "+" + Math.round((C({ income: m * 1e4, spouse: true }).tedori - C({ income: m * 1e4 }).tedori) / 12).toLocaleString("ja-JP") + "円/月"]),
      n: ["※東京都・30歳・会社員・賞与なし・子なしの概算", "※配偶者の収入が控除の範囲内の場合の目安です"],
      caption: "配偶者控除があると毎月の手取りはこれくらい増えます。 #配偶者控除 #扶養 #手取り #お金の話" }) },
  // ---- 2026-12-22 作り直し: ここから新しい型(guess / cut / bars)。同じ型を続けない。until は「この投稿日まで」 ----
  { id: "40_furusato_guess", until: "2026-12-30", f: () => { const x = C({ income: 5e6 }); return guess({
      h: ["年収500万円の", "ふるさと納税 上限は?"], ans: x.furusato, step: 22000, a: 1, fm: (v) => (v / 10000).toFixed(1) + "万円",
      b: { cmp: true, t: "家族構成でも変わる", p: [["独身", x.furusato, man(x.furusato)], ["配偶者控除あり", C({ income: 5e6, spouse: true }).furusato, man(C({ income: 5e6, spouse: true }).furusato)]] },
      n: ["※東京都・30歳・会社員・賞与なしの目安(自己負担2,000円)", "※住宅ローン控除などがあると変わります"],
      caption: "年収500万円のふるさと納税の上限、A・B・Cどれだと思いますか?今年の分は12月31日までです。 #ふるさと納税 #節税 #手取り #お金の話" }); } },
  { id: "21_raise_tedori", f: () => ({
      fmt: "bars", h: ["年収が100万上がると", "手取りはいくら増える?"], s: BASE, hi: 4, f: { pre: "+", suf: "万円", d: 1 },
      r: [[300, 400], [400, 500], [500, 600], [600, 700], [700, 800]].map(([a, b]) => [a + "→" + b + "万", (C({ income: b * 1e4 }).tedori - C({ income: a * 1e4 }).tedori) / 1e4]),
      n: NOTE, caption: "年収が100万円上がっても、手取りが100万円増えるわけではありません。増え方の目安です。 #昇給 #転職 #手取り #お金の話" }) },
  { id: "43_cut_month30", f: () => cut(300000, 12, ["月給30万円", "手元に残るのは?"], "月給30万円の明細から何がいくら引かれるか、順番に引いてみました。 #給与明細 #社会保険料 #手取り #お金の話") },
  { id: "41_furusato_bars", until: "2026-12-30", f: () => ({
      fmt: "bars", h: ["ふるさと納税 今年は12/31まで", "年収別の上限は?"], s: "独身・東京都・30歳・会社員", hi: 2, f: { suf: "万円", d: 1 },
      r: [300, 400, 500, 600, 700, 800].map((m) => ["年収" + m + "万", C({ income: m * 1e4 }).furusato / 1e4]),
      n: ["※賞与なしの目安(自己負担2,000円)", "※住宅ローン控除などがあると変わります"],
      caption: "今年のふるさと納税は12月31日まで。年収別の上限の目安です。保存して寄付の前に見返してください。 #ふるさと納税 #節税 #年収 #お金の話" }) },
  { id: "44_rate_2000", f: () => { const x = C({ income: 2e7 }), r = x.tedori / x.income * 100; return guess({
      h: ["年収2000万円", "手元に残るのは何%?"], ans: r, step: 9, a: 2, fm: (v) => v.toFixed(1) + "%", b: parts(x),
      caption: "年収2000万円、手元に残るのは何%だと思いますか?年収が上がるほど手取り率は下がります。 #年収 #手取り #税金 #お金の話" }); } },
  { id: "22_age45_vs_30", f: () => ({
      fmt: "bars", h: ["同じ年収なのに45歳は", "手取りがいくら減る?"], s: "30歳と45歳の差(年額・介護保険料)", hi: 5, f: { pre: "−", suf: "万円", d: 1 },
      r: [400, 500, 600, 700, 800, 1000].map((m) => ["年収" + m + "万", (C({ income: m * 1e4 }).tedori - C({ income: m * 1e4, age: 45 }).tedori) / 1e4]),
      n: ["※独身・東京都・会社員・賞与なしの概算(年額の差)", "※2026年(令和8年分)の税制で計算した目安です"],
      caption: "同じ年収でも40歳を過ぎると介護保険料のぶん手取りが減ります。年額の差の目安です。 #介護保険 #40代 #手取り #お金の話" }) },
  { id: "45_guess_500", f: () => { const x = C({ income: 5e6 }); return guess({
      h: ["年収500万円", "手取りはいくら?"], ans: x.tedori, step: 350000, a: 0, fm: man, b: parts(x),
      caption: "年収500万円の手取り、A・B・Cどれだと思いますか?次に計算してほしい年収があればコメントで教えてください。 #年収500万 #手取り #給料 #お金の話" }); } },
  { id: "48_cut_700", f: () => cut(7000000, 1, ["年収700万円から", "全部引くといくら残る?"], "年収700万円から社会保険料と税金を順番に引いてみました。 #年収700万 #税金 #手取り #お金の話") },
  { id: "46_spouse_600", f: () => { const a = C({ income: 6e6 }), b = C({ income: 6e6, spouse: true }), d = b.tedori - a.tedori; return guess({
      h: ["年収600万円 配偶者控除で", "手取りはいくら増える?"], s: "東京都・30歳・会社員・子なし", ans: d, step: 28000, a: 1, fm: man,
      b: { t: "減る税金の内訳(年額)", p: [["所得税", a.incomeTax - b.incomeTax, man(a.incomeTax - b.incomeTax)], ["住民税", a.jumin - b.jumin, man(a.jumin - b.jumin)]] },
      n: ["※東京都・30歳・会社員・賞与なし・子なしの概算", "※配偶者の収入が控除の範囲内の場合の目安です"],
      caption: "配偶者控除があると手取りは年にいくら増えるでしょう?A・B・Cで予想してみてください。 #配偶者控除 #扶養 #手取り #お金の話" }); } },
  { id: "49_double", f: () => ({
      fmt: "bars", h: ["年収が2倍になっても", "手取りは2倍にならない"], s: "手取りが何倍になるか(" + BASE + ")", hi: 3, f: { suf: "倍", d: 2 },
      r: [[300, 600], [400, 800], [500, 1000], [1000, 2000]].map(([a, b]) => [a + "→" + b + "万", C({ income: b * 1e4 }).tedori / C({ income: a * 1e4 }).tedori]),
      n: NOTE, caption: "年収が2倍になると手取りは何倍になるか計算しました。 #年収 #手取り #税金 #お金の話" }) },
  { id: "47_tax_or_shakai", f: () => { const x = C({ income: 5e6 }), z = x.incomeTax + x.jumin; return {
      fmt: "guess", h: ["年収500万円で", "多く引かれるのはどっち?"], s: BASE, c: ["税金", "社会保険料"], a: x.shakai > z ? 1 : 0, b: parts(x), n: NOTE,
      caption: "年収500万円の給料から多く引かれるのは、税金と社会保険料のどちらでしょう? #社会保険料 #税金 #手取り #お金の話" }; } },
  { id: "50_cut_month23", f: () => cut(230000, 12, ["月給23万円", "手元に残るのは?"], "月給23万円の明細から何がいくら引かれるか、順番に引いてみました(住民税がかかる2年目以降の目安)。 #給与明細 #社会人 #手取り #お金の話") },
];

function done() {
  try { return JSON.parse(fs.readFileSync(path.join(__dirname, "posted.json"), "utf8")).map((p) => p.id); } catch (e) { return []; }
}
function spec(id) {
  const t = TOPICS.find((x) => x.id === id); if (!t || !t.f) throw new Error("no topic " + id);
  const s = Object.assign({ id }, modern(t.f())); s.caption = withSite(s.caption); return s;
}
// 次の投稿日(posted.json の最後の日の翌日。過去なら今日。日本時間)
function nextDate() {
  const today = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10);
  let last = ""; try { last = JSON.parse(fs.readFileSync(path.join(__dirname, "posted.json"), "utf8")).map((p) => p.date).sort().pop(); } catch (e) {}
  if (!last || last < today) return today;
  return new Date(Date.parse(last + "T00:00:00Z") + 864e5).toISOString().slice(0, 10);
}
module.exports = { spec, TOPICS };
if (require.main === module) {
  const cmd = process.argv[2] || "next", d = done(), used = (t) => t.done || d.includes(t.id);
  if (cmd === "list") {
    for (const t of TOPICS) console.log((used(t) ? "[済] " : "[未] ") + t.id + (t.until ? " (" + t.until + "まで)" : ""));
  } else if (cmd === "spec") {
    console.log(JSON.stringify(spec(process.argv[3]))); // spec <ネタID>: そのネタの JSON を出す
  } else {
    // next [投稿日 YYYY-MM-DD]: 期限切れのネタは飛ばす
    const date = process.argv[3] || nextDate();
    const t = TOPICS.find((x) => !used(x) && x.f && !(x.until && x.until < date));
    console.log(t ? JSON.stringify(spec(t.id)) : "NONE");
  }
}
