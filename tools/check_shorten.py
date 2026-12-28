"""本文の短縮を確かめる。python3 tools/check_shorten.py <slug> <新しい本文のファイル(.html)> [--write]
チェック：会話（tp-talk）の数が減っていない／新しい本文の数字が元の本文にある／<table>なし／
script（計算ツール）が残っている／字数が減っている。--write で記事に書き込む（公開中なら modified を更新）。"""
import json, re, sys, datetime
slug, newf = sys.argv[1], sys.argv[2]
write = '--write' in sys.argv
p = f'content/posts/{slug}.json'
o = json.load(open(p, encoding='utf-8'))
old, new = o['body'], open(newf, encoding='utf-8').read().strip()
strip = lambda h: re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S)
vis = lambda h: re.sub(r'<[^>]+>|\s', '', strip(h))
nums = lambda h: set(re.findall(r'\d[\d,，.．]*', vis(h).replace('&amp;', '&')))
ng = []
if new.count('tp-talk') < old.count('tp-talk'): ng.append(f"会話が減った {old.count('tp-talk')}→{new.count('tp-talk')}")
extra = sorted(n for n in nums(new) - nums(old) if not re.fullmatch(r'[0-9]', n))
if extra: ng.append('元にない数字 ' + ' '.join(extra[:15]))
if '<table' in new and '<table' not in old: ng.append('tableが増えた')
if len(re.findall(r'<script', old)) != len(re.findall(r'<script', new)): ng.append('scriptの数が変わった')
a, b = len(vis(old)), len(vis(new))
if b >= a: ng.append('字数が減っていない')
print(slug, f'{a}→{b}字 ({(a-b)*100//max(a,1)}%減)', '会話', old.count('tp-talk'), '→', new.count('tp-talk'), 'OK' if not ng else 'NG: ' + ' / '.join(ng))
if write and not ng:
    o['body'] = new
    if o['status'] == 'publish':
        o['modified'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%dT%H:%M:%S')
    json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('書き込み済み')
