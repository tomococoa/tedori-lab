// 全ページ共通の部品(build.js と pages/make.py の両方が使う)。@R@ はサイトのルートへの相対パス
exports.head = `<meta property="og:image" content="https://tedorilabo.com/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://tedorilabo.com/favicon.svg" type="image/svg+xml"><link rel="icon" href="https://tedorilabo.com/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="https://tedorilabo.com/apple-touch-icon.png">`;
exports.foot = `<p><a href="@R@about/">運営者情報・計算の方針</a> / <a href="@R@privacy/">プライバシーポリシー</a> / <a href="https://docs.google.com/forms/d/e/1FAIpQLScTSCg39Ai2xXr6sM6r1zaDw3CHf42eeFbyBElXp8p_K-x3yg/viewform" target="_blank" rel="noopener">お問い合わせ</a></p>
<p>アクセス解析にGoogleアナリティクス(Cookie使用・個人を特定しない)を利用しています。入力した金額は送信しません。</p>
<p>姉妹サイト:<a href="https://sumahodailab.com/">スマホ代ラボ(スマホ料金の比較・診断)</a> / <a href="https://gimukalab.com/">義務化対応ラボ(カスハラ対策義務化の書類作成)</a></p>
<p>© 2026 手取りラボ</p>`;
// data-from / data-until: その日(日本時間)になったら表示・非表示を切り替える。計測: 広告クリックと計算ツールの利用(入力値は送らない)
exports.tail = `<script>
(function(){const d=new Date().toLocaleDateString("sv",{timeZone:"Asia/Tokyo"});
document.querySelectorAll("[data-from],[data-until]").forEach(e=>{const f=e.dataset.from,u=e.dataset.until;e.hidden=!!((f&&d<f)||(u&&d>=u))});
const ev=(n,p)=>{if(typeof gtag==="function")gtag("event",n,p||{})};
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest('a[rel~="sponsored"]');if(a)ev("ad_click",{ad_name:a.textContent.trim().slice(0,60)})});
let used=false;document.addEventListener("input",()=>{if(!used){used=true;ev("calc_use")}});})();
</script>`;
