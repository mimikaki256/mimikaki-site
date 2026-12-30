// 中継の動作確認。本物の Claude API は呼ばず、代役のサーバーで形だけ確かめる。
//   cd worker && npm test
import http from "node:http";
import { spawn } from "node:child_process";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const UP = 8799, PORT = 8798, ORIGIN = "https://mimikaki.org";
const catalog = {
  version: "test1",
  articles: [
    { t: "オルカンとS&P500はどっちがいい？", u: "https://mimikaki.org/all-country-vs-sp500/", d: "違いと選び方", c: "投資信託・ETF", date: "2026-12-06" },
    { t: "暴落したら売るべき？", u: "https://mimikaki.org/stock-market-crash-sell-hold-dca/", d: "6つの暴落で検証", c: "NISA・資産形成", date: "2026-11-21" },
  ],
  tools: [{ t: "暴落で資産全体はいくら減る？", u: "https://mimikaki.org/market-crash-total-assets/#sec5", d: "資産全体の下落がわかる", i: "入れるもの：現金・株式" }],
};
const seen = [];
const up = http.createServer((req, res) => {
  if (req.url.startsWith("/catalog.json")) return res.end(JSON.stringify(catalog));
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    const b = JSON.parse(body);
    seen.push({ url: req.url, auth: req.headers.authorization || req.headers["x-api-key"], beta: req.headers["anthropic-beta"], b });
    const q = b.messages.at(-1).content;
    const msg = (text, stop = "end_turn") => ({ id: "msg_test", type: "message", role: "assistant", model: b.model, content: text == null ? [] : [{ type: "text", text }], stop_reason: stop, stop_sequence: null, usage: { input_tokens: 30, output_tokens: 80, cache_read_input_tokens: 5000, cache_creation_input_tokens: 0 } });
    res.setHeader("content-type", "application/json");
    if (q.includes("壊れる")) { res.statusCode = 400; return res.end(JSON.stringify({ type: "error", error: { type: "invalid_request_error", message: "x" } })); }
    if (q.includes("断る")) return res.end(JSON.stringify(msg(null, "refusal")));
    if (q.includes("天気")) return res.end(JSON.stringify(msg(JSON.stringify({ answer: "案内できる記事がありません。", articles: ["A1"], tools: [], in_scope: false }))));
    res.end(JSON.stringify(msg(JSON.stringify({ answer: "暴落の考え方はA2やA1で、金額はT1で確認できます（A2、A1）。NISA2024やS&P500の話もあります。下の記事のA2では例を、下の計算ツールのT1では金額を扱います。", articles: ["A2", "A2", "A99", "x", "A1"], tools: ["T1", "T7"], in_scope: true }))));
  });
}).listen(UP);

const vars = { ANTHROPIC_API_KEY: "test-key", ANTHROPIC_BASE_URL: `http://127.0.0.1:${UP}`, CATALOG_URL: `http://127.0.0.1:${UP}/catalog.json`, PER_IP_DAILY: "4" };
const dev = spawn("node_modules/.bin/wrangler", ["dev", "--port", String(PORT), "--ip", "127.0.0.1", "--local", "--persist-to", fs.mkdtempSync(path.join(os.tmpdir(), "guide-test-")), ...Object.entries(vars).flatMap(([k, v]) => ["--var", `${k}:${v}`])], { env: { ...process.env, WRANGLER_SEND_METRICS: "false", CI: "1" }, stdio: ["ignore", "pipe", "pipe"], detached: true });
let log = "";
dev.stdout.on("data", (d) => (log += d));
dev.stderr.on("data", (d) => (log += d));
const base = `http://127.0.0.1:${PORT}`;
const ask = (q, headers = { Origin: ORIGIN }) => fetch(`${base}/ask`, { method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify({ q }) });

