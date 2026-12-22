import re,os,subprocess,json
src=open("../index.html",encoding="utf-8").read()
style=src.split("<style>")[1].split("</style>")[0]
# 「あわせて読みたい」(関連ツール)。新しいページを作ったら TOOLS と RELATED に1行ずつ足す。
TOOLS={
 "":("年収を入れるだけ","年収から手取り計算"),
 "furusato":("家族構成別","ふるさと納税の上限"),
 "genzei-2026":("2025年と比較","2026年の減税額"),
 "nenshu-up":("転職・昇給前に","年収アップ時の手取り"),
 "gesshu":("毎月の給料から","月収から手取り計算"),
 "shitsugyo":("退職・転職のときに","失業保険の金額"),
 "nisa":("積立額と利回りから","新NISAシミュレーター"),
 "nenshu-kabe":("パート・扶養の人に","年収の壁と手取り"),
 "taishokukin":("勤続年数から","退職金の手取り"),
 "fukugyo":("20万円ルールも確認","副業の税金"),
 "iryohi":("確定申告で戻るお金","医療費控除の還付額"),
 "nenkin":("65歳からの","年金の手取り"),
 "jutaku-loan":("2026年入居の","住宅ローン控除の控除額"),
 "nenshu-400":("内訳・家族別・地域別","年収400万の手取り"),
 "nenshu-500":("内訳・家族別・地域別","年収500万の手取り"),
}
RELATED={
 "furusato":["genzei-2026","jutaku-loan","iryohi",""],
 "genzei-2026":["furusato","nenshu-kabe","gesshu",""],
 "nenshu-up":["gesshu","furusato","fukugyo","shitsugyo"],
 "gesshu":["","nenshu-up","nenshu-kabe","genzei-2026"],
 "shitsugyo":["taishokukin","nenshu-up","fukugyo"],
 "nisa":["furusato","fukugyo","taishokukin"],
 "nenshu-kabe":["gesshu","fukugyo","genzei-2026","furusato"],
 "taishokukin":["shitsugyo","nisa","nenkin","nenshu-up"],
 "fukugyo":["furusato","iryohi","nenshu-kabe","nenshu-up"],
 "iryohi":["furusato","fukugyo","","gesshu"],
 "nenkin":["taishokukin","iryohi","nisa",""],
 "jutaku-loan":["furusato","iryohi","","gesshu"],
 "nenshu-400":["nenshu-500","gesshu","furusato","nenshu-up"],
 "nenshu-500":["nenshu-400","furusato","nenshu-up","genzei-2026"],
}
def related(slug):
    rel=RELATED.get(slug) or [x for x in ["","furusato","fukugyo","nenshu-up"] if x!=slug][:3]
    items="".join(f'<a class="kv" href="../{x+"/" if x else ""}" style="text-decoration:none;color:inherit"><small>{TOOLS[x][0]}</small><b>{TOOLS[x][1]}</b></a>' for x in rel)
    return f'<!--RELATED--><h2>あわせて読みたい</h2>\n<div class="grid">{items}</div><!--/RELATED-->'
def page(slug,title,desc,h1,sub,lead,body,script,faq):
    faqh="".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faq)
    url=f"https://tomococoa.github.io/tedori-lab/{slug}/"
    strip=lambda t:re.sub(r"<[^>]+>","",t)
    ld=[{"@context":"https://schema.org","@type":"WebApplication","name":f"{title}|手取りラボ","url":url,"description":desc,"applicationCategory":"FinanceApplication","operatingSystem":"All","inLanguage":"ja","offers":{"@type":"Offer","price":"0","priceCurrency":"JPY"},"isPartOf":{"@type":"WebSite","name":"手取りラボ","url":"https://tomococoa.github.io/tedori-lab/"}}]
    if faq: ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in faq]})
    ldh="".join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace("</","<\\/")+'</script>' for x in ld)
    ogh=f'<meta property="og:title" content="{title}|手取りラボ"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="手取りラボ"><meta property="og:locale" content="ja_JP"><meta name="twitter:card" content="summary">'
    html=f'''<!DOCTYPE html>
<html lang="ja"><head><script async src="https://www.googletagmanager.com/gtag/js?id=G-VL9S5NE377"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-VL9S5NE377');</script><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}|手取りラボ</title><meta name="description" content="{desc}">
<link rel="canonical" href="https://tomococoa.github.io/tedori-lab/{slug}/">{ogh}{ldh}<style>{style}</style></head><body>
<header><div class="wrap"><div class="brand"><a href="../" style="color:inherit;text-decoration:none">💴 手取り<span>ラボ</span></a></div>
<div class="pr">※当サイトはアフィリエイト広告(PR)を利用しています。計算結果は広告の有無に関係なく同じロジックで表示します。</div></div></header>
<main class="wrap"><h1>{h1}<br><small style="font-size:15px;color:var(--sub)">{sub}</small></h1><p class="lead">{lead}</p>
{body}
<h2>よくある質問</h2>{faqh}
<details><summary>入力内容は送信される?</summary><p>送信されません。計算はすべてお使いのブラウザの中で行います。</p></details>
{related(slug)}
<p><a href="../">← 手取り計算(トップ)へ</a></p>
<footer><p>計算の根拠や注意事項は<a href="../">トップページ</a>をご覧ください。本ツールは概算であり、税務上の助言ではありません。</p><p>アクセス解析にGoogleアナリティクス(Cookie使用)を利用しています。</p><p>姉妹サイト:<a href="https://tomococoa.github.io/sumahodai-lab/">スマホ代ラボ(スマホ料金の比較・診断)</a> / <a href="https://tomococoa.github.io/gimuka-lab/">義務化対応ラボ(カスハラ対策義務化の書類作成)</a></p><p>© 2026 手取りラボ</p></footer>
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

# 4. 失業保険(基本手当)
page("shitsugyo","失業保険(基本手当)はいくらもらえる?2026年8月改定の日額で計算",
 "離職前の月給・年齢・雇用保険の加入期間・退職理由を入れるだけで、失業保険(雇用保険の基本手当)の日額・給付日数・総額の目安がわかる無料ツール。2026年8月1日からの上限額・下限額に対応。",
 "失業保険(基本手当)の計算","2026年8月1日からの上限額・下限額に対応",
 "退職前6か月の月給から「賃金日額」を出し、厚生労働省が定める給付率で基本手当日額を計算します。自己都合か会社都合かで、もらえる日数と開始時期が変わります。",
 '''<section class="card"><label for="m">退職前6か月の平均月給(額面・残業代込み、賞与は除く)</label><div class="inc"><input id="m" type="number" inputmode="decimal" value="30"><b>万円</b></div>
<div class="row"><div><label for="age">退職時の年齢</label><input id="age" type="number" inputmode="numeric" value="35"></div>
<div><label for="yr">雇用保険に入っていた期間</label><select id="yr"><option value="0">1年未満</option><option value="1" selected>1年以上5年未満</option><option value="2">5年以上10年未満</option><option value="3">10年以上20年未満</option><option value="4">20年以上</option></select></div></div>
<label for="rs">退職の理由</label><select id="rs"><option value="0">自己都合(転職・正当な理由のない退職など)</option><option value="1">会社都合(倒産・解雇など=特定受給資格者)</option></select></section>
<section class="card" aria-live="polite"><div class="big"><small>基本手当日額(1日あたり)</small><strong id="res">-</strong><div class="m">給付日数 <b id="dd">-</b>/総額の目安 <b id="tot">-</b></div></div>
<div class="grid"><div class="kv"><small>賃金日額</small><b id="wd">-</b></div><div class="kv"><small>給付率</small><b id="rt">-</b></div>
<div class="kv"><small>4週(28日)分の支給額</small><b id="m28">-</b></div><div class="kv"><small>月給に対する割合</small><b id="pc">-</b></div>
<div class="kv"><small>受給開始までの期間</small><b id="st">-</b></div><div class="kv"><small>日額の上限(この年齢)</small><b id="cap">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>月給別・年齢別の基本手当日額(2026年8月1日以降)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給(額面)</th><th>29歳以下</th><th>30〜44歳</th><th>45〜59歳</th><th>60〜64歳</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">月給×6か月÷180で賃金日額を出した場合の目安です。</p>
<h2>給付日数の早見表</h2><div style="overflow-x:auto"><table><thead><tr><th>会社都合の場合</th><th>1年未満</th><th>1〜5年</th><th>5〜10年</th><th>10〜20年</th><th>20年以上</th></tr></thead><tbody>
<tr><td>29歳以下</td><td>90日</td><td>90日</td><td>120日</td><td>180日</td><td>-</td></tr><tr><td>30〜34歳</td><td>90日</td><td>120日</td><td>180日</td><td>210日</td><td>240日</td></tr>
<tr><td>35〜44歳</td><td>90日</td><td>150日</td><td>180日</td><td>240日</td><td>270日</td></tr><tr><td>45〜59歳</td><td>90日</td><td>180日</td><td>240日</td><td>270日</td><td>330日</td></tr>
<tr><td>60〜64歳</td><td>90日</td><td>150日</td><td>180日</td><td>210日</td><td>240日</td></tr>
<tr><td><b>自己都合など</b>(全年齢)</td><td>-</td><td>90日</td><td>90日</td><td>120日</td><td>150日</td></tr></tbody></table></div>
<p class="note">障害のある方など「就職困難者」は日数が異なります(150〜360日)。自己都合で加入期間1年未満の場合、原則として受給資格がありません(病気・家族の介護などやむを得ない理由の「特定理由離職者」は、離職前1年間に6か月以上の加入で受給できる場合があります)。</p>
<h2>計算の根拠</h2>
<p class="note">・基本手当日額の上限額(29歳以下7,450円/30〜44歳8,270円/45〜59歳9,110円/60〜64歳7,830円)・下限額2,562円、給付率の計算式(賃金日額5,480円未満は80%、5,480〜13,490円(60〜64歳は12,120円)で逓減、それを超えると50%(60〜64歳は45%))は、厚生労働省「雇用保険の基本手当日額の変更」(令和8年8月1日から)によります。<br>
・賃金日額は「離職した日の直前の6か月に毎月きまって支払われた賃金(賞与等は除く)の合計を180で割った金額」(ハローワークインターネットサービス「基本手当について」)。<br>
・所定給付日数はハローワークインターネットサービス「基本手当の所定給付日数」、待期7日と自己都合の給付制限(令和7年4月1日以降の離職は原則1か月、5年間で3回以上の自己都合離職は3か月)は同「よくあるご質問(雇用保険について)」と厚生労働省資料によります。<br>
・実際の支給額はハローワークが離職票をもとに決定します。65歳以上の方は「高年齢求職者給付金」(一時金)となり、このツールの対象外です。</p>''',
 '''const LIM=[[30,14900,7450],[45,16540,8270],[60,18220,9110],[65,17400,7830]];
const DAYS={0:[[30,90,90,120,180,180],[35,90,120,180,210,240],[45,90,150,180,240,270],[60,90,180,240,270,330],[65,90,150,180,210,240]]};
function lim(a){for(const l of LIM)if(a<l[0])return l;return null}
function daily(w,a){const L=lim(a);if(!L)return null;w=Math.min(Math.max(Math.floor(w),3203),L[1]);let y;
 if(w<5480)y=.8*w;else if(a<60){y=w<=13490?.8*w-.3*((w-5480)/(13490-5480))*w:.5*w}else{y=w<=12120?Math.min(.8*w-.35*((w-5480)/(12120-5480))*w,.05*w+12120*.4):.45*w}
 return {w,y:Math.min(Math.floor(y),L[2]),cap:L[2]}}
