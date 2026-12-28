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
// 末尾の /t はTikTokから来た人を数える目印(2026-12-28 追加。/t/index.html がトップへ移す)。消さない。
const SITE_LINE = "▶自分の条件で無料計算「手取りラボ」 tedorilabo.com/t";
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
// ---- 早見表(table)。2026-12-24 追加、主力の型 ----
// cols: [見出し, 幅の比, 見た目(0=黒 1=赤 2=小さい灰色)] / rows: 文字の行 / hl: 黄色にする行 / p: 下の赤い一言
const yen1 = (v) => (v / 1e4).toFixed(1) + "万円", M12 = (m, o) => C(Object.assign({ income: m * 12e4 }, o));
const NM = ["※" + BASE + "の目安(年額を12で割った額)", NOTE[1]];
// 手取り(月)が target 円になる額面の月給を 1,000円単位で探す
function grossFor(target) { for (let g = target; ; g += 1000) if (calc({ income: g * 12 }).tedori / 12 >= target) return g; }
// 国税庁「令和7年分 民間給与実態統計調査」第16表。1年を通じて勤務した給与所得者(パート等を含む)の人数(千人)、階級の上限(万円)
const NTA = [[100, 3703], [200, 5825], [300, 6746], [400, 7987], [500, 7918], [600, 6145], [700, 4035], [800, 2777], [900, 1834], [1000, 1266], [1500, 2422], [2000, 610], [2500, 167], [1e9, 196]];
const topPct = (m) => NTA.filter(([u]) => u > m).reduce((a, x) => a + x[1], 0) / NTA.reduce((a, x) => a + x[1], 0) * 100;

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
  // ---- 2026-12-24: 早見表を主力にする(伸びているお金の動画の多くがこの形だったため)。早見表2〜3本に、ほかの型1本を混ぜる ----
  { id: "60_table_month", f: () => { const m = [18, 20, 22, 24, 26, 28, 30, 32, 35, 38, 40, 45, 50], over = (t) => m.findIndex((x) => M12(x).tedori / 12 >= t), a = over(2e5), b = over(3e5); return {
      fmt: "table", tag: "2026年版 保存用", h: ["月給別 手取り", "早見表"], s: "あなたの行はどれ?",
      cols: [["月給(額面)", 1], ["手取り", 1.1, 1], ["引かれる額", 1, 0]], rows: m.map((x) => { const c = M12(x); return [x + "万円", yen1(c.tedori / 12), yen1((c.income - c.tedori) / 12)]; }),
      hl: [a, b], p: "月給" + m[a] + "万円で、手取り20万円を超える", n: NM,
      caption: "【保存版】月給別の手取り早見表(2026年)。✅月給" + m[a] + "万円で手取り20万円を超える ✅手取り30万円は月給" + m[b] + "万円から ✅月給50万円だと約" + Math.round((M12(50).income - M12(50).tedori) / 12e4) + "万円引かれる。あなたの行はどれでしたか? #手取り #月給 #給料 #給与明細 #お金の勉強" }; } },
  { id: "61_table_reverse", f: () => { const w = [15, 18, 20, 22, 25, 28, 30, 35, 40, 45, 50], g = w.map((x) => grossFor(x * 1e4)); return {
      fmt: "table", tag: "転職・昇給の目安", h: ["この手取りに", "必要な月給は?"], s: "手取りから逆算した早見表",
      cols: [["ほしい手取り", 1, 1], ["必要な月給", 1.1], ["年収だと", 1]], rows: w.map((x, i) => ["月" + x + "万円", yen1(g[i]), Math.round(g[i] * 12 / 1e4) + "万円"]),
      hl: [2, 6], p: "手取り30万円には、月給" + yen1(g[6]) + "が必要", n: NM,
      caption: "【保存版】ほしい手取りから必要な月給を逆算しました。✅手取り20万円なら月給" + yen1(g[2]) + " ✅手取り30万円なら月給" + yen1(g[6]) + " ✅手取り40万円なら月給" + yen1(g[8]) + "。求人の月給を見るときに使ってください。いくらほしいですか? #手取り #月給 #転職 #昇給 #お金の勉強" }; } },
  { id: "62_table_furusato", until: "2026-12-30", f: () => { const m = [300, 350, 400, 450, 500, 550, 600, 700, 800, 900, 1000]; return {
      fmt: "table", tag: "今年は12/31まで", h: ["ふるさと納税", "上限の早見表"], s: "自己負担2,000円ですむ目安",
      cols: [["年収", 1], ["独身・共働き", 1.1, 1], ["配偶者控除あり", 1.1]], rows: m.map((x) => [x.toLocaleString("ja-JP") + "万円", yen1(C({ income: x * 1e4 }).furusato), yen1(C({ income: x * 1e4, spouse: true }).furusato)]),
      hl: [2, 4], p: "寄付の前に、自分の行を確認", n: ["※東京都・30歳・会社員・賞与なしの目安(配偶者の収入は控除の範囲内)", "※住宅ローン控除や医療費控除があると下がります"],
      caption: "【保存版】年収別ふるさと納税の上限早見表。今年の分は12月31日まで。✅年収400万円の独身なら約" + yen1(C({ income: 4e6 }).furusato) + " ✅年収500万円なら約" + yen1(C({ income: 5e6 }).furusato) + " ✅配偶者控除があると下がる。あなたの上限はいくらでしたか? #ふるさと納税 #年収 #節税 #会社員 #お金の勉強" }; } },
  { id: "63_table_rank", f: () => { const m = [200, 300, 400, 500, 600, 700, 800, 900, 1000, 1500, 2000]; return {
      fmt: "table", tag: "国税庁の最新データ", h: ["年収いくらで", "上位何%?"], s: "手取りとセットの早見表",
      cols: [["年収", 1], ["超える人", 1.1, 1], ["手取り(年)", 1.1]], rows: m.map((x) => [x.toLocaleString("ja-JP") + "万円", "上位" + topPct(x).toFixed(1) + "%", Math.round(C({ income: x * 1e4 }).tedori / 1e4).toLocaleString("ja-JP") + "万円"]),
      hl: [3, 8], p: "年収500万円を超える人は、" + topPct(500).toFixed(1) + "%", n: ["※割合: 国税庁 令和7年分 民間給与実態統計調査(1年勤続者・パート等含む)から計算", "※手取り: " + BASE + "・2026年の税制の目安"],
      caption: "【保存版】年収いくらで上位何%かを、国税庁の最新データで計算しました。✅年収500万円を超えるのは" + topPct(500).toFixed(1) + "% ✅年収1,000万円を超えるのは" + topPct(1000).toFixed(1) + "% ✅手取りも並べました。あなたはどの行でしたか? #年収 #平均年収 #手取り #会社員 #お金の勉強" }; } },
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
  { id: "64_table_year", f: () => { const m = [200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000]; return {
      fmt: "table", tag: "保存用", h: ["年収別 手取り", "早見表"], s: "月いくら使えるかも分かる",
      cols: [["年収", 1], ["手取り(年)", 1.1, 1], ["1か月あたり", 1.1]], rows: m.map((x) => { const c = C({ income: x * 1e4 }); return [x.toLocaleString("ja-JP") + "万円", yen1(c.tedori), yen1(c.tedori / 12)]; }),
      hl: [4, 6], p: "年収500万円でも、使えるのは月" + yen1(C({ income: 5e6 }).tedori / 12), n: NOTE,
      caption: "【保存版】年収別の手取り早見表(2026年)。✅年収400万円は手取り約" + yen1(C({ income: 4e6 }).tedori) + " ✅年収500万円は月にすると約" + yen1(C({ income: 5e6 }).tedori / 12) + " ✅年収1,000万円でも約" + Math.round(C({ income: 1e7 }).tedori / 1e4) + "万円。思ったより多い?少ない? #年収 #手取り #税金 #会社員 #お金の勉強" }; } },
  { id: "65_table_pref", f: () => { const { KENPO } = require(path.join(__dirname, "..", "calc.js")), a = Object.keys(KENPO).map((k) => [k, C({ income: 4e6, pref: k }).tedori]).sort((x, y) => y[1] - x[1]), d = a[0][1] - a[46][1]; return {
      fmt: "table", g: 3, tag: "47都道府県", h: ["同じ年収400万でも", "県で手取りが違う"], s: "手取りが多い順(協会けんぽ)",
      cols: [["県", 1], ["手取り(万円)", 1.15, 1]], rows: a.map(([k, v], i) => [k, (v / 1e4).toFixed(1)]), hl: [0, 46], p: a[0][0] + "と" + a[46][0] + "の差は、年" + Math.round(d / 1000) / 10 + "万円",
      n: ["※独身・30歳・会社員・賞与なし・協会けんぽ加入の目安", "※2026年度の都道府県別の健康保険料率で計算"],
      caption: "【保存版】同じ年収400万円でも、住んでいる県で手取りが変わります。健康保険料の率が県ごとに違うためです。✅一番多いのは" + a[0][0] + " ✅一番少ないのは" + a[46][0] + "。あなたの県は何番目でしたか? #都道府県 #手取り #社会保険料 #年収 #お金の勉強" }; } },
  { id: "48_cut_700", f: () => cut(7000000, 1, ["年収700万円から", "全部引くといくら残る?"], "年収700万円から社会保険料と税金を順番に引いてみました。 #年収700万 #税金 #手取り #お金の話") },
  { id: "46_spouse_600", f: () => { const a = C({ income: 6e6 }), b = C({ income: 6e6, spouse: true }), d = b.tedori - a.tedori; return guess({
      h: ["年収600万円 配偶者控除で", "手取りはいくら増える?"], s: "東京都・30歳・会社員・子なし", ans: d, step: 28000, a: 1, fm: man,
      b: { t: "減る税金の内訳(年額)", p: [["所得税", a.incomeTax - b.incomeTax, man(a.incomeTax - b.incomeTax)], ["住民税", a.jumin - b.jumin, man(a.jumin - b.jumin)]] },
      n: ["※東京都・30歳・会社員・賞与なし・子なしの概算", "※配偶者の収入が控除の範囲内の場合の目安です"],
      caption: "配偶者控除があると手取りは年にいくら増えるでしょう?A・B・Cで予想してみてください。 #配偶者控除 #扶養 #手取り #お金の話" }); } },
  { id: "66_table_40s", f: () => { const m = [20, 25, 28, 30, 33, 35, 38, 40, 45, 50, 60]; return {
      fmt: "table", tag: "40歳からの変化", h: ["40歳になると", "手取りが減る表"], s: "介護保険料がかかり始めるため",
      cols: [["月給(額面)", 1.05], ["39歳まで", 1], ["40歳から", 1, 1], ["差", 0.85, 0]], rows: m.map((x) => { const p = M12(x).tedori / 12, q = M12(x, { age: 45 }).tedori / 12; return [x + "万円", yen1(p), yen1(q), "−" + Math.round(p - q).toLocaleString("ja-JP") + "円"]; }),
      hl: [3, 7], p: "月給40万円なら、毎月約" + (Math.round((M12(40).tedori - M12(40, { age: 45 }).tedori) / 12 / 100) * 100).toLocaleString("ja-JP") + "円減る", n: ["※独身・東京都・会社員・賞与なしの目安(年額を12で割った額)", NOTE[1]],
      caption: "【保存版】40歳になると、同じ月給でも手取りが減ります。介護保険料が引かれ始めるためです。月給別にいくら減るかを表にしました。40歳を過ぎた方、明細を見て気づきましたか? #40代 #介護保険 #手取り #給与明細 #お金の勉強" }; } },
  { id: "49_double", f: () => ({
      fmt: "bars", h: ["年収が2倍になっても", "手取りは2倍にならない"], s: "手取りが何倍になるか(" + BASE + ")", hi: 3, f: { suf: "倍", d: 2 },
      r: [[300, 600], [400, 800], [500, 1000], [1000, 2000]].map(([a, b]) => [a + "→" + b + "万", C({ income: b * 1e4 }).tedori / C({ income: a * 1e4 }).tedori]),
      n: NOTE, caption: "年収が2倍になると手取りは何倍になるか計算しました。 #年収 #手取り #税金 #お金の話" }) },
  { id: "47_tax_or_shakai", f: () => { const x = C({ income: 5e6 }), z = x.incomeTax + x.jumin; return {
      fmt: "guess", h: ["年収500万円で", "多く引かれるのはどっち?"], s: BASE, c: ["税金", "社会保険料"], a: x.shakai > z ? 1 : 0, b: parts(x), n: NOTE,
      caption: "年収500万円の給料から多く引かれるのは、税金と社会保険料のどちらでしょう? #社会保険料 #税金 #手取り #お金の話" }; } },
  { id: "50_cut_month23", f: () => cut(230000, 12, ["月給23万円", "手元に残るのは?"], "月給23万円の明細から何がいくら引かれるか、順番に引いてみました(住民税がかかる2年目以降の目安)。 #給与明細 #社会人 #手取り #お金の話") },
  // ---- 2026-12-28 月曜の見直し: 一番伸びた 21_raise_tedori(昇給で手取りはいくら増える・1,185回)に似たネタ ----
  { id: "67_table_raise", f: () => { const m = [250, 300, 350, 400, 450, 500, 550, 600, 650], up = (a) => C({ income: (a + 50) * 1e4 }).tedori - C({ income: a * 1e4 }).tedori; return {
      fmt: "table", tag: "昇給・転職の目安", h: ["年収が50万上がると", "手取りは?"], s: "年収別 増える額の早見表",
      cols: [["今の年収", 1], ["+50万円後", 1], ["手取りの増え方", 1.15, 1]], rows: m.map((x) => [x.toLocaleString("ja-JP") + "万円", (x + 50).toLocaleString("ja-JP") + "万円", "+" + yen1(up(x))]),
      hl: [3, 5], p: "年収500万円なら、増えるのは約" + yen1(up(500)), n: NOTE,
      caption: "【保存版】年収が50万円上がったら、手取りはいくら増えるかを年収別に表にしました。✅年収400万円なら+" + yen1(up(400)) + " ✅年収500万円なら+" + yen1(up(500)) + " ✅年収600万円なら+" + yen1(up(600)) + "。昇給や転職の前に見返してください。 #昇給 #転職 #年収 #手取り #お金の勉強" }; } },
  { id: "68_bars_month_raise", f: () => ({
      fmt: "bars", h: ["月給が1万円上がると", "手取りはいくら増える?"], s: BASE, hi: 4, f: { pre: "+", suf: "円" },
      r: [20, 25, 30, 40, 50].map((m) => ["月給" + m + "→" + (m + 1) + "万", Math.round((M12(m + 1).tedori - M12(m).tedori) / 12)]),
      n: NM, caption: "月給が1万円上がっても、手取りが1万円増えるわけではありません。月給別の増え方の目安です。 #昇給 #月給 #手取り #お金の話" }) },
  { id: "69_table_raise_month", f: () => { const m = [20, 22, 24, 26, 28, 30, 32, 35, 38, 40, 45], up = (a) => (M12(a + 3).tedori - M12(a).tedori) / 12; return {
      fmt: "table", tag: "昇給の目安", h: ["月給が3万上がると", "手取りは?"], s: "月給別 増える額の早見表",
      cols: [["今の月給", 1], ["+3万円後", 1], ["手取りの増え方", 1.15, 1]], rows: m.map((x) => [x + "万円", (x + 3) + "万円", "+" + Math.round(up(x)).toLocaleString("ja-JP") + "円"]),
      hl: [5, 9], p: "月給30万円なら、増えるのは月約" + Math.round(up(30)).toLocaleString("ja-JP") + "円", n: NM,
      caption: "【保存版】月給が3万円上がったら、手取りは毎月いくら増えるかを表にしました。✅月給26万円なら+" + Math.round(up(26)).toLocaleString("ja-JP") + "円 ✅月給30万円なら+" + Math.round(up(30)).toLocaleString("ja-JP") + "円 ✅月給40万円なら+" + Math.round(up(40)).toLocaleString("ja-JP") + "円。求人の月給を比べるときに使ってください。 #昇給 #月給 #転職 #手取り #お金の勉強" }; } },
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
// 次に使うネタのID(期限切れは飛ばす)。無ければ null
function nextId(date) {
  const d = done(), day = date || nextDate(), t = TOPICS.find((x) => !x.done && !d.includes(x.id) && x.f && !(x.until && x.until < day));
  return t ? t.id : null;
}
module.exports = { spec, TOPICS, nextId };
if (require.main === module) {
  const cmd = process.argv[2] || "next", d = done(), used = (t) => t.done || d.includes(t.id);
  if (cmd === "list") {
    for (const t of TOPICS) console.log((used(t) ? "[済] " : "[未] ") + t.id + (t.until ? " (" + t.until + "まで)" : ""));
  } else if (cmd === "spec") {
    console.log(JSON.stringify(spec(process.argv[3]))); // spec <ネタID>: そのネタの JSON を出す
  } else {
    // next [投稿日 YYYY-MM-DD]: 期限切れのネタは飛ばす
    const id = nextId(process.argv[3]); console.log(id ? JSON.stringify(spec(id)) : "NONE");
  }
}