let failed = false;
try {
  for (let i = 0; ; i++) {
    if (log.includes("Ready on")) break; // 自分が起動したサーバーの準備を待つ
    if (i > 80) throw new Error("wrangler dev did not start\n" + log.slice(-2000));
    await new Promise((r) => setTimeout(r, 500));
  }
  let r = await fetch(base); assert.equal((await r.text()).trim(), "guide relay: ok");
  r = await ask("暴落したら？", {}); assert.equal(r.status, 403, "Originなしは拒否");
  r = await ask("暴落したら？", { Origin: "https://evil.example" }); assert.equal(r.status, 403, "別サイトからは拒否");
  r = await fetch(`${base}/ask`, { method: "OPTIONS", headers: { Origin: ORIGIN, "Access-Control-Request-Method": "POST" } });
  assert.equal(r.status, 204); assert.equal(r.headers.get("access-control-allow-origin"), ORIGIN);
  r = await ask("あ"); assert.equal(r.status, 400, "短すぎ");
  r = await ask("あ".repeat(201)); assert.equal(r.status, 413, "長すぎ");
  assert.equal(seen.length, 0, "ここまでAIは呼ばれない");

  r = await ask("暴落したら売ったほうがいい？"); assert.equal(r.status, 200);
  let j = await r.json();
  assert.deepEqual(j.articles.map((a) => a.u), [catalog.articles[1].u, catalog.articles[0].u], "存在しない番号と重複は除く");
  assert.deepEqual(j.tools.map((a) => a.u), [catalog.tools[0].u]);
  assert.equal(j.in_scope, true);
  assert.equal(j.answer, "暴落の考え方は下の記事で、金額は下の計算ツールで確認できます。NISA2024やS&P500の話もあります。下の記事では例を、下の計算ツールでは金額を扱います。", "答えの中の記事番号は言葉に置きかえる");
  const s = seen[0];
  assert.match(s.auth, /test-key$/, "キーは中継からだけ送る"); assert.match(s.beta, /server-side-fallback-2026-07-01/);
  assert.equal(s.b.model, "claude-haiku-5-5"); assert.equal(s.b.fallbacks, "default");
  assert.equal(s.b.output_config.effort, "medium"); assert.equal(s.b.output_config.format.type, "json_schema");
  assert.deepEqual(s.b.system[0].cache_control, { type: "ephemeral" });
  assert.ok(s.b.system[0].text.includes("A2｜NISA・資産形成｜暴落したら売るべき？"), "記事一覧が指示に入る");
  assert.equal(s.b.messages.length, 1); assert.equal(s.b.messages[0].content, "【質問】\n暴落したら売ったほうがいい?", "全角記号は半角にそろえて送る");
  assert.ok(!("thinking" in s.b) && !("temperature" in s.b));

  r = await ask("暴落したら売ったほうがいい？"); assert.equal(r.status, 200); assert.equal(seen.length, 1, "同じ質問は使い回す");
  r = await ask("今日の天気は？"); j = await r.json(); assert.equal(j.in_scope, false); assert.equal(j.articles.length, 1, "対象外でも、挙げられた記事は一覧にあるものだけ返す");
  r = await ask("断るはずの質問"); assert.equal(r.status, 502); assert.equal((await r.json()).error, "ai");
  r = await ask("壊れるはずの質問"); assert.equal(r.status, 502);
  r = await ask("5回目の質問です"); assert.equal(r.status, 429, "1日の回数（テストでは4回）を超えたら止める");
  assert.equal((await r.json()).error, "daily_you");
  // 指示（記事一覧まで）が毎回同じ＝キャッシュが効く形か
  assert.equal(new Set(seen.map((x) => x.b.system[0].text)).size, 1);
  console.log(`ok: ${seen.length} upstream calls`);
} catch (err) {
  failed = true;
  console.error(err);
  console.error(log.slice(-1500));
} finally {
  try { process.kill(-dev.pid, "SIGTERM"); } catch {} // 子プロセスごと止める
  up.close();
  setTimeout(() => process.exit(failed ? 1 : 0), 300);
}
