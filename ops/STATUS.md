# いまの状態（作業のたびに更新する）
ユーザーの個人的な事実・目標・アクセスの数字は、公開リポジトリには書かない（作業環境の /home/user/handover/facts.md）。

## サイト
- mimikaki.org は GitHub Pages の静的サイト（2026-12-18にWordPressから移行。WordPressはもう使わない）。
- 記事は約70本公開＋予約77本（2027-03-14まで毎日7:00）。

## 予約・スケジュール
- 毎朝 9:27：毎朝の記事作業
- 12/30 18:00：investment-review-2026（1/3 7:00予約）の準備。
- 1/1：月次報告。1/3：investment-review-2026 の公開確認。
- 1月上旬：12/28にタイトルを変えた covered-call-etf-5-comparison・reit-basics・mutual-fund-regular-withdrawal のクリック率を比べる。

## 鮮度：未対応（一次資料が自動で開けないもの）
- 441（QQQ・QYLD）：Invesco・Global X US が自動アクセスを拒否 → スクリーンショット待ち。
- 1379（NASDAQ100の業種）、1419（iShares）、919（BALQの公式ページが9/8のまま）。

## 予約済み（確認待ち）
- 1/3 7:00：investment-review-2026（12/30の数字に更新済み）。

## 作業メモ
- 2027-01-02：675Aの記事の見出しに「675Aと563Aの違い」「NISAは対象外」（検索「563a 675a」5位・「675a nisa」10位）。1/2公開の ideco-receive-lump-sum-or-pension を確認し、FIREまとめ（STEP4）にカード。
- 2027-01-01：CHPYは積立をやめて全売却する方針（ユーザー）。売却後に数字を聞いて chpy-triauto-cfd-investment-results を「全部売った結果」に書き直す（旗艦なので案を見せてOK後）。資産公開のカードの説明「毎月1万円積立と分配金再投資」も直す。売ったお金は現金で持つ（ユーザー決定）。同時に直す記事：563a-nasdaq100-daily-covered-call、core-satellite-how-much、covered-call-etf-5-comparison、covered-call-etf-guide（2027年1月からの買い方の記述）、covered-call-matome、investment-results-assets、triple-nasdaq100-monthly-10000、nisa-individual-stocks-or-funds。
- 2027-01-01：2027年の方針の変更を37ページに反映（予約中もふくむ）。一括で買ったあと、約定日と金額が分かれば「年初一括」の記事に実績を足す。
- 2027-01-01：新記事の下書き ethereum-bitcoin-tsumitate-results（FREDの価格で月1万円×71か月を計算）→ 1/1 公開（ユーザーOK）。アイキャッチ設定済み。作り方は tools/builders/build_eth_btc_results.py。暗号資産の記事・資産公開からリンク済み、Xの予約に追加済み。
- 2027-01-01：新NISAまとめ（STEP1）に nisa-2027-new-year-checklist のカード。トリプル・レバナスの2記事の見出しに「トリナス」。
- 2026-12-31：暗号資産の積立開始を「2024年ごろ」→「2021年2月から」に訂正（暗号資産の記事・積立の記事。ユーザー回答）。
- 2026-12-31：ユーザー依頼「目標に届くように改善」→ ops/GROWTH.md を作成（途中の目安、新記事 週3本、候補リスト）。毎朝の作業を「新記事 月・水・金／改善 最大3本」に変更。
- 2026-12-31 月次報告（書き出し12/31、期間12/2〜12/29の28日）：クリック72・表示1,505・CTR4.8％・平均順位12.8。前半14日 30クリック／689表示 → 後半14日 42／816（クリック+40％）。スマホがクリックの82％。3月末の目標（月1,000クリック）までは約14倍が必要。クリックが取れているのは実際の記録の記事（トリプルNASDAQ 14・CHPY 10＋旧URL 7・レバナス 7・675A 5）。12/28〜29に直した記事（REIT・カバコETF比較・定期売却など）はまだデータに入っていない→1月中旬に比べる。トップの「まず読んでほしい記事」にCHPY・トリプルNASDAQを入れた。
- 2026-12-31：トップページにデザイン本の考え方を反映（傾き・飾りを減らす、まとめ4枚＋計算ツールの帯、スマホの記事一覧を横長カードに。スマホのページの長さ 9,226px→約5,850px）。
- 2026-12-31：デザイン本の考え方をさらに反映：角の丸みを8px／12pxの2種類に（4,774か所）、注記「※」の突き出し、「この記事の結論」を緑・影つきで強調（全記事）、見出しH2・H3を少し大きく。
- 2026-12-31：ユーザーのデザイン本を参考に、記事内の囲み・帯・見出しの色を4つの役割（緑・青・赤・金）にそろえた（153ファイル・5,474か所。横棒グラフ・凡例・SVG・計算ツールは対象外）。道具は tools/recolor_roles.py、ルールは RULES.md「図の色」。元の content は作業環境の /home/user/work/backup_recolor1231/。
- 2026-12-31：住宅ローン控除1年目の公開を確認し、税金まとめ（STEP4）にカード。楽天優待の記事を12/28締切後の内容に（タイトル・説明文も変更）。
- 2026-12-30夜：ユーザーのマネーフォワード（12/30）で、ふり返り記事（1/3公開）と資産公開を年末の数字に更新。資産総額43,405,299円。スペースXが含み益になったため、ふり返りの「個別株は全部含み損」を「ほとんど含み損」に。他13記事の「12月6日時点 約4,271万円」は日付つきのため据え置き。3つの質問はユーザー回答「変わりなし」→本文はそのまま。
- 2026-12-30：記事案内（質問すると記事と計算ツールを案内するページ `/guide/`）を公開。中継は Cloudflare Workers の `mimikaki-guide`（`https://mimikaki-guide.sunpo-lab.workers.dev`、main への push で自動で作り直される）。モデルは Haiku 5.5・EFFORT medium。APIキー（Console での名前は `mimikaki-guide`）は Cloudflare のシークレットにあり、有効期限は作成から2年（2028年12月ごろ。正確な日付は Console の「キー」で確認）。期限が切れると言葉の一致だけになるので、その前に新しいキーを作ってシークレットを入れ替える。指示文を変えたら、実際に数問たずねて答えの文を確かめること（番号が文に出る・見えない表にふれる、が過去に起きた）。
- 2026-12-30：50年ローンの記事を、繰上げ返済・日銀利上げ・頭金の記事からリンク。医療費控除の記事を税金まとめ（STEP4）に追加。
- 2026-12-29：金の記事を新NISAまとめ（STEP2）とゴールドプラスの記事からリンク。build.py の top_blocks が計算ツールのJS（「i<BIZ」など）をタグと読み、そこから後ろの段落にリンクカードが付かなかったのを修正。
- 次の短縮候補：公開中で字数の長い順（旗艦と、CTRを比べている3記事は除く）。
- 長い記事の要約（毎朝の(a)）はほぼ出尽くした。
- 2026-12-28：作業環境が入れ替わり、以前の引き継ぎと道具が消えた → ops/ と tools/ をリポジトリに作り直した。
- 2026-12-28：133記事の「この記事の結論」を3つ・120字以内に短縮（バックアップは作業環境の /home/user/work/backup_concl1228/）。本文の短縮は毎朝2本ずつ。

