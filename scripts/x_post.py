#!/usr/bin/env python3
"""Xへの自動投稿（GitHub Actions から実行）。

使い方:
  python scripts/x_post.py new     … 新しく公開された記事をお知らせする（1回に1本）
  python scripts/x_post.py queue   … social/x_queue.json の、まだ投稿していない先頭の1件を投稿する
                                      （URLつきの投稿は料金が高いので、予約リストにはURLを入れない。
                                        URLをつけるのは新しい記事のお知らせだけ）
  python scripts/x_post.py check   … 予約リストの文字数を確かめるだけ（投稿しない）
  --dry を付けると、投稿せずに内容だけ表示する。

認証は OAuth 2.0（2026年12月以降に作ったXのアプリは OAuth 1.0a が使えない）。
GitHub の Secrets：X_CLIENT_ID / X_CLIENT_SECRET / X_REFRESH_TOKEN / GH_SECRETS_TOKEN。
X の refresh token は使うたびに新しいものに替わるので、受け取った新しい refresh token を
すぐに `gh secret set X_REFRESH_TOKEN` で保存してから投稿する（保存できなければ投稿しない）。
鍵がなければ投稿せずに終わる。最初の refresh token は scripts/x_auth.ps1 で作る。
"""
import base64, datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / 'social' / 'x_queue.json'
STATE = ROOT / 'social' / 'x_state.json'
CASUAL = ROOT / 'social' / 'x_casual.json'  # 記事の紹介ではない、ふだんのつぶやき
SITE = 'https://mimikaki.org/'
JST = datetime.timezone(datetime.timedelta(hours=9))
API = 'https://api.x.com/2/tweets'
MAX_PER_DAY = 3        # 1日の合計（記事のお知らせ・記事の紹介・つぶやき）
MAX_CASUAL_PER_DAY = 1 # そのうち、つぶやきは1日1件まで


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


TOKEN_URL = 'https://api.x.com/2/oauth2/token'


def mask(v):
    if os.environ.get('GITHUB_ACTIONS') and v:
        print(f'::add-mask::{v}', flush=True)



def can_save_secret():
    """X の refresh token を使う前に、GitHub の Secrets に書き込めるかを確かめる。
    書き込めないまま refresh すると、古い token は無効になり、新しい token も保存できず失われるため。"""
    import subprocess
    repo = os.environ.get('GITHUB_REPOSITORY', 'mimikaki256/mimikaki-site')
    r = subprocess.run(['gh', 'secret', 'set', 'X_WRITE_CHECK', '--repo', repo],
                       input='ok', text=True, capture_output=True)
    return r.returncode == 0, r.stderr[:300]

