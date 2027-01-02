import re,os,subprocess,json
# ページの一覧と更新日(sitemap と各ページの「更新」表示の元)。ページを追加・変更したら pages.json の日付を直す
PAGES=json.load(open("pages/pages.json",encoding="utf-8"))
DAY=lambda slug:PAGES[slug].replace("-","/")
# 全ページ共通の head(アイコン・OGP画像)・フッター・末尾スクリプト。トップ(template.html)にも build.js から同じ部品が入る
PARTS=json.loads(subprocess.run(["node","-e","console.log(JSON.stringify(require('./parts.js')))"],capture_output=True,text=True,check=True,encoding="utf-8").stdout)
style=PARTS["style"]
def finish(html,slug,root="../"):
    """部品の @R@ をサイトのルートへの相対パスに、ヘッダーの今のページに aria-current を付ける"""
    html=html.replace(f' data-s="{slug}"',' aria-current="page"')
    return re.sub(r' data-s="[^"]*"',"",html).replace("@R@",root)
# 「あわせて読みたい」(関連ツール)。新しいページを作ったら ../tools.json に1行(アイコン・短い説明・名前)、RELATED に1行足す。
RELATED={
 "furusato":["genzei-2026","jutaku-loan","iryohi",""],
 "genzei-2026":["furusato","nenshu-665","nenshu-kabe",""],
 "nenshu-up":["nenshu-665","gyakusan","furusato","shitsugyo"],
 "gesshu":["gyakusan","","nenshu-up","nenshu-kabe"],
 "gyakusan":["gesshu","nenshu-up","nenshu-665",""],
 "nenshu-665":["nenshu-up","genzei-2026","furusato","gyakusan"],
 "shitsugyo":["taishokukin","shobyo-teate","nenshu-up","fukugyo"],
 "shobyo-teate":["ikuji-kyugyo","shitsugyo","gesshu","iryohi"],
 "ikuji-kyugyo":["shobyo-teate","gesshu","furusato","nenshu-kabe"],
 "nisa":["furusato","fukugyo","taishokukin"],
 "nenshu-kabe":["gesshu","fukugyo","genzei-2026","furusato"],
 "taishokukin":["shitsugyo","nini-keizoku","nisa","nenkin"],
 "nini-keizoku":["shitsugyo","taishokukin","shobyo-teate","nenshu-kabe"],
 "fukugyo":["furusato","iryohi","nenshu-kabe","nenshu-up"],
 "iryohi":["furusato","fukugyo","","gesshu"],
 "nenkin":["taishokukin","iryohi","nisa",""],
 "jutaku-loan":["furusato","iryohi","","gesshu"],
 "nenshu-400":["nenshu-500","gesshu","furusato","nenshu-up"],
 "nenshu-500":["nenshu-400","furusato","nenshu-up","genzei-2026"],
}
def related(slug):
    rel=RELATED.get(slug) or [x for x in ["","furusato","fukugyo","nenshu-up"] if x!=slug][:3]
    return f'<!--RELATED--><h2>あわせて読みたい</h2>\n<div class="tools">{"".join(PARTS["cards"][x] for x in rel)}</div><!--/RELATED-->'
# 計算結果のすぐ下に置くもの。広告は、A8の「広告掲載URL管理」に登録したページだけに置く。ほかのページはサイト内の案内(promo)
AFTER_CALC={"furusato":PARTS["adFurusato"],"fukugyo":PARTS["adFukugyo"],"iryohi":PARTS["adIryohi"]}
SBAR={"furusato":PARTS["sbarFurusato"],"fukugyo":PARTS["sbarFukugyo"]}
def layout(slug,body):
    """本文の先頭2つの <section class="card">(入力・結果)を横並びにし、広告か案内を挟んで、残りの本文を返す"""
    m=re.match(r'\s*(<section class="card">.*?</section>)\s*(<section class="card[^"]*" aria-live="polite">.*?</section>)(.*)$',body,re.S)
    if not m: raise SystemExit(f"{slug}: 本文は 入力・結果 の2つの <section class=\"card\"> から始めてください")
    a,b,rest=m.groups()
    step=lambda n,t:f'<p class="step"><i>{n}</i>{t}</p>'
    a=a.replace('<section class="card">','<section class="card" aria-label="入力">'+step(1,"条件を入れる"),1)
    b=re.sub(r'(<section[^>]*>)',lambda x:x.group(1)+step(2,"結果を見る"),b,count=1)
    return f'<div class="calc">\n{a}\n{b}\n</div>\n{AFTER_CALC.get(slug) or PARTS["promo"]}',rest.strip()
TW=lambda t:t.replace('<div style="overflow-x:auto">','<div class="tw">')
def page(slug,title,desc,h1,sub,lead,body,script,faq):
    top,rest=layout(slug,TW(body).replace("@AD_KAKUTEI@",PARTS["adKakuteiSlim"]).replace("@AD_FURUSATO@",PARTS["adFurusatoSlim"]))
    faqh="".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faq)
    url=f"https://tedorilabo.com/{slug}/"
    strip=lambda t:re.sub(r"<[^>]+>","",t)
    crumb={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"手取りラボ","item":"https://tedorilabo.com/"},{"@type":"ListItem","position":2,"name":strip(h1),"item":url}]}
    ld=[{"@context":"https://schema.org","@type":"WebApplication","name":f"{title}|手取りラボ","url":url,"description":desc,"applicationCategory":"FinanceApplication","operatingSystem":"All","inLanguage":"ja","offers":{"@type":"Offer","price":"0","priceCurrency":"JPY"},"isPartOf":{"@type":"WebSite","name":"手取りラボ","url":"https://tedorilabo.com/"}}]
    ld[0]["dateModified"]=PAGES[slug]
    ld.append(crumb)
    if faq: ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in faq]})
    ldh="".join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace("</","<\\/")+'</script>' for x in ld)
    ogh=f'<meta property="og:title" content="{title}|手取りラボ"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="手取りラボ"><meta property="og:locale" content="ja_JP">'+PARTS["head"]
    html=f'''<!DOCTYPE html>
<html lang="ja"><head><script async src="https://www.googletagmanager.com/gtag/js?id=G-VL9S5NE377"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-VL9S5NE377');</script><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}|手取りラボ</title><meta name="description" content="{desc}">
<link rel="canonical" href="https://tedorilabo.com/{slug}/">{ogh}{ldh}<style>{style}</style></head><body>
{PARTS["header"]}
<main><div class="hero sub"><div class="wrap hero-in"><p class="crumb"><a href="../">手取りラボ</a> › {PARTS["groups"][slug]}</p><h1>{h1} <small>{sub}</small></h1><div class="mark">{PARTS["icons"][slug]}</div>
<p class="lead">{lead} <span class="badge">更新 {DAY(slug)}</span></p></div></div>
<div class="wrap body">
{top}
<div class="cols"><div class="main">
{rest}
<h2>よくある質問</h2>{faqh}
<details><summary>入力内容は送信される?</summary><p>送信されません。計算はすべてお使いのブラウザの中で行います。</p></details>
<p class="note">本ツールは概算であり、税務上の助言ではありません。正確な金額は税務署・お住まいの自治体・勤務先にご確認ください。</p>
<p class="back"><a href="../">← 手取り計算(トップ)へ</a></p>
</div><div class="side">{related(slug)}</div></div>
</div></main>
{PARTS["footer"]}{SBAR.get(slug,"")}
<script src="../calc.js"></script><script>
(function(){{const $=id=>document.getElementById(id),yen=v=>Math.round(v).toLocaleString("ja-JP")+"円",man=v=>(v/10000).toFixed(1).replace(/\\.0$/,"")+"万円";
const sel=$("pref");if(sel)Object.keys(TedoriCalc.KENPO).forEach(p=>{{const o=document.createElement("option");o.textContent=p;if(p==="東京都")o.selected=true;sel.appendChild(o)}});
{script}
document.querySelectorAll("input,select").forEach(e=>e.addEventListener("input",run));run();}})();
</script>{PARTS["tail"]}</body></html>'''
    os.makedirs(f"../{slug}",exist_ok=True);open(f"../{slug}/index.html","w",encoding="utf-8").write(finish(html,slug))

common_in='''<div class="row"><div><label for="age">年齢</label><input id="age" type="number" inputmode="numeric" value="30"></div>
<div><label for="pref">勤務地</label><select id="pref"></select></div></div>'''

