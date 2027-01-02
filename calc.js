// 手取りラボ 計算ロジック(令和8年分 所得税 / 令和9年度 住民税 / 2026年度 社会保険料率)
// 出典: 国税庁「令和8年分 年末調整のしかた」、各市区町村「令和9年度 住民税税制改正」、
//       協会けんぽ「令和8年度 保険料率」、厚生労働省「令和8年度 雇用保険料率」
(function (root) {
  const KENPO = {
    "北海道":10.28,"青森県":9.85,"岩手県":9.51,"宮城県":10.10,"秋田県":10.01,"山形県":9.75,"福島県":9.50,
    "茨城県":9.52,"栃木県":9.82,"群馬県":9.68,"埼玉県":9.67,"千葉県":9.73,"東京都":9.85,"神奈川県":9.92,
    "新潟県":9.21,"富山県":9.59,"石川県":9.70,"福井県":9.71,"山梨県":9.55,"長野県":9.63,"岐阜県":9.80,
    "静岡県":9.61,"愛知県":9.93,"三重県":9.77,"滋賀県":9.88,"京都府":9.89,"大阪府":10.13,"兵庫県":10.12,
    "奈良県":9.91,"和歌山県":10.06,"鳥取県":9.86,"島根県":9.94,"岡山県":10.05,"広島県":9.78,"山口県":10.15,
    "徳島県":10.24,"香川県":10.02,"愛媛県":9.98,"高知県":10.05,"福岡県":10.11,"佐賀県":10.55,"長崎県":10.06,
    "熊本県":10.08,"大分県":10.08,"宮崎県":9.77,"鹿児島県":10.13,"沖縄県":9.44
  };
  const KAIGO = 1.62;      // 介護保険料率(40〜64歳、全国一律)
  const SHIEN = 0.23;      // 子ども・子育て支援金率
  const KOSEI = 18.3;      // 厚生年金保険料率
  const KOYO_EMP = 0.5;    // 雇用保険 労働者負担(一般の事業)
  const HEALTH_CAP = 1390000, PENSION_CAP = 650000;

  const floorTo = (v, unit) => Math.floor(v / unit) * unit;

  // 給与所得控除(令和8年分 所得税・令和9年度 住民税 共通:220万円未満は最低74万円)
  function kyuyoKojo(income, year) {
    let k;
    if (income <= 1900000) k = year === 2025 ? 650000 : 740000;
    else if (income <= 3600000) k = income * 0.3 + 80000;
    else if (income <= 6600000) k = income * 0.2 + 440000;
    else if (income <= 8500000) k = income * 0.1 + 1100000;
    else k = 1950000;
    if (year !== 2025 && income < 2200000) k = Math.max(k, 740000);
    return Math.min(income, Math.floor(k));
  }

  // 所得税の基礎控除(令和8年分)
  function kisoIncomeTax(gokei, year) {
    if (year === 2025) {
      if (gokei <= 1320000) return 950000;
      if (gokei <= 3360000) return 880000;
      if (gokei <= 4890000) return 680000;
      if (gokei <= 6550000) return 630000;
      if (gokei <= 23500000) return 580000;
    }
    if (gokei <= 4890000) return 1040000;
    if (gokei <= 6550000) return 670000;
    if (gokei <= 23500000) return 620000;
    if (gokei <= 24000000) return 480000;
    if (gokei <= 24500000) return 320000;
    if (gokei <= 25000000) return 160000;
    return 0;
  }
  // 住民税の基礎控除
  function kisoJumin(gokei) {
    if (gokei <= 24000000) return 430000;
    if (gokei <= 24500000) return 290000;
    if (gokei <= 25000000) return 150000;
    return 0;
  }
  // 配偶者控除(配偶者の所得が要件内とする)[所得税, 住民税]
  // old=true は老人控除対象配偶者(その年12月31日現在70歳以上。国税庁No.1191)
  function haigusha(gokei, old) {
    if (gokei <= 9000000) return old ? [480000, 380000] : [380000, 330000];
    if (gokei <= 9500000) return old ? [320000, 260000] : [260000, 220000];
    if (gokei <= 10000000) return old ? [160000, 130000] : [130000, 110000];
    return [0, 0];
  }
  function incomeTaxRate(taxable) {
    const t = [[1950000,0.05,0],[3300000,0.10,97500],[6950000,0.20,427500],[9000000,0.23,636000],
               [18000000,0.33,1536000],[40000000,0.40,2796000],[Infinity,0.45,4796000]];
    for (const [lim, r, d] of t) if (taxable <= lim) return { rate: r, ded: d };
  }

  function calc(opt) {
    const income = Math.max(0, Math.floor(opt.income || 0));
    const age = opt.age || 30;
    const pref = opt.pref || "東京都";
    const shaho = opt.shaho !== false;
    const year = opt.year || 2026;
    const spouse = !!opt.spouse;
    const oldSpouse = spouse && !!opt.oldSpouse;
    const deps = Math.max(0, opt.deps || 0);           // 16歳以上の一般扶養
    const specialDeps = Math.max(0, opt.specialDeps || 0); // 19〜22歳の特定扶養

    // 社会保険料(賞与なし・標準報酬は月額をそのまま使う概算)
    let health = 0, pension = 0, koyo = 0;
    if (shaho && income > 0) {
      // 標準報酬月額の下限(健康保険58,000円・厚生年金88,000円)と上限を反映
      const monthly = income / 12;
      let hr = KENPO[pref] / 2 + SHIEN / 2 + (age >= 40 && age < 65 ? KAIGO / 2 : 0);
      health = Math.round(Math.min(Math.max(monthly, 58000), HEALTH_CAP) * hr / 100) * 12;
      pension = Math.round(Math.min(Math.max(monthly, 88000), PENSION_CAP) * KOSEI / 2 / 100) * 12;
    }
    // 雇用保険: 社会保険加入時は原則加入。扶養内パートなど社保なしでも koyo:true で加入扱い
    if (income > 0 && ((shaho && opt.koyo !== false) || (!shaho && opt.koyo === true))) {
      koyo = Math.round(income * KOYO_EMP / 100);
    }
    const shakai = health + pension + koyo;

    // 所得金額調整控除(国税庁No.1411): 給与収入850万円超で23歳未満の扶養親族がいる場合。(収入[上限1,000万円]−850万円)×10%、1円未満切上げ
    // child23=true で適用。19〜22歳の特定扶養がいれば自動で適用
    const chosei850 = (opt.child23 || specialDeps > 0) && income > 8500000 ? Math.ceil((Math.min(income, 10000000) - 8500000) / 10) : 0;
    const kyuyoShotoku = income - kyuyoKojo(income, year) - chosei850;
    // 給与以外の所得(副業の雑所得・事業所得など。収入−必要経費)を合計所得に加える
    const extra = Math.max(0, Math.floor(opt.extra || 0));
    const gokei = kyuyoShotoku + extra;

    // 所得税
    const [spI, spJ] = spouse ? haigusha(gokei, oldSpouse) : [0, 0];
    const depI = deps * 380000 + specialDeps * 630000;
    const depJ = deps * 330000 + specialDeps * 450000;
    // ほかの所得控除(医療費控除など)。所得税・住民税の両方から引く
    const kojoX = Math.max(0, Math.floor(opt.kojo || 0));
    const kojoI = shakai + kisoIncomeTax(gokei, year) + spI + depI + kojoX;
    const taxableI = Math.max(0, floorTo(gokei - kojoI, 1000));
    const { rate, ded } = incomeTaxRate(taxableI);
    const taxOf = t => { const x = incomeTaxRate(t); return Math.max(0, t * x.rate - x.ded); };
    const baseTax = Math.max(0, taxableI * rate - ded);
    const incomeTax = floorTo(baseTax * 1.021, 100);

    // 住民税(標準税率10%、均等割5,000円)
    const kojoJ = shakai + kisoJumin(gokei) + spJ + depJ + kojoX;
    const taxableJ = Math.max(0, floorTo(gokei - kojoJ, 1000));
    const jintekiDiff = 50000 + (spouse && gokei <= 9000000 ? (oldSpouse ? 100000 : 50000) : 0) + deps * 50000 + specialDeps * 180000;
    let chosei = 0;
    if (gokei <= 25000000 && taxableJ > 0) {
      if (taxableJ <= 2000000) chosei = Math.min(jintekiDiff, taxableJ) * 0.05;
      else chosei = Math.max((jintekiDiff - (taxableJ - 2000000)) * 0.05, 2500);
    }
    // 住民税非課税の目安(1級地。自治体により異なる)
    const famN = (spouse ? 1 : 0) + deps + specialDeps;
    const hikazei = famN === 0 ? gokei <= 450000 : gokei <= 350000 * (famN + 1) + 100000 + 210000;
    let shotokuwari = hikazei ? 0 : Math.max(0, Math.floor(taxableJ * 0.10 - chosei));
    shotokuwari = floorTo(shotokuwari, 100);
    const kintowari = hikazei ? 0 : 5000;
    const jumin = shotokuwari + kintowari;

    const tedori = income - shakai - incomeTax - jumin;

    // ふるさと納税の控除上限(目安)
    // 特例控除の割合は「住民税の課税所得 − 人的控除の差 − (所得税の基礎控除 − 48万円)」で決まる(横浜市・千代田区の公表式)。0円未満なら90%
    const tokureiKijun = taxableJ - jintekiDiff - Math.max(0, kisoIncomeTax(gokei, year) - 480000);
    const furuRate = tokureiKijun < 0 ? 0 : rate;
    const furusato = shotokuwari > 0
      ? floorTo((year === 2025 ? shotokuwari * 0.2 : Math.min(shotokuwari * 0.2, 1930000)) / (0.9 - furuRate * 1.021) + 2000, 1000)  // 2027年の寄付分から特例控除は193万円が上限(名古屋市「令和8年度税制改正の大綱(市税関係)」)
      : 0;
    // 上限まで寄付して確定申告したとき、所得税率の区分が下がって2,000円を超える自己負担の目安(ワンストップ特例では発生しない)
    let furusatoOver = 0;
    if (furusato > 2000 && furuRate > 0) {
      const x = furusato - 2000;
      furusatoOver = Math.max(0, Math.round((x * rate - (baseTax - taxOf(Math.max(0, taxableI - x)))) * 1.021));
    }

    return { income, health, pension, koyo, shakai, kyuyoShotoku, gokei, taxableI, baseTax, incomeTax, taxableJ,
             shotokuwari, kintowari, jumin, tedori, monthly: Math.round(tedori / 12), marginal: rate, furusato, furusatoOver, chosei850 };
  }

  const api = { calc, KENPO, KAIGO, SHIEN, KOSEI };
  if (typeof module !== "undefined") module.exports = api; else root.TedoriCalc = api;
})(this);