def access_token():
    cid, csec, rt = (os.environ.get(k, '') for k in ('X_CLIENT_ID', 'X_CLIENT_SECRET', 'X_REFRESH_TOKEN'))
    if not (cid and csec and rt):
        return None
    ok, err = can_save_secret()
    if not ok:
        raise SystemExit('GH_SECRETS_TOKEN で Secrets に書き込めないので、X の鍵には触らずに止めました'
                         '（合鍵の Secrets の権限を Read and write に）: ' + err)
    basic = base64.b64encode(f'{cid}:{csec}'.encode()).decode()
    data = urllib.parse.urlencode({'grant_type': 'refresh_token', 'refresh_token': rt}).encode()
    req = urllib.request.Request(TOKEN_URL, data=data, method='POST', headers={
        'Authorization': f'Basic {basic}', 'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            tok = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f'X token refresh failed {e.code}: {e.read().decode()[:300]}'
                         ' （X_REFRESH_TOKEN が古い可能性。scripts/x_auth.ps1 で作り直す）')
    at, new_rt = tok.get('access_token'), tok.get('refresh_token')
    mask(at); mask(new_rt)
    if new_rt and new_rt != rt:
        # 古い refresh token はもう使えないので、投稿より先に保存する
        import subprocess
        repo = os.environ.get('GITHUB_REPOSITORY', 'mimikaki256/mimikaki-site')
        r = subprocess.run(['gh', 'secret', 'set', 'X_REFRESH_TOKEN', '--repo', repo],
                           input=new_rt, text=True, capture_output=True)
        if r.returncode != 0:
            raise SystemExit('新しい refresh token を保存できなかったので、投稿しませんでした: ' + r.stderr[:300])
        print('refresh token saved')
    return at


def tweet(text, dry):
    w = weight(text)
    if w > 280:
        raise SystemExit(f'too long ({w}/280): {text}')
    print(f'--- ({w}/280)\n{text}\n---')
    if dry:
        return 'dry-run'
    at = access_token()
    if not at:
        print('X の鍵が登録されていないので、投稿しませんでした。')
        return None
    req = urllib.request.Request(API, data=json.dumps({'text': text}).encode(), method='POST',
                                 headers={'Authorization': f'Bearer {at}', 'Content-Type': 'application/json'})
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



def casual_today(state):
    today = now().strftime('%Y-%m-%d')
    return sum(1 for h in state.get('history', []) if h.get('kind') == 'casual' and h.get('at', '').startswith(today))


def run_casual(dry):
    """ふだんのつぶやきを1件投稿する。not_before より前・not_after を過ぎたものは使わない。"""
    state = load(STATE, {})
    q = load(CASUAL, [])
    if posted_today(state) >= MAX_PER_DAY or casual_today(state) >= MAX_CASUAL_PER_DAY:
        print('today limit reached'); return
    today = now().strftime('%Y-%m-%d')
    for item in q:
        if item.get('posted_at'):
            continue
        if item.get('not_before') and item['not_before'] > today:
            continue
        if item.get('not_after') and item['not_after'] < today:
            continue
        if re.search(r'https?://', item['text']):
            raise SystemExit(f'casual item {item["id"]} has a URL')
        tid = tweet(item['text'], dry)
        if tid and not dry:
            item['posted_at'] = now().strftime('%Y-%m-%dT%H:%M:%S')
            item['tweet_id'] = tid
            save(CASUAL, q)
            record(state, 'casual', item['id'], tid, item['text'])
            save(STATE, state)
        return
    print('casual queue is empty')


def run_status():
    """登録した鍵がそろっているかだけを表示する（値は表示しない）。"""
    for k in ('X_CLIENT_ID', 'X_CLIENT_SECRET', 'X_REFRESH_TOKEN', 'GH_TOKEN'):
        print(f'{k}: {"登録あり" if os.environ.get(k) else "未登録"}')
    if os.environ.get('GH_TOKEN') and os.environ.get('GITHUB_REPOSITORY'):
        import subprocess
        r = subprocess.run(['gh', 'api', f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/secrets", '--jq', '.secrets[].name'],
                           capture_output=True, text=True)
        print('GH_SECRETS_TOKEN で Secrets を読めるか:', 'OK' if r.returncode == 0 else 'NG（権限を確認）')
        ok, err = can_save_secret()
        print('GH_SECRETS_TOKEN で Secrets に書き込めるか:', 'OK' if ok else 'NG（Secrets の権限を Read and write に）')
        if not ok: print('  エラー:', err.strip())
        if r.returncode == 0:
            want = {'X_CLIENT_ID', 'X_CLIENT_SECRET', 'X_REFRESH_TOKEN', 'GH_SECRETS_TOKEN'}
            names = set(r.stdout.split()) - {'X_WRITE_CHECK'}
            print('そろっている名前:', ' '.join(sorted(names & want)) or 'なし')
            print('足りない名前:', ' '.join(sorted(want - names)) or 'なし')
            # 想定外の名前は、値を名前欄に入れた可能性があるので、名前そのものは表示しない
            print('想定外の名前の数:', len(names - want))

def run_check():
    q = load(QUEUE, []) + load(CASUAL, [])
    ids = set()
    bad = 0
    today = now().strftime('%Y-%m-%d')
    for item in q:
        w = weight(item['text'])
        flag = 'NG' if w > 280 else 'ok'
        bad += w > 280
        if re.search(r'https?://', item['text']):
            flag = 'NG(URL)'; bad += 1
        assert item['id'] not in ids, item['id']
        ids.add(item['id'])
        print(f'{flag} {w:3}/280 {"済" if item.get("posted_at") else "未"} {item["id"]}')
    for name, lst in (('queue', load(QUEUE, [])), ('casual', load(CASUAL, []))):
        live = [i for i in lst if not i.get('posted_at') and not (i.get('not_after') and i['not_after'] < today)]
        print(f'unposted {name}', len(live))
    if bad:
        raise SystemExit(1)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    dry = '--dry' in sys.argv
    {'new': lambda: run_new(dry), 'queue': lambda: run_queue(dry), 'casual': lambda: run_casual(dry), 'check': run_check, 'status': run_status}[mode]()