# 1. ふるさと納税上限
page("furusato","ふるさと納税の上限額シミュレーター 2027年分|家族構成別の早見表つき",
 "年収と家族構成を入れるだけで、2027年分(令和9年分)のふるさと納税の控除上限額の目安がわかる無料シミュレーター。防衛特別所得税の開始と特例控除の新しい上限(193万円)を確認済み。独身・夫婦・子どもありの年収別早見表つき。",
 "ふるさと納税の上限額シミュレーター","2027年分・家族構成別にすぐわかる",
 "2027年1月からの寄付は2027年分です。2027年分の所得税(基礎控除は2026年分と同じ)と最新の社会保険料率で、自己負担2,000円で済む寄付額の目安を計算します。上限は2027年の年収で決まるので、見込みの年収を入れてください。<span data-until=\'2027-01-11\'>2026年分のワンストップ特例の申請書は1月10日必着です。間に合わない場合は確定申告で控除を受けられます。</span>",
 '''<section class="card"><label for="inc">額面の年収</label><div class="inc"><input id="inc" type="number" inputmode="numeric" value="500"><b>万円</b></div>'''+common_in+'''
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している</label>
<div class="row"><div><label for="dp">扶養する家族(16歳以上)</label><select id="dp"><option>0</option><option>1</option><option>2</option></select></div>
<div><label for="sd">うち19〜22歳</label><select id="sd"><option>0</option><option>1</option><option>2</option></select></div></div>
<label class="chk" id="c23w" hidden><input id="c23" type="checkbox"> 23歳未満の子を扶養している(15歳以下も含む。年収850万円超の人の「所得金額調整控除」に使います)</label></section>
<section class="card furu" aria-live="polite"><div class="big"><small>控除上限額の目安</small><strong id="res">-</strong><div class="m">住民税の所得割 <b id="sw">-</b>/所得税率 <b id="mr">-</b></div></div>
<p class="note" id="ov" style="color:var(--warn)" hidden></p>
<p class="note">住宅ローン控除・医療費控除・iDeCoなどがある方は上限が下がります。1〜2割ほど余裕をもって寄付するのがおすすめです。15歳以下の子は扶養控除の対象外のため、年収850万円以下なら上限には影響しません。</p></section>
<h2>年収別・家族構成別の上限早見表(東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>独身・共働き</th><th>夫婦(配偶者扶養)</th><th>夫婦+高校生</th><th>夫婦+大学生</th></tr></thead><tbody id="tbl"></tbody></table></div>
@AD_FURUSATO@
<h2>計算の根拠</h2>
<p class="note">・所得税の基礎控除と給与所得控除は、国税庁「令和8年度税制改正による所得税の基礎控除の見直し等について」(2026年分・2027年分に同じ基礎控除を適用)によります。<br>
・2027年分からの防衛特別所得税(基準所得税額の1%)と復興特別所得税の1.1%への引き下げは、財務省「令和8年度税制改正の大綱」によります。上乗せの合計は2.1%で、これまでと同じ割合で計算しています。<br>
・特例控除額の上限193万円(給与収入1億円相当、令和9年寄附分から)は、名古屋市「令和8年度税制改正の大綱(市税関係)」によります。<br>
・住民税は標準税率10%、特例控除は住民税の所得割の20%までとして計算し、社会保険料は協会けんぽの令和8年度の都道府県別料率によります。早見表は給与収入だけの場合の目安です。</p>''',
 '''const c=o=>TedoriCalc.calc(Object.assign({age:+$("age").value,pref:sel.value},o));
function run(){const sd=Math.min(+$("sd").value,+$("dp").value),y=(+$("inc").value||0)*1e4,r=c({income:y,spouse:$("sp").checked,deps:+$("dp").value-sd,specialDeps:sd,child23:$("c23").checked});
$("c23w").hidden=y<=85e5;$("ov").hidden=r.furusatoOver<500;$("ov").textContent=r.furusatoOver<500?"":"所得税率の境目に近い年収です。上限まで寄付して確定申告すると、自己負担が2,000円より約"+(Math.round(r.furusatoOver/100)*100).toLocaleString("ja-JP")+"円多くなる見込みです(ワンストップ特例なら増えません)。";
$("res").textContent=r.furusato?"約"+r.furusato.toLocaleString("ja-JP")+"円":"ほぼメリットなし";$("sw").textContent=yen(r.shotokuwari);$("mr").textContent=(r.marginal*100)+"%";
const lim=$("adlim");if(lim)lim.innerHTML=r.furusato?`上限の目安は<em>約${r.furusato.toLocaleString("ja-JP")}円</em>。この範囲で寄付先をさがせます`:"この年収では控除がほとんどなく、寄付の大半が自己負担になります";}
let h="";for(let y=300;y<=1500;y+=(y<1000?100:250)){const g=o=>{const r=TedoriCalc.calc(Object.assign({income:y*1e4,age:30,pref:"東京都"},o));return r.furusato?r.furusato.toLocaleString("ja-JP")+"円":"-"};
h+=`<tr><td>${y}万円</td><td>${g({})}</td><td>${g({spouse:true})}</td><td>${g({spouse:true,deps:1,child23:true})}</td><td>${g({spouse:true,specialDeps:1})}</td></tr>`}$("tbl").innerHTML=h;''',
 [("2027年分で上限は変わる?","ほとんどの人は2026年分と同じです。所得税の基礎控除(合計所得489万円以下で104万円など)は2026年分と2027年分で同じ金額です。2027年分から所得税に防衛特別所得税(1%)が加わりますが、復興特別所得税が2.1%から1.1%に下がるため、上乗せの合計は2.1%のままです。また2027年の寄付分から、住民税の特例控除に193万円(給与収入1億円相当)の上限ができます(このツールにも反映済み。影響するのは年収がおよそ1億円を超える人です)。社会保険料率は毎年3〜4月に変わるため、2027年分の上限は少し変わることがあります。"),
  ("2025年より上限が下がったのはなぜ?","2026年分は所得税の基礎控除が最大104万円に上がり、所得税率の区分が10%から5%に下がる人がいます。税率が下がると、住民税から引かれる「特例控除」の割合が上がるぶん、上限額(住民税の所得割の20%までで決まる額)は下がります。独身・年収500万円では約6万1,000円から約5万7,000円になります。"),
  ("上限の範囲内なのに自己負担が2,000円を超えることはある?","あります。寄付をすると所得税の課税所得が減るため、税率の境目(課税所得195万・330万・695万・900万円など)をまたぐと、確定申告で戻る所得税が計算より少なくなります。このツールは、その可能性がある年収では超える金額の目安を表示します。ワンストップ特例では所得税の分も住民税から引かれるため、この差は出ません。"),
  ("ワンストップ特例の申請はいつまで?","寄付した翌年の1月10日必着です。2026年分は2027年1月10日、2027年分は2028年1月10日までに、寄付した自治体に届く必要があります。間に合わなかった場合は、確定申告(還付申告)をすれば控除を受けられます。医療費控除などで確定申告をする人は、ワンストップ特例の分も申告書に書いてください。"),
  ("上限を超えて寄付するとどうなる?","上限を超えた分は控除されず、純粋な自己負担になります。損をするわけではありませんが、節税にはなりません。"),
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
<p>「手取りで月30万円ほしい」のように、ほしい手取りから額面を知りたい場合は<a href="../gyakusan/">手取りから額面を逆算</a>するツールを使ってください。</p>
<h2>月給別の手取り早見表(ボーナスなし・東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給(額面)</th><th>手取り(月)</th><th>手取り率</th></tr></thead><tbody id="tbl"></tbody></table></div>''',
 '''function run(){const m=(+$("m").value||0)*1e4,b=(+$("bn").value||0)*1e4,y=m*12+b,r=TedoriCalc.calc({income:y,age:+$("age").value,pref:sel.value}),sh=y?m*12/y:1;
const f=v=>yen(v*sh/12);$("res").textContent=yen((y-r.shakai-r.incomeTax-r.jumin)*sh/12);$("ty").textContent=man(r.tedori);
$("h").textContent=f(r.health);$("p").textContent=f(r.pension);$("k").textContent=f(r.koyo);$("it").textContent=f(r.incomeTax);$("jm").textContent=f(r.jumin);$("yr").textContent=man(y);}
let h="";for(let m=15;m<=80;m+=(m<40?1:m<50?5:10)){const r=TedoriCalc.calc({income:m*12e4,age:30,pref:"東京都"});h+=`<tr><td>${m}万円</td><td>${yen(r.monthly)}</td><td>${(r.tedori/r.income*100).toFixed(1)}%</td></tr>`}$("tbl").innerHTML=h;''',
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

# 4-2. 傷病手当金・出産手当金(2026-12-26)
page("shobyo-teate","傷病手当金・出産手当金はいくら?1日あたりの金額と休んだ間の手取りを計算【2026年版】",
 "月給(標準報酬月額)を入れるだけで、協会けんぽの計算式で傷病手当金・出産手当金の1日あたりの金額と合計額、休んでいる間の手取り(社会保険料・住民税を引いた額)の目安がわかる無料ツール。標準報酬月額別の早見表つき。",
 "傷病手当金・出産手当金の計算","病気・ケガや出産で会社を休んだときの給付と手取り",
 "会社員(協会けんぽの健康保険に加入)が病気やケガ、出産で休み、給与が出ないときに受け取れる給付を、協会けんぽの公式の計算式で計算します。休んでいる間も天引きされる社会保険料と住民税を引いた「手元に残る額」も出します。",
 '''<section class="card"><label for="kind">給付の種類</label><select id="kind"><option value="0">傷病手当金(業務外の病気・ケガで休む)</option><option value="1">出産手当金(出産のために休む)</option></select>
<label for="m">休む前の月給(額面・残業代や通勤手当を含む平均)</label><div class="inc"><input id="m" type="number" inputmode="decimal" value="30"><b>万円</b></div>
<label class="chk"><input id="short" type="checkbox"> 今の会社の健康保険に入って12か月たっていない</label>
<div class="row"><div><label for="age">年齢</label><input id="age" type="number" inputmode="numeric" value="35"></div>
<div><label for="pref">勤務地</label><select id="pref"></select></div></div>
<div id="wS"><label for="dS">連続して休む日数(土日・祝日も含む)</label><div class="inc"><input id="dS" type="number" inputmode="numeric" value="30"><b>日</b></div></div>
<div id="wB" hidden><div class="row"><div><label for="tw">妊娠</label><select id="tw"><option value="42">1人(産前42日)</option><option value="98">双子以上(産前98日)</option></select></div>
<div><label for="late">予定日より遅れた日数</label><div class="inc"><input id="late" type="number" inputmode="numeric" value="0"><b>日</b></div></div></div></div></section>
<section class="card" aria-live="polite"><div class="big"><small id="rl">1日あたりの支給額</small><strong id="res">-</strong><div class="m">支給される日数 <b id="dd">-</b>/合計 <b id="tot">-</b></div></div>
<div class="grid"><div class="kv"><small>標準報酬月額(目安)</small><b id="std">-</b></div><div class="kv"><small>30日分の給付</small><b id="m30">-</b></div>
<div class="kv"><small>休んでいる間も払う社会保険料(月)</small><b id="sh">-</b></div><div class="kv"><small>住民税(月・前年の所得分)</small><b id="jm">-</b></div>
<div class="kv"><small>休んでいる間の手取り(30日あたり)</small><b id="net">-</b></div><div class="kv"><small>ふだんの手取り(月)</small><b id="nor">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>標準報酬月額別の金額早見表(協会けんぽ・2026年)</h2><div style="overflow-x:auto"><table><thead><tr><th>標準報酬月額</th><th>報酬月額(この範囲の月給)</th><th>1日あたり</th><th>30日分</th><th>出産手当金(98日)</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">支給開始日以前の12か月間、同じ標準報酬月額だった場合の金額です。給付は非課税のため、この金額から所得税は引かれません。</p>
<h2>休んでいる間の手取り(30日あたり・東京都・35歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給</th><th>ふだんの手取り</th><th>傷病手当金で休んだ月</th><th>産前産後休業の月</th></tr></thead><tbody id="t2"></tbody></table></div>
<p class="note">傷病手当金の月は、30日分の給付から健康保険・厚生年金の保険料(本人負担分)と住民税を引いた額です。産前産後休業の月は、健康保険・厚生年金の保険料が免除されるため、住民税だけを引いています。住民税は前年もふだんと同じ月給だった場合の金額です。</p>
<h2>傷病手当金と出産手当金のちがい</h2><div style="overflow-x:auto"><table><thead><tr><th></th><th>傷病手当金</th><th>出産手当金</th></tr></thead><tbody>
<tr><td>もらえる人</td><td>業務外の病気・ケガで仕事に就けない被保険者</td><td>出産のために会社を休む被保険者</td></tr>
<tr><td>1日あたりの金額</td><td colspan="2" style="text-align:center">支給開始日以前の12か月の標準報酬月額の平均 ÷ 30 × 2/3</td></tr>
<tr><td>支給される期間</td><td>連続3日の待期のあと、4日目から。支給開始日から通算1年6か月まで</td><td>出産日以前42日(多胎98日)から出産の翌日以後56日まで。予定日より遅れた日数も対象</td></tr>
<tr><td>給与が出たとき</td><td colspan="2" style="text-align:center">給与の日額が給付の日額より少なければ、差額を支給</td></tr>
<tr><td>健康保険・厚生年金の保険料</td><td>払い続ける</td><td>産前産後休業の期間は免除(事業主の申出が必要)</td></tr>
<tr><td>所得税・住民税</td><td colspan="2" style="text-align:center">給付そのものには、かからない(非課税)</td></tr></tbody></table></div>
<p class="note">両方を受けられる期間は出産手当金が優先され、傷病手当金のほうが多い場合は差額が傷病手当金として支給されます。業務上・通勤中のケガや病気は労災保険の対象で、傷病手当金の対象ではありません。</p>
<h2>計算の根拠</h2>
<p class="note">・1日あたりの金額は「支給開始日以前の継続した12か月間の各月の標準報酬月額を平均した額÷30(10円未満四捨五入)×2/3(1円未満四捨五入)」。12か月に満たない場合は、直近の継続した各月の標準報酬月額の平均と、前年度9月30日時点の全被保険者の標準報酬月額の平均(支給開始日が令和7年4月1日以降は32万円)の低いほう(協会けんぽ「病気やケガで会社を休んだとき(傷病手当金)」「出産で会社を休んだとき(出産手当金)」)。このツールでは、今の月給の標準報酬月額が12か月続いたものとして計算します。<br>
・待期3日・通算1年6か月・給与との差額支給・資格喪失後の継続給付の条件は協会けんぽの同ページ、出産手当金と傷病手当金の調整、退職後に老齢年金を受けるときの調整は協会けんぽ福岡支部「令和8年度健康保険委員研修会」資料によります。<br>
・標準報酬月額の等級は、日本年金機構「保険料額表(令和8年度版)」(厚生年金1〜32等級)と協会けんぽの都道府県別保険料額表(健康保険の50等級・上限139万円)によります。<br>
・休んでいる間の社会保険料は、協会けんぽ令和8年度の都道府県別の健康保険料率、介護保険料率1.62%(40〜64歳)、子ども・子育て支援金率0.23%、厚生年金保険料率18.3%の本人負担(半分)です。産前産後休業中の保険料の免除は日本年金機構「厚生年金保険料等の免除(産前産後休業・育児休業等期間)」によります(免除期間は年金額の計算では納付済みとして扱われます)。<br>
・傷病手当金が非課税所得で所得税がかからないことは、国税庁タックスアンサーNo.1400の質疑応答(根拠:健康保険法第62条ほか)によります。出産手当金も同じ健康保険法の保険給付です。住民税は前年の所得にかかるため、休んでいる間も天引きまたは自分での納付が続きます。<br>
・健康保険組合・共済組合に加入している方は、独自の上乗せ(付加給付)がある場合があります。実際の支給額は加入先が決定します。</p>''',
 '''const G=[[58,63],[68,73],[78,83],[88,93],[98,101],[104,107],[110,114],[118,122],[126,130],[134,138],[142,146],[150,155],[160,165],[170,175],[180,185],[190,195],[200,210],[220,230],[240,250],[260,270],[280,290],[300,310],[320,330],[340,350],[360,370],[380,395],[410,425],[440,455],[470,485],[500,515],[530,545],[560,575],[590,605],[620,635],[650,665],[680,695],[710,730],[750,770],[790,810],[830,855],[880,905],[930,955],[980,1005],[1030,1055],[1090,1115],[1150,1175],[1210,1235],[1270,1295],[1330,1355],[1390,1e9]];
function std(w){for(const g of G)if(w<g[1]*1000)return g[0]*1000;return 1390000}
function daily(s){return Math.round(Math.round(s/30/10)*10*2/3)}
function hoken(s,age,p){const hr=TedoriCalc.KENPO[p]/2+TedoriCalc.SHIEN/2+(age>=40&&age<65?TedoriCalc.KAIGO/2:0);return Math.round(s*hr/100)+Math.round(Math.min(Math.max(s,88000),650000)*TedoriCalc.KOSEI/2/100)}
function base(m,age,p){const r=TedoriCalc.calc({income:m*12,age,pref:p});return {jm:Math.round(r.jumin/12),nor:r.monthly}}
function run(){const k=+$("kind").value,m=(+$("m").value||0)*1e4,age=+$("age").value||0,p=sel.value;let s=std(m);const cut=$("short").checked&&s>320000;if(cut)s=320000;
 const d=daily(s);$("wS").hidden=k==1;$("wB").hidden=k!=1;let n;
 if(k==0){const dS=Math.max(0,Math.floor(+$("dS").value||0));n=Math.max(0,dS-3)}else{n=(+$("tw").value)+Math.max(0,Math.floor(+$("late").value||0))+56}
 const b=base(m,age,p),sh=k==1?0:hoken(std(m),age,p),net=d*30-sh-b.jm;
 $("rl").textContent=(k==0?"傷病手当金":"出産手当金")+"の1日あたりの金額";$("res").textContent=yen(d);$("dd").textContent=n+"日";$("tot").textContent=yen(d*n);
 $("std").textContent=yen(s);$("m30").textContent=yen(d*30);$("sh").textContent=k==1?"0円(免除)":yen(sh);$("jm").textContent=yen(b.jm);$("net").textContent=yen(net);$("nor").textContent=yen(b.nor);
 $("msg").textContent=(cut?"加入12か月未満のため、32万円で計算しています(直近の各月の平均が32万円より低い場合はその額)。":"")+(k==0?"最初の連続3日(待期。有給休暇・公休日も含む)は支給されません。給付は支給開始日から通算1年6か月までです。休んでいる間も健康保険・厚生年金の保険料と住民税はかかります。":"出産日以前42日(双子以上は98日)から出産翌日以後56日までのうち、休んだ日が対象です。予定日より早く生まれた場合は、産前の日数が短くなります。この期間は健康保険・厚生年金の保険料が免除されます(会社からの申出が必要)。")}
let h="";[[150,"146,000〜155,000円"],[180,"175,000〜185,000円"],[200,"195,000〜210,000円"],[220,"210,000〜230,000円"],[240,"230,000〜250,000円"],[260,"250,000〜270,000円"],[280,"270,000〜290,000円"],[300,"290,000〜310,000円"],[320,"310,000〜330,000円"],[340,"330,000〜350,000円"],[360,"350,000〜370,000円"],[380,"370,000〜395,000円"],[410,"395,000〜425,000円"],[440,"425,000〜455,000円"],[470,"455,000〜485,000円"],[500,"485,000〜515,000円"],[560,"545,000〜575,000円"],[620,"605,000〜635,000円"],[710,"695,000〜730,000円"],[830,"810,000〜855,000円"],[980,"955,000〜1,005,000円"]].forEach(([v,r])=>{const d=daily(v*1000);h+=`<tr><td>${(v*1000).toLocaleString("ja-JP")}円</td><td>${r}</td><td>${yen(d)}</td><td>${yen(d*30)}</td><td>${yen(d*98)}</td></tr>`});$("tbl").innerHTML=h;
h="";[20,25,30,35,40,50].forEach(v=>{const m=v*1e4,s=std(m),d=daily(s),b=base(m,35,"東京都");h+=`<tr><td>${v}万円</td><td>${yen(b.nor)}</td><td>${yen(d*30-hoken(s,35,"東京都")-b.jm)}</td><td>${yen(d*30-b.jm)}</td></tr>`});$("t2").innerHTML=h;''',
 [("傷病手当金は給料の何割もらえる?","標準報酬月額の3分の2です。月給30万円(標準報酬月額30万円)なら1日6,667円、30日で約20万円です。非課税ですが、休んでいる間も健康保険・厚生年金の保険料と住民税はかかるため、手元に残るのはふだんの手取りの6割ほどになります(下の表を参照)。"),
  ("待期の3日間は有給休暇でもいい?","はい。協会けんぽによると、待期には有給休暇や土日・祝日などの公休日も含まれます。連続した3日間で待期が完成し、4日目から支給の対象になります。有給休暇で給与が出た日は、傷病手当金は支給されません(給与が日額より少なければ差額)。"),
  ("会社を辞めたあとも傷病手当金はもらえる?","退職日の前日までに継続して1年以上の被保険者期間(任意継続の期間などを除く)があり、退職日に傷病手当金を受けているか受けられる状態なら、退職後も続けて受けられます。退職日に出勤すると、続けて受けることはできません。"),
  ("出産手当金と出産育児一時金は別のもの?","別の制度です。出産手当金は会社を休んで給与が出ない間の生活を支える給付、出産育児一時金は出産の費用にあてる給付です。会社員本人が出産する場合は、条件を満たせば両方受け取れます。"),
  ("傷病手当金をもらうと翌年の税金は?","傷病手当金は非課税で、年収(給与収入)には含まれません。そのため休んだ年の給与収入が減ると、翌年度の住民税は下がります。")])

# 4-3. 育児休業給付金(2026-12-29)
page("ikuji-kyugyo","育児休業給付金はいくら?育休中の手取りを月給から計算【2026年8月改定の上限額】",
 "休業前の月給と育休の期間を入れるだけで、育児休業給付金(67%・181日目から50%)と出生後休業支援給付金(13%・28日)の金額、育休中の手取り(社会保険料免除・住民税を引いた額)の目安がわかる無料ツール。2026年8月改定の上限額・下限額で計算し、月給別の早見表つき。",
 "育児休業給付金の計算","育休中にもらえる額と、手元に残る額",
 "雇用保険に加入している会社員が育児休業を取ったときの給付を、厚生労働省・ハローワークの計算式と2026年8月1日からの上限額で計算します。育休中は健康保険・厚生年金の保険料が免除され、給付に所得税はかかりませんが、住民税(前年の所得分)はかかるため、それを引いた「手元に残る額」も出します。",
 '''<section class="card"><label for="m">休業前6か月の月給の平均(額面・残業代や通勤手当を含む。賞与は除く)</label><div class="inc"><input id="m" type="number" inputmode="decimal" value="30"><b>万円</b></div>
<div class="row"><div><label for="who">育休を取る人</label><select id="who"><option value="0">母(産後休業のあとから)</option><option value="1">父(子の出生から)</option></select></div>
<div><label for="mon">育休の期間</label><div class="inc"><input id="mon" type="number" inputmode="numeric" value="10"><b>か月</b></div></div></div>
<label class="chk"><input id="sup" type="checkbox" checked> 出生後休業支援給付金の対象(本人と配偶者がそれぞれ14日以上育休を取る。配偶者が専業主婦(夫)・ひとり親などは本人だけで可)</label>'''+common_in+'''</section>
<section class="card" aria-live="polite"><div class="big"><small>育休1〜6か月目の給付(1か月あたり)</small><strong id="res">-</strong><div class="m">7か月目から <b id="r50">-</b>/期間の合計 <b id="tot">-</b></div></div>
<div class="grid"><div class="kv"><small>休業開始時賃金日額</small><b id="wd">-</b></div><div class="kv"><small>出生後休業支援給付金(28日分)</small><b id="sp">-</b></div>
<div class="kv"><small>育休中の手取り(1〜6か月目・月)</small><b id="n67">-</b></div><div class="kv"><small>育休中の手取り(7か月目から・月)</small><b id="n50">-</b></div>
<div class="kv"><small>ふだんの手取り(月)</small><b id="nor">-</b></div><div class="kv"><small>育休中も払う住民税(月)</small><b id="jm">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>月給別の育児休業給付金 早見表(2026年8月〜2027年7月)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給(額面)</th><th>賃金日額</th><th>1〜6か月目(月・67%)</th><th>7か月目から(月・50%)</th><th>出生後休業支援給付金(28日)</th><th>10か月の合計</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">休業前6か月の月給が毎月同じで、育休の1か月(支給単位期間)を30日とした金額です。「10か月の合計」は、出生後休業支援給付金(28日分)を含みます。月給49万6,200円を超える分は給付に反映されません(上限額)。</p>
<h2>ふだんの手取りと育休中の手取り(東京都・30歳)</h2><div style="overflow-x:auto"><table><thead><tr><th>月給</th><th>ふだんの手取り</th><th>育休1〜6か月目</th><th>割合</th><th>7か月目から</th><th>割合</th></tr></thead><tbody id="t2"></tbody></table></div>
<p class="note">育休中の手取りは、給付(30日分)から住民税(前年もふだんと同じ月給だった場合)を引いた額です。健康保険・厚生年金の保険料は免除、雇用保険料は給与が出ないためかからず、給付は非課税で所得税もかかりません。出生後休業支援給付金を受ける月は、さらに最大6万205円増えます。</p>
<h2>育休中にもらえる給付の一覧(2026年8月1日から)</h2><div style="overflow-x:auto"><table><thead><tr><th>給付</th><th>計算式</th><th>上限額</th><th>主な条件</th></tr></thead><tbody>
<tr><td>育児休業給付金</td><td>賃金日額 × 支給日数 × 67%(育休開始から181日目以降は50%)</td><td>30日で332,454円(50%は248,100円)</td><td>原則、子が1歳になるまでの育児休業(保育所に入れないなどの場合は最長2歳まで)</td></tr>
<tr><td>出生時育児休業給付金(産後パパ育休)</td><td>賃金日額 × 休業日数(28日まで) × 67%</td><td>28日で310,290円</td><td>子の出生後8週間以内に取る出生時育児休業</td></tr>
<tr><td>出生後休業支援給付金</td><td>賃金日額 × 休業日数(28日まで) × 13%</td><td>28日で60,205円</td><td>父は子の出生後8週間以内、母は産後休業後8週間以内に、本人と配偶者がそれぞれ通算14日以上の育休(配偶者の育休を要件としない場合あり)</td></tr>
</tbody></table></div>
<p class="note">賃金日額は「休業開始前の直近6か月に支払われた賃金の総額÷180」で、上限16,540円・下限3,203円(2027年7月31日までの額)。67%の給付と出生後休業支援給付金の13%を合わせると給付率80%になり、社会保険料の免除と非課税を合わせて、厚生労働省は「手取り10割相当」と説明しています。母の産前産後休業の期間は、育児休業給付金ではなく健康保険の出産手当金の対象です(<a href="../shobyo-teate/">出産手当金の計算</a>)。</p>
<h2>計算の根拠</h2>
<p class="note">・賃金日額(休業開始前直近6か月の賃金総額÷180。臨時の賃金と3か月を超える期間ごとの賃金=賞与などを除く)、上限16,540円・下限3,203円、各給付の計算式と上限額・下限額(育児休業給付金:67%で332,454円/64,380円、50%で248,100円/48,045円。出生時育児休業給付金310,290円。出生後休業支援給付金60,205円/11,658円)、出生後休業支援給付金の要件、育休中の就業(10日・80時間まで)と賃金が出た場合の減額は、都道府県労働局・ハローワーク「育児休業等給付の内容と支給申請手続」(2026(令和8)年8月1日改訂版)によります。<br>
・支給限度額の変更(育児休業給付金の賃金月額の上限483,300円→496,200円、下限90,420円→96,090円)は厚生労働省・都道府県労働局・ハローワークの受給者向けのお知らせ(令和8年8月1日から)、賃金日額の上限16,540円は厚生労働省「雇用保険の基本手当日額の変更」(令和8年8月1日実施)の30歳以上45歳未満の上限額と同じです。<br>
・育休中の健康保険料・厚生年金保険料の免除、給付が非課税であること、給付率80%で「手取り10割相当」となることは、厚生労働省「育児休業を取得される方へ」(2025年4月からの出生後休業支援給付制度の案内)によります。<br>
・このツールでは、育休の1か月を30日とし、1〜6か月目を67%、7か月目からを50%として計算します(実際は育休開始から181日目で切り替わります)。円未満は切り捨てています。住民税・ふだんの手取りは手取りラボの計算(令和8年分所得税・令和9年度住民税・協会けんぽ令和8年度料率)によります。<br>
・2026年12月29日に確認。上限額・下限額は毎年8月1日に改定されます。実際の支給額はハローワークが決定します。</p>''',
 '''const wd=m=>Math.min(Math.max(Math.floor(m/30),3203),16540),k67=d=>Math.floor(d*30*67/100),k50=d=>Math.floor(d*30*50/100),sp=d=>Math.floor(d*28*13/100);
function total(d,mon,s){let t=0;for(let i=1;i<=mon;i++)t+=i<=6?k67(d):k50(d);return t+(s&&mon>0?sp(d):0)}
function base(m,age,p){const r=TedoriCalc.calc({income:m*12,age,pref:p});return {jm:Math.round(r.jumin/12),nor:r.monthly}}
function run(){const m=(+$("m").value||0)*1e4,mon=Math.min(Math.max(Math.round(+$("mon").value||0),0),24),s=$("sup").checked,age=+$("age").value||0,p=sel.value,d=wd(m),b=base(m,age,p);
 $("res").textContent=yen(k67(d));$("r50").textContent=mon>6?yen(k50(d)):"対象外(6か月以内)";$("tot").textContent=yen(total(d,mon,s));
 $("wd").textContent=yen(d);$("sp").textContent=s?yen(sp(d)):"対象外";$("n67").textContent=yen(k67(d)-b.jm);$("n50").textContent=yen(k50(d)-b.jm);$("nor").textContent=yen(b.nor);$("jm").textContent=yen(b.jm);
 const t=[];if(m/30>16540)t.push("月給が上限(賃金月額496,200円)を超えるため、上限額で計算しています。");if(m>0&&m/30<3203)t.push("月給が下限(賃金月額96,090円)より低いため、下限額で計算しています。");
 t.push($("who").value=="1"?"父は子の出生日から育休を取れます。出生後8週間以内の最大28日は、産後パパ育休(出生時育児休業給付金・67%)として取ることもできます。":"母は出産翌日から56日間が産後休業(健康保険の出産手当金の対象)で、育休はその翌日からです。子が1歳になるまで取ると約10か月です。");
 if(mon>12)t.push("1歳を超える育休の延長は、保育所に入れないなどの場合に限られます(最長2歳まで)。");
 t.push("育休中は健康保険・厚生年金の保険料が免除され、給付は非課税です。住民税は前年の所得にかかるため、育休中も払います。");$("msg").textContent=t.join(" ")}
let h="";[15,18,20,22,25,28,30,35,40,45,50,60].forEach(v=>{const d=wd(v*1e4);h+=`<tr><td>${v}万円</td><td>${yen(d)}</td><td>${yen(k67(d))}</td><td>${yen(k50(d))}</td><td>${yen(sp(d))}</td><td>${man(total(d,10,true))}</td></tr>`});$("tbl").innerHTML=h;
h="";const pc=(a,b)=>Math.round(a/b*100)+"%";[20,25,30,35,40,50].forEach(v=>{const m=v*1e4,d=wd(m),b=base(m,30,"東京都"),a=k67(d)-b.jm,c=k50(d)-b.jm;h+=`<tr><td>${v}万円</td><td>${yen(b.nor)}</td><td>${yen(a)}</td><td>${pc(a,b.nor)}</td><td>${yen(c)}</td><td>${pc(c,b.nor)}</td></tr>`});$("t2").innerHTML=h;''',
 [("育児休業給付金は月給の何割もらえる?","休業前の賃金(賞与を除く)の67%です。育休開始から181日目以降は50%になります。月給30万円なら1〜6か月目は月20万1,000円、7か月目からは月15万円です。社会保険料が免除され非課税のため、手元に残る額はふだんの手取りの約8割(1〜6か月目)になります(上の表を参照)。"),
  ("「手取り10割」になるのはどんなとき?","出生後休業支援給付金(13%)を受けられる最大28日間です。父は子の出生後8週間以内、母は産後休業後8週間以内に、本人と配偶者がそれぞれ14日以上の育休を取ると、67%と合わせて給付率80%になり、厚生労働省は社会保険料の免除・非課税と合わせて手取り10割相当と説明しています。配偶者が専業主婦(夫)の場合やひとり親の場合などは、配偶者の育休は要件になりません。"),
  ("育児休業給付金に税金はかかる?","所得税はかかりません(非課税)。住民税は前年の所得にかかるため、育休中も払います。給与天引きができない期間は、会社が立て替える・普通徴収に切り替えるなど扱いが分かれるので、勤務先に確認してください。給付は収入に含まれないため、育休を取った年の翌年度の住民税は下がります。"),
  ("ボーナスは給付額に入る?","入りません。賃金日額は休業開始前の直近6か月に支払われた賃金の総額÷180で、臨時の賃金や3か月を超える期間ごとに支払われる賃金(賞与など)は除かれます。残業代や通勤手当は含まれます。"),
  ("育休中に少し働いてもいい?","支給単位期間(1か月ごと)の就業が10日以下、10日を超える場合は80時間以下なら対象になります。ただし会社から賃金が出ると、その額によって給付が減ったり(賃金と給付の合計が休業前の賃金の80%を超える分)、支給されなかったりします。")])

# 4-4. 任意継続の保険料(2027-01-02)
page("nini-keizoku","任意継続の保険料はいくら?退職後の健康保険料を月給から計算【協会けんぽ・令和8年度】",
 "退職時の月給・年齢・住んでいる都道府県を入れるだけで、協会けんぽの任意継続の保険料(月額・年額・2年間)と在職中の本人負担との差がわかる無料ツール。標準報酬月額の上限32万円、子ども・子育て支援金を反映。都道府県別の早見表つき。",
 "任意継続の保険料計算","退職後も会社の健康保険(協会けんぽ)を続けるといくら?",
 "会社を辞めたあとも、協会けんぽの健康保険に最長2年加入できるのが「任意継続」です。在職中は会社が半分払っていた保険料を全額自分で払うため、金額は大きく変わります。協会けんぽの計算方法で、月々の保険料を計算します。",
 '''<section class="card"><label for="m">退職時の月給(額面・残業代や通勤手当を含む平均)</label><div class="inc"><input id="m" type="number" inputmode="decimal" value="30"><b>万円</b></div>
<div class="row"><div><label for="age">年齢</label><input id="age" type="number" inputmode="numeric" value="45"></div>
<div><label for="pref">住んでいる都道府県</label><select id="pref"></select></div></div></section>
<section class="card" aria-live="polite"><div class="big"><small>任意継続の保険料(月額)</small><strong id="res">-</strong><div class="m">年額 <b id="yr">-</b>/2年間 <b id="y2">-</b></div></div>
<div class="grid"><div class="kv"><small>保険料の計算に使う標準報酬月額</small><b id="std">-</b></div><div class="kv"><small>保険料率(全額・本人負担)</small><b id="rt">-</b></div>
<div class="kv"><small>在職中の本人負担(健康保険・月)</small><b id="cur">-</b></div><div class="kv"><small>在職中より増える額(月)</small><b id="df">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>標準報酬月額別の任意継続の保険料(月額)</h2><p>選んだ都道府県(初期値は東京都)の令和8年度の料率で計算しています。標準報酬月額が32万円を超える人は、すべて32万円の行の金額になります。</p>
<div style="overflow-x:auto"><table><thead><tr><th>標準報酬月額</th><th>報酬月額(この範囲の月給)</th><th>39歳以下・65歳以上</th><th>40〜64歳(介護保険料を含む)</th><th>在職中の本人負担(40〜64歳)</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">任意継続の保険料は、在職中に会社が負担していた分も含めた全額です。在職中の本人負担は、同じ標準報酬月額で在職していた場合の健康保険・介護保険・子ども・子育て支援金の半分で、厚生年金は含みません。</p>
<h2>都道府県別の上限額(標準報酬月額32万円の人の月額)</h2><div style="overflow-x:auto"><table><thead><tr><th>都道府県</th><th>健康保険料率</th><th>39歳以下・65歳以上</th><th>40〜64歳</th></tr></thead><tbody id="t2"></tbody></table></div>
<p class="note">退職時の月給がおおむね31万円以上(標準報酬月額32万円以上)の人は、どれだけ月給が高くても任意継続の保険料はこの金額が上限です。健康保険料率は協会けんぽの各都道府県の料率で、保険料にはこれに子ども・子育て支援金率0.23%を足した率をかけます。</p>
<h2>退職後の健康保険の3つの選び方</h2><div style="overflow-x:auto"><table><thead><tr><th></th><th>任意継続(協会けんぽ)</th><th>国民健康保険</th><th>家族の健康保険の扶養</th></tr></thead><tbody>
<tr><td>保険料の決まり方</td><td>退職時の標準報酬月額(上限32万円)×都道府県の料率。家族を扶養に入れても変わらない</td><td>前年の所得と世帯の加入人数などで、市区町村ごとの計算方法で決まる</td><td>本人の保険料はかからない(収入などの条件あり)</td></tr>
<tr><td>手続きの期限</td><td>資格喪失日(退職日の翌日)から20日以内</td><td>お住まいの市区町村で手続き</td><td>家族の勤務先を通して手続き</td></tr>
<tr><td>加入できる期間</td><td>2年間(本人の申出でやめることもできる)</td><td>ほかの健康保険に入るまで</td><td>条件を満たすあいだ</td></tr>
<tr><td>倒産・解雇などで辞めた場合</td><td>特別な軽減はない</td><td>離職の翌年度末まで、前年の給与所得を30/100として計算する軽減がある</td><td>-</td></tr></tbody></table></div>
<p class="note">国民健康保険料は市区町村で計算方法が違うため、このツールでは計算していません。退職した年の翌年の途中までは前年の高い所得で計算されることが多いので、市区町村の窓口やホームページで国民健康保険料の見込み額を出してもらい、上の任意継続の金額と比べてください。家族の扶養に入れる収入の目安は<a href="../nenshu-kabe/">年収の壁</a>のページで説明しています。</p>
<h2>計算の根拠</h2>
<p class="note">・任意継続の保険料が「退職時の標準報酬月額×お住まいの都道府県の保険料率(40歳以上65歳未満は介護保険料率を含む)」で、標準報酬月額が32万円を超える場合は32万円で計算すること、在職中の事業主負担がなくなり全額を本人が払うこと、保険料が原則2年間変わらないこと(40歳・65歳になったとき、料率・上限が変わったとき、料率の違う都道府県に引っ越したときは変わる)、日割りがないこと、納めた保険料が社会保険料控除の対象になることは、協会けんぽ「よくあるご質問 任意継続 保険料について」によります。<br>
・令和8年度の標準報酬月額の上限32万円(令和7年9月30日時点の全被保険者の平均318,100円=第23級)は、協会けんぽ「令和8年度の任意継続被保険者の標準報酬月額の上限について」によります。<br>
・加入の条件(資格喪失日の前日までに継続して2か月以上の被保険者期間)と20日以内の申出、加入期間2年は協会けんぽ「よくあるご質問 任意継続」の加入条件・加入期間のページ、資格を失う場合(就職してほかの健康保険に入る、保険料を期限までに納めない、本人が脱退を申し出る など)、前納の割引(年4%・複利現価法)、毎月の納付期限(10日)、任意継続の期間中に起きた病気・ケガによる傷病手当金と出産手当金が出ないことは、協会けんぽ「任意継続」の給付と手続きのページによります。<br>
・都道府県別の健康保険料率は協会けんぽ「令和8年度 都道府県単位保険料率」(令和8年3月分から)、介護保険料率1.62%、子ども・子育て支援金率0.23%は協会けんぽの令和8年度の保険料額表(東京都:10.08%/40〜64歳11.70%)によります。標準報酬月額の等級は協会けんぽの保険料額表によります。金額は円未満を四捨五入した概算です。<br>
・国民健康保険の保険料が市町村の条例で決まること、非自発的失業者(雇用保険の特定受給資格者・特定理由離職者)の軽減は、厚生労働省「国民健康保険の保険料・保険税について」によります。<br>
・健康保険組合に加入していた方は、任意継続の上限額や料率が組合ごとに違います。加入していた健康保険組合で確認してください。</p>''',
 '''const G=[[58,63],[68,73],[78,83],[88,93],[98,101],[104,107],[110,114],[118,122],[126,130],[134,138],[142,146],[150,155],[160,165],[170,175],[180,185],[190,195],[200,210],[220,230],[240,250],[260,270],[280,290],[300,310],[320,330],[340,350],[360,370],[380,395],[410,425],[440,455],[470,485],[500,515],[530,545],[560,575],[590,605],[620,635],[650,665],[680,695],[710,730],[750,770],[790,810],[830,855],[880,905],[930,955],[980,1005],[1030,1055],[1090,1115],[1150,1175],[1210,1235],[1270,1295],[1330,1355],[1390,1e9]];
const CAP=320000;
function std(w){for(const g of G)if(w<g[1]*1000)return g[0]*1000;return 1390000}
function rate(p,kaigo){return TedoriCalc.KENPO[p]+TedoriCalc.SHIEN+(kaigo?TedoriCalc.KAIGO:0)}
const pct=v=>(Math.round(v*100)/100).toFixed(2)+"%";
function run(){const m=(+$("m").value||0)*1e4,age=+$("age").value||0,p=sel.value,kaigo=age>=40&&age<65,s0=std(m),s=Math.min(s0,CAP),r=rate(p,kaigo);
 const mo=Math.round(s*r/100),cur=Math.round(s0*r/2/100);
 $("res").textContent=yen(mo);$("yr").textContent=yen(mo*12);$("y2").textContent=yen(mo*24);$("std").textContent=yen(s);$("rt").textContent=pct(r);$("cur").textContent=yen(cur);$("df").textContent=(mo-cur>=0?"+":"")+yen(mo-cur);
 $("msg").textContent=(age>=75?"75歳以上の方は後期高齢者医療制度に加入するため、任意継続には加入できません。":"")+(s0>CAP?"退職時の標準報酬月額は"+yen(s0)+"ですが、任意継続では上限の32万円で計算します。":"")+(age>=65&&age<75?"65歳以上の介護保険料は健康保険とは別に市区町村に納めるため、この金額には含みません。":"")+(age>=35&&age<40?"40歳になる月から介護保険料が加わり、保険料が上がります。":"")+"2年間の合計は、料率や年齢の区分が変わらない場合の目安です。";
 let h="";G.forEach((g,i)=>{const v=g[0]*1000;if(v<150000||v>CAP)return;const lo=i?G[i-1][1]*1000:0;
  h+=`<tr><td>${yen(v)}</td><td>${lo.toLocaleString("ja-JP")}〜${(g[1]*1000).toLocaleString("ja-JP")}円未満</td><td>${yen(Math.round(v*rate(p,false)/100))}</td><td>${yen(Math.round(v*rate(p,true)/100))}</td><td>${yen(Math.round(v*rate(p,true)/2/100))}</td></tr>`});
 $("tbl").innerHTML=h;}
let h2="";Object.keys(TedoriCalc.KENPO).forEach(p=>{h2+=`<tr><td>${p}</td><td>${pct(TedoriCalc.KENPO[p])}</td><td>${yen(Math.round(CAP*rate(p,false)/100))}</td><td>${yen(Math.round(CAP*rate(p,true)/100))}</td></tr>`});$("t2").innerHTML=h2;''',
 [("任意継続の保険料は在職中の2倍になる?","同じ標準報酬月額なら、ほぼ2倍です。在職中は会社と本人で半分ずつ負担していましたが、任意継続では全額を本人が払います。ただし標準報酬月額は上限32万円(令和8年度)で計算するため、退職時の月給が高い人は2倍より少なくなります。"),
  ("任意継続と国民健康保険はどちらが安い?","人によって違います。国民健康保険料は前年の所得と世帯の人数で市区町村ごとに決まるため、前年の年収が高い人や、扶養している家族が多い人は任意継続のほうが安くなることがあります。倒産・解雇などで辞めた人は、前年の給与所得を30/100として計算する国民健康保険の軽減の対象になります。市区町村で国民健康保険料の見込み額を確認して比べてください。"),
  ("任意継続はいつまでに申し込む?","資格喪失日(退職日の翌日)から20日以内に「任意継続被保険者資格取得申出書」を協会けんぽに提出します。20日目が土日・祝日なら翌営業日までです。郵送の場合は20日以内に届いている必要があります。"),
  ("任意継続を途中でやめられる?","やめられます。本人が脱退を申し出たときのほか、就職してほかの健康保険に入ったとき、保険料を納付期限までに納めなかったときも資格を失います。国民健康保険や家族の扶養に切り替えたいときは、先に任意継続の脱退の手続きを確認してください。"),
  ("任意継続の保険料は確定申告で控除できる?","できます。納めた保険料の全額が社会保険料控除の対象です。スマホ決済で納めた場合は領収証書が出ないため、必要な方はコンビニや金融機関で納付してください。")])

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
<tr><td>非課税保有期間</td><td colspan="2" style="text-align:center">無期限</td></tr><tr><td>口座を開ける年齢</td><td>18歳以上(2027年1月からは0歳から)</td><td>18歳以上</td></tr></tbody></table></div>
<h2>2027年1月から:0〜17歳もつみたて投資枠を使える(こどもNISA)</h2>
<div style="overflow-x:auto"><table><thead><tr><th></th><th>0〜17歳</th><th>18歳以上</th></tr></thead><tbody>
<tr><td>使える枠</td><td>つみたて投資枠のみ</td><td>つみたて投資枠+成長投資枠</td></tr><tr><td>年間投資枠</td><td>60万円</td><td>合計360万円</td></tr><tr><td>非課税保有限度額</td><td>600万円</td><td>合計1,800万円</td></tr>
<tr><td>払い出し</td><td>原則できない。12歳以降は、本人の教育費や生活費に充てる場合に所定の書類で非課税の払い出しが可能</td><td>いつでも可能</td></tr></tbody></table></div>
<p>年60万円は毎月5万円です。上の計算で「毎月の積立額」を5万円、積立期間を10年にすると、上限の600万円を使い切った場合の金額がわかります。</p>
<h2>計算の根拠</h2>
<p class="note">・0〜17歳のつみたて投資枠(年60万円・総額600万円・2027年1月から・払い出しの条件)は、日本証券業協会「0歳からNISA口座が開設できるようになります!」と金融庁の令和8年度税制改正の資料によります。<br>
・月利=年利÷12として、毎月の積立と複利を月単位で計算しています。手数料(信託報酬など)は含みません。<br>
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
・保険料率は協会けんぽの都道府県別料率と厚生年金18.3%(本人負担は半分)、標準報酬月額の下限(健康保険5.8万円・厚生年金8.8万円)を使った概算です。住民税は標準税率10%・均等割など5,000円で計算しています。</p>''',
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
page("taishokukin","退職金の手取り計算|100万・500万・1000万・2000万円の早見表つき【勤続年数別】",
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
<h2>勤続年数×退職金額の手取り早見表(従業員の場合)</h2><div style="overflow-x:auto"><table><thead><tr><th>退職金</th><th>勤続2年</th><th>5年</th><th>10年</th><th>20年</th><th>30年</th><th>38年</th></tr></thead><tbody id="tbl"></tbody></table></div>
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
h="";[100,200,300,500,800,1000,1500,2000,2500,3000,4000].forEach(v=>{h+=`<tr><td>${v}万円</td>`+[2,5,10,20,30,38].map(n=>`<td>${man(tx(v*1e4,n,false,false).net)}</td>`).join("")+"</tr>"});$("tbl").innerHTML=h;''',
 [("退職金100万円の手取りはいくら?","勤続3年以上なら100万円がそのまま手取りです。退職所得控除が勤続3年で120万円あり、税金がかからないためです。勤続2年以下の場合は控除が80万円なので、残り20万円の半分の10万円に課税され、所得税5,105円と住民税1万円を引いた約98万5,000円になります。"),
  ("退職金1000万円の手取りはいくら?","勤続25年以上なら退職所得控除が1,150万円以上になり、1,000万円がそのまま手取りです。勤続20年(控除800万円)では、残り200万円の半分の100万円に課税され、所得税約5万1,000円と住民税10万円を引いた約984万9,000円が目安です。"),
  ("退職金に社会保険料はかかる?","退職金(退職一時金)には健康保険料・厚生年金保険料・雇用保険料はかかりません。かかるのは所得税(復興特別所得税を含む)と住民税で、通常は支払時に差し引かれます。"),
  ("確定申告は必要?","会社に「退職所得の受給に関する申告書」を提出していれば、源泉徴収で課税が完了するため原則不要です。提出していない場合は20.42%が差し引かれるため、確定申告で精算します。"),
  ("勤続年数に端数があるときは?","1年未満の端数は1年に切り上げます。たとえば勤続10年2か月なら11年として計算します。")])

# 8. 副業の税金
page("fukugyo","副業の税金はいくら?20万・50万・60万・100万円の早見表と計算 2026年版",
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
<h2>本業の年収×副業の所得で増える税金(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>本業の年収</th><th>副業10万円</th><th>20万円</th><th>30万円</th><th>50万円</th><th>60万円</th><th>80万円</th><th>100万円</th><th>200万円</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">「副業○万円」は収入から経費を引いた所得の金額です。表の金額は所得税(復興特別所得税を含む)と住民税の増加額の合計です。</p>
<h2>副業で年60万円(月5万円)稼いだ場合</h2>
<p>経費を引いた所得が60万円なら、20万円を超えるため所得税の確定申告が必要です。本業の年収ごとに、増える税金と手元に残る金額は次のとおりです(東京都・30歳・独身)。</p>
<div style="overflow-x:auto"><table><thead><tr><th>本業の年収</th><th>増える所得税</th><th>増える住民税</th><th>副業の手取り(60万円のうち)</th></tr></thead><tbody id="t60"></tbody></table></div>
<p>本業の年収が600万円前後の人は、副業を足すと合計所得が489万円を超え、所得税の基礎控除が104万円から67万円に下がることがあります。その場合は、税率から想像するより多く所得税が増えます(<a href="../nenshu-665/">年収665万円の壁</a>)。</p>
@AD_KAKUTEI@
<h2>20万円ルールの整理</h2><div style="overflow-x:auto"><table><thead><tr><th>副業の所得(給与以外)</th><th>所得税の確定申告</th><th>住民税の申告</th></tr></thead><tbody>
<tr><td>20万円以下</td><td>原則不要(医療費控除・ふるさと納税などで確定申告をする場合は、副業の所得も含めて申告)</td><td>必要(確定申告をしない場合、お住まいの市区町村へ申告)</td></tr>
<tr><td>20万円超</td><td>必要</td><td>確定申告をすれば不要(確定申告の内容が市区町村に送られます)</td></tr>
</tbody></table></div>
<p class="note">給与を1か所から受け、年末調整を受けている会社員の場合です。2か所以上から給与を受けている(副業もアルバイトなどの給与)場合は、年末調整をされなかった給与の収入金額と給与以外の所得の合計で20万円を判定します。給与の収入金額が2,000万円を超える方は、副業の有無にかかわらず確定申告が必要です。</p>
<h2>副業の売上と経費を記録するなら</h2><p>上の計算に入れる「収入」と「経費」は、1年分の記録がないと出せません。当サイトの運営者が、仕事の種類ごとに令和8年分の記録用Excel(有料。各980円・買い切り・マクロ不使用)を作っています。税額の目安と、申告書に書く数字まで1つのファイルで出ます。</p>
<div class="tools"><a class="tool" href="https://gyomu-tmpl-lab.booth.pm/items/9336573" rel="noopener"><span><small>ガソリン代・スマホ代の按分つき</small><b>料理の配達員</b></span></a>
<a class="tool" href="https://gyomu-tmpl-lab.booth.pm/items/9366016" rel="noopener"><span><small>在庫と販売手数料の計算つき</small><b>ハンドメイド作家</b></span></a>
<a class="tool" href="https://gyomu-tmpl-lab.booth.pm/items/9355628" rel="noopener"><span><small>原稿料の源泉徴収に対応</small><b>ライター・デザイナー</b></span></a>
<a class="tool" href="https://gyomu-tmpl-lab.booth.pm/items/9317555" rel="noopener"><span><small>引かれた源泉徴収の還付の目安つき</small><b>業務委託スタッフ</b></span></a></div>
<p class="note">販売と決済はBOOTH(pixiv)で行います。<a href="https://gyomu-tmpl-lab.booth.pm/" rel="noopener">ほかの職種のノートを見る</a>。無料で十分な方は、国税庁の「確定申告書等作成コーナー」だけでも申告できます。</p>
<h2>計算の根拠</h2>
<p class="note">・確定申告が必要な人の基準(給与を1か所から受けていて、給与所得・退職所得以外の所得金額の合計額が20万円を超える人など)は、国税庁タックスアンサーNo.1900「給与所得者で確定申告が必要な人」によります。<br>
・20万円以下で確定申告をしない場合も住民税の申告が必要なことは、横浜市「給与以外に副収入がある場合の住民税の申告は」・名古屋市「市民税・県民税の申告に関するQ&A」(住民税には所得税のような申告の省略範囲はない)によります。<br>
・所得税・住民税は、トップページと同じ計算(令和8年分の所得税:基礎控除・給与所得控除の改正後、復興特別所得税2.1%/令和9年度の住民税:標準税率10%・均等割など5,000円/2026年度の協会けんぽ・厚生年金・雇用保険の料率)で、副業の所得を本業の給与所得に加えた場合と加えない場合の差を出しています。合計所得金額が489万円を超えると所得税の基礎控除が小さくなる影響も含みます。<br>
・青色申告特別控除、副業での損失と他の所得との損益通算、源泉徴収された税額の精算は計算に含みません。</p>''',
 '''function df(y,s,age,p){const a=TedoriCalc.calc({income:y,age,pref:p}),b=TedoriCalc.calc({income:y,age,pref:p,extra:s});return {a,b,i:b.incomeTax-a.incomeTax,j:b.jumin-a.jumin}}
function run(){const y=(+$("inc").value||0)*1e4,rv=(+$("sr").value||0)*1e4,ex=(+$("ex").value||0)*1e4,s=Math.max(0,rv-ex),r=df(y,s,+$("age").value,sel.value),t=r.i+r.j;
 $("res").textContent=yen(t);$("net").textContent=yen(rv-ex-t);$("rt").textContent=s?(t/s*100).toFixed(1)+"%":"-";
 $("so").textContent=yen(s);$("mr").textContent=(r.b.marginal*100)+"%";$("it").textContent=yen(r.i);$("jm").textContent=yen(r.j);
 const lim=$("adlim");if(lim)lim.innerHTML=s>200000?"この副業は<em>確定申告が必要</em>。会計ソフトで準備できます":"副業の確定申告は、会計ソフトで準備できます";
 $("judge").textContent=s>200000?"副業の所得が20万円を超えるため、所得税の確定申告が必要です(翌年2月16日〜3月15日が原則の期間)。確定申告をすれば、住民税の申告は別にしなくてかまいません。":s>0?"副業の所得が20万円以下のため、ほかに申告する理由がなければ所得税の確定申告は不要です。ただし住民税には20万円ルールがないため、お住まいの市区町村に住民税の申告が必要です。医療費控除やふるさと納税(6自治体以上)などで確定申告をする場合は、副業の所得も含めて申告します。":"副業の所得がない(収入が経費以下)の場合、増える税金はありません。";}
let h="";[300,400,500,600,800,1000].forEach(y=>{h+=`<tr><td>${y}万円</td>`+[10,20,30,50,60,80,100,200].map(s=>{const r=df(y*1e4,s*1e4,30,"東京都");return `<td>${yen(r.i+r.j)}</td>`}).join("")+"</tr>"});$("tbl").innerHTML=h;
h="";[300,400,500,600,700,800,1000].forEach(y=>{const r=df(y*1e4,6e5,30,"東京都");h+=`<tr><td>${y}万円</td><td>${yen(r.i)}</td><td>${yen(r.j)}</td><td>${yen(6e5-r.i-r.j)}</td></tr>`});$("t60").innerHTML=h;''',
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
@AD_KAKUTEI@
<h2>2027年(令和9年分)からのセルフメディケーション税制の見直し</h2>
<p>令和8年度の税制改正で、セルフメディケーション税制の対象に消化器官用薬、生薬を含む鎮咳去痰薬、OTC検査薬などが加わり、やせることや美容が目的で使われるおそれのある医薬品は対象から外れます。スイッチOTC医薬品の適用期限はなくなり、それ以外の医薬品は5年延長されます。これらは2027年(令和9年)以降に購入した分から適用されるため、2026年分の申告は今までどおりの対象品目で計算します。</p>
<h2>計算の根拠</h2>
<p class="note">・医療費控除の計算(10万円・総所得金額等の5%・上限200万円)は国税庁タックスアンサーNo.1120「医療費を支払ったとき(医療費控除)」、対象になる医療費・ならないものはNo.1122「医療費控除の対象となる医療費」によります。<br>
・セルフメディケーション税制(1万2,000円を超える部分・上限8万8,000円、一定の取組の要件、通常の医療費控除と併用できないこと、選択の変更ができないこと)はNo.1129「セルフメディケーション税制(特定一般用医薬品等購入費を支払ったときの医療費控除の特例)」によります。<br>
・還付申告の提出期間はNo.2030「還付申告」によります。2027年以降の見直しは厚生労働省「令和8年度 税制改正の概要(厚生労働省関係)」によります。<br>
・税額はトップページと同じ計算(令和8年分の所得税:改正後の基礎控除・給与所得控除、復興特別所得税2.1%/令和9年度の住民税:標準税率10%・均等割など5,000円/2026年度の協会けんぽ・厚生年金・雇用保険の料率)です。住宅ローン控除・iDeCo・生命保険料控除などほかの控除があると戻る額は変わります。源泉徴収された所得税より多くは戻りません。</p>''',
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

page("nenkin","年金の手取りはいくら?100万・200万・260万円などの早見表と計算 2026年分",
 "年金の年額と年齢を入れるだけで、公的年金等控除・所得税・住民税と年金の手取り(年額・月額・2か月ごとの振込額)の目安がわかる無料ツール。2026年分(令和8年分)の基礎控除の引き上げ、確定申告不要制度と住民税非課税の目安も判定します。",
 "年金の手取り計算","公的年金等控除と所得税・住民税から、年金の手取りを計算",
 "老齢年金(国民年金・厚生年金・企業年金など)は「雑所得」として課税され、年齢と年金額に応じた「公的年金等控除」が差し引かれます。2026年分(令和8年分)の所得税と2027年度の住民税で、年金の手取りを計算します。",
 '''<section class="card"><label for="nk">公的年金等の収入(年額・額面。2か所以上ある場合は合計)</label><div class="inc"><input id="nk" type="number" inputmode="decimal" value="200"><b>万円</b></div>
<div class="row"><div><label for="ag">年齢(2026年12月31日時点)</label><select id="ag"><option value="65">65歳以上(昭和37年1月1日以前生まれ)</option><option value="64">65歳未満(昭和37年1月2日以後生まれ)</option></select></div>
<div><label for="sp">配偶者</label><select id="sp"><option value="0">扶養していない・いない</option><option value="1">扶養している(70歳未満)</option><option value="2">扶養している(70歳以上)</option></select></div></div>
<label for="sk">年金から天引き・自分で払った社会保険料(年額。介護保険料・国民健康保険料・後期高齢者医療保険料など)</label><div class="inc"><input id="sk" type="number" inputmode="numeric" value="0"><b>円</b></div>
<p class="note" style="margin:6px 0 0"><button type="button" id="kgb" style="font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--accent)">介護保険料の全国平均(年74,700円)を入れる</button></p>
<label for="ot">年金以外の所得(給与所得・事業所得など。収入ではなく所得)</label><div class="inc"><input id="ot" type="number" inputmode="decimal" value="0"><b>万円</b></div></section>
<section class="card" aria-live="polite"><div class="big"><small>年金の手取り(年額の目安)</small><strong id="res">-</strong><div class="m">月あたり <b id="rm">-</b>/2か月ごとの振込 <b id="r2">-</b></div></div>
<div class="grid"><div class="kv"><small>公的年金等控除</small><b id="kj">-</b></div><div class="kv"><small>年金の雑所得</small><b id="zs">-</b></div>
<div class="kv"><small>所得税(復興特別所得税を含む)</small><b id="it">-</b></div><div class="kv"><small>住民税(年)</small><b id="jm">-</b></div>
<div class="kv"><small>社会保険料(入力額)</small><b id="sh">-</b></div><div class="kv"><small>手取り率</small><b id="rt">-</b></div></div>
<h3 style="font-size:15px;margin:14px 0 6px">確定申告と住民税の判定</h3><ul id="jd" style="margin:0;padding-left:1.2em;font-size:14px;line-height:1.7"></ul>
<p class="note">介護保険料・国民健康保険料・後期高齢者医療保険料は、お住まいの市区町村と所得によって大きく違うため、このツールでは自動計算しません。年金の「振込通知書」や「源泉徴収票」に書かれた天引き額(年額)を入れてください。0円のままだと、社会保険料を引く前の金額になります。</p></section>
<h2>年金収入別の税金と手取り(65歳以上・単身・東京都など1級地)</h2><div style="overflow-x:auto"><table><thead><tr><th>年金(年額)</th><th>所得税</th><th>住民税</th><th>税引き後(年)</th><th>介護保険料も引いた額(年)</th><th>介護保険料も引いた額(月)</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">「税引き後」は社会保険料を0円とした金額です。右の2列は、65歳以上の介護保険料を全国平均の月6,225円(年74,700円。2024〜2026年度)とした場合で、介護保険料は所得と市区町村で変わります。国民健康保険料・後期高齢者医療保険料は含まないため、実際の手取りはさらに少なくなります。</p>
<h2>65歳未満で年金を受け取る場合(単身・社会保険料0円)</h2><div style="overflow-x:auto"><table><thead><tr><th>年金(年額)</th><th>所得税</th><th>住民税</th><th>税引き後(年)</th><th>税引き後(月)</th></tr></thead><tbody id="t64"></tbody></table></div>
<p class="note">65歳未満は公的年金等控除が60万円から(65歳以上は110万円から)のため、同じ年金額でも税金が多くなります。</p>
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
・65歳以上の介護保険料の全国平均(月6,225円)は、厚生労働省「第9期計画期間における介護保険の第1号保険料について」(令和6〜8年度)によります。<br>
・住民税が非課税になる年金収入の目安は、日本年金機構「住民税の非課税限度額基準について」(2026年9月3日更新)によります。<br>
・住民税は標準税率10%と、均等割4,000円・森林環境税1,000円の合計5,000円で計算しています。寡婦・ひとり親・障害者控除、生命保険料控除などは含みません。</p>''',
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
$("kgb").addEventListener("click",()=>{$("sk").value=74700;run()});
let h="";[80,100,120,140,150,155,160,170,180,190,200,210,220,230,240,250,260,270,280,290,300,320,350,400,500].forEach(m=>{const x=nk(m*1e4,true,0,0,0),k=nk(m*1e4,true,74700,0,0);h+=`<tr><td>${m}万円</td><td>${yen(x.r.incomeTax)}</td><td>${yen(x.r.jumin)}</td><td>${yen(x.net)}</td><td>${yen(k.net)}</td><td>${yen(k.net/12)}</td></tr>`});$("tbl").innerHTML=h;
h="";[60,80,100,120,150,180,200,250,300].forEach(m=>{const x=nk(m*1e4,false,0,0,0);h+=`<tr><td>${m}万円</td><td>${yen(x.r.incomeTax)}</td><td>${yen(x.r.jumin)}</td><td>${yen(x.net)}</td><td>${yen(x.net/12)}</td></tr>`});$("t64").innerHTML=h;''',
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
・所得税は令和8年分(基礎控除は合計所得489万円以下で104万円、489万円超655万円以下で67万円、給与所得控除の最低額74万円)、住民税は令和9年度分(基礎控除43万円・標準税率10%、均等割4,000円と森林環境税1,000円の合計5,000円)で計算しています。財務省「令和8年度税制改正の大綱の概要」、国税庁「令和8年分 年末調整のしかた」によります。<br>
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


# 年収アップ(もとは手書きページ。2026-12-22 から make.py で生成)
page("nenshu-up","年収が上がると手取りはいくら増える?2026年版 年収アップ手取りシミュレーター",
 "今の年収と転職・昇給後の年収を入れるだけで、手取りが年間・月あたりいくら増えるかを2026年の税制・社会保険料率で計算。年収50万円アップで手取りは何万円増えるか、増えにくい年収帯(665万円の壁)もわかります。",
 "年収が上がると手取りはいくら増える?","転職・昇給前に、本当に増える金額をチェック",
 "年収が上がっても、税金と社会保険料も増えるので手取りは同じだけ増えません。2026年の税制・料率で、実際に増える金額を計算します。",
 """<section class="card"><div class="row"><div><label for="a">今の年収</label><div class="inc"><input id="a" type="number" inputmode="numeric" value="400"><b>万円</b></div></div>
<div><label for="b">上がった後の年収</label><div class="inc"><input id="b" type="number" inputmode="numeric" value="500"><b>万円</b></div></div></div>"""+common_in+"""</section>
<section class="card" aria-live="polite"><div class="big"><small>手取りの増加(年間)</small><strong id="up">-</strong><div class="m">月あたり <b id="upm">-</b>(額面アップ分の <b id="keep">-</b>が手元に残る)</div></div>
<div class="grid"><div class="kv"><small>今の手取り</small><b id="ta">-</b></div><div class="kv"><small>上がった後の手取り</small><b id="tb">-</b></div>
<div class="kv"><small>社会保険料の増加</small><b id="ds">-</b></div><div class="kv"><small>税金の増加</small><b id="dt">-</b></div>
<div class="kv"><small>ふるさと納税上限(今)</small><b id="fa">-</b></div><div class="kv"><small>ふるさと納税上限(後)</small><b id="fb">-</b></div></div></section>
<h2>年収アップ別・手取りの増え方(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収の変化</th><th>手取りの増加(年)</th><th>月あたり</th><th>手元に残る割合</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">賞与なし・協会けんぽ加入の概算です。住民税は翌年から上がるため、上がった年は手取りの増え方が一時的に大きく見えることがあります。</p>
<h2>増えにくい年収帯:665万円前後</h2>
<p>2026年分と2027年分の所得税は、年収665万5,556円(給与だけの場合)を超えると基礎控除が104万円から67万円に下がります。東京都・30歳・独身なら、年収655万円から675万円に20万円上がっても、手取りは1年で約10.2万円しか増えません。昇給や残業でこの年収をまたぐ人は、<a href="../nenshu-665/">年収665万円の壁</a>で自分の条件の差を確認してください。</p>""",
 """const c=(y,age,pref)=>TedoriCalc.calc({income:y*10000,age,pref}),sg=v=>v>=0?"+":"";
function run(){const age=+$("age").value,p=sel.value,A=c(+$("a").value||0,age,p),B=c(+$("b").value||0,age,p),d=B.tedori-A.tedori,gross=B.income-A.income;
 $("up").textContent=sg(d)+man(d);$("upm").textContent=sg(d)+yen(d/12);$("keep").textContent=gross>0?(d/gross*100).toFixed(0)+"%":"-";
 $("ta").textContent=man(A.tedori);$("tb").textContent=man(B.tedori);$("ds").textContent=yen(B.shakai-A.shakai);$("dt").textContent=yen(B.incomeTax+B.jumin-A.incomeTax-A.jumin);$("fa").textContent=yen(A.furusato);$("fb").textContent=yen(B.furusato);}
let h="";[[300,350],[350,400],[400,450],[400,500],[450,500],[500,550],[500,600],[600,650],[650,700],[600,700],[700,800],[800,1000]].forEach(([x,y])=>{const d=c(y,30,"東京都").tedori-c(x,30,"東京都").tedori;h+=`<tr><td>${x}万→${y}万円</td><td>+${man(d)}</td><td>+${yen(d/12)}</td><td>${(d/(y-x)/100).toFixed(0)}%</td></tr>`});$("tbl").innerHTML=h;""",
 [("年収が上がって手取りが減ることはある?","あります。会社員では、年収が665万5,556円を少し超えたとき(所得税の基礎控除が37万円下がる。2026年分・2027年分)と、パートなどで社会保険に新しく入るときです。665万円の壁は、東京都・30歳・独身なら年収671万円まで上がれば、超える前の手取りに戻ります。"),
  ("年収が50万円上がると手取りはいくら増える?","年収400万円から450万円なら約37.7万円(月あたり約3.1万円)です。年収650万円から700万円では約29.4万円に下がります。基礎控除が下がり、所得税率も10%から20%の範囲に入るためです(東京都・30歳・独身)。")])

# 手取りから額面を逆算
page("gyakusan","手取りから額面を逆算|手取り20万・25万・30万円に必要な月給と年収【2026年版】",
 "ほしい手取り(月または年)を入れるだけで、必要な額面の月給と年収を逆算する無料ツール。手取り15万〜100万円の早見表、賞与あり・なし、年齢・都道府県・扶養にも対応。2026年の税制と協会けんぽの料率で計算します。",
 "手取りから額面を逆算","手取り30万円ほしいなら、額面はいくら必要?",
 "転職の希望年収や求人票の月給を考えるときに、「手取りでいくらほしいか」から必要な額面を計算します。税金と社会保険料は年収によって率が変わるため、手取りを0.8で割る方法よりも正確に出せます。",
 """<section class="card"><div class="row"><div><label for="t">ほしい手取り</label><div class="inc"><input id="t" type="number" inputmode="decimal" value="30"><b>万円</b></div></div>
<div><label for="un">期間</label><select id="un"><option value="m">月の手取り</option><option value="y">年の手取り</option></select></div></div>
<label for="bn">賞与(年間)</label><select id="bn"><option value="0">なし</option><option value="2">月給の2か月分</option><option value="3">月給の3か月分</option><option value="4">月給の4か月分</option><option value="5">月給の5か月分</option></select>"""+common_in+"""
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している(配偶者控除)</label>
<label for="dp">扶養する家族(16〜18歳・23歳以上)</label><select id="dp"><option>0</option><option>1</option><option>2</option></select></section>
<section class="card" aria-live="polite"><div class="big"><small>必要な額面の月給</small><strong id="res">-</strong><div class="m">額面の年収 <b id="yr">-</b>/手取り率 <b id="rt">-</b></div></div>
<div class="grid"><div class="kv"><small>年間の手取り</small><b id="ty">-</b></div><div class="kv"><small>賞与(額面・年間)</small><b id="by">-</b></div>
<div class="kv"><small>社会保険料(年)</small><b id="sh">-</b></div><div class="kv"><small>所得税+住民税(年)</small><b id="tx">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>月の手取りから見る、必要な月給と年収(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>月の手取り</th><th>月給(賞与なし)</th><th>年収(賞与なし)</th><th>月給(賞与4か月)</th><th>年収(賞与4か月)</th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">「賞与4か月」は、月の手取りのほかに月給4か月分の賞与が別に出る場合です。同じ月の手取りでも年収が高くなって税率が上がるため、必要な月給は賞与なしより少し高くなります。</p>
<h2>年の手取りから見る、必要な年収</h2><div style="overflow-x:auto"><table><thead><tr><th>年の手取り</th><th>必要な年収</th><th>手取り率</th></tr></thead><tbody id="t2"></tbody></table></div>
<h2>同じ手取りでも、条件で必要な額面は変わる</h2><div style="overflow-x:auto"><table><thead><tr><th>条件</th><th>手取り月20万円</th><th>月25万円</th><th>月30万円</th><th>月40万円</th></tr></thead><tbody id="t3"></tbody></table></div>
<p class="note">金額は賞与なしの場合に必要な年収です。40歳から介護保険料が加わるため、必要な額面が上がります。配偶者控除・扶養控除があると税金が減るため、必要な額面は下がります。</p>
<h2>「手取り÷0.8」はどこまで使える?</h2>
<p>目安としてよく使われる「手取り÷0.8」は、月の手取りが23万円前後(年収345万円前後)ならほぼ合います。それより手取りが多いと額面が足りなくなります。たとえば月の手取り50万円は、0.8で割ると62.5万円ですが、実際には月給約67.2万円が必要です。年収が上がるほど所得税率が上がるためです。手取り月30万円の場合も、0.8で割ると37.5万円、計算では約38万円と5,000円ほど違います。</p>
<h2>求人票や内定の条件と比べるときの注意</h2>
<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li><b>入社1年目と2年目で手取りが変わります。</b>住民税は前年の所得にかかるため、前年に収入がなかった人は1年目の住民税がなく、その分手取りが多くなります。このツールは住民税を払う年の金額です。</li>
<li><b>求人票の月給に固定残業代や手当が含まれていないか確認してください。</b>通勤手当は税金がかからない範囲でも社会保険料の計算には入るため、手取りが少し減ります。</li>
<li><b>会社の健康保険組合によって保険料率が違います。</b>このツールは協会けんぽの都道府県別料率で計算しています。</li></ul>
<h2>計算の根拠</h2>
<p class="note">・<a href="../">トップページの手取り計算</a>と同じ計算式で、ほしい手取りに届く最も低い年収を1,000円単位で探しています。所得税は令和8年分、住民税は令和9年度分(標準税率10%と、均等割4,000円・森林環境税1,000円)、社会保険料は2026年度の協会けんぽ・厚生年金・雇用保険の料率です。<br>
・月の手取りは、年間の手取りを月給と賞与の割合で分けた平均です。実際の社会保険料は標準報酬月額の等級で決まり、所得税は毎月の源泉徴収と年末調整で精算するため、給与明細とは数千円ずれることがあります。</p>""",
 """function need(T,o){let y=Math.floor(T/1e4)*1e4;const g=v=>TedoriCalc.calc(Object.assign({},o,{income:v})).tedori;if(T<=0)return 0;while(y<2e8&&g(y)<T)y+=(T>3e7?1e5:1e4);y=Math.max(0,y-(T>3e7?1e5:1e4));while(g(y)<T)y+=1000;return y}
const base={age:30,pref:"東京都"};
function run(){const t=Math.min(1e8,(+$("t").value||0)*1e4),k=+$("bn").value,m=$("un").value=="m",o={age:+$("age").value,pref:sel.value,spouse:$("sp").checked,deps:+$("dp").value};
 const T=m?t*(12+k):t;if(T>1e8){["res","yr","rt","ty","by","sh","tx"].forEach(i=>$(i).textContent="-");$("msg").textContent="年の手取り1億円までの範囲で入力してください。";return}
 const y=need(T,o),r=TedoriCalc.calc(Object.assign({},o,{income:y})),mo=y/(12+k);
 $("res").textContent=yen(mo);$("yr").textContent=man(y);$("rt").textContent=y?(r.tedori/y*100).toFixed(1)+"%":"-";$("ty").textContent=man(r.tedori);$("by").textContent=k?man(mo*k):"なし";
 $("sh").textContent=yen(r.shakai);$("tx").textContent=yen(r.incomeTax+r.jumin);
 $("msg").textContent=(m?"月の手取り"+man(t):"年の手取り"+man(t))+"に必要な額面です。"+(k?"賞与の手取りは別に年約"+man(r.tedori*k/(12+k))+"あります。":"")+(y>6655556&&y<72e5?"年収665万5,556円を超えると基礎控除が下がるため、この前後は額面を増やしても手取りが増えにくい年収帯です。":"");}
let h="";[15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,32,35,38,40,45,50,60,70,80,100].forEach(m=>{const a=need(m*12e4,base),b=need(m*16e4,base);h+=`<tr><td>${m}万円</td><td>${yen(a/12)}</td><td>${man(a)}</td><td>${yen(b/16)}</td><td>${man(b)}</td></tr>`});$("tbl").innerHTML=h;
h="";[200,250,300,350,400,450,500,600,700,800,1000].forEach(m=>{const a=need(m*1e4,base);h+=`<tr><td>${m}万円</td><td>${man(a)}</td><td>${(m*1e6/a).toFixed(1)}%</td></tr>`});$("t2").innerHTML=h;
h="";[["東京都・30歳・独身",{}],["東京都・45歳・独身(介護保険あり)",{age:45}],["東京都・30歳・配偶者を扶養",{spouse:true}],["佐賀県・30歳・独身(健康保険料率が最も高い)",{pref:"佐賀県"}],["新潟県・30歳・独身(健康保険料率が最も低い)",{pref:"新潟県"}]].forEach(([n,o])=>{h+=`<tr><td>${n}</td>`+[20,25,30,40].map(m=>`<td>${man(need(m*12e4,Object.assign({},base,o)))}</td>`).join("")+"</tr>"});$("t3").innerHTML=h;""",
 [("手取り20万円に必要な額面は?","月給約24.9万円(年収約298万円)です。東京都・30歳・独身・賞与なしの場合で、手取り率は約80%です。"),
  ("手取り25万円に必要な額面は?","月給約31.4万円(年収約377万円)です(東京都・30歳・独身・賞与なし)。賞与が月給の4か月分あるなら、月給約31.8万円(年収約509万円)が目安です。"),
  ("手取り30万円に必要な額面は?","月給約38万円(年収456万円)です(東京都・30歳・独身・賞与なし)。40〜64歳は介護保険料が加わるため、年収約460万円が必要です。"),
  ("手取り40万円に必要な額面は?","月給約51.6万円(年収約619万円)です(東京都・30歳・独身・賞与なし)。"),
  ("手取り50万円に必要な額面は?","月給約67.2万円(年収約807万円)です(東京都・30歳・独身・賞与なし)。所得税率が20%の範囲に入るため、手取り率は約74%まで下がります。")])

# 年収665万円の壁
page("nenshu-665","年収665万円の壁とは?1円超えると手取りが約3.7万円減る理由と計算【2026・2027年分】",
 "年収665万5,556円を超えると所得税の基礎控除が104万円から67万円に下がり、手取りが減る「665万円の壁」。自分の条件で減る金額と、手取りが元に戻る年収を計算できる無料ツール。iDeCoやふるさと納税で避けられるかも解説。",
 "年収665万円の壁","超えると減る手取りと、元に戻る年収を計算",
 "2026年分と2027年分の所得税では、合計所得が489万円(給与だけなら年収665万5,556円)を超えると、基礎控除が104万円から67万円に一度に下がります。残業代や賞与でこの年収をまたぐ人は、額面が増えたのに手取りが減ることがあります。",
 """<section class="card"><label for="inc">額面の年収(見込み)</label><div class="inc"><input id="inc" type="number" inputmode="decimal" step="0.1" value="668"><b>万円</b></div>"""+common_in+"""
<label class="chk"><input id="sp" type="checkbox"> 配偶者を扶養している(配偶者控除)</label>
<div class="row"><div><label for="dp">扶養する家族(16歳以上)</label><select id="dp"><option>0</option><option>1</option><option>2</option></select></div>
<div><label for="sd">うち19〜22歳</label><select id="sd"><option>0</option><option>1</option><option>2</option></select></div></div>
<label for="ex">給与以外の所得(副業など。収入−経費)</label><div class="inc"><input id="ex" type="number" inputmode="decimal" value="0"><b>万円</b></div></section>
<section class="card" aria-live="polite"><div class="big"><small id="cap">壁の手前と比べた手取り</small><strong id="res">-</strong><div class="m" id="sub">-</div></div>
<div class="grid"><div class="kv"><small>この年収の手取り</small><b id="tn">-</b></div><div class="kv"><small>壁の手前の手取り</small><b id="tw">-</b></div>
<div class="kv"><small>この年収の合計所得</small><b id="gk">-</b></div><div class="kv"><small>所得税の基礎控除</small><b id="ks">-</b></div>
<div class="kv"><small>壁になる年収(あなたの場合)</small><b id="wl">-</b></div><div class="kv"><small>手取りが元に戻る年収</small><b id="rc">-</b></div></div>
<p class="note" id="msg"></p></section>
<h2>665万円前後の手取り(東京都・30歳・独身)</h2><div style="overflow-x:auto"><table><thead><tr><th>年収</th><th>基礎控除</th><th>所得税</th><th>手取り(年)</th><th>665万円との差</th></tr></thead><tbody id="tbl"></tbody></table></div>
<h2>家族構成・年齢別の減る金額</h2><div style="overflow-x:auto"><table><thead><tr><th>条件(東京都)</th><th>壁を超えたときに減る手取り</th><th>元に戻る年収</th></tr></thead><tbody id="t2"></tbody></table></div>
<p class="note">年収665万5,000円と665万6,000円の手取りを比べた金額です。扶養が多いと所得税率が5%の範囲に入るため、減る金額が小さくなることがあります。</p>
<h2>なぜ665万円で手取りが減るのか</h2>
<p>会社員の合計所得は「年収 − 給与所得控除」です。年収665万5,556円のときの給与所得控除は約176.6万円で、合計所得がちょうど489万円になります。2026年分の基礎控除は、合計所得489万円以下なら104万円、489万円を超えて655万円以下なら67万円です。差は37万円なので、所得税率10%の人は、復興特別所得税を含めて約3万7,800円の所得税が一度に増えます。</p>
<div style="overflow-x:auto"><table><thead><tr><th>合計所得</th><th>給与だけの場合の年収</th><th>基礎控除(2026・2027年分)</th></tr></thead><tbody>
<tr><td>489万円以下</td><td>665万5,556円以下</td><td>104万円</td></tr><tr><td>489万円超655万円以下</td><td>665万5,556円超850万円以下</td><td>67万円</td></tr><tr><td>655万円超2,350万円以下</td><td>850万円超2,545万円以下</td><td>62万円</td></tr></tbody></table></div>
<p>年収850万円にも同じしくみの段差がありますが、差は5万円なので、増える所得税は約1万円です。住民税の基礎控除は43万円のままなので、住民税に段差はありません。</p>
<h2>iDeCoやふるさと納税で壁を避けられる?</h2>
<p>避けられません。基礎控除の金額は、iDeCo・生命保険料控除・医療費控除・ふるさと納税などの所得控除を<b>引く前</b>の「合計所得金額」で決まります。これらを使うと所得税そのものは減りますが、合計所得は変わらないため、基礎控除は67万円のままです。</p>
<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li><b>判定に使うのは、その年の1〜12月に支払日が来た給与と賞与の合計です。</b>12月分の残業代が翌年1月に支払われるなら、翌年の年収に入ります。</li>
<li><b>副業の所得も合計所得に入ります。</b>年収650万円の会社員に副業の所得が20万円あれば、合計所得は496万円となり、壁を超えます。</li>
<li><b>壁を超えるのを避けるために働き方を変えるかは、超える幅で考えてください。</b>独身・30歳・東京都なら、年収671万円まで増えれば手取りは壁の手前と同じに戻り、その先は増えていきます。</li></ul>
<h2>計算の根拠</h2>
<p class="note">・基礎控除額と給与収入の換算(665万5,556円・850万円)、2026年分と2027年分に適用されることは、国税庁「令和8年度税制改正による所得税の基礎控除の見直し等について」のパンフレットによります。給与所得控除が変わる特定支出控除・所得金額調整控除を使う場合は、壁になる年収が変わります。<br>
・手取りは<a href="../">トップページ</a>と同じ計算(賞与なし・協会けんぽ加入の概算)です。2027年分は社会保険料率が変わるため、金額が少し変わります。</p>""",
 """const kiso=g=>g<=489e4?104:g<=655e4?67:g<=2350e4?62:g<=2400e4?48:g<=2450e4?32:g<=2500e4?16:0,c=(y,o)=>TedoriCalc.calc(Object.assign({age:30,pref:"東京都"},o,{income:y}));
// 合計所得が489万円を超えない最大の年収(1,000円単位)と、手取りが壁の手前に戻る年収
function wall(o){let lo=0,hi=9e6;while(hi-lo>1000){const m=Math.floor((lo+hi)/2e3)*1e3;if(c(m,o).gokei<=489e4)lo=m;else hi=m}return lo}
function back(w,o){const t=c(w,o).tedori;let y=w+1000;while(y<w+3e6&&c(y,o).tedori<t)y+=1000;return y}
function run(){const y=(+$("inc").value||0)*1e4,sd=Math.min(+$("sd").value,+$("dp").value),o={age:+$("age").value,pref:sel.value,spouse:$("sp").checked,deps:+$("dp").value-sd,specialDeps:sd,extra:(+$("ex").value||0)*1e4};
 const r=c(y,o),w=wall(o),a=c(w,o),b=back(w,o),d=r.tedori-a.tedori;
 $("tn").textContent=yen(r.tedori);$("gk").textContent=man(r.gokei);$("ks").textContent=kiso(r.gokei)+"万円";
 if(o.extra>489e4){["tw","wl","rc","res"].forEach(i=>$(i).textContent="-");$("sub").textContent="給与以外の所得だけで合計所得が489万円を超えています";$("msg").textContent="";return}
 $("tw").textContent=yen(a.tedori);$("wl").textContent=o.extra?"約"+man(w):"665万5,556円";$("rc").textContent="約"+man(b);
 $("res").textContent=y<=w?"壁の手前":(d>=0?"+":"-")+yen(Math.abs(d));
 $("sub").textContent=y<=w?"あと約"+man(w-y)+"で壁を超えます":d<0?"額面は増えても、手取りは壁の手前より少ない":"壁の手前より手取りが多い";
 $("msg").textContent="壁を超えた直後の手取りの減少は約"+yen(a.tedori-c(w+1000,o).tedori)+"です。"+(y>w&&d<0?"年収が約"+man(b)+"を超えれば、手取りは壁の手前より多くなります。":"");}
let h="";const z=c(665e4,{}).tedori;[640,650,660,665,666,668,670,672,675,680,690,700].forEach(v=>{const r=c(v*1e4,{}),d=r.tedori-z;h+=`<tr><td>${v==665||v==666?"<b>"+v+"万円</b>":v+"万円"}</td><td>${kiso(r.gokei)}万円</td><td>${yen(r.incomeTax)}</td><td>${yen(r.tedori)}</td><td>${v==665?"-":(d>=0?"+":"-")+yen(Math.abs(d))}</td></tr>`});$("tbl").innerHTML=h;
h="";[["独身・30歳",{}],["独身・45歳(介護保険あり)",{age:45}],["配偶者を扶養・30歳",{spouse:true}],["配偶者と16〜18歳の子を扶養・45歳",{age:45,spouse:true,deps:1}],["配偶者と16〜18歳・19〜22歳の子を扶養・50歳",{age:50,spouse:true,deps:1,specialDeps:1}]].forEach(([n,o])=>{const w=wall(o),a=c(w,o).tedori;h+=`<tr><td>${n}</td><td>約${yen(a-c(w+1000,o).tedori)}</td><td>約${man(back(w,o))}</td></tr>`});$("t2").innerHTML=h;""",
 [("665万円の壁はいつから?","2026年分(令和8年分)の所得税からです。会社員は2026年12月の年末調整で反映されます。国税庁の資料では、2027年分も同じ金額です。2028年分以後は、合計所得132万円を超える人の基礎控除が原則62万円に変わる予定のため、この段差はなくなります。"),
  ("年末調整のあとに残業代で超えたらどうなる?","12月の給与や賞与を含めて665万5,556円を超えると、その年の基礎控除は67万円になります。会社が年末調整をやり直すか、確定申告で精算します。見込みで書いた基礎控除申告書の金額と違った場合は、早めに会社に伝えてください。"),
  ("共働きの場合は夫婦の合計で判定する?","いいえ。基礎控除は1人ずつ、本人の合計所得で決まります。夫婦それぞれの年収が665万円以下なら、2人とも104万円の基礎控除を受けられます。")])

# 運営者情報・プライバシーポリシー・404(計算ツールではないページ)
def plain(slug,title,desc,body,root="../"):
    url=f"https://tedorilabo.com/{slug}/"
    html=f"""<!DOCTYPE html>
<html lang="ja"><head><script async src="https://www.googletagmanager.com/gtag/js?id=G-VL9S5NE377"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-VL9S5NE377');</script><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}|手取りラボ</title><meta name="description" content="{desc}">
{'<meta name="robots" content="noindex">' if slug=="404" else f'<link rel="canonical" href="{url}"><meta property="og:title" content="{title}|手取りラボ"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="手取りラボ">'}{PARTS["head"]}<style>{style}</style></head><body>
{PARTS["header"]}
<main><div class="hero sub flat"><div class="wrap"><h1>{title}</h1></div></div>
<div class="wrap body flat">
{TW(body)}
<p class="back"><a href="{root}">← 手取り計算(トップ)へ</a></p>
</div></main>
{PARTS["footer"]}{PARTS["tail"]}</body></html>"""
    if slug=="404": out="../404.html"
    else: os.makedirs(f"../{slug}",exist_ok=True);out=f"../{slug}/index.html"
    open(out,"w",encoding="utf-8").write(finish(html,slug,root))

plain("about","運営者情報・計算の方針","手取りラボの運営者情報、計算に使っている公的資料、更新の時期、広告の扱い、訂正の記録をまとめたページです。",
f"""<p class="lead"><span class="badge">更新 {DAY("about")}</span></p>
<h2>このサイトについて</h2>
<p>手取りラボ(https://tedorilabo.com/)は、給料・年金・退職金・副業などの「手元に残る金額」を、自分の条件で計算できる無料ツールのサイトです。個人が運営しています。</p>
<h2>計算の方針</h2>
<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li>税率・控除額・保険料率は、国税庁・財務省・総務省・厚生労働省・日本年金機構・協会けんぽ・自治体などの公的資料で確認した数字だけを使います。確認できない数字は載せません。</li>
<li>各ページの「計算の根拠」に、使った資料の名前と前提を書いています。</li>
<li>結果は概算です。社会保険料は標準報酬月額の等級表ではなく月額から計算しているため、実際の給与明細とは差が出ます。</li>
<li>税理士・社会保険労務士など専門家の監修は受けていません。個別の判断は、税務署・自治体・勤務先・専門家に確認してください。</li></ul>
<h2>更新の時期</h2>
<div style="overflow-x:auto"><table><thead><tr><th>時期</th><th>更新する内容</th></tr></thead><tbody>
<tr><td>3月</td><td>協会けんぽの健康保険料率・介護保険料率</td></tr><tr><td>4月</td><td>雇用保険料率、子ども・子育て支援金率</td></tr><tr><td>8月</td><td>失業保険(基本手当)の上限額・下限額</td></tr><tr><td>12月〜1月</td><td>税制改正、所得税・住民税の控除額</td></tr></tbody></table></div>
<h2>広告について</h2>
<p>アフィリエイト広告(A8.net)を利用しています。広告には「PR」と表示します。広告から申し込みがあると、サイトに報酬が支払われることがあります。計算結果や説明の内容が、広告によって変わることはありません。</p>
<h2>お問い合わせ</h2>
<p>計算や説明の誤りのご指摘、質問、掲載についての連絡は、<a href="https://docs.google.com/forms/d/e/1FAIpQLScTSCg39Ai2xXr6sM6r1zaDw3CHf42eeFbyBElXp8p_K-x3yg/viewform" target="_blank" rel="noopener">お問い合わせフォーム</a>(Googleフォーム)から送ってください。ログインは不要で、返信が必要な場合だけメールアドレスを書いてください。個別の税額の相談や申告の代行はお受けできません。</p>
<h2>訂正の記録</h2>
<ul style="font-size:15px;line-height:1.8;padding-left:1.2em">
<li>2026年12月22日:トップページの手取り計算で「うち19〜22歳の家族」を選ぶと、同じ人の扶養控除を二重に数え、税金が少なく表示される誤りを直しました。</li>
<li>2026年12月22日:年収850万円を超え、23歳未満の家族を扶養している場合の「所得金額調整控除」を計算に入れました。</li>
<li>2026年12月22日:「年収アップの手取り」のページで「通常の昇給で手取りが減ることはない」としていた説明を直し、年収665万円の壁の説明を加えました。</li>
<li>2026年12月22日:住民税の均等割の説明を「均等割4,000円と森林環境税1,000円の合計5,000円」に直しました(計算額は変わりません)。</li></ul>""")

plain("privacy","プライバシーポリシー","手取りラボのプライバシーポリシー。入力した金額の扱い、アクセス解析(Googleアナリティクス)とCookie、アフィリエイト広告、免責事項について説明します。",
f"""<p class="lead"><span class="badge">更新 {DAY("privacy")}</span></p>
<h2>計算ツールに入力した内容</h2>
<p>年収・年齢・家族構成など、計算ツールに入力した内容は、お使いのブラウザの中だけで計算に使います。サーバーへの送信や保存はしません。</p>
<h2>アクセス解析</h2>
<p>サイトの利用状況を知るために、Google LLCの「Googleアナリティクス」を使っています。Googleアナリティクスは、Cookieを使って、見たページ・参照元・おおよその地域・端末の種類などの情報を集めます。広告やサイト内の案内のリンクが押されたこと、計算ツールが使われたことも、回数として記録します(入力した金額は含みません)。これらの情報から個人を特定することはしません。</p>
<p>集められた情報の扱いは<a href="https://policies.google.com/technologies/partner-sites?hl=ja" rel="nofollow">Googleのポリシーと規約</a>をご覧ください。計測を止めたい場合は、ブラウザの設定でCookieを無効にするか、<a href="https://tools.google.com/dlpage/gaoptout?hl=ja" rel="nofollow">Googleアナリティクス オプトアウト アドオン</a>を使ってください。</p>
<h2>アフィリエイト広告</h2>
<p>アフィリエイトサービス「A8.net」の広告を掲載しています。広告のリンクを押すと、申し込みがどのサイトを経由したかを確認するために、A8.netや広告主がCookieなどを使うことがあります。広告主のサイトで入力した個人情報を、当サイトが受け取ることはありません。</p>
<h2>お問い合わせフォーム</h2>
<p>お問い合わせには、Google LLCの「Googleフォーム」を使っています。送られた内容と、書かれた場合のメールアドレスは、Googleのサーバーに保存されます。返信と、サイトの誤りの修正・改善のためだけに使い、法令で求められた場合を除いて第三者に渡しません。マイナンバーや口座番号は書かないでください。送った内容の削除を希望する場合は、同じフォームから連絡してください。</p>
<h2>免責事項</h2>
<p>計算結果と説明は、公的資料をもとにした概算・一般的な情報で、税務・法律・投資の助言ではありません。法改正や個別の事情によって、実際の金額と異なることがあります。計算結果を使ったことで生じた損害について、当サイトは責任を負いません。リンク先のサイトの内容についても同じです。</p>
<h2>改定</h2>
<p>内容を変えたときは、このページの更新日を直します。</p>""")

plain("404","ページが見つかりません","",
"""<p>お探しのページは移動したか、なくなった可能性があります。計算ツールは下から選べます。</p>
<div class="wide">"""+PARTS["toolsAll"]+"</div>",root="/")

# 早見表などスクリプトで作る部分を、初期値の計算結果でHTMLに焼き込む(検索エンジンやスクリプトが動く前でも読めるように)
subprocess.run(["node","prerender.js"],check=True)
