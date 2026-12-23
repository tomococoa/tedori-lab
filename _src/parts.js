// 全ページ共通の部品(build.js と pages/make.py の両方が使う)。@R@ はサイトのルートへの相対パス
const fs = require("fs"), path = require("path");
const read = f => { try { return fs.readFileSync(path.join(__dirname, f), "utf8"); } catch (e) { return ""; } };
const GROUPS = JSON.parse(read("tools.json"));
const FORM = "https://docs.google.com/forms/d/e/1FAIpQLScTSCg39Ai2xXr6sM6r1zaDw3CHf42eeFbyBElXp8p_K-x3yg/viewform";
const href = slug => `@R@${slug ? slug + "/" : ""}`;
const icon = n => `<svg class="ic" aria-hidden="true"><use href="@R@img/icons.svg#${n}"/></svg>`;
const card = (t, color) => `<a class="tool ${color}" href="${href(t.slug)}"><i>${icon(t.icon)}</i><span><small>${t.small}</small><b>${t.name}</b></span></a>`;

exports.style = read("style.css").trim();
exports.head = `<meta property="og:image" content="https://tedorilabo.com/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://tedorilabo.com/favicon.svg" type="image/svg+xml"><link rel="icon" href="https://tedorilabo.com/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="https://tedorilabo.com/apple-touch-icon.png">`;

