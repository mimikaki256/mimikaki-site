# 投資夫婦の資産形成術（mimikaki.org）

WordPressから移した静的サイトです。GitHub Pages（GitHub Actions）で公開します。

- `content/posts/*.json` … 記事（`date` が日本時間で今より後なら予約扱いで、まだ公開しない）
- `content/pages/*.json` … 固定ページ
- `content/site.json` … カテゴリー・旧URLの転送・トップのタイトルなど
- `assets/*.css` … デザイン（`base.css` 全体、`article.css` 本文、`article-legacy.css`・`wp-blocks.css` は移す前の本文の部品）
- `public/` … そのまま公開するファイル（画像は `public/wp-content/uploads/` に、元のURLのまま）
- `build.py` … `_site/` を作る。`python3 build.py`
- `worker/` … 「記事案内」（質問すると記事を案内するページ）の中継。`content/site.json` に `guide_api_url` があるときだけ、ページ `/guide/` が出る。手順は `worker/README.md`

毎朝7:00（日本時間）に自動で作り直すので、予約した記事はその時間に公開されます。
