#!/usr/bin/env python3
"""投資夫婦の資産形成術（mimikaki.org）静的サイトのビルド。
content/posts/*.json, content/pages/*.json, content/site.json -> _site/
使い方: python3 build.py [--now 2026-12-18T07:00:00] [--all]
  公開日（JST）が --now 以前の記事だけを出力（予約投稿）。--all で全部。
"""
import json, os, re, sys, html, shutil, glob, hashlib
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, '_site')
BASE = 'https://mimikaki.org'
SITE = '投資夫婦の資産形成術'
TAG = 'マンガでわかる、夫婦の資産形成'
JST = timezone(timedelta(hours=9))
GA = 'G-MXKGTMZEEE'
ADS = 'ca-pub-8281951139160260'
HUBS = [('covered-call-matome', 'カバードコール', 'カバードコール投資のまとめ', '563A・CHPYの実例つき。しくみ→比較→持ち方の順に読めます。'),
        ('nisa-matome', '新NISA', '新NISAのまとめ', 'つみたて枠・成長枠の使い方と、投資夫婦の実際の積立。'),
        ('fire-matome', 'FIRE・取り崩し', 'FIRE・取り崩しのまとめ', '必要な資金、暴落への備え、4％ルールと定期売却。')]
CAT_ICON = {'nisa': 'N', '投資信託・etf': '投', '節約・家計管理': '家', '投資の基礎知識': '基', 'dividend': '配', 'fire': 'F'}
CAT_ORDER = ['nisa', '投資信託・etf', 'dividend', 'fire', '投資の基礎知識', '節約・家計管理']
FOOT = [('profile', '運営者プロフィール'), ('サイトマップ', 'サイトマップ'), ('disclaimer', '免責事項'), ('editorial-policy', '編集方針'),
        ('privacy-policy-2', 'プライバシーポリシー'), ('terms', '利用規約'), ('contact', 'お問い合わせ')]

e = lambda s: html.escape(s or '', quote=True)


def url(slug):
    return f'{BASE}/{quote(slug)}/'


def caturl(slug):
    return f'{BASE}/category/{quote(slug)}/'


def load():
    site = json.load(open(os.path.join(ROOT, 'content/site.json'), encoding='utf-8'))
    posts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(ROOT, 'content/posts/*.json'))]
    pages = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(ROOT, 'content/pages/*.json'))]
    return site, posts, pages


def jdate(s):
    return datetime.fromisoformat(s).replace(tzinfo=JST)


def ymd(s):
    d = jdate(s)
    return f'{d.year}年{d.month}月{d.day}日'


def asset_ver():
    h = hashlib.md5()
    for f in sorted(glob.glob(os.path.join(ROOT, 'assets/*.css'))):
        h.update(open(f, 'rb').read())
    return h.hexdigest()[:8]


VER = None


def head(title, desc, canon, og_type='website', image=None, jsonld=None, noindex=False, extra=''):
    img = image or f'{BASE}/wp-content/uploads/2026/11/bd4e07dd278eca3752304d284dd7cecf.png'
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (jsonld or []))
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="max-image-preview:large">'}
<link rel="canonical" href="{e(canon)}">
<meta name="google-site-verification" content="FxM6Ymbkj4TRGuvJxbIEPC00OtwoeZVrwSuXmNbUCYk">
<meta property="og:locale" content="ja_JP">
<meta property="og:site_name" content="{SITE}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{e(img)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-32x32.png" sizes="32x32">
<link rel="icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-192x192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-180x180.png">
<link rel="stylesheet" href="/assets/site.css?v={VER}">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA}');</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" crossorigin="anonymous"></script>
{ld}{extra}</head>
'''


def header(site, active=None):
    hubs = ''.join(f'<a href="/{quote(s)}/" class="feat{" on" if active == s else ""}">{e(n)}</a>' for s, n, _, _ in HUBS)
    cats = {c['slug']: c for c in site['categories']}
    cl = ''.join(f'<a href="/category/{quote(s)}/"{" class=\"on\"" if active == s else ""}>{e(cats[s]["name"])}</a>' for s in CAT_ORDER if s in cats)
    return f'''<header class="site">
  <div class="bar">
    <a href="/" class="logo"><span class="mark" aria-hidden="true">¥</span><span class="ttl">{SITE}<small>{TAG}</small></span></a>
    <a href="/profile/" class="about">運営者プロフィール</a>
  </div>
  <nav class="gnav" aria-label="メニュー"><span class="lbl">まとめ</span>{hubs}<span class="sep" aria-hidden="true"></span>{cl}</nav>
