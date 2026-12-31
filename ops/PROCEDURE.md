# 作業手順（引き継ぎ）
このフォルダ（ops/）と tools/ はリポジトリに入っているので、作業環境が入れ替わっても消えません。
公開されるのは `_site/` だけです（ops/ と tools/ はサイトに出ません）。ただしリポジトリは**公開リポジトリ**なので、
ユーザーの個人的な事実（家計・保険・家族のことなど）はここに書かず、作業環境の `/home/user/handover/facts.md` に書きます。

## 0. 最初に
- 作業場所 `/home/user/work/static`。無ければ `git clone https://github.com/mimikaki256/mimikaki-site /home/user/work/static`
- 必ず最初に `git pull --rebase --autostash`（Xの自動投稿が social/ を書き換えて push するため）
- `/home/user/handover/facts.md` が無ければ、作業環境が入れ替わったということ。ユーザーに伝え、`ops/STATUS.md` の「ユーザーから聞いた事実（公開済みのもの）」を使う。未公開の事実は推測で書かない。

## 1. サイトのしくみ
- `content/posts/*.json`（記事）、`content/pages/*.json`（固定ページ・まとめ）。`status`: publish / future（`date` が来たら公開）/ draft（`/preview/スラッグ/` に noindex で出る）
- `python3 build.py` → `_site/`。GitHub Actions（pages.yml）が main への push と定時（UTC 22:07・23:37）に作り直して公開する。**定時は数時間遅れることが多い**ので、朝の作業で `gh api -X POST repos/mimikaki256/mimikaki-site/actions/workflows/pages.yml/dispatches -f ref=main` を実行する。
- 確認：`cd _site && (python3 -m http.server 8765 >/dev/null 2>&1 &); sleep 1; node ../tools/check390.js /パス/ ; pkill -f "http.server 8765"`（横幅390・brokenimg 0 を確認）
- コミット：`git -c user.name="投資夫婦" -c user.email="noreply@mimikaki.org" commit -m "英語の要約"`、本文の最後に Co-Authored-By と Claude-Session の行。`git pull --rebase --autostash && git push` → `gh run list -R mimikaki256/mimikaki-site -L 1 -w pages.yml` で成功を確認 → 公開ページを `curl "https://mimikaki.org/パス/?nc=$RANDOM"` で確認。
- 記事の部品：`tools/helpers.py`（P, H2, TALK, BOX, BARS, EQ, CHECK, TILES, CARD, S, A）。新記事は小さなPythonスクリプトで body を組み立てて JSON に書く（id は既存の最大+1）。
- 直す前のJSONは `/home/user/work/{スラッグ}_before_{内容}{日付}.json` に保存。直したら、段落数・見出し数・リンク数が意図せず減っていないか比べ、`modified` を日本時間で更新（看板記事のリンク文字だけの修正などは更新しない）。
- ネットワーク：許可されていないサイトは update_environment で許可をお願いする（回避しない）。
- 記事案内：`build.py` が毎回 `guide/catalog.json`（公開中の記事・まとめ・計算ツールの一覧）を作る。`content/site.json` に `guide_api_url` があるときだけ `/guide/` のページ・入口・プライバシーポリシーの追記が出る。中継は `worker/`（Cloudflare Workers。APIキーはそこだけ）。直したら `cd worker && npm test`。

## 2. 毎朝の作業（9:27、スケジュールされたタスク）
1. ニュース確認（税制改正など最優先があれば、その記事）。
2. 手動ビルドを実行。前日〜当日に公開された記事をスマホ幅で確認し、関係するまとめページ（content/pages/ の covered-call-matome・nisa-matome・fire-matome・tax-matome）にカードを足す。
3. 新しい記事は**月曜だけ1本**、下書きで作る。投資夫婦の実体験・実データを軸に、検索される具体的な悩み1つに答える。公開はユーザーのOK後（OKが出たら、予約の空いている日の7:00）。
4. 既存記事の改善を最大5本：(a) **本文の短縮を2本**（ops/RULES.md の「読みやすさ」。見本は mutual-fund-regular-withdrawal（2026-12-28 ユーザーOK）：会話は全部残す・比べる文章は図（COMPARE等）に・2〜3割減。新しい本文をHTMLファイルに書き、`python3 tools/check_shorten.py <slug> <file>` でOKを確かめてから `--write`。公開中で長い記事から。旗艦記事560・566・462・510は提案してOKを待つ。ops/STATUS.md の「短縮済み」に記録）、(b) 古い数字の更新（ops/STATUS.md の「鮮度：未対応」）、(c) Search Consoleの新しいデータがあるときだけタイトル・説明文の改善、(d) まとめページ・計算ツール集を育てる。
5. Xの予約：social/x_queue.json（記事紹介）、social/x_casual.json（つぶやき）の未投稿がそれぞれ5件未満のときだけ補充。`python3 scripts/x_post.py check`。
6. ビルド → 390px確認 → コミット → push → デプロイ確認 → 公開ページ確認。
7. 毎月1日：Search Consoleの書き出しをお願いし、目標との差を表で報告。
8. ops/STATUS.md（と作業環境の facts.md）を更新して push。
9. 報告：日本語で、要点・URL・必要ならアイキャッチ指示文（1回貼れば全部作れる形）・体験談の質問、最後に「あなたにやってもらうこと」「やったほうがいいこと（任意）」「私が次に進めること」の3つの表。

- 注意：tools/builders/ のスクリプトは下書きを作ったときのもの。公開後に本文を直したあとは、再実行すると直した内容が消えるので使わない。

## 2026-12-31 からの変更（ユーザー依頼「目標に届くように改善」）
- 新しい記事は週3本（月・水・金）。テーマは ops/GROWTH.md の候補の上から。★の記事はユーザーの数字が届いてから書く（届くまでは次の候補へ）。
- 既存記事の改善は1日最大3本（短縮2本＋検索の言葉に合わせた見出しの調整1本）。
- 毎月1日の月次報告では、ops/GROWTH.md の途中の目安（1月末150・2月末400・3月末1,000）と比べる。