## 短縮済み（本文）
- 1/2：insurance-assets-term-nisa（8%減・tableを図に）、mortgage-prepayment-vs-investment（10%減・重複する表2つとグラフ1つを整理）
- 1/1：high-dividend-vs-index-withdrawal（7%減・架空の例4→2）、trust-fee-difference-20-years（11%減・架空の例4→2）
- 12/31：rakuten-shareholder-benefit-2026-30th（権利付最終日のあとの内容に書き直し・計算ツールと架空の5人を削除・24%減）、ideco-optimal-contribution-tax-deductions（7%減）
- 12/30：tokutei-account-withholding-choice（19%減・年末の日程を2027年向けに）、kakeibo-20years-easy-budget-management（10%減）
- 12/29：capital-loss-offset-year-end（締切後の内容に更新・21%減）、nisa-fill-early-taxable-account-switch（12%減。架空の例2人・FAQを図に）
- mutual-fund-regular-withdrawal（12/28・見本）
- 12/28：point-investment-vpaypay-muf、stock-bond-balance-funds、dividend-30000-per-month、covered-call-etf-guide、dividend-100man-semi-retirement、crypto-btc-eth-beginner-investing、tsumitate-investment-contribution-power、covered-call-etf-vs-mutual-fund（各20〜22％減・会話は全部残す・tableは図に）