</header>
'''


def footer():
    links = ''.join(f'<a href="/{quote(s)}/">{e(n)}</a>' for s, n in FOOT)
    return f'''<footer class="site">
  <div class="wrap">
    <a href="/" class="logo sm"><span class="mark" aria-hidden="true">¥</span><span class="ttl">{SITE}</span></a>
    <p class="fdesc">投資歴11年・FP2級・AFPの投資夫婦が、実際の運用の数字と公的なデータで、資産形成をわかりやすく検証しています。記事は一般的な情報で、投資の判断はご自身でお願いします。</p>
    <nav class="flinks">{links}</nav>
    <p class="copy">© {datetime.now(JST).year} {SITE}</p>
  </div>
</footer>
<script>
document.querySelectorAll('.entry-content table').forEach(function(t){{var p=t.parentElement;if(p&&!p.classList.contains('wp-block-table')&&getComputedStyle(p).overflowX==='visible'){{var w=document.createElement('div');w.className='tscroll';p.insertBefore(w,t);w.appendChild(t);}}}});
</script>
</body>
</html>
'''


def card(p, cats, small=False):
    f = p.get('featured') or {}
    img = f'<img src="{e(f.get("card") or f.get("src"))}" alt="" width="768" height="432" loading="lazy">' if f else '<div class="noimg"></div>'
    c = p['categories'][0] if p['categories'] else None
    chip = f'<span class="chip">{e(cats[c]["name"])}</span>' if c in cats else ''
    return f'<a class="pcard" href="/{quote(p["slug"])}/">{img}<div class="pb">{chip}<h3>{e(p["title"])}</h3><time datetime="{p["date"][:10]}">{ymd(p["date"])}</time></div></a>'


PREFIX = ''


def prefixed(s):
    """仮のURL（https://ユーザー名.github.io/mimikaki-site/）で見るときだけ、/ で始まるリンクの前に置く。"""
    if not PREFIX:
        return s
    s = re.sub(r'((?:href|src|action)=")/(?!/)', r'\1' + PREFIX + '/', s)
    s = re.sub(r'(srcset="[^"]*")', lambda m: re.sub(r'(^srcset="|,\s*)/(?!/)', lambda n: n.group(1) + PREFIX + '/', m.group(1)), s)
    return s


def write(path, s):
    if path.endswith('.html'):
        s = prefixed(s)
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)


def author_box():
    return '''<aside class="author">
