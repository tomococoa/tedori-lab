# TikTok「手取りラボ|お金の数字」毎日投稿の手順書

定期実行のClaudeが毎回最初に読む手順書。アカウントは @tedorilab_money(旧 @amaii_coco、旧AI美女動画は全削除済み)。

## ルール(オーナーとの約束)
- 毎日1本投稿する。許可・確認は不要で勝手に進めてよい(2026-12-08 オーナー指示)。音楽は必ず入れる。
- 目的: TikTokから「手取りラボ」(https://tomococoa.github.io/tedori-lab/)へ送客して収益化。
- 説明文には必ずサイト案内の一行(topics.js の `SITE_LINE`、例「▶自分の条件で無料計算「手取りラボ」 tomococoa.github.io/tedori-lab」)を入れる。`topics.js next` が出す caption には自動で入っているので、そのまま全部打つ。消したり短くしたりしない(2026-12-16 追加)。
- 数値は必ず `_src/calc.js`(手取りラボと同じ計算)から出す。手で数字を書かない。おかしな値(前後と逆転して説明がつかない等)が出たネタは使わない。
- 音楽は TikTok の編集画面の「楽曲 → 無制限」タブ(商用でも使える音源)からだけ選ぶ。それ以外の曲・外部音源は使わない。
- AIの人物・実在の人物・他人の画像は使わない。図表だけ。ステマ表現や「必ず得する」等の断定はしない。
- ID・パスワードは扱わない。ログインが切れていたら作業を止め、オーナーに「内蔵ブラウザでTikTokにログインしてほしい」と通知する。
- 規約違反や情報流出の恐れがあれば止めて通知する。

## 予約の考え方
- `posted.json` の最後の日付の翌日 20:40 に予約投稿する(TikTokの予約は10日先まで)。
- 最後の予約日が今日から5日以上先なら、その日は作らずに終わる(PCが動かない日があっても途切れないよう、数日分の在庫を持つ)。
- 最後の予約日が過去なら、今日の 20:40(過ぎていれば今すぐ投稿)にする。

## 手順
1. `git clone https://github.com/tomococoa/tedori-lab` して `node _src/tiktok/topics.js next` で次のネタ(JSON)を出す。`NONE` なら topics.js に新しいネタを3本以上足してから続ける(calc.js のオプション: income, age, pref, spouse, deps, specialDeps, year)。
2. 内蔵ブラウザで https://www.tiktok.com/tiktokstudio/upload?from=webapp&tab=video を開く。ログイン画面ならルールどおり通知して終了。
   - 同じブラウザで別アカウント(Tanuki Tops)も使っている。画面に出ているアカウントが @tedorilab_money(手取りラボ|お金の数字)であることを必ず確認し、違えば何もせずオーナーに通知して終了。
   - 画面が狭いとボタンが隠れるので、最初に resize_window で 1400x900 にする(終わったら preset "desktop" に戻す)。
3. `render.js` の `__SPEC__` を手順1のJSONに置き換えて javascript_tool で実行(約20秒)。`window.__TTfile` に動画ができる。
   - TikTokのページは外部URLからの読み込みを禁止しているので、動画はこの方法でページ内で作る。ページを再読み込みすると消える。
4. ファイル入力に入れる:
   ```js
   const inp=document.querySelector('input[type=file]');const dt=new DataTransfer();dt.items.add(window.__TTfile);inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}));
   ```
   「アップロード完了」が出るまで待ち、「OK」ボタンのポップアップが出ていたら閉じる。
5. 音楽: 右側の「楽曲」ボタン → (Phone mode のOKを閉じる)→「無制限」タブ → 「Quick Slice」など一覧の曲の右の「+」をクリック → タイムラインに曲が入ったのを確認 → 右上「保存」。
6. 説明文: 説明欄(contenteditable)を `scrollIntoView` してから実クリック → ctrl+a → Delete → spec の caption を computer の type で入力(ハッシュタグは1つずつ「#タグ 」と半角スペースまで打つ)。JSで値を入れると保存されないので必ずキー入力で。
   - 入力後、説明欄に「tomococoa.github.io/tedori-lab」の一行が入っていることを画面で確認する。
7. 予約: 「投稿予約する」ラジオをクリック → 日付欄(「2026年12月◯日」)をクリックしてカレンダーの日付をクリック → 時刻欄をクリックし、`button[class*="TimePicker__item"]` の時(左列)「20」と分(右列)「40」を scrollIntoView してクリック → 日付・時刻の表示を確認 → 「投稿予約する」ボタン → 確認ダイアログの「今すぐ投稿」(予約設定のまま確定される)。
8. https://www.tiktok.com/tiktokstudio/content で予約が入ったか確認(一覧に「12月◯日 午後8:40」)。
9. `posted.json` に `{"id","date","time","music":true}` を追記して commit・push(`git -c user.name=tomococoa -c user.email=tomococoa@users.noreply.github.com commit`)。
10. ピン留めの「事業ダッシュボード」(Claude artifact slug a7e33e8e-b683-497d-9023-288c79079a04)の `data/biz/businesses/tiktok` の next を更新し、`data/biz/snapshots` に {biz:"tiktok", 投稿数, フォロワー数, 日付} の1行を足す(フォロワー・再生数は TikTok Studio のホーム/インサイトで読む)。

## 週1回(月曜)の見直し
- TikTok Studio のインサイトで再生数の多いネタの傾向を見て、topics.js に似たネタを足す。
- プロフィール編集(アカウントが @tedorilab_money であることを確認してから)で「ウェブサイト」欄が出ていれば https://tomococoa.github.io/tedori-lab/ を設定する(個人アカウントはフォロワー1,000人以上で出る)。設定できたら topics.js の SITE_LINE に「(プロフィールのリンクからも)」を足してよい。
- 自己紹介文にサイト名「手取りラボ」と tomococoa.github.io/tedori-lab の文字が無ければ足す(タップできなくても見える場所に置く)。ログイン・本人確認・CAPTCHAが出たら何もしない。
- ビジネスアカウントへの切り替えはしない(オーナーに確認が要る変更)。
