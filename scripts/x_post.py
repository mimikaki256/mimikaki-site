#!/usr/bin/env python3
"""Xへの自動投稿（GitHub Actions から実行）。

使い方:
  python scripts/x_post.py new     … 新しく公開された記事をお知らせする（1回に1本）
  python scripts/x_post.py queue   … social/x_queue.json の、まだ投稿していない先頭の1件を投稿する
                                      （URLつきの投稿は料金が高いので、予約リストにはURLを入れない。
                                        URLをつけるのは新しい記事のお知らせだけ）
  python scripts/x_post.py check   … 予約リストの文字数を確かめるだけ（投稿しない）
  --dry を付けると、投稿せずに内容だけ表示する。

鍵は環境変数 X_API_KEY / X_API_SECRET / X_ACCESS_TOKEN / X_ACCESS_TOKEN_SECRET
（GitHub の Secrets）から読む。鍵がなければ投稿せずに終わる。
"""
import base64, datetime, hashlib, hmac, json, os, re, secrets, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / 'social' / 'x_queue.json'
STATE = ROOT / 'social' / 'x_state.json'
SITE = 'https://mimikaki.org/'
JST = datetime.timezone(datetime.timedelta(hours=9))
API = 'https://api.x.com/2/tweets'
MAX_PER_DAY = 2


def weight(text):
    """X の文字数（URLは23、日本語などは2、英数字は1）。上限は280。"""
    n = 0
    for part in re.split(r'(https?://\S+)', text):
        if re.match(r'https?://', part):
            n += 23
            continue
        for ch in part:
            o = ord(ch)
            n += 1 if (o <= 4351 or 8192 <= o <= 8205 or 8208 <= o <= 8223 or 8242 <= o <= 8247) else 2
    return n


def load(p, default):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return default


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def now():
    return datetime.datetime.now(JST)


def posted_today(state):
    today = now().strftime('%Y-%m-%d')
    return sum(1 for h in state.get('history', []) if h['at'].startswith(today))


def oauth_header(method, url, keys):
    ck, cs, tk, ts = keys
    p = {'oauth_consumer_key': ck, 'oauth_nonce': secrets.token_hex(16),
         'oauth_signature_method': 'HMAC-SHA1', 'oauth_timestamp': str(int(time.time())),
         'oauth_token': tk, 'oauth_version': '1.0'}
    q = lambda s: urllib.parse.quote(s, safe='~')
    base = '&'.join([method, q(url), q('&'.join(f'{q(k)}={q(v)}' for k, v in sorted(p.items())))])
    key = f'{q(cs)}&{q(ts)}'
    p['oauth_signature'] = base64.b64encode(hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()).decode()
    return 'OAuth ' + ', '.join(f'{q(k)}="{q(v)}"' for k, v in sorted(p.items()))


def tweet(text, dry):
    w = weight(text)
    if w > 280:
        raise SystemExit(f'too long ({w}/280): {text}')
    print(f'--- ({w}/280)\n{text}\n---')
    if dry:
        return 'dry-run'
    keys = [os.environ.get(k, '') for k in ('X_API_KEY', 'X_API_SECRET', 'X_ACCESS_TOKEN', 'X_ACCESS_TOKEN_SECRET')]
    if not all(keys):
        print('X の鍵が登録されていないので、投稿しませんでした。')
        return None
    req = urllib.request.Request(API, data=json.dumps({'text': text}).encode(), method='POST',
                                 headers={'Authorization': oauth_header('POST', API, keys),
                                          'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f'X API error {e.code}: {e.read().decode()[:500]}')
    tid = body.get('data', {}).get('id')
    print('posted', tid)
    return tid


def record(state, kind, key, tid, text):
    state.setdefault('history', []).append({'at': now().strftime('%Y-%m-%dT%H:%M:%S'), 'kind': kind,
                                            'key': key, 'id': tid, 'text': text})


def posts():
    for f in sorted((ROOT / 'content' / 'posts').glob('*.json')):
        o = json.loads(f.read_text(encoding='utf-8'))
        yield o


def run_new(dry):
    state = load(STATE, {})
    done = set(state.get('announced', []))
    cutoff = now() - datetime.timedelta(days=2)
    for o in sorted(posts(), key=lambda o: o['date']):
        if o['status'] not in ('publish', 'future') or o['slug'] in done:
            continue
        d = datetime.datetime.fromisoformat(o['date']).replace(tzinfo=JST)
        if d > now() or d < cutoff:
            continue
        if posted_today(state) >= MAX_PER_DAY:
            print('today limit reached'); return
        url = f'{SITE}{o["slug"]}/'
        title = o.get('x_text') or o['title']
        text = f'【新しい記事】\n{title}\n\n{url}'
        tid = tweet(text, dry)
        if tid and not dry:
            state.setdefault('announced', []).append(o['slug'])
            record(state, 'new', o['slug'], tid, text)
            save(STATE, state)
        return
    print('no new article')


def run_queue(dry):
    state = load(STATE, {})
    q = load(QUEUE, [])
    if posted_today(state) >= MAX_PER_DAY:
        print('today limit reached'); return
    for item in q:
        if item.get('posted_at'):
            continue
        if item.get('not_before') and item['not_before'] > now().strftime('%Y-%m-%d'):
            continue
        if re.search(r'https?://', item['text']):
            raise SystemExit(f'queue item {item["id"]} has a URL (URL付きの投稿は料金が高いので外す)')
        tid = tweet(item['text'], dry)
        if tid and not dry:
            item['posted_at'] = now().strftime('%Y-%m-%dT%H:%M:%S')
            item['tweet_id'] = tid
            save(QUEUE, q)
            record(state, 'queue', item['id'], tid, item['text'])
            save(STATE, state)
        return
    print('queue is empty')


def run_check():
    q = load(QUEUE, [])
    ids = set()
    bad = 0
    for item in q:
        w = weight(item['text'])
        flag = 'NG' if w > 280 else 'ok'
        bad += w > 280
        if re.search(r'https?://', item['text']):
            flag = 'NG(URL)'; bad += 1
        assert item['id'] not in ids, item['id']
        ids.add(item['id'])
        print(f'{flag} {w:3}/280 {"済" if item.get("posted_at") else "未"} {item["id"]}')
    print('unposted', sum(1 for i in q if not i.get('posted_at')))
    if bad:
        raise SystemExit(1)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    dry = '--dry' in sys.argv
    {'new': lambda: run_new(dry), 'queue': lambda: run_queue(dry), 'check': run_check}[mode]()