<img src="/wp-content/uploads/2026/11/couple-avatar-240.webp" alt="投資夫婦" width="96" height="96" loading="lazy">
<div><b>この記事を書いた人：投資夫婦</b>
<p>投資歴11年・FP2級・AFP。日本株・米国個別株・FX・CFDも経験し、現在は投資信託の長期積立が中心。実際の運用実績と、数字にもとづく検証を発信しています。</p>
<a href="/profile/">運営者プロフィール ›</a>・<a href="/editorial-policy/">編集方針 ›</a></div>
</aside>'''


def build(now, include_all=False):
    global VER, PREFIX
    VER = asset_ver()
    site, posts, pages = load()
    PREFIX = site.get('path_prefix', '').rstrip('/')
    cats = {c['slug']: c for c in site['categories']}
    live = [p for p in posts if include_all or jdate(p['date']) <= now]
    live.sort(key=lambda p: p['date'], reverse=True)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # 静的ファイル
    shutil.copytree(os.path.join(ROOT, 'public'), OUT, dirs_exist_ok=True)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    css = ''.join(open(f, encoding='utf-8').read() + '\n' for f in [os.path.join(ROOT, 'assets', n) for n in ('base.css', 'wp-blocks.css', 'article-legacy.css', 'article.css')])
    open(os.path.join(OUT, 'assets/site.css'), 'w', encoding='utf-8').write(css)

    org = {'@type': 'Person', 'name': '投資夫婦', 'url': f'{BASE}/profile/'}

    # 記事
    for i, p in enumerate(live):
        cat = cats.get(p['categories'][0]) if p['categories'] else None
        canon = url(p['slug'])
        img = BASE + p['featured']['src'] if p.get('featured') else None
        crumbs = [('ホーム', BASE + '/')] + ([(cat['name'], caturl(cat['slug']))] if cat else []) + [(p['title'], canon)]
        ld = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'], 'description': p['description'],
               'datePublished': jdate(p['date']).isoformat(), 'dateModified': jdate(p['modified']).isoformat(),
               'mainEntityOfPage': canon, 'author': org, 'publisher': {'@type': 'Organization', 'name': SITE, 'url': BASE + '/'},
               **({'image': img} if img else {})},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': b} for n, (a, b) in enumerate(crumbs)]}]
        bc = ' › '.join(f'<a href="{e(b)}">{e(a)}</a>' for a, b in crumbs[:-1])
        rel = [q for q in live if q is not p and cat and cat['slug'] in q['categories']][:6]
        if len(rel) < 6:
            rel += [q for q in live if q is not p and q not in rel][:6 - len(rel)]
        newer = live[i - 1] if i > 0 else None
        older = live[i + 1] if i + 1 < len(live) else None
        fi = p.get('featured')
        hero = f'<img class="eyecatch" src="{e(fi["src"])}" alt="{e(fi.get("alt") or p["title"])}" width="{fi["w"] or 1672}" height="{fi["h"] or 941}" fetchpriority="high">' if fi else ''
        upd = f'<span>更新日 <time datetime="{p["modified"][:10]}">{ymd(p["modified"])}</time></span>' if p['modified'][:10] > p['date'][:10] else ''
        pn = ''.join([f'<a class="pn prev" href="/{quote(older["slug"])}/"><small>前の記事</small>{e(older["title"])}</a>' if older else '<span></span>',
                      f'<a class="pn next" href="/{quote(newer["slug"])}/"><small>次の記事</small>{e(newer["title"])}</a>' if newer else '<span></span>'])
        body = f'''<body class="single-post">
{header(site, cat['slug'] if cat else None)}<main class="wrap narrow">
<nav class="crumbs" aria-label="パンくず">{bc}</nav>
<article class="post">
<header class="ahead">{f'<a class="chip" href="/category/{quote(cat["slug"])}/">{e(cat["name"])}</a>' if cat else ''}
<h1 class="entry-title">{e(p['title'])}</h1>
<p class="dates"><span>公開日 <time datetime="{p['date'][:10]}">{ymd(p['date'])}</time></span>{upd}</p></header>
{hero}
<div class="entry-content">
{p['body']}
</div>
</article>
{author_box()}
<nav class="pnav">{pn}</nav>
<section class="related"><h2 class="sec">関連する記事</h2><div class="pgrid">{''.join(card(q, cats) for q in rel)}</div></section>
</main>
{footer()}'''
        write(f'{p["slug"]}/index.html', head(p.get('head_title') or p['title'], p['description'], canon, 'article', img, ld) + body)

    # 固定ページ
    for p in pages:
        canon = url(p['slug'])
        content = p['body']
        if p['slug'] == 'サイトマップ':
            content = sitemap_html(live, site, cats)
        if p['slug'] == 'contact':
            content = contact_html(site)
        crumbs = [('ホーム', BASE + '/'), (p['title'], canon)]
        ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': b} for n, (a, b) in enumerate(crumbs)]}]
        body = f'''<body class="page">
{header(site, p['slug'])}<main class="wrap narrow">
<nav class="crumbs" aria-label="パンくず"><a href="/">ホーム</a></nav>
<article class="post">
<header class="ahead"><h1 class="entry-title">{e(p['title'])}</h1></header>
<div class="entry-content">
{content}
</div>
</article>
</main>
{footer()}'''
        write(f'{p["slug"]}/index.html', head(p.get('head_title') or p['title'], p['description'], canon, 'website', None, ld) + body)

    # カテゴリー
    for c in site['categories']:
        items = [p for p in live if c['slug'] in p['categories']]
        canon = caturl(c['slug'])
        body = f'''<body class="archive">
{header(site, c['slug'])}<main class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="/">ホーム</a></nav>
<header class="lhead"><span class="ic big">{CAT_ICON.get(c['slug'], '・')}</span><div><h1>{e(c['name'])}</h1><p>{e(c['description'])}</p><small>{len(items)}記事</small></div></header>
<div class="pgrid">{''.join(card(p, cats) for p in items)}</div>
</main>
{footer()}'''
        write(f'category/{c["slug"]}/index.html', head(c.get('head_title') or c['name'], c.get('description', ''), canon) + body)

    # トップ
    counts = {c['slug']: sum(1 for p in live if c['slug'] in p['categories']) for c in site['categories']}
    catcards = ''.join(f'<a class="cat" href="/category/{quote(s)}/"><span class="ic">{CAT_ICON.get(s, "・")}</span><span><b>{e(cats[s]["name"])}</b><small>{counts.get(s, 0)}記事</small></span></a>' for s in CAT_ORDER if s in cats)
    hubcards = ''.join(f'<a class="hub" href="/{quote(s)}/"><span class="badge">まとめ</span><b>{e(t)} ›</b><span class="d">{e(d)}</span></a>' for s, _, t, d in HUBS)
    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'url': BASE + '/', 'description': site.get('home_description', '')}]
    body = f'''<body class="home">
{header(site)}<section class="hero"><div class="wrap">
<div><div class="badges"><span>実際の運用実績を公開</span><span>FP2級・AFP</span><span>投資歴11年</span></div>
<h1>夫婦の資産形成を、<br><em>実際の数字</em>で確かめる。</h1>
<p class="lead">新NISA・投資信託・カバードコール・FIRE。投資夫婦が自分の口座の数字と公的なデータをもとに、図とマンガでわかりやすく検証しています。</p>
<a class="btn" href="/nisa-matome/">まとめから読む</a><a class="btn sub" href="/investment-results-assets/">資産公開を見る</a></div>
<div class="duo"><img src="/wp-content/uploads/2026/11/husband_happy.webp" alt="投資夫婦の夫" width="150" height="150"><img src="/wp-content/uploads/2026/11/wife_happy.webp" alt="投資夫婦の妻" width="150" height="150"></div>
</div></section>
<main class="wrap">
<h2 class="sec">何をお探しですか？</h2><div class="cats">{catcards}</div>
<h2 class="sec">テーマ別のまとめ</h2><div class="hubs">{hubcards}</div>
<h2 class="sec">新着記事</h2><div class="pgrid">{''.join(card(p, cats) for p in live[:9])}</div>
<p class="more"><a class="btn sub" href="/{quote('サイトマップ')}/">すべての記事を見る</a></p>
<section class="about-box"><b>このサイトについて</b><p>投資夫婦（FP2級・AFP、投資歴11年）が、新NISA・投資信託・ETFの実際の運用と家計を記録しています。記事は公的な資料と運用会社の公表データで確かめて書いています。詳しくは<a href="/profile/">運営者プロフィール</a>と<a href="/editorial-policy/">編集方針</a>をご覧ください。投資の判断はご自身でお願いします。</p></section>
</main>
{footer()}'''
    write('index.html', head(site['home_title'], site['home_description'], BASE + '/', 'website', None, ld) + body)

    # 404
    write('404.html', head(f'ページが見つかりません – {SITE}', 'お探しのページは見つかりませんでした。', BASE + '/404.html', noindex=True) + f'''<body class="page">
{header(site)}<main class="wrap narrow"><article class="post"><h1 class="entry-title">ページが見つかりません</h1>
<div class="entry-content"><p>お探しのページは、移動したか削除された可能性があります。</p><p><a class="btn" href="/">トップページへ</a></p></div></article>
<section class="related"><h2 class="sec">新着記事</h2><div class="pgrid">{''.join(card(p, cats) for p in live[:6])}</div></section></main>
{footer()}''')

    # 転送（旧URL）
    for r in site.get('redirects', []):
        to = r['to']
        path = r['from'].strip('/')
        if not path or os.path.exists(os.path.join(OUT, path, 'index.html')):
            continue
        write(f'{path}/index.html', f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title>
<link rel="canonical" href="{e(to)}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={e(to)}">
<script>location.replace({json.dumps(to)});</script></head><body><p>このページは <a href="{e(to)}">{e(to)}</a> に移動しました。</p></body></html>''')

    # sitemap.xml
    urls = [(BASE + '/', live[0]['modified'] if live else None)]
    urls += [(url(p['slug']), p['modified']) for p in live]
    urls += [(url(p['slug']), p['modified']) for p in pages]
    urls += [(caturl(c['slug']), max([p['modified'] for p in live if c['slug'] in p['categories']] or [None])) for c in site['categories']]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{e(u)}</loc>' + (f'<lastmod>{jdate(m).isoformat()}</lastmod>' if m else '') + '</url>\n' for u, m in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
    write('ads.txt', 'google.com, pub-8281951139160260, DIRECT, f08c47fec0942fa0\n')
    if not PREFIX:
        write('CNAME', 'mimikaki.org\n')
    write('.nojekyll', '')
    return len(live), len(pages)