function days(a,yr,rs){if(rs==1){for(const r of DAYS[0])if(a<r[0])return r[yr+1];return 0}return [0,90,90,120,150][yr]}
function run(){const m=(+$("m").value||0)*1e4,a=+$("age").value||0,yr=+$("yr").value,rs=+$("rs").value,r=daily(m*6/180,a);
 if(!r||a<15){["res","dd","tot","wd","rt","m28","pc","st","cap"].forEach(k=>$(k).textContent="-");$("msg").textContent="65歳以上の方は基本手当ではなく高年齢求職者給付金(一時金)の対象です。";return}
 const d=days(a,yr,rs);$("res").textContent=yen(r.y);$("wd").textContent=yen(r.w);$("rt").textContent=(r.y/r.w*100).toFixed(0)+"%";$("cap").textContent=yen(r.cap);
 $("m28").textContent=yen(r.y*28);$("pc").textContent=m?(r.y*28/m*100).toFixed(0)+"%":"-";
 $("dd").textContent=d?d+"日":"受給資格なし";$("tot").textContent=d?man(r.y*d):"-";
 $("st").textContent=rs==1?"待期7日のあと":"待期7日+1か月";
 $("msg").textContent=(d?"":"自己都合で雇用保険の加入期間が1年未満の場合、原則として受給できません。")+(rs==1?"会社都合の場合、7日間の待期のあとから支給対象になります。":"自己都合の場合、待期7日間のあと原則1か月の給付制限があります(5年間で3回以上の自己都合離職は3か月)。")+" 支給は原則4週間に1回、失業の認定を受けた日数分です。";}
let h="";[15,18,20,22,25,28,30,35,40,45,50,60].forEach(v=>{const w=v*1e4*6/180;h+=`<tr><td>${v}万円</td>`+[25,35,50,62].map(a=>`<td>${yen(daily(w,a).y)}</td>`).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("失業保険は手取りの何割くらい?","額面月給の約45〜80%です。月給が低いほど給付率が高く、月給が高いと上限額で頭打ちになります。基本手当は非課税で、所得税・住民税はかかりません。"),
  ("退職理由は誰が決める?","離職票の記載をもとに、ハローワークが判断します。会社の記載に納得できない場合は、手続きの際にハローワークに申し出ることができます。"),
  ("受給できる期間に期限はある?","原則として離職日の翌日から1年間です(給付日数330日の方は1年と30日、360日の方は1年と60日)。この期間を過ぎると、日数が残っていても受け取れません。")])

