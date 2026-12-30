# 記事案内の中継（worker/）

サイトの「記事案内」ページ（`/guide/`）から質問を受け取り、Claude API に答えさせて返す小さなサーバーです。
Cloudflare Workers で動かします。APIキーはここだけに置き、サイトのページやこのリポジトリには書きません。

```
読者のブラウザ（mimikaki.org/guide/）
   │ 質問（200文字まで）
   ▼
中継（この worker/。Cloudflare Workers）── 記事の一覧 https://mimikaki.org/guide/catalog.json を読む
   │ 指示文＋記事の一覧＋質問
   ▼
Claude API
```

- 記事の一覧（`guide/catalog.json`）は `build.py` が毎回作ります。新しい記事は自動で案内の対象になります。
- AI には記事の番号だけを答えさせ、タイトルとURLは一覧から引きます。存在しないページは出ません。
- AI につながらないときは、ページ側が言葉の一致で記事を探します（費用はかかりません）。

## 公開までの手順（最初の1回だけ）

1. **APIキーを作る**：Claude Console（platform.claude.com）で APIキーを作り、控える。あわせて月の支出上限を設定しておく。
2. **Cloudflare のアカウントを作る**（無料プランで足ります）。
3. **この worker/ をデプロイする**。どちらかの方法で。
   - 画面から：Cloudflare の Workers & Pages → Create application → From Git repository → GitHub の `mimikaki-site`。
     Project name は `mimikaki-guide`、Deploy command は `cd worker && npm ci && npx wrangler deploy`（ルートディレクトリの欄はない）。
     一覧にリポジトリが出ないときは、GitHub の設定（Applications → Cloudflare Workers and Pages）でアクセスを許可する。
   - パソコンから：`cd worker && npm install && npx wrangler login && npx wrangler deploy`
4. **APIキーを登録する**：Worker の Settings → Variables and secrets（上のほう。Builds の中の同名の欄ではない）で、Secret にチェックを入れて `ANTHROPIC_API_KEY` に 1 のキーを入れる（パソコンからなら `npx wrangler secret put ANTHROPIC_API_KEY`）。
5. **動作を確かめる**：Worker のURL（`https://mimikaki-guide.〇〇.workers.dev`）をブラウザで開き、`guide relay: ok` と出ればよい。
6. **サイトにつなぐ**：`content/site.json` に `"guide_api_url": "https://mimikaki-guide.〇〇.workers.dev"` を足して push する。
   これで `/guide/` のページ、トップと記事一覧からの入口、プライバシーポリシーの追記が出ます。

やめるときは `guide_api_url` を消して push します（ページと入口が消えます）。

いまの本番：`https://mimikaki-guide.sunpo-lab.workers.dev`（2026-12-30 公開）。main に push すると Cloudflare が自動で作り直します。
main 以外のブランチ（プルリクエスト）では作りません。Worker の Settings → Builds → Previews Base の「Builds for Preview branches」をオフにしています（2026-12-30。オンにすると `npx wrangler preview` が動き、`wrangler.jsonc` に `previews` の項目が無いので失敗します）。
APIキーには有効期限があります。切れる前に新しいキーを作り、シークレットを入れ替えてください。

## 設定（wrangler.jsonc の vars）

| 名前 | いまの値 | 意味 |
|---|---|---|
| `MODEL` | `claude-haiku-5-5` | 使うモデル。答え方がルールを守れないときは `claude-sonnet-5-6` や `claude-opus-5-6` に上げる（費用は下の表） |
| `EFFORT` | `medium` | 考える深さ。`low` だと答えの文が不自然になることがあったので中にしている |
| `PER_IP_DAILY` | `10` | 同じ接続元が1日に使える回数 |
| `DAILY_CAP` | `100` | 全体で1日に使える回数。超えたら翌日まで言葉の一致だけになる |
| `ALLOWED_ORIGINS` | `https://mimikaki.org` | 呼び出しを受け付けるサイト |
| `CATALOG_URL` | `https://mimikaki.org/guide/catalog.json` | 記事の一覧の場所 |

ほかに、同じ接続元からは1分に5回まで（`ratelimits`）。同じ質問への答えは1時間使い回します（回数にも費用にも数えません）。
日付の区切りは日本時間です。回数は KV（`QUOTA`）に、IPアドレスを復元できない形にした値で数えています。

## 費用の目安（未計測の概算）

指示文と記事の一覧で、1回あたり約1.6万〜2万トークンを送ります。5分以内に続けて使われると、この部分は割引（キャッシュ）になります。

| モデル | 間があいたとき | 続けて使われたとき |
|---|---|---|
| Opus 5.6 | 約 $0.10 | 約 $0.015 |
| Sonnet 5.6 | 約 $0.05 | 約 $0.007 |
| Haiku 5.5 | 約 $0.003 | 約 $0.0005 |

実際の値は、Worker のログに出る `cache_read` / `cache_write` / `out` と、Console の使用量で確かめてください。
記事が増えると送る量も増えます。

## モデルについて

- いまは Haiku 5.5（2026-12-30 ユーザーの選択。安さを優先し、公開後に答え方を確かめて必要なら上げる）。
- Opus 5.6 に変える場合、送った内容が Anthropic 側で30日間保存される設定の組織でだけ使えます。
- 安全上の理由で回答が断られたときに既定の別モデルで答え直す設定（`fallbacks: "default"`）を入れています。この答え直しに対応していないモデル（Haiku 5.5 など）では、断られたらそのまま終わり、ページ側が言葉の一致に切り替えます。

## 確認のしかた

```bash
cd worker && npm install && npm test
```

本物の Claude API は呼ばず、代役のサーバーで、受け付け・回数制限・答えの読み取り・使い回しを確かめます。

サイト側を手元で試すとき：

```bash
GUIDE_API_URL=http://localhost:8787 python3 build.py
```

指示文（答え方のルール）は `guide.js` の `RULES` にあります。