def sitemap_html(live, site, cats):
    out = ['<p>このサイトのすべての記事を、カテゴリーごとに並べています。</p>']
    hub = ''.join(f'<li><a href="/{quote(s)}/">{e(t)}</a></li>' for s, _, t, _ in HUBS)
    out.append(f'<h2 class="wp-block-heading">テーマ別のまとめ</h2><ul>{hub}</ul>')
    for s in CAT_ORDER:
        if s not in cats:
            continue
        items = [p for p in live if s in p['categories']]
        lis = ''.join(f'<li><a href="/{quote(p["slug"])}/">{e(p["title"])}</a></li>' for p in items)
        out.append(f'<h2 class="wp-block-heading">{e(cats[s]["name"])}（{len(items)}）</h2><ul>{lis}</ul>')
    fixed = ''.join(f'<li><a href="/{quote(s)}/">{e(n)}</a></li>' for s, n in FOOT if s != 'サイトマップ')
    out.append(f'<h2 class="wp-block-heading">このサイトについて</h2><ul>{fixed}</ul>')
    return '\n'.join(out)


def contact_html(site):
    form = site.get('contact_form_url')
    btn = f'<p><a class="btn" href="{e(form)}" target="_blank" rel="noopener">お問い合わせフォームを開く</a></p>' if form else '<p><b>（お問い合わせフォームのURLを設定してください）</b></p>'
    return f'''<p>当ブログ「投資夫婦の資産形成術」へのお問い合わせは、以下のフォームからお願いいたします。</p>
<p>記事内容についてのご質問、掲載情報の誤りのご指摘、広告掲載やお仕事に関するお問い合わせなどを受け付けています。</p>
<p>お問い合わせ内容によっては、返信できない場合があります。また、個別の投資助言や特定銘柄の売買判断には対応しておりません。</p>
{btn}
<p class="has-small-font-size">送信いただいた内容は、<a href="/privacy-policy-2/">プライバシーポリシー</a>にしたがって取り扱います。</p>'''


if __name__ == '__main__':
    now = datetime.now(JST)
    if '--now' in sys.argv:
        now = datetime.fromisoformat(sys.argv[sys.argv.index('--now') + 1]).replace(tzinfo=JST)
    n, m = build(now, '--all' in sys.argv)
    print(f'built {n} posts, {m} pages -> {OUT}')
