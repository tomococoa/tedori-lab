import re,os,subprocess,json
src=open("../index.html",encoding="utf-8").read()
style=src.split("<style>")[1].split("</style>")[0]
def page(slug,title,desc,h1,sub,lead,body,script,faq):
    faqh="".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faq)
    html=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}|手取りラボ</title><meta name="description" content="{desc}">
<link rel="canonical" href="https://tomococoa.github.io/tedori-lab/{slug}/"><style>{style}</style></head><body>
<header><div class="wrap"><div class="brand"><a href="../" style="color:inherit;text-decoration:none">💴 手取り<span>ラボ</span></a></div>
<div class="pr">※当サイトはアフィリエイト広告(PR)を利用しています。計算結果は広告の有無に関係なく同じロジックで表示します。</div></div></header>
<main class="wrap"><h1>{h1}<br><small style="font-size:15px;color:var(--sub)">{sub}</small></h1><p class="lead">{lead}</p>
{body}
<h2>よくある質問</h2>{faqh}
<details><summary>入力内容は送信される?</summary><p>送信されません。計算はすべてお使いのブラウザの中で行います。</p></details>
<p><a href="../">← 手取り計算(トップ)へ</a></p>
<footer><p>計算の根拠や注意事項は<a href="../">トップページ</a>をご覧ください。本ツールは概算であり、税務上の助言ではありません。</p><p>© 2026 手取りラボ</p></footer>
</main><script src="../calc.js"></script><script>
(function(){{const $=id=>document.getElementById(id),yen=v=>Math.round(v).toLocaleString("ja-JP")+"円",man=v=>(v/10000).toFixed(1).replace(/\\.0$/,"")+"万円";
const sel=$("pref");if(sel)Object.keys(TedoriCalc.KENPO).forEach(p=>{{const o=document.createElement("option");o.textContent=p;if(p==="東京都")o.selected=true;sel.appendChild(o)}});
{script}
document.querySelectorAll("input,select").forEach(e=>e.addEventListener("input",run));run();}})();
</script></body></html>'''
    os.makedirs(f"../{slug}",exist_ok=True);open(f"../{slug}/index.html","w",encoding="utf-8").write(html)

common_in='''<div class="row"><div><label for="age">年齢</label><input id="age" type="number" inputmode="numeric" value="30"></div>
<div><label for="pref">勤務地</label><select id="pref"></select></div></div>'''

# 1. ふるさと納税上限
page("furusato","ふるさと納税の上限額シミュレーター 2026年分|家族構成別の早見表つき",
 "年収と家族構成を入れるだけで、2026年分(令和8年分)のふるさと納税の控除上限額の目安がわかる無料シミュレーター。独身・夫婦・子どもありの年収別早見表つき。",
 "ふるさと納税の上限額シミュレーター","2026年分・家族構成別にすぐわかる",
 "2026年の税制改正と最新の社会保険料率で、自己負担2,000円で済む寄付額の目安を計算します。2026年分の寄付は12月31日までです。",
 '''<section class="card"><label for="inc">額面の年収</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="500"><b>万円</b></div>'''+common_in+'''
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している</label>
<div class="row"><div><label for="dp">扶養する家族(16歳以上)</label><select id="dp"><option>0</option><option>1</option><option>2</option></select></div>
<div><label for="sd">うち19〜22歳</label><select id="sd"><option>0</option><option>1</option><option>2</option></select></div></div></section>
<section class="card furu" aria-live="polite"><div class="big"><small>控除上限額の目安</small><strong id="res">-</strong><div class="m">住民税の所得割 <b id="sw">-</b>/所得税率 <b id="mr">-</b></div></div>
<p class="note">住宅ローン控除・医療費控除・iDeCoなどがある方は上限が下がります。1〜2割ほど余裕をもって寄付するのがおすすめです。15歳以下の子は扶養控除の対象外のため、上限には影響しません。</p>'''+open('furusato_ads.html',encoding='utf-8').read()+'''</section>
<h2>年収別・家族構成別の上限早見表(東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>独身・共働き</th><th>夫婦(配偶者扶養)</th><th>夫婦+高校生</th><th>夫婦+大学生</th></tr></thead><tbody id="tbl"></tbody></table></div>''',
 '''const c=o=>TedoriCalc.calc(Object.assign({age:+$("age").value,pref:sel.value},o));
function run(){const sd=Math.min(+$("sd").value,+$("dp").value),r=c({income:(+$("inc").value||0)*1e4,spouse:$("sp").checked,deps:+$("dp").value-sd,specialDeps:sd});
$("res").textContent=r.furusato?"約"+r.furusato.toLocaleString("ja-JP")+"円":"ほぼメリットなし";$("sw").textContent=yen(r.shotokuwari);$("mr").textContent=(r.marginal*100)+"%";}
let h="";for(let y=300;y<=1500;y+=(y<1000?100:250)){const g=o=>{const r=TedoriCalc.calc(Object.assign({income:y*1e4,age:30,pref:"東京都"},o));return r.furusato?r.furusato.toLocaleString("ja-JP")+"円":"-"};
h+=`<tr><td>${y}万円</td><td>${g({})}</td><td>${g({spouse:true})}</td><td>${g({spouse:true,deps:1})}</td><td>${g({spouse:true,specialDeps:1})}</td></tr>`}$("tbl").innerHTML=h;''',
 [("上限を超えて寄付するとどうなる?","上限を超えた分は控除されず、純粋な自己負担になります。損をするわけではありませんが、節税にはなりません。"),
  ("会社員でも確定申告は必要?","寄付先が5自治体以内で、ほかに確定申告の必要がなければ「ワンストップ特例」を使えば確定申告は不要です。")])

# 2. 2026年の減税額
page("genzei-2026","2026年の減税でいくら手取りが増える?年収別に2025年と比較",
 "2026年(令和8年)の基礎控除104万円・給与所得控除最低74万円への引き上げで、所得税と住民税がいくら減るかを年収から計算。2025年分と比べた手取りの増加額がわかります。",
 "2026年の減税で手取りはいくら増える?","2025年と比べた減税額を年収から計算",
 "令和8年度の税制改正で所得税の基礎控除と給与所得控除が引き上げられました。同じ年収・同じ社会保険料で、2025年分と2026年分の税金を比べます。",
 '''<section class="card"><label for="inc">額面の年収</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="500"><b>万円</b></div>'''+common_in+'''</section>
<section class="card" aria-live="polite"><div class="big"><small>2025年分と比べた減税額(年間)</small><strong id="res">-</strong><div class="m">月あたり <b id="rm">-</b></div></div>
<div class="grid"><div class="kv"><small>所得税 2025年分</small><b id="i5">-</b></div><div class="kv"><small>所得税 2026年分</small><b id="i6">-</b></div>
<div class="kv"><small>住民税(2025年の所得分)</small><b id="j5">-</b></div><div class="kv"><small>住民税(2026年の所得分)</small><b id="j6">-</b></div></div>
<p class="note">所得税の減税分は、会社員なら主に2026年12月の年末調整で戻ってきます。住民税は年収220万円以下の方のみ、2027年6月以降の天引きから下がります。</p></section>
<h2>年収別の減税額(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>所得税の減少</th><th>住民税の減少</th><th>合計</th></tr></thead><tbody id="tbl"></tbody></table></div>''',
 '''function d(y,age,p){const a=TedoriCalc.calc({income:y*1e4,age,pref:p,year:2025}),b=TedoriCalc.calc({income:y*1e4,age,pref:p});return {a,b,i:a.incomeTax-b.incomeTax,j:a.jumin-b.jumin}}
function run(){const r=d(+$("inc").value||0,+$("age").value,sel.value),t=r.i+r.j;$("res").textContent=yen(t);$("rm").textContent=yen(t/12);
$("i5").textContent=yen(r.a.incomeTax);$("i6").textContent=yen(r.b.incomeTax);$("j5").textContent=yen(r.a.jumin);$("j6").textContent=yen(r.b.jumin);}
let h="";[150,180,200,250,300,400,500,600,700,800,1000].forEach(y=>{const r=d(y,30,"東京都");h+=`<tr><td>${y}万円</td><td>${yen(r.i)}</td><td>${yen(r.j)}</td><td>${yen(r.i+r.j)}</td></tr>`});$("tbl").innerHTML=h;''',
 [("年収が高いと減税されない?","合計所得が655万円を超える方は、基礎控除の上乗せが小さいか、ありません。ただし基礎控除の本則部分(58万円→62万円)の引き上げは、合計所得2,350万円以下の方が対象です。"),
  ("減税分はいつ戻る?","会社員は2026年12月(または翌年1月)の給与で、年末調整の還付として受け取るのが一般的です。")])

# 3. 月収から手取り
page("gesshu","月収から手取りを計算 2026年版|額面の給料から毎月の手取りがすぐわかる",
 "額面の月収(月給)を入れるだけで、2026年の社会保険料率と税制で毎月の手取り額がわかる無料ツール。健康保険・厚生年金・雇用保険・所得税・住民税の内訳つき。",
 "月収から手取りを計算","額面の月給から、毎月の手取りがすぐわかる",
 "額面の月給とボーナスを入れると、2026年の料率で毎月の手取りと天引きの内訳を計算します。住民税は1年を平均した金額です。",
 '''<section class="card"><div class="row"><div><label for="m">額面の月給</label><div class="inc"><input id="m" type="number" inputmode="numeric" value="30"><b>万円</b></div></div>
<div><label for="bn">ボーナス(年間合計)</label><div class="inc"><input id="bn" type="number" inputmode="numeric" value="0"><b>万円</b></div></div></div>'''+common_in+'''</section>
<section class="card" aria-live="polite"><div class="big"><small>毎月の手取り(ボーナス除く目安)</small><strong id="res">-</strong><div class="m">年間の手取り <b id="ty">-</b></div></div>
<div class="grid"><div class="kv"><small>健康保険(月)</small><b id="h">-</b></div><div class="kv"><small>厚生年金(月)</small><b id="p">-</b></div>
<div class="kv"><small>雇用保険(月)</small><b id="k">-</b></div><div class="kv"><small>所得税(月)</small><b id="it">-</b></div><div class="kv"><small>住民税(月・平均)</small><b id="jm">-</b></div><div class="kv"><small>年収(額面)</small><b id="yr">-</b></div></div>
<p class="note">ボーナスがある場合は、年収全体で計算した天引きを月給とボーナスの割合で按分した概算です。</p></section>
<h2>月給別の手取り早見表(ボーナスなし・東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給(額面)</th><th>手取り(月)</th><th>手取り率</th></tr></thead><tbody id="tbl"></tbody></table></div>''',
 '''function run(){const m=(+$("m").value||0)*1e4,b=(+$("bn").value||0)*1e4,y=m*12+b,r=TedoriCalc.calc({income:y,age:+$("age").value,pref:sel.value}),sh=y?m*12/y:1;
const f=v=>yen(v*sh/12);$("res").textContent=yen((y-r.shakai-r.incomeTax-r.jumin)*sh/12);$("ty").textContent=man(r.tedori);
$("h").textContent=f(r.health);$("p").textContent=f(r.pension);$("k").textContent=f(r.koyo);$("it").textContent=f(r.incomeTax);$("jm").textContent=f(r.jumin);$("yr").textContent=man(y);}
let h="";for(let m=15;m<=80;m+=(m<50?5:10)){const r=TedoriCalc.calc({income:m*12e4,age:30,pref:"東京都"});h+=`<tr><td>${m}万円</td><td>${yen(r.monthly)}</td><td>${(r.tedori/r.income*100).toFixed(1)}%</td></tr>`}$("tbl").innerHTML=h;''',
 [("新卒1年目は住民税がかからない?","住民税は前年の所得にかかるため、新卒1年目は原則かかりません。その分、このツールの結果より手取りが多くなります。"),
  ("手取りは額面の何割?","年収300万〜600万円の会社員なら、おおよそ額面の77〜81%が手取りになります(2026年・協会けんぽ加入の場合)。")])