# 5. 新NISA積立シミュレーター
page("nisa","新NISAつみたてシミュレーター|毎月の積立額と利回りから将来の金額を計算",
 "毎月の積立額・想定利回り・積立期間を入れるだけで、新NISAで積み立てた場合の将来の金額と、課税口座と比べて非課税になる税額の目安がわかる無料シミュレーター。年間360万円・生涯1,800万円の枠を考慮します。",
 "新NISAつみたてシミュレーター","積立額と利回りから、将来の金額と非課税メリットを計算",
 "毎月同じ金額を積み立て、一定の利回りで複利運用できたと仮定した計算です。実際の運用成果は市場によって変わり、元本割れすることもあります。特定の金融商品をおすすめするものではありません。",
 '''<section class="card"><div class="row"><div><label for="mo">毎月の積立額</label><div class="inc"><input id="mo" type="number" inputmode="decimal" value="3"><b>万円</b></div></div>
<div><label for="ini">最初にまとめて投資</label><div class="inc"><input id="ini" type="number" inputmode="decimal" value="0"><b>万円</b></div></div></div>
<div class="row"><div><label for="rate">想定利回り(年)</label><div class="inc"><input id="rate" type="number" inputmode="decimal" step="0.5" value="3"><b>%</b></div></div>
<div><label for="yrs">積立期間</label><div class="inc"><input id="yrs" type="number" inputmode="numeric" value="20"><b>年</b></div></div></div></section>
<section class="card" aria-live="polite"><div class="big"><small>最終的な金額(税引前・非課税)</small><strong id="res">-</strong><div class="m">うち運用益 <b id="gain">-</b></div></div>
<div class="grid"><div class="kv"><small>投資した元本</small><b id="prin">-</b></div><div class="kv"><small>課税口座なら引かれる税金(20.315%)</small><b id="tax">-</b></div>
<div class="kv"><small>NISA枠の使用額</small><b id="used">-</b></div><div class="kv"><small>年間の投資額</small><b id="ann">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>年ごとの推移(入力した条件)</h2><div style="overflow-x:auto"><table><thead><tr><th>経過年数</th><th>元本</th><th>評価額</th><th>運用益</th></tr></thead><tbody id="prog"></tbody></table></div>
<h2>積立額別の早見表(年3%で運用できた場合)</h2><div style="overflow-x:auto"><table><thead><tr><th>毎月</th><th>10年後</th><th>20年後</th><th>30年後</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">年3%は計算例として置いた仮定の数字で、将来の利回りを示すものではありません。利回り0%や1%でも試して、元本との差を確かめてください。</p>
<h2>新NISAの枠(2026年12月時点)</h2><div style="overflow-x:auto"><table><thead><tr><th></th><th>つみたて投資枠</th><th>成長投資枠</th></tr></thead><tbody>
<tr><td>年間投資枠</td><td>120万円</td><td>240万円</td></tr><tr><td>非課税保有限度額</td><td colspan="2" style="text-align:center">合計1,800万円(うち成長投資枠は1,200万円まで)</td></tr>
<tr><td>非課税保有期間</td><td colspan="2" style="text-align:center">無期限</td></tr><tr><td>口座を開ける年齢</td><td colspan="2" style="text-align:center">18歳以上</td></tr></tbody></table></div>
<h2>計算の根拠</h2>
<p class="note">・月利=年利÷12として、毎月の積立と複利を月単位で計算しています。手数料(信託報酬など)は含みません。<br>
・NISAの枠は金融庁「新しいNISA」の資料(年間投資枠:つみたて投資枠120万円・成長投資枠240万円、非課税保有限度額1,800万円・うち成長投資枠1,200万円、保有期間無期限、枠は簿価残高方式で売却後に再利用可)によります。生涯枠は元本(簿価)で数えるため、このツールでは元本の合計が1,800万円に達した時点で積立を止めて計算します。<br>
・課税口座の税率は、国税庁タックスアンサーNo.1463の上場株式等の譲渡所得等の税率20%(所得税15%・住民税5%)に、復興特別所得税(所得税額×2.1%)を加えた20.315%です。</p>''',
 '''function sim(mo,ini,rate,yrs){const r=rate/100/12;let v=0,p=0,rows=[];const add=x=>{const c=Math.max(0,Math.min(x,1800e4-p));p+=c;v+=c;return c};
 let annual=0;for(let y=1;y<=yrs;y++){let yAdd=0;if(y==1)yAdd+=add(Math.min(ini,3600000));for(let m=0;m<12;m++){yAdd+=add(Math.min(mo,3600000-yAdd));v*=1+r}if(y==1)annual=yAdd;rows.push([y,p,v])}return {v,p,rows,annual}}
function run(){const mo=(+$("mo").value||0)*1e4,ini=(+$("ini").value||0)*1e4,rate=+$("rate").value||0,yrs=Math.min(Math.max(Math.round(+$("yrs").value||0),0),60),s=sim(mo,ini,rate,yrs),g=s.v-s.p;
 $("res").textContent=man(s.v);$("gain").textContent=man(g);$("prin").textContent=man(s.p);$("tax").textContent=g>0?man(g*.20315):"0円";$("used").textContent=man(s.p)+" / 1,800万円";$("ann").textContent=man(s.annual);
 const m=[];if(ini+mo*12>3600000)m.push("NISAで1年間に投資できるのは合計360万円(つみたて投資枠120万円+成長投資枠240万円)までのため、超える分は計算に入れていません。");
 if(mo*12>1200000)m.push("毎月10万円を超える積立は、つみたて投資枠(年120万円)を超えるため、成長投資枠の利用が前提です。");
 if(s.p>=1800e4)m.push("元本が生涯の非課税保有限度額1,800万円に達したため、その後は積立をせずに運用を続けた計算です。");
 $("msg").textContent=m.join(" ");
 let h="";s.rows.forEach(([y,p,v])=>{if(y%5==0||y==yrs||y==1)h+=`<tr><td>${y}年後</td><td>${man(p)}</td><td>${man(v)}</td><td>${man(v-p)}</td></tr>`});$("prog").innerHTML=h||"<tr><td colspan=4>積立期間を入力してください</td></tr>";}
let h="";[1,2,3,5,10].forEach(x=>{h+=`<tr><td>${x}万円</td>`+[10,20,30].map(y=>`<td>${man(sim(x*1e4,0,3,y).v)}</td>`).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("利回りは何%で計算すればいい?","将来の利回りは誰にもわかりません。複数の利回り(0%・1%・3%など)で試し、結果に幅があることを前提に考えるのがおすすめです。値下がりして元本を下回ることもあります。"),
  ("途中で売ったら枠はどうなる?","売却した商品の購入時の金額(簿価)分の枠が、翌年以降に復活します。ただし年間投資枠(360万円)の上限は変わりません。"),
  ("iDeCoとの違いは?","iDeCoは掛金が所得控除になり所得税・住民税が減る一方、原則60歳まで引き出せません。NISAは所得控除はありませんが、いつでも売却できます。")])

# 6. 年収の壁(パート年収別の手取り)
page("nenshu-kabe","年収の壁 2026年版|パート年収別の手取りを社会保険あり・なしで比較",
 "2026年(令和8年分)の年収の壁を整理。住民税119万円・扶養控除136万円・社会保険の扶養130万円・所得税178万円の壁と、2026年10月に撤廃された106万円の賃金要件を反映し、パートの年収別の手取りを社会保険あり・なしで比較できる無料ツール。",
 "年収の壁とパートの手取り","2026年分の壁と、社会保険あり・なしの手取り比較",
 "パート・アルバイトの年収を入れると、2026年分の税制と社会保険料率で手取りを計算し、どの「壁」を超えているかを表示します。勤務先の社会保険に入る場合と入らない場合を比べられます。",
 '''<section class="card"><label for="inc">パートの年収(額面・交通費を除く)</label><div class="inc"><input id="inc" type="number" inputmode="decimal" value="130"><b>万円</b></div>'''+common_in+'''
<label for="ins">社会保険(健康保険・厚生年金)</label><select id="ins"><option value="0">勤務先の社会保険に入らない(扶養内など)</option><option value="1">勤務先の社会保険に加入する</option></select>
<label class="chk"><input id="ky" type="checkbox" checked> 雇用保険に加入している(週20時間以上の勤務など)</label>
<label class="chk"><input id="st" type="checkbox"> 19歳以上23歳未満(親などの扶養に入っている学生など)</label></section>
<section class="card" aria-live="polite"><div class="big"><small>年間の手取り(目安)</small><strong id="res">-</strong><div class="m">月あたり <b id="rm">-</b>/手取り率 <b id="rt">-</b></div></div>
<div class="grid"><div class="kv"><small>健康保険+厚生年金(年)</small><b id="sh">-</b></div><div class="kv"><small>雇用保険(年)</small><b id="k">-</b></div>
<div class="kv"><small>所得税(年)</small><b id="it">-</b></div><div class="kv"><small>住民税(年・翌年度分)</small><b id="jm">-</b></div></div>
<h3 style="font-size:15px;margin:14px 0 6px">この年収で関係する壁</h3><ul id="walls" style="margin:0;padding-left:1.2em;font-size:14px;line-height:1.7"></ul>
<p class="note" id="msg"></p></section>
<h2>2026年分の主な「年収の壁」</h2><div style="overflow-x:auto"><table><thead><tr><th>年収(給与のみ)</th><th>何が起きるか</th></tr></thead><tbody>
<tr><td>119万円超</td><td>本人に住民税がかかり始める(扶養のない単身・東京23区など。自治体によって少し低い場合あり。2027年度の住民税から)</td></tr>
<tr><td>130万円以上</td><td>家族の社会保険(健康保険・年金)の扶養から外れ、勤務先の社会保険か国民健康保険・国民年金に加入(19歳以上23歳未満は150万円以上)</td></tr>
<tr><td>136万円超</td><td>配偶者控除の対象外(配偶者特別控除に移る)/親などの扶養控除の対象外になる</td></tr>
<tr><td>169万円超</td><td>配偶者特別控除が38万円から段階的に減る</td></tr>
<tr><td>178万円超</td><td>本人に所得税がかかり始める(社会保険料の控除がない場合)</td></tr>
<tr><td>207万円超</td><td>配偶者特別控除がなくなる</td></tr>
<tr><td>(年収に関係なく)</td><td>週20時間以上・従業員51人以上の会社などで働く学生以外の人は、勤務先の社会保険に加入。月額8.8万円(年収約106万円)の賃金要件は2026年10月に撤廃</td></tr>
</tbody></table></div>
<p class="note">配偶者控除・配偶者特別控除は、扶養する側(配偶者)の合計所得金額が1,000万円以下の場合です。控除額は配偶者の所得により38万円・26万円・13万円などに分かれます。</p>
<h2>年収別の手取り比較(東京都・30歳・雇用保険あり)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>社会保険なし</th><th>社会保険あり</th><th>差</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">「社会保険なし」は家族の扶養に入っている前提で、本人の保険料負担がない場合です。年収130万円以上で扶養から外れ、勤務先の社会保険にも入らない場合は、国民健康保険料(自治体ごとに異なる)と国民年金保険料がかかるため、この表より手取りが少なくなります。</p>
<h2>計算の根拠</h2>
<p class="note">・所得税:基礎控除(合計所得489万円以下は104万円)・給与所得控除の最低保障額74万円は、財務省「令和8年度税制改正の大綱の概要」(所得税の課税最低限を178万円まで特例的に引上げ)と国税庁「令和8年分 基礎控除等の改正に関するFAQ」によります。<br>
・扶養親族・同一生計配偶者の合計所得金額要件(58万円→62万円)は同FAQ、配偶者特別控除の区分(配偶者の合計所得金額95万円以下で38万円、133万円超で0円)は国税庁タックスアンサーNo.2672によります。給与収入への換算は「収入−74万円」(給与収入219万1,000円未満)で計算しています。<br>
・住民税:江戸川区「令和9年度 住民税の改正」(給与所得控除の最低保障額74万円、単身で非課税となる給与収入の目安119万円以下、扶養の要件136万円)によります。<br>
・社会保険:厚生労働省「年収の壁への対応」(被扶養者の年収要件130万円未満、19歳以上23歳未満は150万円未満)、日本年金機構「2026年10月に社会保険の短時間労働者に係る賃金要件が撤廃されました」(週20時間以上・従業員51人以上・学生でないこと)によります。<br>
・保険料率は協会けんぽの都道府県別料率と厚生年金18.3%(本人負担は半分)、標準報酬月額の下限(健康保険5.8万円・厚生年金8.8万円)を使った概算です。住民税は標準税率10%・均等割5,000円で計算しています。</p>''',
 '''function wl(y,ins,st,r){const w=[],m=y/1e4;
 w.push(r.jumin>0?"住民税がかかります(年"+yen(r.jumin)+")。":"住民税はかからない見込みです(119万円以下。自治体により異なります)。");
 if(ins==0)w.push(m>=(st?150:130)?"家族の社会保険の扶養に入れません("+(st?150:130)+"万円以上)。国民健康保険・国民年金への加入が必要になり、手取りは上の表示より少なくなります。":"家族の社会保険の扶養に入れる年収です("+(st?150:130)+"万円未満。見込み年収で判定)。");
 else w.push("勤務先の健康保険・厚生年金に加入するため、家族の社会保険の扶養からは外れます。将来の厚生年金が増え、病気やけがで休んだときの傷病手当金の対象になります。");
 w.push(m<=136?"家族の扶養控除・配偶者控除の対象です(136万円以下)。":m<=169?"配偶者控除の対象外ですが、配偶者特別控除は満額の38万円です(169万円以下)。親などの扶養控除の対象外です。":m<=207?"配偶者特別控除が段階的に減ります(207万円超で0円)。":"配偶者特別控除の対象外です。");
 w.push(r.incomeTax>0?"所得税がかかります(年"+yen(r.incomeTax)+")。":"所得税はかかりません。");return w}
function run(){const y=(+$("inc").value||0)*1e4,ins=+$("ins").value,st=$("st").checked,r=TedoriCalc.calc({income:y,age:+$("age").value,pref:sel.value,shaho:ins==1,koyo:$("ky").checked});
 $("res").textContent=yen(r.tedori);$("rm").textContent=yen(r.tedori/12);$("rt").textContent=y?(r.tedori/y*100).toFixed(1)+"%":"-";
 $("sh").textContent=yen(r.health+r.pension);$("k").textContent=yen(r.koyo);$("it").textContent=yen(r.incomeTax);$("jm").textContent=yen(r.jumin);
 $("walls").innerHTML=wl(y,ins,st,r).map(t=>"<li>"+t+"</li>").join("");
 $("msg").textContent="配偶者控除・扶養控除の判定は、その年(1〜12月)の給与収入で行います。社会保険の扶養は、今後1年間の見込み年収(労働契約の内容など)で判定します。";}
let h="";for(let y=100;y<=220;y+=10){const a=TedoriCalc.calc({income:y*1e4,age:30,pref:"東京都",shaho:false,koyo:true}),b=TedoriCalc.calc({income:y*1e4,age:30,pref:"東京都"});
 h+=`<tr><td>${y}万円</td><td>${y>=130?"(扶養外)":yen(a.tedori)}</td><td>${yen(b.tedori)}</td><td>${y>=130?"-":yen(b.tedori-a.tedori)}</td></tr>`}$("tbl").innerHTML=h;''',
 [("106万円の壁はなくなった?","2026年10月から、勤務先の社会保険に入る条件のうち「月額8.8万円(年収約106万円)以上」という賃金の要件がなくなりました。現在は、週20時間以上働き、従業員51人以上の会社などに勤める学生以外の人が加入の対象です。年収ではなく働く時間で決まるようになりました。"),
  ("社会保険に入ると損?","手取りは保険料の分だけ減りますが、将来の老齢厚生年金が増え、障害厚生年金や、病気・出産で休んだときの傷病手当金・出産手当金の対象にもなります。手取りだけで判断せず、長い目で比べるのがおすすめです。"),
  ("130万円と136万円の違いは?","130万円は社会保険(健康保険・年金)の扶養の基準で、今後1年間の見込み年収で判定します。136万円は税金(配偶者控除・扶養控除)の基準で、その年1〜12月の給与収入で判定します。判定する制度も時期も別のものです。")])

# 7. 退職金の手取り
page("taishokukin","退職金の手取り計算|退職所得控除と税金を勤続年数から計算",
 "退職金の額と勤続年数を入れるだけで、退職所得控除・所得税・住民税と手取り額がわかる無料ツール。勤続5年以下の短期退職手当等・役員の特定役員退職手当等にも対応。勤続年数×退職金額の手取り早見表つき。",
 "退職金の手取り計算","退職所得控除と税金を勤続年数から計算",
 "退職金(退職一時金)は、ほかの所得と分けて課税され、勤続年数に応じた「退職所得控除」が差し引かれます。退職金の額と勤続年数から、所得税・住民税と手取りを計算します。社会保険料はかかりません。",
 '''<section class="card"><div class="row"><div><label for="amt">退職金の額(額面)</label><div class="inc"><input id="amt" type="number" inputmode="decimal" value="2000"><b>万円</b></div></div>
<div><label for="yrs">勤続年数(1年未満は切り上げ)</label><div class="inc"><input id="yrs" type="number" inputmode="numeric" value="30"><b>年</b></div></div></div>
<label for="tp">退職時の立場</label><select id="tp"><option value="0">従業員(役員ではない)</option><option value="1">役員等</option></select>
<label class="chk"><input id="dis" type="checkbox"> 障害者になったことが直接の原因で退職した</label></section>
<section class="card" aria-live="polite"><div class="big"><small>退職金の手取り(目安)</small><strong id="res">-</strong><div class="m">税金の合計 <b id="tt">-</b>/手取り率 <b id="rt">-</b></div></div>
<div class="grid"><div class="kv"><small>退職所得控除</small><b id="kj">-</b></div><div class="kv"><small>課税される退職所得</small><b id="so">-</b></div>
<div class="kv"><small>所得税(復興特別所得税を含む)</small><b id="it">-</b></div><div class="kv"><small>住民税</small><b id="jm">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>退職所得控除の早見表</h2><div style="overflow-x:auto"><table><thead><tr><th>勤続年数</th><th>退職所得控除</th><th>勤続年数</th><th>退職所得控除</th></tr></thead><tbody id="kt"></tbody></table></div>
<p class="note">退職金がこの金額以下なら、税金はかかりません(従業員の場合)。</p>
<h2>勤続年数×退職金額の手取り早見表(従業員の場合)</h2><div style="overflow-x:auto"><table><thead><tr><th>退職金</th><th>勤続10年</th><th>20年</th><th>30年</th><th>38年</th><th>42年</th></tr></thead><tbody id="tbl"></tbody></table></div>
<h2>計算の根拠</h2>
<p class="note">・退職所得控除(勤続20年以下は40万円×勤続年数・最低80万円、20年超は800万円+70万円×(勤続年数−20年)、障害者になったことが直接の原因の退職は100万円加算、1年未満の端数は1年に切上げ)と、退職所得の金額((収入−退職所得控除)×1/2。勤続5年以下の役員等は1/2なし、勤続5年以下の役員等以外は控除後300万円を超える部分に1/2なし)は、国税庁タックスアンサーNo.1420「退職金を受け取ったとき(退職所得)」によります。<br>
・所得税は所得税の速算表で計算し、復興特別所得税(所得税額の2.1%)を加えています。<br>
・住民税は、広島市「退職所得に対する住民税のあらまし」による分離課税の税率(市町村民税6%・道府県民税4%、退職所得の金額は1,000円未満切捨て、税額は100円未満切捨て)で計算しています。<br>
・「退職所得の受給に関する申告書」を提出している前提です。提出しないと支払額の20.42%が源泉徴収され、確定申告で精算します。前年以前や同じ年にほかの退職金(iDeCo・企業型DCの一時金を含む)を受け取った場合は、控除額の計算が変わるため、このツールの結果と異なります。</p>''',
 '''const RT=[[1950000,.05,0],[3300000,.1,97500],[6950000,.2,427500],[9000000,.23,636000],[18000000,.33,1536000],[40000000,.4,2796000],[Infinity,.45,4796000]];
function kojo(n,dis){n=Math.max(1,Math.ceil(n));return (n<=20?Math.max(400000*n,800000):8000000+700000*(n-20))+(dis?1000000:0)}
function tx(amt,n,yaku,dis){const k=kojo(n,dis),a=Math.max(0,amt-k);let s;n=Math.max(1,Math.ceil(n));
 if(n>5)s=a/2;else if(yaku)s=a;else s=a<=3000000?a/2:1500000+(a-3000000);s=Math.floor(s/1000)*1000;
 let it=0;if(s>0){for(const[l,r,d]of RT)if(s<=l){it=Math.floor((s*r-d)*1.021);break}}
 const jm=Math.floor(s*.06/100)*100+Math.floor(s*.04/100)*100;return {k,s,it,jm,net:amt-it-jm}}
function run(){const amt=(+$("amt").value||0)*1e4,n=+$("yrs").value||0,yaku=$("tp").value=="1",r=tx(amt,n,yaku,$("dis").checked);
 $("res").textContent=yen(r.net);$("tt").textContent=yen(r.it+r.jm);$("rt").textContent=amt?(r.net/amt*100).toFixed(1)+"%":"-";
 $("kj").textContent=yen(r.k);$("so").textContent=yen(r.s);$("it").textContent=yen(r.it);$("jm").textContent=yen(r.jm);
 const c=Math.max(1,Math.ceil(n));$("msg").textContent=(c<=5?(yaku?"勤続5年以下の役員等の退職金(特定役員退職手当等)のため、1/2の計算がありません。":"勤続5年以下のため短期退職手当等として、控除後300万円を超える部分は1/2になりません。"):"控除後の金額の1/2に課税されます。")+(r.s==0?" 退職所得控除の範囲内のため、税金はかかりません。":"");}
let h="";for(let i=0;i<8;i++){const a=[1,3,5,10,15,20,25,30][i],b=[32,35,36,37,38,40,42,45][i];h+=`<tr><td>${a}年</td><td>${man(kojo(a))}</td><td>${b}年</td><td>${man(kojo(b))}</td></tr>`}$("kt").innerHTML=h;
h="";[500,1000,1500,2000,2500,3000,4000].forEach(v=>{h+=`<tr><td>${v}万円</td>`+[10,20,30,38,42].map(n=>`<td>${man(tx(v*1e4,n,false,false).net)}</td>`).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("退職金に社会保険料はかかる?","退職金(退職一時金)には健康保険料・厚生年金保険料・雇用保険料はかかりません。かかるのは所得税(復興特別所得税を含む)と住民税で、通常は支払時に差し引かれます。"),
  ("確定申告は必要?","会社に「退職所得の受給に関する申告書」を提出していれば、源泉徴収で課税が完了するため原則不要です。提出していない場合は20.42%が差し引かれるため、確定申告で精算します。"),
  ("勤続年数に端数があるときは?","1年未満の端数は1年に切り上げます。たとえば勤続10年2か月なら11年として計算します。")])

# 8. 副業の税金
page("fukugyo","副業の税金計算 2026年版|20万円ルールと増える所得税・住民税",
 "本業の年収と副業の収入・経費を入れるだけで、副業で増える所得税・住民税と副業の手取り、確定申告が必要かどうか(20万円ルール)がわかる無料ツール。2026年分(令和8年分)の税制に対応。",
 "副業の税金計算","増える所得税・住民税と、20万円ルールの判定",
 "会社員が給与以外に副業(業務委託・ネット販売・執筆など)で所得を得た場合に、本業の給与と合算して増える所得税(復興特別所得税を含む)と住民税を計算します。副業の所得は「収入−必要経費」です。",
 '''<section class="card"><label for="inc">本業の年収(額面の給与)</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="500"><b>万円</b></div>
<div class="row"><div><label for="sr">副業の収入(年間)</label><div class="inc"><input id="sr" type="number" inputmode="decimal" value="30"><b>万円</b></div></div>
<div><label for="ex">副業の必要経費(年間)</label><div class="inc"><input id="ex" type="number" inputmode="decimal" value="5"><b>万円</b></div></div></div>'''+common_in+'''</section>
<section class="card" aria-live="polite"><div class="big"><small>副業で増える税金(年間)</small><strong id="res">-</strong><div class="m">副業の手取り <b id="net">-</b>/税負担率 <b id="rt">-</b></div></div>
<div class="grid"><div class="kv"><small>副業の所得(収入−経費)</small><b id="so">-</b></div><div class="kv"><small>副業を含めた所得税率</small><b id="mr">-</b></div>
<div class="kv"><small>増える所得税</small><b id="it">-</b></div><div class="kv"><small>増える住民税</small><b id="jm">-</b></div></div>
<h3 style="font-size:15px;margin:14px 0 6px">確定申告は必要?</h3><p id="judge" style="margin:0;font-size:14px;line-height:1.7"></p>
<p class="note">副業先で所得税が源泉徴収されている場合(原稿料・デザイン料などの報酬)は、確定申告でこの増税額との差額を精算します。社会保険料は本業の給与で決まるため、業務委託などの副業では増えない前提です(副業先でも雇用されて社会保険に入る場合を除く)。</p></section>
<h2>本業の年収×副業の所得で増える税金(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>本業の年収</th><th>副業10万円</th><th>20万円</th><th>50万円</th><th>100万円</th><th>200万円</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">「副業○万円」は収入から経費を引いた所得の金額です。表の金額は所得税(復興特別所得税を含む)と住民税の増加額の合計です。</p>
<h2>20万円ルールの整理</h2><div style="overflow-x:auto"><table><thead><tr><th>副業の所得(給与以外)</th><th>所得税の確定申告</th><th>住民税の申告</th></tr></thead><tbody>
<tr><td>20万円以下</td><td>原則不要(医療費控除・ふるさと納税などで確定申告をする場合は、副業の所得も含めて申告)</td><td>必要(確定申告をしない場合、お住まいの市区町村へ申告)</td></tr>
<tr><td>20万円超</td><td>必要</td><td>確定申告をすれば不要(確定申告の内容が市区町村に送られます)</td></tr>
</tbody></table></div>
<p class="note">給与を1か所から受け、年末調整を受けている会社員の場合です。2か所以上から給与を受けている(副業もアルバイトなどの給与)場合は、年末調整をされなかった給与の収入金額と給与以外の所得の合計で20万円を判定します。給与の収入金額が2,000万円を超える方は、副業の有無にかかわらず確定申告が必要です。</p>
<h2>計算の根拠</h2>
<p class="note">・確定申告が必要な人の基準(給与を1か所から受けていて、給与所得・退職所得以外の所得金額の合計額が20万円を超える人など)は、国税庁タックスアンサーNo.1900「給与所得者で確定申告が必要な人」によります。<br>
・20万円以下で確定申告をしない場合も住民税の申告が必要なことは、横浜市「給与以外に副収入がある場合の住民税の申告は」・名古屋市「市民税・県民税の申告に関するQ&A」(住民税には所得税のような申告の省略範囲はない)によります。<br>
・所得税・住民税は、トップページと同じ計算(令和8年分の所得税:基礎控除・給与所得控除の改正後、復興特別所得税2.1%/令和9年度の住民税:標準税率10%・均等割5,000円/2026年度の協会けんぽ・厚生年金・雇用保険の料率)で、副業の所得を本業の給与所得に加えた場合と加えない場合の差を出しています。合計所得金額が489万円を超えると所得税の基礎控除が小さくなる影響も含みます。<br>
・青色申告特別控除、副業での損失と他の所得との損益通算、源泉徴収された税額の精算は計算に含みません。</p>''',
 '''function df(y,s,age,p){const a=TedoriCalc.calc({income:y,age,pref:p}),b=TedoriCalc.calc({income:y,age,pref:p,extra:s});return {a,b,i:b.incomeTax-a.incomeTax,j:b.jumin-a.jumin}}
function run(){const y=(+$("inc").value||0)*1e4,rv=(+$("sr").value||0)*1e4,ex=(+$("ex").value||0)*1e4,s=Math.max(0,rv-ex),r=df(y,s,+$("age").value,sel.value),t=r.i+r.j;
 $("res").textContent=yen(t);$("net").textContent=yen(rv-ex-t);$("rt").textContent=s?(t/s*100).toFixed(1)+"%":"-";
 $("so").textContent=yen(s);$("mr").textContent=(r.b.marginal*100)+"%";$("it").textContent=yen(r.i);$("jm").textContent=yen(r.j);
 $("judge").textContent=s>200000?"副業の所得が20万円を超えるため、所得税の確定申告が必要です(翌年2月16日〜3月15日が原則の期間)。確定申告をすれば、住民税の申告は別にしなくてかまいません。":s>0?"副業の所得が20万円以下のため、ほかに申告する理由がなければ所得税の確定申告は不要です。ただし住民税には20万円ルールがないため、お住まいの市区町村に住民税の申告が必要です。医療費控除やふるさと納税(6自治体以上)などで確定申告をする場合は、副業の所得も含めて申告します。":"副業の所得がない(収入が経費以下)の場合、増える税金はありません。";}
let h="";[300,400,500,600,800,1000].forEach(y=>{h+=`<tr><td>${y}万円</td>`+[10,20,50,100,200].map(s=>{const r=df(y*1e4,s*1e4,30,"東京都");return `<td>${yen(r.i+r.j)}</td>`}).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("副業が20万円以下なら税金はかからない?","かかります。20万円ルールは所得税の確定申告が不要になる基準で、所得税・住民税がかからないという意味ではありません。住民税は申告して納める必要があります。"),
  ("20万円は収入?所得?","所得(収入から必要経費を引いた金額)で判定します。たとえば収入30万円・経費12万円なら所得は18万円です。"),
  ("副業の税金はいつ払う?","所得税は確定申告をして原則3月15日までに納めます。住民税は翌年6月以降に、本業の給与からの天引きなどで納めます。")])

page("iryohi","医療費控除はいくら戻る?還付額計算 2026年分|セルフメディケーションと比較",
 "年収と1年間の医療費を入れるだけで、医療費控除で戻る所得税と減る住民税の目安がわかる無料ツール。市販薬のセルフメディケーション税制とどちらが得かも同時に比較。2026年分(令和8年分)の確定申告に対応。",
 "医療費控除の還付額計算","セルフメディケーション税制とどっちが得かも比較",
 "2026年(令和8年)の1月1日〜12月31日に支払った医療費で、2027年に確定申告をしたときに戻る所得税(復興特別所得税を含む)と、2027年度に減る住民税の目安を計算します。市販薬の特例(セルフメディケーション税制)と同時に計算し、多く戻るほうを表示します。",
 '''<section class="card"><label for="inc">額面の年収(給与)</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="500"><b>万円</b></div>'''+common_in+'''
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している</label>
<label for="med">1年間に支払った医療費の合計(家族の分も合算可)</label><div class="inc"><input id="med" type="number" inputmode="numeric" value="200000"><b>円</b></div>
<label for="hos">そのうち保険金・高額療養費などで戻った額</label><div class="inc"><input id="hos" type="number" inputmode="numeric" value="0"><b>円</b></div>
<label for="otc">そのうちセルフメディケーション税制の対象の市販薬</label><div class="inc"><input id="otc" type="number" inputmode="numeric" value="20000"><b>円</b></div>
<label class="chk"><input id="ks" type="checkbox" checked> 2026年に健康診断・予防接種・がん検診などを受けた</label></section>
<section class="card" aria-live="polite"><div class="big"><small>戻る・減る税金の目安(多いほう)</small><strong id="res">-</strong><div class="m" id="best">-</div></div>
<div class="grid"><div class="kv"><small>医療費控除の控除額</small><b id="d1">-</b></div><div class="kv"><small>セルフメディケーションの控除額</small><b id="d2">-</b></div>
<div class="kv"><small>医療費控除:所得税の還付</small><b id="i1">-</b></div><div class="kv"><small>セルフメディケーション:所得税の還付</small><b id="i2">-</b></div>
<div class="kv"><small>医療費控除:住民税の減額</small><b id="j1">-</b></div><div class="kv"><small>セルフメディケーション:住民税の減額</small><b id="j2">-</b></div></div>
<p class="note" id="msg"></p>
<p class="note">所得税は確定申告のあと1〜2か月ほどで口座に振り込まれます。住民税は振り込みではなく、2027年6月からの住民税が少なくなります。2つの制度は併用できず、どちらか一方を選びます。</p></section>
<h2>年収別・医療費別の戻る金額(医療費控除・東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>医療費15万円</th><th>20万円</th><th>30万円</th><th>50万円</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">所得税の還付と住民税の減額の合計です。保険金などで戻った額は0円としています。年収200万円台以下では10万円ではなく「所得の5%」を超えた分から対象になるため、医療費が10万円以下でも戻ることがあります。</p>
<h2>計算のしかた</h2>
<p>医療費控除の控除額は「その年に支払った医療費 − 保険金などで補填された額 − 10万円」です(上限200万円)。総所得金額等が200万円未満の人は、10万円の代わりに総所得金額等の5%を引きます。会社員で給与のほかに所得がなければ、総所得金額等は「年収 − 給与所得控除」です。</p>
<p>戻る税金は控除額そのものではありません。控除額に所得税率(5〜45%、復興特別所得税2.1%を上乗せ)をかけた分の所得税が戻り、翌年度の住民税が控除額の約10%少なくなります。たとえば東京都・30歳・独身で年収500万円、医療費が20万円なら、控除額は10万円です。2026年分は基礎控除が引き上げられたため、この年収でも所得税率は5%で、所得税が約5,100円戻り、住民税が約1万円減って、合わせて約1万5,000円です。上の表と計算結果は、トップページと同じ計算で「控除がある場合とない場合の税額の差」を出しています。</p>
<h2>セルフメディケーション税制とどっちが得?</h2>
<p>セルフメディケーション税制は、対象の市販薬(パッケージに識別マークがあるものが多く、レシートにも対象である旨が表示されます)の購入額から1万2,000円を引いた額を控除する特例です(上限8万8,000円)。申告する本人がその年に健康診断・予防接種・がん検診などを受けていることが条件です。</p>
<div style="overflow-x:auto"><table><thead><tr><th></th><th>医療費控除</th><th>セルフメディケーション税制</th></tr></thead><tbody>
<tr><td>対象</td><td>病院・歯科の治療費、処方薬、治療のための市販薬、通院の電車・バス代など</td><td>対象の市販薬のみ</td></tr>
<tr><td>引かれる額</td><td>10万円(所得200万円未満は所得の5%)</td><td>1万2,000円</td></tr>
<tr><td>上限</td><td>200万円</td><td>8万8,000円</td></tr>
<tr><td>条件</td><td>なし</td><td>健康診断・予防接種などを受けていること</td></tr></tbody></table></div>
<p>病院にあまり行かず市販薬が中心の年はセルフメディケーション税制、入院・出産・歯科治療などで医療費が10万円を大きく超える年は医療費控除が有利になりやすいです。一度選んだ方法は、あとから更正の請求などで変えられないため、申告前にこのツールで両方を比べてください。</p>
<h2>対象になる医療費・ならないもの</h2>
<div style="overflow-x:auto"><table><thead><tr><th>対象になる</th><th>対象にならない</th></tr></thead><tbody>
<tr><td>医師・歯科医師の診療費、治療のための処方薬・市販薬(風邪薬など)</td><td>ビタミン剤など病気の予防・健康増進のための医薬品</td></tr>
<tr><td>通院のための電車・バス代</td><td>自家用車で通院するときのガソリン代・駐車場代、公共交通機関が使えるのに乗ったタクシー代</td></tr>
<tr><td>助産師による分べんの介助</td><td>健康診断の費用、医師への謝礼(原則)</td></tr></tbody></table></div>
<p class="note">生計を一にする家族(別居の仕送り先の親や学生の子なども含む)の医療費は、まとめて1人が申告できます。所得税率の高い人がまとめると戻る額が大きくなることが多いです。</p>
<h2>申告のしかた</h2>
<p>・会社員は年末調整では医療費控除を受けられないため、確定申告(還付申告)をします。還付申告は2027年1月1日から5年間提出できます。<br>
・領収書の提出の代わりに「医療費控除の明細書」を付けます。健康保険組合などから届く「医療費のお知らせ(医療費通知)」を使うと明細の記入を省略できます。e-Taxならマイナポータル連携で医療費のデータを自動で入力できます。<br>
・ふるさと納税でワンストップ特例を申請していても、確定申告をすると特例は使われなくなります。寄附金控除も確定申告書に必ず書いてください(<a href="../furusato/">ふるさと納税の上限額シミュレーター</a>)。<br>
・副業の所得が20万円以下でも、確定申告をするなら副業の所得も含めて申告します(<a href="../fukugyo/">副業の税金計算</a>)。</p>
<div style="margin-top:12px"><div class="note" style="margin-bottom:4px">PR|確定申告ソフトで申告書を作る場合</div><div><a href="https://px.a8.net/svt/ejp?a8mat=4BIUFI+RZEZE+35XE+609HU" rel="nofollow sponsored">やよいの青色申告オンライン</a><img border="0" width="1" height="1" src="https://www11.a8.net/0.gif?a8mat=4BIUFI+RZEZE+35XE+609HU" alt=""></div><div style="margin-top:4px"><a href="https://px.a8.net/svt/ejp?a8mat=4BIUFI+18NJX6+4JGQ+BX3J6" rel="nofollow sponsored">自動化でカンタンに書類作成 マネーフォワード クラウド確定申告</a><img border="0" width="1" height="1" src="https://www12.a8.net/0.gif?a8mat=4BIUFI+18NJX6+4JGQ+BX3J6" alt=""></div></div>
<h2>2027年(令和9年分)からのセルフメディケーション税制の見直し</h2>
<p>令和8年度の税制改正で、セルフメディケーション税制の対象に消化器官用薬、生薬を含む鎮咳去痰薬、OTC検査薬などが加わり、やせることや美容が目的で使われるおそれのある医薬品は対象から外れます。スイッチOTC医薬品の適用期限はなくなり、それ以外の医薬品は5年延長されます。これらは2027年(令和9年)以降に購入した分から適用されるため、2026年分の申告は今までどおりの対象品目で計算します。</p>
<h2>計算の根拠</h2>
<p class="note">・医療費控除の計算(10万円・総所得金額等の5%・上限200万円)は国税庁タックスアンサーNo.1120「医療費を支払ったとき(医療費控除)」、対象になる医療費・ならないものはNo.1122「医療費控除の対象となる医療費」によります。<br>
・セルフメディケーション税制(1万2,000円を超える部分・上限8万8,000円、一定の取組の要件、通常の医療費控除と併用できないこと、選択の変更ができないこと)はNo.1129「セルフメディケーション税制(特定一般用医薬品等購入費を支払ったときの医療費控除の特例)」によります。<br>
・還付申告の提出期間はNo.2030「還付申告」によります。2027年以降の見直しは厚生労働省「令和8年度 税制改正の概要(厚生労働省関係)」によります。<br>
・税額はトップページと同じ計算(令和8年分の所得税:改正後の基礎控除・給与所得控除、復興特別所得税2.1%/令和9年度の住民税:標準税率10%・均等割5,000円/2026年度の協会けんぽ・厚生年金・雇用保険の料率)です。住宅ローン控除・iDeCo・生命保険料控除などほかの控除があると戻る額は変わります。源泉徴収された所得税より多くは戻りません。</p>''',
 '''function gain(o,d){const a=TedoriCalc.calc(o),b=TedoriCalc.calc(Object.assign({},o,{kojo:d}));return {i:a.incomeTax-b.incomeTax,j:a.jumin-b.jumin,a}}
function ded1(o,med,hos){const s=TedoriCalc.calc(o).kyuyoShotoku,th=Math.min(100000,Math.floor(s*0.05));return Math.min(2000000,Math.max(0,med-hos-th))}
function run(){const o={income:(+$("inc").value||0)*1e4,age:+$("age").value,pref:sel.value,spouse:$("sp").checked};
 const med=+$("med").value||0,hos=Math.min(med,+$("hos").value||0),otc=Math.min(+$("otc").value||0,med),ks=$("ks").checked;
 const d1=ded1(o,med,hos),d2=ks?Math.min(88000,Math.max(0,otc-12000)):0,g1=gain(o,d1),g2=gain(o,d2),t1=g1.i+g1.j,t2=g2.i+g2.j;
 $("d1").textContent=yen(d1);$("d2").textContent=yen(d2);$("i1").textContent=yen(g1.i);$("i2").textContent=yen(g2.i);$("j1").textContent=yen(g1.j);$("j2").textContent=yen(g2.j);
 $("res").textContent=yen(Math.max(t1,t2));
 $("best").textContent=!t1&&!t2?"この条件では、どちらの制度でも税金は戻りません":t1>=t2?"医療費控除のほうが有利(セルフメディケーションは "+yen(t2)+")":"セルフメディケーション税制のほうが有利(医療費控除は "+yen(t1)+")";
 const th=Math.min(100000,Math.floor(g1.a.kyuyoShotoku*0.05));
 $("msg").textContent=(!ks?"健康診断などを受けていない年は、セルフメディケーション税制は使えません。":"")+(d1===0?"医療費控除は、医療費(保険金などを引いた額)が"+yen(th)+"を超えた分から対象になります。":"")+(g1.a.incomeTax===0?"この年収では所得税がかからないため、所得税は戻りません。":"");}
let h="";[200,300,400,500,600,800,1000].forEach(y=>{const o={income:y*1e4,age:30,pref:"東京都"};h+=`<tr><td>${y}万円</td>`+[15,20,30,50].map(m=>{const g=gain(o,ded1(o,m*1e4,0));return `<td>${yen(g.i+g.j)}</td>`}).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("医療費控除で戻るのは控除額そのまま?","いいえ。控除額は所得から引かれる金額で、戻る税金は「控除額×所得税率(復興特別所得税を含む)」と翌年度の住民税の約10%です。年収500万円(東京都・独身)で控除額10万円なら、所得税約5,100円と住民税約1万円で、合わせて1万5,000円ほどが目安です。"),
  ("医療費が10万円以下でも医療費控除は使える?","総所得金額等が200万円未満の人は、10万円ではなく所得の5%を超えた分から対象になるため、使える場合があります。また市販薬が多い年は、1万2,000円を超えれば使えるセルフメディケーション税制も検討してください。"),
  ("医療費控除とセルフメディケーション税制は両方使える?","併用はできず、どちらか一方を選びます。選んだあとに更正の請求などで変更することもできないため、申告前に両方の金額を比べてください。"),
  ("医療費控除はいつまでに申告すればいい?","会社員などの還付申告は、医療費を支払った年の翌年1月1日から5年間提出できます。2026年分なら2027年1月から申告できます。")])

page("nenkin","年金の手取り計算 2026年分|公的年金等控除と所得税・住民税",
 "年金の年額と年齢を入れるだけで、公的年金等控除・所得税・住民税と年金の手取り(年額・月額・2か月ごとの振込額)の目安がわかる無料ツール。2026年分(令和8年分)の基礎控除の引き上げ、確定申告不要制度と住民税非課税の目安も判定します。",
 "年金の手取り計算","公的年金等控除と所得税・住民税から、年金の手取りを計算",
 "老齢年金(国民年金・厚生年金・企業年金など)は「雑所得」として課税され、年齢と年金額に応じた「公的年金等控除」が差し引かれます。2026年分(令和8年分)の所得税と2027年度の住民税で、年金の手取りを計算します。",
 '''<section class="card"><label for="nk">公的年金等の収入(年額・額面。2か所以上ある場合は合計)</label><div class="inc"><input id="nk" type="number" inputmode="decimal" value="200"><b>万円</b></div>
<div class="row"><div><label for="ag">年齢(2026年12月31日時点)</label><select id="ag"><option value="65">65歳以上(昭和37年1月1日以前生まれ)</option><option value="64">65歳未満(昭和37年1月2日以後生まれ)</option></select></div>
<div><label for="sp">配偶者</label><select id="sp"><option value="0">扶養していない・いない</option><option value="1">扶養している(70歳未満)</option><option value="2">扶養している(70歳以上)</option></select></div></div>
<label for="sk">年金から天引き・自分で払った社会保険料(年額。介護保険料・国民健康保険料・後期高齢者医療保険料など)</label><div class="inc"><input id="sk" type="number" inputmode="numeric" value="0"><b>円</b></div>
<label for="ot">年金以外の所得(給与所得・事業所得など。収入ではなく所得)</label><div class="inc"><input id="ot" type="number" inputmode="decimal" value="0"><b>万円</b></div></section>
<section class="card" aria-live="polite"><div class="big"><small>年金の手取り(年額の目安)</small><strong id="res">-</strong><div class="m">月あたり <b id="rm">-</b>/2か月ごとの振込 <b id="r2">-</b></div></div>
<div class="grid"><div class="kv"><small>公的年金等控除</small><b id="kj">-</b></div><div class="kv"><small>年金の雑所得</small><b id="zs">-</b></div>
<div class="kv"><small>所得税(復興特別所得税を含む)</small><b id="it">-</b></div><div class="kv"><small>住民税(年)</small><b id="jm">-</b></div>
<div class="kv"><small>社会保険料(入力額)</small><b id="sh">-</b></div><div class="kv"><small>手取り率</small><b id="rt">-</b></div></div>
<h3 style="font-size:15px;margin:14px 0 6px">確定申告と住民税の判定</h3><ul id="jd" style="margin:0;padding-left:1.2em;font-size:14px;line-height:1.7"></ul>
<p class="note">介護保険料・国民健康保険料・後期高齢者医療保険料は、お住まいの市区町村と所得によって大きく違うため、このツールでは自動計算しません。年金の「振込通知書」や「源泉徴収票」に書かれた天引き額(年額)を入れてください。0円のままだと、社会保険料を引く前の金額になります。</p></section>
<h2>年金収入別の税金と手取り(65歳以上・単身・社会保険料0円・東京都など1級地)</h2><div style="overflow-x:auto"><table><thead><tr><th>年金(年額)</th><th>雑所得</th><th>所得税</th><th>住民税</th><th>税引き後(年)</th><th>税引き後(月)</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">社会保険料(介護保険料・健康保険料)を引く前の金額です。実際には、ここから市区町村の介護保険料などが差し引かれます。社会保険料が多いほど税金は少し下がります。</p>
<h2>公的年金等控除の表(2026年分)</h2><div style="overflow-x:auto"><table><thead><tr><th>年齢</th><th>公的年金等の収入</th><th>雑所得の金額</th></tr></thead><tbody>
<tr><td rowspan="6">65歳未満</td><td>60万円以下</td><td>0円</td></tr><tr><td>60万円超130万円未満</td><td>収入−60万円</td></tr><tr><td>130万円以上410万円未満</td><td>収入×0.75−27万5千円</td></tr>
<tr><td>410万円以上770万円未満</td><td>収入×0.85−68万5千円</td></tr><tr><td>770万円以上1,000万円未満</td><td>収入×0.95−145万5千円</td></tr><tr><td>1,000万円以上</td><td>収入−195万5千円</td></tr>
<tr><td rowspan="6">65歳以上</td><td>110万円以下</td><td>0円</td></tr><tr><td>110万円超330万円未満</td><td>収入−110万円</td></tr><tr><td>330万円以上410万円未満</td><td>収入×0.75−27万5千円</td></tr>
<tr><td>410万円以上770万円未満</td><td>収入×0.85−68万5千円</td></tr><tr><td>770万円以上1,000万円未満</td><td>収入×0.95−145万5千円</td></tr><tr><td>1,000万円以上</td><td>収入−195万5千円</td></tr></tbody></table></div>
<p class="note">年金以外の所得(公的年金等に係る雑所得以外の合計所得金額)が1,000万円以下の場合の表です。1,000万円を超える方は控除額が10万〜20万円少なくなるため、このツールの対象外です。2026年分の65歳以上は昭和37年1月1日以前に生まれた方です。</p>
<h2>住民税がかからない年金収入の目安(単身)</h2><div style="overflow-x:auto"><table><thead><tr><th>お住まいの級地</th><th>65歳未満</th><th>65歳以上</th></tr></thead><tbody>
<tr><td>1級地(東京23区・大阪市など)</td><td>105万円以下</td><td>155万円以下</td></tr><tr><td>2級地</td><td>101.5万円以下</td><td>151.5万円以下</td></tr><tr><td>3級地</td><td>98万円以下</td><td>148万円以下</td></tr></tbody></table></div>
<p class="note">年金以外の収入がない単身の方の目安です。このツールは1級地の基準で判定しています。お住まいの市区町村の級地は日本年金機構のページや市区町村で確認できます。</p>
<h2>確定申告は必要?</h2>
<p>公的年金等の収入が400万円以下で、年金以外の所得が20万円以下なら、所得税の確定申告は不要です(年金の全部が源泉徴収の対象である場合)。ただし医療費控除などで税金を取り戻したい場合は、確定申告(還付申告)ができます(<a href="../iryohi/">医療費控除の還付額計算</a>)。また、確定申告が不要でも、年金の源泉徴収票に載っていない社会保険料や生命保険料などの控除を受けるには、住民税の申告が必要な場合があります。</p>
<p>2026年分は基礎控除が引き上げられたため、年金から差し引かれた所得税が多すぎた分は、原則として年金の支払者(日本年金機構など)から還付されます。新たに扶養控除の対象になった家族がいる場合などは、確定申告が必要です。</p>
<h2>計算の根拠</h2>
<p class="note">・公的年金等に係る雑所得の速算表と、2026年分の年齢区分(65歳以上は昭和37年1月1日以前生まれ)は、国税庁「暮らしの税情報(令和8年度版)年金収入の所得計算」とタックスアンサーNo.1600「公的年金等の課税関係」(令和8年4月1日現在法令等)によります。住民税も同じ表で所得を計算します。<br>
・所得税の基礎控除(合計所得489万円以下は104万円=62万円+特例42万円、489万円超655万円以下は67万円)は、財務省「令和8年度税制改正の大綱の概要」によります。住民税の基礎控除は43万円です。<br>
・配偶者控除(本人の合計所得900万円以下で一般38万円・70歳以上の老人控除対象配偶者48万円、配偶者の合計所得62万円以下)は国税庁タックスアンサーNo.1191「配偶者控除」によります。配偶者が65歳以上で年金収入だけなら、172万円以下が目安です。<br>
・確定申告不要制度(公的年金等の収入400万円以下かつ年金以外の所得20万円以下)と、2026年分の還付の扱いは、国税庁「年金受給者の確定申告不要制度について」(令和8年12月)によります。<br>
・住民税が非課税になる年金収入の目安は、日本年金機構「住民税の非課税限度額基準について」(2026年9月3日更新)によります。<br>
・住民税は標準税率10%・均等割5,000円で計算しています(森林環境税1,000円は含みません)。寡婦・ひとり親・障害者控除、生命保険料控除などは含みません。</p>''',
 '''function zk(v,o){if(o){if(v<=11e5)return 0;if(v<33e5)return v-11e5}else{if(v<=6e5)return 0;if(v<13e5)return v-6e5}
 if(v<41e5)return Math.floor(v*.75-275e3);if(v<77e5)return Math.floor(v*.85-685e3);if(v<1e7)return Math.floor(v*.95-1455e3);return v-1955e3}
function nk(v,o,sk,ot,sp){const z=zk(v,o),r=TedoriCalc.calc({income:0,shaho:false,extra:z+ot,kojo:sk,spouse:sp>0,oldSpouse:sp==2,pref:"東京都"});return {z,r,net:v-sk-r.incomeTax-r.jumin}}
function run(){const v=(+$("nk").value||0)*1e4,o=$("ag").value=="65",sk=Math.max(0,+$("sk").value||0),ot0=Math.max(0,(+$("ot").value||0)*1e4),ot=Math.min(ot0,1e7),sp=+$("sp").value,x=nk(v,o,sk,ot,sp);
 $("res").textContent=yen(x.net);$("rm").textContent=yen(x.net/12);$("r2").textContent=yen(x.net/6);$("kj").textContent=yen(v-x.z);$("zs").textContent=yen(x.z);
 $("it").textContent=yen(x.r.incomeTax);$("jm").textContent=yen(x.r.jumin);$("sh").textContent=yen(sk);$("rt").textContent=v?(x.net/v*100).toFixed(1)+"%":"-";
 const j=[];j.push(v<=4e6&&ot<=2e5?"所得税の確定申告は原則不要です(年金400万円以下・年金以外の所得20万円以下)。医療費控除などで還付を受けたい場合は申告できます。":"所得税の確定申告が必要です("+(v>4e6?"公的年金等の収入が400万円超":"年金以外の所得が20万円超")+")。");
 j.push(x.r.jumin>0?"住民税がかかります(年"+yen(x.r.jumin)+"。65歳以上は原則として年金から天引き)。":"住民税はかからない見込みです(1級地の基準。お住まいの地域によって異なります)。");
 j.push(x.r.incomeTax>0?"所得税がかかります(年"+yen(x.r.incomeTax)+")。":"所得税はかかりません。");
 if(ot0>1e7)j.push("年金以外の所得が1,000万円を超える場合は公的年金等控除が少なくなるため、このツールの結果より税金が多くなります。");
 if(sp>0)j.push("配偶者控除は、配偶者の合計所得金額が62万円以下(65歳以上で年金収入だけなら172万円以下)の場合です。");
 $("jd").innerHTML=j.map(t=>"<li>"+t+"</li>").join("");}
let h="";[100,150,155,180,200,250,300,350,400,500].forEach(m=>{const x=nk(m*1e4,true,0,0,0);h+=`<tr><td>${m}万円</td><td>${yen(x.z)}</td><td>${yen(x.r.incomeTax)}</td><td>${yen(x.r.jumin)}</td><td>${man(x.net)}</td><td>${yen(x.net/12)}</td></tr>`});$("tbl").innerHTML=h;''',
 [("年金にも税金はかかる?","かかります。老齢年金は雑所得として所得税・住民税の対象です。ただし公的年金等控除と基礎控除があるため、65歳以上で年金だけの単身の方なら、2026年分は年金収入が約214万円以下なら所得税はかかりません(社会保険料控除がない場合)。障害年金・遺族年金は非課税です。"),
  ("年金の振込額が年額÷6と違うのはなぜ?","年金は2か月分ずつ偶数月に振り込まれ、そこから所得税・住民税・介護保険料・健康保険料が天引きされます。住民税の天引き額は10月・12月・2月と、4月・6月・8月で変わることがあるため、振込額は毎回同じとは限りません。"),
  ("確定申告をしなくていいのに、還付申告をしたほうがいい場合は?","医療費が多かった年(医療費控除)や、源泉徴収票に載っていない社会保険料・生命保険料を払っている場合などは、確定申告をすると所得税が戻ることがあります。")])

page("jutaku-loan","住宅ローン控除はいくら戻る?2026年入居の控除額計算|省エネ基準別",
 "2026年(令和8年)に入居した住宅の住宅ローン控除(住宅借入金等特別控除)の控除額を、年収・借入額・住宅の省エネ性能(認定住宅・ZEH水準・省エネ基準適合)から計算する無料ツール。所得税から引ききれない分の住民税の控除、13年間の控除額の推移もわかります。",
 "住宅ローン控除の控除額計算","2026年入居・新築/中古・省エネ基準別",
 "2026年(令和8年)に入居した場合の住宅ローン控除を、国税庁の令和8年4月1日現在の表で計算します。控除額は「年末のローン残高×0.7%」ですが、住宅の省エネ性能ごとの上限があり、所得税から引ききれない分は翌年度の住民税から一部が引かれます。",
 '''<section class="card"><label for="inc">額面の年収(給与)</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="600"><b>万円</b></div>'''+common_in+'''
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している(配偶者控除)</label>
<div class="row"><div><label for="kd">住宅の取得方法</label><select id="kd"><option value="new">新築(注文住宅・新築の分譲)</option><option value="kaitori">買取再販(業者がリフォームした中古)</option><option value="old">中古(既存住宅)</option></select></div>
<div><label for="ty">住宅の省エネ性能</label><select id="ty"><option value="nintei">認定長期優良住宅・認定低炭素住宅</option><option value="zeh" selected>ZEH水準省エネ住宅</option><option value="shoene">省エネ基準適合住宅</option><option value="other">その他の住宅(省エネ基準を満たさない)</option></select></div></div>
<label class="chk"><input id="tk" type="checkbox"> 19歳未満の子を扶養している、または本人か配偶者が40歳未満(子育て・若者夫婦世帯)</label>
<div class="row"><div><label for="ln">借入額</label><div class="inc"><input id="ln" type="number" inputmode="numeric" value="4000"><b>万円</b></div></div>
<div><label for="rt">金利(年)</label><div class="inc"><input id="rt" type="number" inputmode="decimal" step="0.05" value="0.8"><b>%</b></div></div></div>
<div class="row"><div><label for="yr">返済期間</label><div class="inc"><input id="yr" type="number" inputmode="numeric" value="35"><b>年</b></div></div>
<div><label for="sm">床面積</label><select id="sm"><option value="0">50㎡以上</option><option value="1">40㎡以上50㎡未満</option></select></div></div></section>
<section class="card" aria-live="polite"><div class="big"><small>1年目(2026年分)に戻る税金の目安</small><strong id="res">-</strong><div class="m">控除期間 <b id="pd">-</b>/期間全体の合計 <b id="tot">-</b></div></div>
<div class="grid"><div class="kv"><small>年末残高(1年目)</small><b id="bl">-</b></div><div class="kv"><small>控除額(残高×0.7%と上限の小さいほう)</small><b id="cr">-</b></div>
<div class="kv"><small>所得税から(復興特別所得税を含む)</small><b id="it">-</b></div><div class="kv"><small>住民税から(2027年度)</small><b id="jm">-</b></div>
<div class="kv"><small>年間の控除上限</small><b id="cp">-</b></div><div class="kv"><small>使いきれない控除</small><b id="ls">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>年ごとの控除額の推移</h2><div style="overflow-x:auto"><table><thead><tr><th>年分</th><th>年末残高</th><th>残高×0.7%</th><th>戻る税金(所得税+住民税)</th></tr></thead><tbody id="sch"></tbody></table></div>
<p class="note">1月に入居し、元利均等返済で毎月返済した場合の年末残高です。2年目以降も同じ年収・家族構成が続くと仮定しています。ボーナス払いや繰上返済をすると残高が変わります。</p>
<h2>2026年入居の住宅ローン控除の表</h2><div style="overflow-x:auto"><table><thead><tr><th>取得方法</th><th>住宅の区分</th><th>控除期間</th><th>年間の控除上限(子育て・若者夫婦世帯)</th></tr></thead><tbody>
<tr><td rowspan="4">新築</td><td>認定長期優良・認定低炭素</td><td>13年</td><td>31.5万円(35万円)</td></tr><tr><td>ZEH水準省エネ</td><td>13年</td><td>24.5万円(31.5万円)</td></tr><tr><td>省エネ基準適合</td><td>13年</td><td>14万円(21万円)</td></tr><tr><td>その他</td><td>原則対象外</td><td>0円(※)</td></tr>
<tr><td rowspan="4">買取再販</td><td>認定長期優良・認定低炭素</td><td>13年</td><td>31.5万円(35万円)</td></tr><tr><td>ZEH水準省エネ</td><td>13年</td><td>24.5万円(31.5万円)</td></tr><tr><td>省エネ基準適合</td><td>13年</td><td>14万円(21万円)</td></tr><tr><td>その他</td><td>10年</td><td>14万円</td></tr>
<tr><td rowspan="4">中古(既存)</td><td>認定長期優良・認定低炭素</td><td>13年</td><td>24.5万円(31.5万円)</td></tr><tr><td>ZEH水準省エネ</td><td>13年</td><td>24.5万円(31.5万円)</td></tr><tr><td>省エネ基準適合</td><td>13年</td><td>14万円(21万円)</td></tr><tr><td>その他</td><td>10年</td><td>14万円</td></tr></tbody></table></div>
<p class="note">控除率はすべて年末残高の0.7%です。年間の控除上限を0.7%で割った金額が、対象になる借入残高の上限です(例: 24.5万円÷0.7%=3,500万円)。( )内は「子育て・若者夫婦世帯」(19歳未満の扶養親族がいる人、または本人か配偶者が40歳未満の夫婦)の上限です。※新築の「その他の住宅」は、令和5年12月31日までに建築確認を受けたもの(または令和6年6月30日までに建築されたもの)に限り、10年・14万円で対象になります。新築の省エネ基準適合住宅は、令和10年から12年に入居すると対象外になります。</p>
<h2>所得税から引ききれない分は住民税から</h2>
<p>住宅ローン控除は、まず所得税(復興特別所得税を計算する前の所得税)から引きます。所得税より控除額が多いときは、引ききれなかった分を翌年度の住民税から引けます。ただし住民税から引ける額は「所得税の課税総所得金額等の5%」で、最高9万7,500円です。年収が低めで借入額が大きいと、このツールの「使いきれない控除」が出て、上限まで戻らないことがあります。</p>
<p>住宅ローン控除で所得税・住民税が減ると、<a href="../furusato/">ふるさと納税の控除上限</a>も下がることがあります。ふるさと納税をしている方は、少し余裕を持って寄付額を決めてください。</p>
<h2>計算の根拠</h2>
<p class="note">・控除期間・控除率・年間の控除上限・所得要件(合計所得金額2,000万円以下、床面積40㎡以上50㎡未満は1,000万円以下)・床面積要件・特例対象個人の範囲は、国税庁タックスアンサーNo.1211-1(住宅の新築等)、No.1211-2(買取再販住宅)、No.1211-3(既存住宅)(いずれも令和8年4月1日現在法令等)によります。令和8年1月1日以降に床面積40㎡以上50㎡未満の住宅に入居した場合は、子育て・若者夫婦世帯の上乗せは使えません。<br>
・住民税からの控除(所得税の課税総所得金額等の5%、最高97,500円)は、杉並区「住宅借入金等特別税額控除(住宅ローン控除)について」など市区町村の案内によります。<br>
・所得税・住民税・社会保険料は、このサイトのトップページと同じ計算(令和8年分の所得税、令和9年度の住民税、協会けんぽの2026年度料率)です。<br>
・実際の控除額は、借入残高と住宅の取得対価(補助金などを引いた額)の少ないほうに0.7%をかけます。1年目は確定申告が必要で、会社員は2年目から年末調整で控除できます。省エネ性能は、証明書(住宅性能評価書・認定通知書など)で確認してください。</p>''',
 '''const CAP={new:{nintei:[13,315e3,350e3],zeh:[13,245e3,315e3],shoene:[13,140e3,210e3],other:[0,0,0]},
kaitori:{nintei:[13,315e3,350e3],zeh:[13,245e3,315e3],shoene:[13,140e3,210e3],other:[10,140e3,140e3]},
old:{nintei:[13,245e3,315e3],zeh:[13,245e3,315e3],shoene:[13,140e3,210e3],other:[10,140e3,140e3]}};
function bal(L,r,n,k){const i=r/1200,m=n*12,t=Math.min(12*k,m);if(t>=m)return 0;if(!i)return L*(1-t/m);const p=L*i/(1-Math.pow(1+i,-m));return Math.max(0,L*Math.pow(1+i,t)-p*(Math.pow(1+i,t)-1)/i)}
function gain(r,c){const b=r.baseTax,useI=Math.min(c,b),it=r.incomeTax-Math.floor(Math.max(0,b-useI)*1.021/100)*100,jl=Math.min(Math.floor(r.taxableI*0.05),97500),j=Math.min(c-useI,jl,r.shotokuwari);return {it,j,lost:c-useI-j}}
function run(){const r=TedoriCalc.calc({income:(+$("inc").value||0)*1e4,age:+$("age").value,pref:sel.value,spouse:$("sp").checked}),
 kd=$("kd").value,ty=$("ty").value,sm=$("sm").value=="1",tk=$("tk").checked&&!sm,L=(+$("ln").value||0)*1e4,rt=+$("rt").value||0,n=Math.max(1,+$("yr").value||1);
 const [per,c0,c1]=CAP[kd][ty],cap=tk?c1:c0,ok=r.gokei<=(sm?1e7:2e7);const msg=[];
 if(!per)msg.push("2026年に入居した新築の「その他の住宅」(省エネ基準を満たさない住宅)は、原則として住宅ローン控除の対象外です(令和5年12月31日までに建築確認を受けたものなどを除く)。");
 if(!ok)msg.push("合計所得金額が"+(sm?"1,000":"2,000")+"万円を超える年は、住宅ローン控除を受けられません。");
 if(sm&&$("tk").checked)msg.push("2026年以降に入居した床面積40㎡以上50㎡未満の住宅は、子育て・若者夫婦世帯の上乗せの対象外です。");
 let tot=0,h="",y1=null;for(let k=1;k<=per;k++){const b=bal(L,rt,n,k),c=ok?Math.min(Math.floor(b*0.007),cap):0,g=gain(r,c);tot+=g.it+g.j;if(k===1)y1={b,c,g};
  h+=`<tr><td>${2025+k}年分</td><td>${man(b)}</td><td>${yen(b*0.007)}</td><td>${yen(g.it+g.j)}</td></tr>`}
 if(!y1){const b=bal(L,rt,n,1);y1={b,c:0,g:{it:0,j:0,lost:0}}}
 $("res").textContent=yen(y1.g.it+y1.g.j);$("pd").textContent=per?per+"年":"対象外";$("tot").textContent=man(tot);
 $("bl").textContent=man(y1.b);$("cr").textContent=yen(y1.c);$("it").textContent=yen(y1.g.it);$("jm").textContent=yen(y1.g.j);$("cp").textContent=yen(cap);$("ls").textContent=yen(y1.g.lost);
 if(y1.g.lost>0)msg.push("所得税と住民税(上限"+yen(Math.min(Math.floor(r.taxableI*0.05),97500))+")から引ききれない控除が"+yen(y1.g.lost)+"あります。この分は戻りません。");
 $("msg").textContent=msg.join("");$("sch").innerHTML=h||'<tr><td colspan="4">控除の対象外です</td></tr>';}''',
 [("住宅ローン控除で戻るのは「残高×0.7%」そのまま?","上限の範囲なら、残高×0.7%の金額が所得税(足りなければ住民税)から引かれます。ただし所得税と住民税の上限(課税総所得金額等の5%、最高9万7,500円)の合計より控除額が多いと、引ききれない分は戻りません。年収が低めで借入が大きい方は、このツールで「使いきれない控除」を確認してください。"),
  ("1年目はどうやって手続きする?","入居した年の分は、翌年に確定申告をします。2026年入居なら2027年2月16日〜3月15日が目安です(還付申告は1月から提出できます)。会社員は2年目以降、年末調整で控除できます。"),
  ("中古住宅でも13年間控除を受けられる?","2026年以降に入居した中古(既存)住宅でも、認定長期優良住宅・認定低炭素住宅・ZEH水準省エネ住宅・省エネ基準適合住宅なら控除期間は13年です(国税庁No.1211-3、令和8年4月1日現在)。省エネ基準を満たさない「その他の住宅」は10年です。"),
  ("住宅ローン控除とふるさと納税は併用できる?","併用できます。ただし住宅ローン控除で所得税が減ると、ふるさと納税の控除上限が下がる場合があります。特に住民税から住宅ローン控除を引く方は、上限より少なめに寄付するのが安全です。")])

# 年収別ページ(/nenshu-400/ など)。数値は calc.js で計算し、解説文は年収ごとに書く。
NENSHU_PAGES=[400,500]
def nenshu(y,lead,points,faq):
    nav=" / ".join(f'<a href="../nenshu-{v}/">年収{v}万円</a>' if v!=y else f"<b>年収{v}万円</b>" for v in NENSHU_PAGES)
    body='''<section class="card"><label for="inc">額面の年収</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="@Y@"><b>万円</b></div>'''+common_in+'''
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している</label>
<div class="row"><div><label for="dp">扶養する家族(16歳以上)</label><select id="dp"><option>0</option><option>1</option><option>2</option></select></div>
<div><label for="sd">うち19〜22歳</label><select id="sd"><option>0</option><option>1</option><option>2</option></select></div></div></section>
<section class="card" aria-live="polite"><div class="big"><small>手取り(年額の目安)</small><strong id="res">-</strong><div class="m">月あたり <b id="rm">-</b>/手取り率 <b id="rt">-</b></div></div>
<div class="grid"><div class="kv"><small>健康保険(子ども・子育て支援金・介護保険を含む)</small><b id="h">-</b></div><div class="kv"><small>厚生年金</small><b id="p">-</b></div>
<div class="kv"><small>雇用保険</small><b id="k">-</b></div><div class="kv"><small>所得税(復興特別所得税を含む)</small><b id="it">-</b></div>
<div class="kv"><small>住民税</small><b id="jm">-</b></div><div class="kv"><small>ふるさと納税の上限(目安)</small><b id="fu">-</b></div></div>
<p class="note">賞与なし・協会けんぽ加入の会社員として、年収を12で割った月額で社会保険料を計算した概算です。</p></section>
<h2>年収@Y@万円のポイント</h2>'''+points+'''
<h2>年収@Y@万円の手取りの内訳(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>項目</th><th>年額</th><th>月額</th></tr></thead><tbody id="t1"></tbody></table></div>
<h2>家族構成別の手取り(年収@Y@万円・東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>家族構成</th><th>所得税</th><th>住民税</th><th>手取り(年)</th><th>手取り(月)</th><th>ふるさと納税の上限</th></tr></thead><tbody id="t2"></tbody></table></div>
<p class="note">配偶者は配偶者控除の対象(2026年分は配偶者の合計所得金額62万円以下。給与収入だけなら136万円以下)とした場合です。16〜18歳の子は一般の扶養控除、19〜22歳は特定扶養控除で計算しています。15歳以下の子は扶養控除がないため、手取りは独身と同じです。</p>
<h2>前後の年収と比べると(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>手取り(年)</th><th>手取り(月)</th><th>年収50万円あたりの手取りの差</th></tr></thead><tbody id="t3"></tbody></table></div>
<h2>都道府県で手取りはどれくらい違う?(年収@Y@万円・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>都道府県</th><th>健康保険料率</th><th>健康保険料(年)</th><th>手取り(年)</th></tr></thead><tbody id="t4"></tbody></table></div>
<p class="note">協会けんぽの健康保険料率(令和8年度)は都道府県ごとに違います。料率が最も高い県と低い県、東京都・大阪府を並べました。住民税は標準税率で計算しているため、地域による差は健康保険料の差だけです。</p>
<h2>2025年分と比べた所得税(東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>家族構成</th><th>2025年分</th><th>2026年分</th><th>減った額</th></tr></thead><tbody id="t5"></tbody></table></div>
<p class="note">2026年分(令和8年分)は所得税の基礎控除と給与所得控除の最低額が引き上げられました。減税分は主に2026年12月の年末調整で戻ります。年収ごとの減税額は<a href="../genzei-2026/">2026年の減税額</a>で計算できます。</p>
<p>ほかの年収の解説: '''+nav+''' / <a href="../">年収別の早見表(150万〜1,500万円)</a></p>
<h2>計算の根拠</h2>
<p class="note">・健康保険料率(都道府県別)・介護保険料率1.62%(40〜64歳)・子ども・子育て支援金率0.23%(2026年4月分から)は、協会けんぽ「令和8年度の協会けんぽの保険料率」によります。厚生年金保険料率は18.3%(本人負担9.15%)です。<br>
・雇用保険料率(一般の事業の労働者負担0.5%、令和8年4月1日〜令和9年3月31日)は、厚生労働省(各都道府県労働局)「令和8年度の雇用保険料率について」によります。<br>
・所得税は令和8年分(基礎控除は合計所得489万円以下で104万円、489万円超655万円以下で67万円、給与所得控除の最低額74万円)、住民税は令和9年度分(基礎控除43万円・標準税率10%・均等割5,000円。森林環境税1,000円は含みません)で計算しています。財務省「令和8年度税制改正の大綱の概要」、国税庁「令和8年分 年末調整のしかた」によります。<br>
・平均給与は、国税庁「令和7年分 民間給与実態統計調査」(令和8年9月公表)の、1年を通じて勤務した給与所得者の平均です。<br>
・実際の社会保険料は「標準報酬月額」の等級で決まり、賞与があると月給と賞与に分けてかかるため、数千円〜数万円ずれることがあります。組合健保・公務員共済の方は料率が違います。</p>'''
    script='''const c=o=>TedoriCalc.calc(Object.assign({income:@Y@e4,age:30,pref:"東京都"},o)),mm=v=>yen(v/12);
function run(){const sd=Math.min(+$("sd").value,+$("dp").value),r=TedoriCalc.calc({income:(+$("inc").value||0)*1e4,age:+$("age").value,pref:sel.value,spouse:$("sp").checked,deps:+$("dp").value-sd,specialDeps:sd});
 $("res").textContent=man(r.tedori);$("rm").textContent=yen(r.monthly);$("rt").textContent=r.income?(r.tedori/r.income*100).toFixed(1)+"%":"-";
 $("h").textContent=yen(r.health);$("p").textContent=yen(r.pension);$("k").textContent=yen(r.koyo);$("it").textContent=yen(r.incomeTax);$("jm").textContent=yen(r.jumin);
 $("fu").textContent=r.furusato?"約"+yen(r.furusato):"ほぼメリットなし";}
const b=c({});$("t1").innerHTML=[["額面の年収",b.income],["健康保険(子ども・子育て支援金を含む)",-b.health],["厚生年金",-b.pension],["雇用保険",-b.koyo],["所得税",-b.incomeTax],["住民税",-b.jumin],["手取り",b.tedori]].map(([n,v])=>`<tr><td>${n}</td><td>${yen(v)}</td><td>${mm(v)}</td></tr>`).join("");
$("t2").innerHTML=[["独身・共働き",{}],["夫婦(配偶者を扶養)",{spouse:true}],["夫婦+16〜18歳の子",{spouse:true,deps:1}],["夫婦+19〜22歳の子",{spouse:true,specialDeps:1}],["独身・40歳(介護保険あり)",{age:40}]].map(([n,o])=>{const r=c(o);return `<tr><td>${n}</td><td>${yen(r.incomeTax)}</td><td>${yen(r.jumin)}</td><td>${man(r.tedori)}</td><td>${yen(r.monthly)}</td><td>${r.furusato?yen(r.furusato):"-"}</td></tr>`}).join("");
let pv=null,h3="";for(let v=@Y@-100;v<=@Y@+100;v+=50){const r=c({income:v*1e4});h3+=`<tr><td>${v===@Y@?"<b>"+v+"万円</b>":v+"万円"}</td><td>${man(r.tedori)}</td><td>${yen(r.monthly)}</td><td>${pv?"+"+yen(r.tedori-pv):"-"}</td></tr>`;pv=r.tedori}$("t3").innerHTML=h3;
const K=TedoriCalc.KENPO,ks=Object.keys(K).sort((a,b)=>K[b]-K[a]),ps=[...new Set([ks[0],ks[1],"大阪府","東京都",ks[ks.length-2],ks[ks.length-1]])];
$("t4").innerHTML=ps.map(p=>{const r=c({pref:p});return `<tr><td>${p}</td><td>${K[p].toFixed(2)}%</td><td>${yen(r.health)}</td><td>${man(r.tedori)}</td></tr>`}).join("");
$("t5").innerHTML=[["独身",{}],["夫婦(配偶者を扶養)",{spouse:true}],["夫婦+16〜18歳の子",{spouse:true,deps:1}]].map(([n,o])=>{const a=c(Object.assign({year:2025},o)),r=c(o);return `<tr><td>${n}</td><td>${yen(a.incomeTax)}</td><td>${yen(r.incomeTax)}</td><td>${yen(a.incomeTax-r.incomeTax)}</td></tr>`}).join("");'''
    Y=str(y)
    page(f"nenshu-{y}",f"年収{y}万円の手取りはいくら?2026年版|内訳・家族構成別・都道府県別",
     f"年収{y}万円(額面)の会社員の手取りを、2026年の税制と協会けんぽの料率で計算。健康保険・厚生年金・所得税・住民税の内訳、家族構成別・都道府県別の手取り、2025年分との比較、ふるさと納税の上限の目安がわかります。",
     f"年収{y}万円の手取りはいくら?",f"2026年版・内訳と家族構成別・都道府県別",
     lead,body.replace("@Y@",Y),script.replace("@Y@",Y),faq)

nenshu(500,"年収500万円(額面)の会社員の手取りは、東京都・30歳・独身なら年約393万円、月約32.8万円です(賞与なしの場合)。額面から約107万円が社会保険料と税金で差し引かれます。年齢・勤務地・家族構成を変えて計算できます。",
 '''<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li><b>手取り率は約79%。</b>差し引かれる約107万円のうち、約73万円が社会保険料(厚生年金約45.8万円・健康保険約25.2万円・雇用保険2.5万円)で、税金(所得税約9.1万円・住民税約24.2万円)より多くなります。</li>
<li><b>2026年分は所得税が約2.8万円減ります。</b>独身の場合、基礎控除が104万円になったことで課税所得は約178万円となり、所得税率5%の範囲に収まります(2025年分は10%の範囲でした)。所得税は約11.9万円から約9.1万円になります。基礎控除104万円は合計所得489万円以下の人が対象で、給与だけなら年収665万円程度までです。</li>
<li><b>住民税は変わりません。</b>住民税の基礎控除は43万円のままなので、2026年の所得にかかる住民税(2027年6月から天引き)は約24.2万円で、2025年分と同じです。</li>
<li><b>平均給与(487万円)と同じくらいの水準です。</b>国税庁の令和7年分 民間給与実態統計調査では、1年を通じて勤務した給与所得者の平均給与は487万円、正社員は559万円でした。</li>
<li><b>40歳になると手取りが約3.4万円減ります。</b>40〜64歳は介護保険料(1.62%の半分)が健康保険料に加わるためです。</li>
<li><b>月給の目安。</b>賞与なしなら月給約41.7万円、賞与が年4か月分なら月給約31.3万円+賞与約125万円が年収500万円です。</li>
<li><b>ふるさと納税の上限は約5.7万円</b>(独身)、配偶者を扶養していると約5万円が目安です。家族構成に合わせて<a href="../furusato/">ふるさと納税の上限額シミュレーター</a>で確認できます。</li></ul>''',
 [("年収500万円の手取りは月いくら?","東京都・30歳・独身・賞与なしの場合、月約32.8万円(年約393万円)です。賞与がある場合は、月給からの手取りはこれより少なく、残りが賞与の手取りになります。"),
  ("年収500万円の所得税率は?","2026年分は、独身で社会保険料のほかに控除がない場合、課税所得が約178万円となり、所得税率は5%(復興特別所得税を含めて5.105%)です。2025年分は基礎控除が少なかったため10%の範囲でした。"),
  ("年収500万円で配偶者を扶養するといくら変わる?","配偶者控除(所得税38万円・住民税33万円)により、所得税と住民税が合わせて約5.2万円減り、手取りは年約398万円になります(東京都・30歳)。")])

nenshu(400,"年収400万円(額面)の会社員の手取りは、東京都・30歳・独身なら年約318万円、月約26.5万円です(賞与なしの場合)。額面から約82万円が社会保険料と税金で差し引かれます。年齢・勤務地・家族構成を変えて計算できます。",
 '''<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li><b>手取り率は約79%。</b>差し引かれる約82万円のうち、約59万円が社会保険料(厚生年金約36.6万円・健康保険約20.2万円・雇用保険2万円)で、税金(所得税約5.8万円・住民税約17.7万円)の倍以上です。</li>
<li><b>2026年分は所得税が約8,200円減ります。</b>基礎控除が104万円に増え、独身の課税所得は約113万円、所得税率は5%です。所得税は約6.6万円から約5.8万円になります。</li>
<li><b>住民税は所得税の約3倍。</b>住民税の基礎控除は43万円のままで税率は一律10%のため、年収400万円では住民税(約17.7万円)のほうが所得税よりずっと多くなります。住民税は前年の所得にかかり、2026年の所得分は2027年6月から天引きされます。</li>
<li><b>平均給与(487万円)より少し下の水準です。</b>国税庁の令和7年分 民間給与実態統計調査では、1年を通じて勤務した給与所得者の平均給与は487万円でした。</li>
<li><b>配偶者と16〜18歳の子を扶養すると、手取りは年約11万円増えます。</b>配偶者控除と扶養控除で所得税・住民税が減るためです(東京都・30歳で約329万円)。</li>
<li><b>月給の目安。</b>賞与なしなら月給約33.3万円、賞与が年4か月分なら月給25万円+賞与100万円が年収400万円です。</li>
<li><b>ふるさと納税の上限は約4.2万円</b>(独身)が目安です。<a href="../furusato/">ふるさと納税の上限額シミュレーター</a>で家族構成ごとに確認できます。</li></ul>''',
 [("年収400万円の手取りは月いくら?","東京都・30歳・独身・賞与なしの場合、月約26.5万円(年約318万円)です。賞与がある場合は、月給からの手取りはこれより少なく、残りが賞与の手取りになります。"),
  ("年収400万円で一人暮らしはできる?","手取りは月約26.5万円が目安です。家賃は手取りの3分の1以下(約8.8万円以下)に抑えると、ほかの生活費や貯金に回しやすくなります。住民税は入社2年目の6月から天引きが始まるため、1年目は手取りが多めになる点にも注意してください。"),
  ("年収400万円の所得税率は?","2026年分は、独身で社会保険料のほかに控除がない場合、課税所得が約113万円で、所得税率は5%(復興特別所得税を含めて5.105%)です。")])

# 手書きページ(nenshu-up)の「あわせて読みたい」も同じ定義から差し替える
_p="../nenshu-up/index.html";_h=open(_p,encoding="utf-8").read()
if "<!--RELATED-->" in _h: _h=re.sub(r"<!--RELATED-->.*?<!--/RELATED-->",lambda m:related("nenshu-up"),_h,flags=re.S)
else: _h=_h.replace('<p><a href="../">← 手取り計算(トップ)へ</a></p>',related("nenshu-up")+'\n<p><a href="../">← 手取り計算(トップ)へ</a></p>',1)
open(_p,"w",encoding="utf-8").write(_h)