// ヘッダー。data-s はビルドのときに、今のページなら aria-current に変わる
const logo = `<svg viewBox="0 0 96 96" aria-hidden="true"><rect width="96" height="96" rx="22" fill="#0f7b5f"/><path d="M28 24 48 50 68 24M48 50V76M32 54H64M32 65H64" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const NAV = [["", "年収から計算"], ["gesshu", "月収から"], ["gyakusan", "手取りから逆算"], ["furusato", "ふるさと納税"], ["fukugyo", "副業の税金"], ["iryohi", "医療費控除"]];
exports.header = `<header class="hd"><div class="wrap hd-in"><a class="brand" href="@R@">${logo}<b>手取り<span>ラボ</span></b></a>
<nav class="gnav" aria-label="主な計算ツール">${NAV.map(([s, n]) => `<a href="${href(s)}" data-s="${s}">${n}</a>`).join("")}<a class="all" href="@R@#tools">すべてのツール</a></nav></div></header>
<div class="pr"><div class="wrap">※当サイトはアフィリエイト広告(PR)を利用しています。計算結果は広告の有無に関係なく同じロジックで表示します。</div></div>`;

exports.tools = GROUPS.map(g => `<h3 class="tg">${g.group}</h3>\n<div class="tools">\n${g.items.filter(t => t.slug).map(t => card(t, g.color)).join("\n")}\n</div>`).join("\n");
exports.toolsAll = GROUPS.map(g => `<h3 class="tg">${g.group}</h3>\n<div class="tools">\n${g.items.map(t => card(t, g.color)).join("\n")}\n</div>`).join("\n");
// slug → カードのHTML・アイコン・グループ名(make.py の「あわせて読みたい」とページ上部で使う)
exports.cards = {}; exports.icons = {}; exports.groups = {};
for (const g of GROUPS) for (const t of g.items) { exports.cards[t.slug] = card(t, g.color); exports.icons[t.slug] = icon(t.icon); exports.groups[t.slug] = g.group; }

exports.footer = `<footer><div class="wrap"><div class="ft"><div><a class="brand" href="@R@">${logo}<b>手取り<span>ラボ</span></b></a>
<p>給料・年金・副業などの「手元に残る金額」を、自分の条件で計算できる無料ツールです。</p>
<p><a href="@R@about/">運営者情報・計算の方針</a><br><a href="@R@privacy/">プライバシーポリシー</a><br><a href="${FORM}" target="_blank" rel="noopener">お問い合わせ</a></p></div>
${GROUPS.map(g => `<div><h4>${g.group}</h4><ul>${g.items.map(t => `<li><a href="${href(t.slug)}">${t.name}</a></li>`).join("")}</ul></div>`).join("\n")}</div>
<div class="cp"><p>アクセス解析にGoogleアナリティクス(Cookie使用・個人を特定しない)を利用しています。入力した金額は送信しません。</p>
<p>姉妹サイト:<a href="https://sumahodailab.com/">スマホ代ラボ(スマホ料金の比較・診断)</a> / <a href="https://gimukalab.com/">義務化対応ラボ(カスハラ対策義務化の書類作成)</a></p>
<p>© 2026 手取りラボ</p></div></div></footer>`;

// ---- 広告(PR)の箱 ----
// 広告コードは furusato_ads.html / kakutei_ads.html に、ASPで取得したものを1行に1本、そのまま置く(文言・リンク・1px画像は変えない)。
// 見た目は外側の .ad-btn のCSSだけで付ける。画像は自作(広告主の素材ではない)なのでリンクにしない。
const codes = f => read(f).split("\n").map(s => s.trim()).filter(s => s.startsWith("<a "));
const box = ({ codes, pos, id, img, days, head, list, cap, note, slim }) => !codes.length ? "" :
`<aside class="ad${slim ? " slim" : ""}"${id ? ` id="${id}"` : ""} data-ad="${pos}" aria-label="広告"><span class="ad-pr">広告・PR</span>${days || ""}
${slim ? "" : `<img class="ad-img" src="@R@img/${img}.svg" width="280" height="230" alt="" loading="lazy">`}<div>${head}
${list ? `<ul>${list.map(x => `<li${x.attr || ""}>${x.t || x}</li>`).join("")}</ul>` : ""}
<p class="ad-cap">${cap}</p>
${codes.map(c => `<div class="ad-btn">${c}</div>`).join("\n")}
${note ? `<p class="ad-note">${note}</p>` : ""}</div></aside>`;

const FU = codes("furusato_ads.html"), KA = codes("kakutei_ads.html");
const days = `<span class="ad-days" data-days="2026-12-31" data-until="2027-01-01">12/31まで</span>`;
exports.adFurusato = box({ codes: FU, pos: "furusato_result", id: "ad1", img: "furusato", days,
  head: `<p class="ad-h" id="adlim">上限の目安がわかったら、寄付先をさがす</p>`,
  list: [{ t: "2026年分になるのは、12月31日までに支払いが終わった寄付です。", attr: ` data-until="2027-01-01"` },
    { t: "これからの寄付は2027年分です。上限は2027年の年収で決まります。", attr: ` data-from="2027-01-01" hidden` },
    "会社員で寄付先が5自治体以内なら、確定申告のいらない「ワンストップ特例」を使えます。"],
  cap: "寄付先をさがす(ふるさと本舗のサイトへ)",
  note: "寄付額は上限より少し低めにすると安心です。返礼品の内容や発送時期は、寄付の前にリンク先で確かめてください。" });
exports.adFurusatoSlim = box({ codes: FU, pos: "furusato_table", slim: true, days,
  head: `<p class="ad-h">上限の範囲で、寄付先をさがす</p>`, cap: "ふるさと本舗のサイトへ" });

const yayoi = [
  "銀行の明細やカードの利用を自動で取り込み、帳簿をつけられます。",
  "確定申告書の作成とe-Taxでの提出に対応しています(マイナンバーカードとスマホが必要)。",
  { t: "初年度0円のキャンペーン中です(2027年3月15日の申込分まで)。", attr: ` data-until="2027-03-16"` }];
const yayoiNote = `青色申告ができるのは、事業所得などがあり、税務署に届け出た人です。<span data-until="2027-03-16">初年度0円は、自動更新の支払方法の登録が条件です。2年目からはセルフプランで年11,800円(税抜)かかります。</span>料金と条件は2026年12月24日に公式サイトで確認しました。申し込む前に最新の内容を確かめてください。`;
const cap = "帳簿と申告書を作る(弥生のサイトへ)";
exports.adFukugyo = box({ codes: KA, pos: "fukugyo_result", id: "ad1", img: "kakutei", head: `<p class="ad-h" id="adlim">副業の確定申告は、会計ソフトで準備できます</p>`, list: yayoi, cap, note: yayoiNote });
exports.adIryohi = box({ codes: KA, pos: "iryohi_result", id: "ad1", img: "kakutei", head: `<p class="ad-h">副業や個人事業の所得もある人は、帳簿と申告書をソフトで作れます</p>`, list: yayoi, cap,
  note: "会社員で医療費控除だけを申告するなら、国税庁の「確定申告書等作成コーナー」(無料)で足ります。" + yayoiNote });
exports.adKakuteiSlim = box({ codes: KA, pos: "kakutei_text", slim: true, head: `<p class="ad-h">副業・個人事業の帳簿と申告書を、まとめて作る</p>`, cap: "弥生のサイトへ" });

// ---- サイト内の案内(広告ではない。年が明けたら自動で医療費控除に替わる) ----
const promo = (slug, img, small, b, t, attr) => `<a class="promo" href="${href(slug)}" data-promo="${slug}"${attr || ""}><img src="@R@img/${img}.svg" width="280" height="230" alt="" loading="lazy"><span><small>${small}</small><b>${b}</b><span>${t}</span></span></a>`;
exports.promo = promo("furusato", "furusato", "2026年分は12月31日まで", "ふるさと納税の上限額を計算する", "年収と家族構成から、自己負担2,000円で済む寄付額の目安がわかります。", ` data-until="2027-01-01"`)
  + promo("iryohi", "kakutei", "2026年分の還付申告は1月から", "医療費控除で戻る額を計算する", "1年間の医療費を入れると、戻る税金の目安がわかります。", ` data-from="2027-01-01" hidden`);
exports.promoFukugyo = promo("fukugyo", "kakutei", "確定申告は2月16日から3月15日", "副業の税金を計算する", "増える税金と、確定申告が必要かどうかがわかります。");

exports.promoIryohi = promo("iryohi", "kakutei", "還付申告は1月から", "医療費控除で戻る額を計算する", "1年間の医療費を入れると、戻る税金の目安がわかります。").replace(/<img[^>]*>/, `<div class="pi">${icon("medical")}</div>`);

// ---- スマホの画面下に出す結果バー。リンク先は広告そのものではなく、ページ内のPRの箱(#ad1) ----
const sbar = (label, src, btn) => `<div class="sbar" id="sbar" data-src="${src}" aria-hidden="true"><span><small>${label}</small><b></b></span><a href="#ad1" tabindex="-1">${btn}</a></div>`;
exports.sbarTop = FU.length ? sbar("ふるさと納税の上限目安", "furusato", "寄付先をさがす(PR)") : "";
exports.sbarFurusato = FU.length ? sbar("控除上限額の目安", "res", "寄付先をさがす(PR)") : "";
exports.sbarFukugyo = KA.length ? sbar("副業で増える税金", "res", "申告の準備をする(PR)") : "";

// data-from / data-until: その日(日本時間)になったら表示・非表示を切り替える。data-days: 締切日までの残り日数を出す。
// 計測: 広告クリック(ad_pos=置き場所)・サイト内の案内のクリック・計算ツールの利用(入力値は送らない)
exports.tail = `<script>
(function(){const d=new Date().toLocaleDateString("sv",{timeZone:"Asia/Tokyo"}),all=s=>document.querySelectorAll(s);
all("[data-from],[data-until]").forEach(e=>{const f=e.dataset.from,u=e.dataset.until;e.hidden=!!((f&&d<f)||(u&&d>=u))});
all("[data-days]").forEach(e=>{const n=Math.round((Date.parse(e.dataset.days)-Date.parse(d))/864e5),t=e.dataset.days.slice(5).split("-").map(Number).join("/");if(n>=0&&n<=60)e.textContent=n?t+"まで あと"+n+"日":"今日("+t+")まで"});
const cur=document.querySelector(".gnav [aria-current]");if(cur)cur.parentNode.scrollLeft=cur.offsetLeft-cur.parentNode.offsetLeft-40;
const ev=(n,p)=>{if(typeof gtag==="function")gtag("event",n,p||{})},near=(e,s)=>e.target.closest&&e.target.closest(s);
document.addEventListener("click",e=>{const a=near(e,'a[rel~="sponsored"]');if(a){const b=a.closest("[data-ad]");ev("ad_click",{ad_name:a.textContent.trim().slice(0,60),ad_pos:b?b.dataset.ad:"other"})}
const p=near(e,"[data-promo]");if(p)ev("promo_click",{promo:p.dataset.promo});if(near(e,".sbar a"))ev("promo_click",{promo:"sbar"})});
let used=false;document.addEventListener("input",()=>{if(!used){used=true;ev("calc_use")}});
const bar=document.getElementById("sbar");if(bar&&"IntersectionObserver" in window){const src=document.getElementById(bar.dataset.src),out=bar.querySelector("b"),link=bar.querySelector("a"),seen=new Set();
const show=()=>{const on=src.getBoundingClientRect().bottom<0&&!seen.size&&/\\d/.test(src.textContent);out.textContent=src.textContent;bar.classList.toggle("on",on);bar.setAttribute("aria-hidden",!on);link.tabIndex=on?0:-1};
const io=new IntersectionObserver(x=>{x.forEach(e=>e.isIntersecting?seen.add(e.target):seen.delete(e.target));show()});all(".ad,.calc,footer").forEach(e=>io.observe(e))}})();
</script>`;
