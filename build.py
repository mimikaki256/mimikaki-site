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
        ('fire-matome', 'FIRE・取り崩し', 'FIRE・取り崩しのまとめ', '必要な資金、暴落への備え、4％ルールと定期売却。'),
        ('tax-matome', '税金・節税', '税金・節税のまとめ', '特定口座・iDeCo・ふるさと納税・損出し・確定申告。'),
        ('tools', '計算ツール', '計算ツール集', 'FIRE・年金・NISA・高配当を、自分の数字で試算できる16本。')]
CAT_ICON = {'nisa': 'N', '投資信託・etf': '投', '節約・家計管理': '家', '投資の基礎知識': '基', 'dividend': '配', 'fire': 'F'}
CAT_DESC = {'nisa': 'つみたて枠・成長枠の使い方と出口', '投資信託・etf': 'S&P500・オルカン・カバコETFの比較', 'dividend': '高配当・分配金の実例と注意点',
            'fire': '必要な資金と取り崩しの計画', '投資の基礎知識': '税金・金利・しくみをやさしく', '節約・家計管理': '家計簿・保険・株主優待・ポイント'}
# 2026-12-31：検索でクリックが取れている「実際の記録」の記事を前に出す（CHPY・トリプルNASDAQ）
POPULAR = ['investment-results-assets', 'chpy-triauto-cfd-investment-results', 'triple-nasdaq100-monthly-10000',
           'covered-call-etf-5-comparison', 'all-country-vs-sp500', 'nisa-tsumitate-growth-frame-how-to-use']
CAT_ORDER = ['nisa', '投資信託・etf', 'dividend', 'fire', '投資の基礎知識', '節約・家計管理']
FOOT = [('start-here', 'はじめての方へ'), ('glossary', '用語集'), ('profile', '運営者プロフィール'), ('articles', '記事一覧'), ('サイトマップ', 'サイトマップ'), ('disclaimer', '免責事項'), ('editorial-policy', '編集方針'),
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
    noindex = noindex or bool(PREFIX)  # 確認用のURL（github.io）は検索に出さない
    ld =''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (jsonld or []))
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
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(img)}">
<link rel="alternate" type="application/rss+xml" title="{SITE}" href="{BASE}/feed.xml">
<link rel="icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-32x32.png" sizes="32x32">
<link rel="icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-192x192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-180x180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@700;900&display=swap">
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
    <form class="hsearch" action="/articles/" method="get" role="search"><input type="search" name="q" placeholder="記事を探す" aria-label="記事を探す"><button type="submit" aria-label="検索"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></button></form>
  </div>
  <nav class="gnav" aria-label="メニュー"><span class="lbl">まとめ</span>{hubs}<span class="sep" aria-hidden="true"></span>{cl}</nav>
</header>
'''


FOOT_CATS = []
HAVE_PAGES = set()
LIVE = {}  # 公開中の記事 slug → 記事（リンクカード用）

XLOGO = '<svg class="xlogo" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>'
X_HANDLE = ''


def xfollow():
    if not X_HANDLE:
        return ''
    return (f'<aside class="xfollow"><b><span aria-hidden="true">⭐</span> Xで更新をお知らせ</b>'
            f'<p>新しい記事のお知らせ、運用の記録、お金の豆知識をポストしています。</p>'
            f'<a class="xbtn" href="https://x.com/intent/follow?screen_name={X_HANDLE}" target="_blank" rel="noopener">{XLOGO}@{X_HANDLE} をフォロー</a></aside>')


AFF = {}


def afbox(p):
    # アフィリエイトの枠。content/affiliates.json の enabled が false の間は何も出さない（AFF_FORCE=1 で手元確認用に表示）
    if not (AFF.get('enabled') or os.environ.get('AFF_FORCE') == '1'):
        return ''
    out = ''
    for k in AFF.get('placements', {}).get(p['slug'], []):
        g = AFF.get('programs', {}).get(k)
        if not g:
            continue
        out += (f'<aside class="afbox"><div class="afhead"><span class="pr">PR</span>{e(g["title"])}</div>'
                f'<p>{e(g["note"])}</p><div class="afban">{g["banner"]}</div>'
                f'<p class="aflink">{g["text"]}{e(g.get("button", ""))}</p></aside>')
    return out


def xshare(p, where):
    t = quote(p['title'], safe='')
    u = quote(url(p['slug']), safe='')
    via = f'&via={X_HANDLE}' if X_HANDLE else ''
    href = f'https://x.com/intent/post?text={t}&url={u}{via}'
    if where == 'top':
        return f'<a class="xshare top" href="{href}" target="_blank" rel="noopener">{XLOGO}ポスト</a>'
    return (f'<div class="xshare-end"><p>この記事が役に立ったら、Xでシェアしてもらえるとうれしいです。</p>'
            f'<a class="xbtn" href="{href}" target="_blank" rel="noopener">{XLOGO}この記事をポストする</a></div>')


def footer():
    links = ''.join(f'<a href="/{quote(s)}/">{e(n)}</a>' for s, n in FOOT if s not in ('start-here', 'glossary') or s in HAVE_PAGES)
    hubs = ''.join(f'<a href="/{quote(s)}/">{e(t)}</a>' for s, _, t, _ in HUBS)
    cl = ''.join(f'<a href="/category/{quote(s)}/">{e(n)}</a>' for s, n in FOOT_CATS)
    return f'''<footer class="site">
  <div class="wrap fgrid">
    <div class="fabout"><a href="/" class="logo sm"><span class="mark" aria-hidden="true">¥</span><span class="ttl">{SITE}</span></a>
    <p class="fdesc">投資歴11年・FP2級・AFPの投資夫婦が、実際の運用の数字と公的なデータで、資産形成をわかりやすく検証しています。記事は一般的な情報で、投資の判断はご自身でお願いします。</p>{f'<p class="fx"><a href="https://x.com/{X_HANDLE}" target="_blank" rel="noopener">{XLOGO}X（@{X_HANDLE}）</a></p>' if X_HANDLE else ''}</div>
    <nav class="fcol" aria-label="カテゴリー"><b>カテゴリー</b>{cl}</nav>
    <nav class="fcol" aria-label="まとめ"><b>テーマ別のまとめ</b>{hubs}<a href="/articles/">記事一覧（検索）</a></nav>
    <nav class="fcol" aria-label="サイト情報"><b>サイトについて</b>{links}</nav>
  </div>
  <div class="wrap"><p class="copy">© {datetime.now(JST).year} {SITE}</p></div>
</footer>
<script>
document.querySelectorAll('.entry-content table').forEach(function(t){{var p=t.parentElement;if(p&&!p.classList.contains('wp-block-table')&&getComputedStyle(p).overflowX==='visible'){{var w=document.createElement('div');w.className='tscroll';p.insertBefore(w,t);w.appendChild(t);}}}});
var sl=document.querySelectorAll('.stoc a');if(sl.length&&'IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{sl.forEach(function(a){{a.classList.toggle('on',a.getAttribute('href')=='#'+x.target.id)}})}}}})}},{{rootMargin:'0px 0px -70% 0px'}});sl.forEach(function(a){{var t=document.getElementById(a.getAttribute('href').slice(1));if(t)io.observe(t)}})}}var rp=document.querySelector('.rprog i');if(rp){{var art=document.querySelector('article.post');var f=function(){{var r=art.getBoundingClientRect();var t=Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)));rp.style.transform='scaleX('+t+')';}};addEventListener('scroll',f,{{passive:true}});f();}}
</script>
</body>
</html>
'''


def webp(u):
    """PNG・JPEG に軽い WebP（optimize_images.py で作ったもの）があれば、そちらのURLにする。"""
    def sub(m):
        path = m.group(2)
        w = re.sub(r'\.(png|jpe?g)$', '.webp', path, flags=re.I)
        return m.group(1) + w if w != path and os.path.isfile(os.path.join(ROOT, 'public', w.lstrip('/'))) else m.group(0)
    return re.sub(r'((?:https?://mimikaki\.org)?)(/wp-content/uploads/[^"\'\s,)<>?]+\.(?:png|jpe?g))', sub, u, flags=re.I)


IMG_DIM = {}


def dims(path):
    f = os.path.join(ROOT, 'public', path.lstrip('/'))
    if f not in IMG_DIM:
        try:
            from PIL import Image
            IMG_DIM[f] = Image.open(f).size
        except Exception:
            IMG_DIM[f] = None
    return IMG_DIM[f]



def add_class(tag, cls):
    """開きタグに class を足す（すでに class があれば後ろに足す）。"""
    if re.search(r'\sclass="', tag):
        return re.sub(r'\sclass="([^"]*)"', lambda m: f' class="{m.group(1)} {cls}"', tag, count=1)
    return tag[:-1] + f' class="{cls}">' if tag.endswith('>') else tag


def design_marks(body):
    """デザイン本の考え方を、表示のときだけ当てる（記事のデータは変えない）。
    ・「※」で始まる注記は、2行目以降を「※」の後ろにそろえる（突き出し）
    ・「この記事の結論」の囲みは、ほかの囲みより一段強く見せる"""
    body = re.sub(r'<p\b[^>]*>(?=\s*※)', lambda m: add_class(m.group(0), 'note-hang'), body)
    body = re.sub(r'<div\b[^>]*>(?=\s*(?:<[^>]+>\s*){0,2}この記事の結論)', lambda m: add_class(m.group(0), 'concl'), body)
    return body

def enhance(body, self_slug=None):
    """本文の画像を軽く・遅延読み込みにし、H2に目次用のidをつける。(本文, 目次の項目) を返す。"""
    if self_slug is not None:
        body = link_cards(body, self_slug)
    def img(m):
        t = m.group(0)
        src = re.search(r'src="(?:https?://mimikaki\.org)?(/wp-content/uploads/[^"]+)"', t)
        if src and not re.search(r'\swidth=', t):
            d = dims(src.group(1))
            if d:
                t = t.replace('<img ', f'<img width="{d[0]}" height="{d[1]}" ', 1)
        if 'loading=' not in t:
            t = t.replace('<img ', '<img loading="lazy" ', 1)
        if 'decoding=' not in t:
            t = t.replace('<img ', '<img decoding="async" ', 1)
        return t
    body = re.sub(r'<img\b[^>]*>', img, body)
    body = webp(body)
    body = design_marks(body)
    toc = []

    def h2(m):
        attrs, inner = m.group(1), m.group(2)
        text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', inner))).strip()
        if not text:
            return m.group(0)
        hid = f'sec{len(toc) + 1}'
        toc.append((hid, text))
        if ' id=' in attrs:
            return m.group(0)
        return f'<h2 id="{hid}"{attrs}>{inner}</h2>'
    body = re.sub(r'<h2\b([^>]*)>(.*?)</h2>', h2, body, flags=re.S)
    return body, toc


REF_H2 = re.compile(r'<h2\b[^>]*>\s*(参考情報|参考資料|出典|参考)')
LINK_RE = re.compile(r'href="(?:https?://mimikaki\.org)?/([a-z0-9\-]+)/?(?:[#?][^"]*)?"')
OLD_REL = re.compile(r'<div\b[^>]*>\s*<p\b[^>]*>\s*関連記事\s*</p>(?:(?!</?div\b).)*?href="(?:https?://mimikaki\.org)?/([a-z0-9\-]+)/?"(?:(?!</?div\b).)*?</div>', re.S)


def lcard(slug):
    """他の記事を案内するリンクカード（公開中の記事だけ。未公開なら空）"""
    q = LIVE.get(slug)
    if not q:
        return ''
    f = q.get('featured') or {}
    img = f'<img src="{e(webp(f.get("card") or f.get("src")))}" alt="" width="768" height="432" loading="lazy" decoding="async">' if f else '<span class="lc-noimg"></span>'
    d = q.get('description') or ''
    d = d[:70] + ('…' if len(d) > 70 else '')
    return (f'<a class="lcard" href="/{quote(slug)}/">{img}<span class="lc-b"><span class="lc-l">あわせて読みたい</span>'
            f'<span class="lc-t">{e(q["title"])}</span><span class="lc-d">{e(d)}</span></span></a>')


def top_blocks(body):
    """本文を、いちばん外側のタグごとの区切りに分ける（開始位置, 終了位置）"""
    out, depth, start = [], 0, None
    void = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'}
    for m in re.finditer(r'<(script|style)\b.*?</\1>|<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>|<!--.*?-->', body, re.S | re.I):
        if m.group(0).startswith('<!--'):
            continue
        if m.group(1):  # script・style は中身ごと1つのかたまり（JSの「i<BIZ」などをタグと読まない）
            if depth == 0:
                out.append((m.start(), m.end()))
            continue
        m_close, m_tag, m_self = m.group(2), m.group(3), m.group(4)
        close, tag, selfc = m_close, m_tag.lower(), m_self
        if tag in void or selfc:
            if depth == 0:
                out.append((m.start(), m.end()))
            continue
        if not close:
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth = max(0, depth - 1)
            if depth == 0 and start is not None:
                out.append((start, m.end())); start = None
    return out


def link_cards(body, self_slug):
    """古い「関連記事」の箱をリンクカードにし、本文中で他の記事を案内している段落のあとにカードを足す"""
    done = {self_slug}

    def old(m):
        sl = m.group(1)
        if sl in done:
            return ''
        done.add(sl)
        return lcard(sl)
    body = OLD_REL.sub(old, body)
    body = re.sub(r'<div class="lc-slot"><a href="https://mimikaki\.org/([a-z0-9\-]+)/">[^<]*</a></div>', old, body)
    done |= set(re.findall(r'class="lcard" href="/([a-z0-9\-]+)/"', body))
    out, last, in_ref = [], 0, False
    for a, b in top_blocks(body):
        blk = body[a:b]
        if blk.startswith('<h2'):
            in_ref = bool(REF_H2.match(blk))
        add = ''
        if not in_ref and 'class="lcard"' not in blk:
            for sl in LINK_RE.findall(blk):
                if sl in LIVE and sl not in done:
                    done.add(sl); add += lcard(sl)
        out.append(body[last:b] + add); last = b
    out.append(body[last:])
    return ''.join(out)


def toc_html(toc):
    if len(toc) < 3:
        return ''
    items = ''.join(f'<li><a href="#{h}">{e(t)}</a></li>' for h, t in toc)
    return f'<nav class="toc" aria-label="目次"><details open><summary>この記事の目次</summary><ol>{items}</ol></details></nav>'


def card(p, cats, small=False):
    f = p.get('featured') or {}
    img = f'<img src="{e(webp(f.get("card") or f.get("src")))}" alt="" width="768" height="432" loading="lazy" decoding="async">' if f else '<div class="noimg"></div>'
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


SITE_ABS = re.compile(r'<(?:a|img|source|video|iframe)\b[^>]*>')
STYLE_ABS = re.compile(r'(style="[^"]*)')


def relativize(s):
    # Same-site links and images use root-relative URLs, so they work over http and https alike.
    # <link>/<meta>/JSON-LD keep the absolute https URL (canonical, og:image).
    s = SITE_ABS.sub(lambda m: re.sub(r'https?://(?:www\.)?mimikaki\.org/', '/', m.group(0)), s)
    return STYLE_ABS.sub(lambda m: m.group(1).replace('https://mimikaki.org/', '/'), s)


def write(path, s):
    if path.endswith('.html'):
        s = prefixed(relativize(s))
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)


def side_html(toc=None):
    """PCだけ右に出す欄（目次・運営者・まとめ）。スマホでは隠す（同じ内容が本文の下にある）。"""
    t = ''
    if toc and len(toc) >= 3:
        t = '<div class="sbox stoc"><b>目次</b><ol>' + ''.join(f'<li><a href="#{h}">{e(x)}</a></li>' for h, x in toc) + '</ol></div>'
    prof = ('<div class="sbox sprof"><img src="/wp-content/uploads/2026/11/couple-avatar-240.webp" alt="" width="64" height="64" loading="lazy">'
            '<b>投資夫婦</b><p>投資歴11年・FP2級・AFP。投資信託の長期積立が中心の共働き夫婦。実際の運用の数字で発信しています。</p>'
            '<a href="/profile/">プロフィール ›</a></div>')
    hubs = '<div class="sbox shub"><b>テーマ別まとめ</b>' + ''.join(f'<a href="/{quote(sl)}/">{e(tt)} ›</a>' for sl, _, tt, _ in HUBS) + '</div>'
    return f'<aside class="side" aria-label="サイドバー">{prof}{hubs}{t}</aside>'


def author_box():
    return '''<aside class="author">
<img src="/wp-content/uploads/2026/11/couple-avatar-240.webp" alt="投資夫婦" width="96" height="96" loading="lazy">
<div><b>この記事を書いた人：投資夫婦</b>
<p>投資歴11年・FP2級・AFP。日本株・米国個別株・FX・CFDも経験し、現在は投資信託の長期積立が中心。実際の運用実績と、数字にもとづく検証を発信しています。</p>
<a href="/profile/">運営者プロフィール ›</a>・<a href="/editorial-policy/">編集方針 ›</a></div>
</aside>'''


def build(now, include_all=False):
    global VER, PREFIX, X_HANDLE, GUIDE_ON
    VER = asset_ver()
    site, posts, pages = load()
    X_HANDLE = site.get('x_handle', '')
    if os.environ.get('GUIDE_API_URL'):  # 手元で試すとき用（worker/README.md）
        site['guide_api_url'] = os.environ['GUIDE_API_URL']
    GUIDE_ON = bool(site.get('guide_api_url'))
    HAVE_PAGES.clear(); HAVE_PAGES.update(q['slug'] for q in pages if q.get('status') == 'publish')
    af = os.path.join(ROOT, 'content/affiliates.json')
    AFF.clear()
    if os.path.exists(af):
        AFF.update(json.load(open(af, encoding='utf-8')))
    PREFIX = site.get('path_prefix', '').rstrip('/')
    cats = {c['slug']: c for c in site['categories']}
    FOOT_CATS[:] = [(s, cats[s]['name']) for s in CAT_ORDER if s in cats]
    # 下書き（status=draft）は一覧・サイトマップに出さず、/preview/スラッグ/ に検索よけ付きで書き出す
    drafts = [p for p in posts if p.get('status') == 'draft']
    live = [p for p in posts if p.get('status') != 'draft' and (include_all or jdate(p['date']) <= now)]
    live.sort(key=lambda p: p['date'], reverse=True)
    LIVE.clear(); LIVE.update((q['slug'], q) for q in live)
    # 予約中（公開日前）の記事も、下書きと同じく /preview/ で確認できるようにする
    drafts += [p for p in posts if p.get('status') != 'draft' and p not in live]
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # 静的ファイル
    shutil.copytree(os.path.join(ROOT, 'public'), OUT, dirs_exist_ok=True)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    css = ''.join(open(f, encoding='utf-8').read() + '\n' for f in [os.path.join(ROOT, 'assets', n) for n in ('base.css', 'wp-blocks.css', 'article-legacy.css', 'article.css', 'polish.css', 'theme.css')])
    open(os.path.join(OUT, 'assets/site.css'), 'w', encoding='utf-8').write(css)

    org = {'@type': 'Person', 'name': '投資夫婦', 'url': f'{BASE}/profile/', 'description': '投資歴11年・FP2級・AFPの夫婦。投資信託の長期積立が中心。',
           'image': f'{BASE}/wp-content/uploads/2026/11/couple-avatar-240.webp', 'knowsAbout': ['新NISA', '投資信託', 'ETF', 'カバードコール', 'FIRE', '家計管理']}
    publisher = {'@type': 'Organization', 'name': SITE, 'url': BASE + '/',
                 'logo': {'@type': 'ImageObject', 'url': f'{BASE}/wp-content/uploads/2026/11/cropped-bd4e07dd278eca3752304d284dd7cecf-192x192.png', 'width': 192, 'height': 192}}
    def crumbs_ld(crumbs):
        return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': b} for n, (a, b) in enumerate(crumbs)]}

    # 記事
    for i, p in enumerate(live + drafts):
        is_draft = p in drafts
        cat = cats.get(p['categories'][0]) if p['categories'] else None
        canon = url(p['slug'])
        img = BASE + p['featured']['src'] if p.get('featured') else None
        crumbs = [('ホーム', BASE + '/')] + ([(cat['name'], caturl(cat['slug']))] if cat else []) + [(p['title'], canon)]
        ld = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'], 'description': p['description'],
               'datePublished': jdate(p['date']).isoformat(), 'dateModified': jdate(p['modified']).isoformat(),
               'mainEntityOfPage': canon, 'author': org, 'publisher': publisher, 'inLanguage': 'ja',
               **({'articleSection': cat['name']} if cat else {}),
               **({'image': img} if img else {})},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': b} for n, (a, b) in enumerate(crumbs)]}]
        bc = ' › '.join(f'<a href="{e(b)}">{e(a)}</a>' for a, b in crumbs[:-1])
        rel = [q for q in live if q is not p and cat and cat['slug'] in q['categories']][:6]
        if len(rel) < 6:
            rel += [q for q in live if q is not p and q not in rel][:6 - len(rel)]
        newer = live[i - 1] if (not is_draft and i > 0) else None
        older = live[i + 1] if (not is_draft and i + 1 < len(live)) else None
        fi = p.get('featured')
        pbody, toc = enhance(p['body'], p['slug'])
        hero = f'<img class="eyecatch" src="{e(webp(fi["src"]))}" alt="{e(fi.get("alt") or p["title"])}" width="{fi["w"] or 1672}" height="{fi["h"] or 941}" fetchpriority="high">' if fi else ''
        mins = max(1, round(len(re.sub(r'<[^>]+>|\s', '', p['body'])) / 600))
        upd = f'<span>更新日 <time datetime="{p["modified"][:10]}">{ymd(p["modified"])}</time></span>' if p['modified'][:10] > p['date'][:10] else ''
        pn = ''.join([f'<a class="pn prev" href="/{quote(older["slug"])}/"><small>前の記事</small>{e(older["title"])}</a>' if older else '<span></span>',
                      f'<a class="pn next" href="/{quote(newer["slug"])}/"><small>次の記事</small>{e(newer["title"])}</a>' if newer else '<span></span>'])
        body = f'''<body class="single-post">
<div class="rprog" aria-hidden="true"><i></i></div>
{header(site, cat['slug'] if cat else None)}<main class="wrap">
<nav class="crumbs" aria-label="パンくず">{bc}</nav>
<div class="layout"><div class="maincol">
<article class="post">
<header class="ahead">{f'<a class="chip" href="/category/{quote(cat["slug"])}/">{e(cat["name"])}</a>' if cat else ''}
<h1 class="entry-title">{e(p['title'])}</h1>
<p class="dates"><span>公開日 <time datetime="{p['date'][:10]}">{ymd(p['date'])}</time></span>{upd}<span>読了目安 約{mins}分</span></p>
<p class="byline"><img src="/wp-content/uploads/2026/11/couple-avatar-240.webp" alt="" width="28" height="28">投資夫婦（FP2級・AFP／投資歴11年）{xshare(p, 'top')}</p></header>
{hero}
{toc_html(toc)}
<div class="entry-content">
{pbody}
</div>
{afbox(p)}{xshare(p, 'end')}
</article>
{author_box()}
{xfollow()}
<nav class="pnav">{pn}</nav>
<section class="related"><h2 class="sec">次に読みたい記事</h2><div class="pgrid">{''.join(card(q, cats) for q in rel)}</div></section>
<aside class="hubcta"><b>テーマごとに、順番に読むなら</b><div>{''.join(f'<a href="/{quote(s)}/"><span class="badge">まとめ</span>{e(t)} ›</a>' for s, _, t, _ in HUBS)}</div></aside>
</div>{side_html(toc)}</div>
</main>
{footer()}'''
        times = f'<meta property="article:published_time" content="{jdate(p["date"]).isoformat()}">\n<meta property="article:modified_time" content="{jdate(p["modified"]).isoformat()}">\n'
        write(f'preview/{p["slug"]}/index.html' if is_draft else f'{p["slug"]}/index.html',
              head(p.get('head_title') or p['title'], p['description'], canon, 'article', img, ld, noindex=is_draft, extra=times) + body)

    # 固定ページ
    for p in pages:
        canon = url(p['slug'])
        content = p['body']
        if p['slug'] == 'サイトマップ':
            content = sitemap_html(live, site, cats)
        if p['slug'] == 'contact':
            content = contact_html(site)
        if p['slug'] == 'privacy-policy-2' and GUIDE_ON:
            content += GUIDE_PRIVACY
        content, _ = enhance(content)
        crumbs = [('ホーム', BASE + '/'), (p['title'], canon)]
        ld = [crumbs_ld(crumbs)]
        if p['slug'] == 'profile':
            ld.append({'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': canon, 'mainEntity': org})
        body = f'''<body class="page">
{header(site, p['slug'])}<main class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="/">ホーム</a></nav>
<div class="layout"><div class="maincol">
<article class="post">
<header class="ahead"><h1 class="entry-title">{e(p['title'])}</h1></header>
<div class="entry-content">
{content}
</div>
</article>
</div>{side_html()}</div>
</main>
{footer()}'''
        if p.get('status') == 'draft':
            # 下書きの固定ページは /preview/スラッグ/ に検索よけ付きで書き出し、サイトマップにも出さない
            write(f'preview/{p["slug"]}/index.html', head(p.get('head_title') or p['title'], p['description'], canon, 'website', None, ld, noindex=True) + body)
            continue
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
<p class="more"><a class="btn sub" href="/articles/">すべての記事から探す</a></p>
</main>
{footer()}'''
        ld = [crumbs_ld([('ホーム', BASE + '/'), (c['name'], canon)]),
              {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': c['name'], 'url': canon, 'description': c.get('description', ''),
               'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'url': url(q['slug']), 'name': q['title']} for n, q in enumerate(items)]}}]
        write(f'category/{c["slug"]}/index.html', head(c.get('head_title') or c['name'], c.get('description', ''), canon, 'website', None, ld) + body)

    # トップ
    counts = {c['slug']: sum(1 for p in live if c['slug'] in p['categories']) for c in site['categories']}
    catcards = ''.join(f'<a class="cat" href="/category/{quote(s)}/"><span class="ic">{CAT_ICON.get(s, "・")}</span><span><b>{e(cats[s]["name"])}</b><em>{e(CAT_DESC.get(s, ""))}</em><small>{counts.get(s, 0)}記事</small></span></a>' for s in CAT_ORDER if s in cats)
    # テーマのまとめ4つはカードで、計算ツール集は種類が違うので横長の帯で（デザイン本：グルーピング）
    hubcards = ''.join(f'<a class="hub" href="/{quote(s)}/"><span class="badge">まとめ</span><b>{e(t)}&nbsp;›</b><span class="d">{e(d)}</span></a>' for s, _, t, d in HUBS if s != 'tools')
    toolstrip = ''.join(f'<a class="toolstrip" href="/{quote(s)}/"><span class="badge">計算ツール</span><b>{e(t)} ›</b><span class="d">{e(d)}</span></a>' for s, _, t, d in HUBS if s == 'tools')
    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'alternateName': '投資夫婦', 'url': BASE + '/', 'inLanguage': 'ja', 'description': site.get('home_description', ''),
           'publisher': publisher, 'potentialAction': {'@type': 'SearchAction', 'target': {'@type': 'EntryPoint', 'urlTemplate': BASE + '/articles/?q={search_term_string}'}, 'query-input': 'required name=search_term_string'}},
          {'@context': 'https://schema.org', **publisher}]
    body = f'''<body class="home">
{header(site)}<section class="hero"><div class="wrap">
<div><div class="badges"><span>実際の運用実績を公開</span><span>FP2級・AFP</span><span>投資歴11年</span></div>
<h1>夫婦の資産形成を、<br><em>実際の数字</em>で確かめる。</h1>
<p class="lead">新NISA・投資信託・カバードコール・FIRE。投資夫婦が自分の口座の数字と公的なデータをもとに、図とマンガでわかりやすく検証しています。</p>
{'<a class="btn" href="/start-here/">はじめての方へ</a>' if 'start-here' in HAVE_PAGES else '<a class="btn" href="/nisa-matome/">まとめから読む</a>'}<a class="btn sub" href="/investment-results-assets/">資産公開を見る</a>
<ul class="stats"><li><b>{len(live)}</b>本の記事</li><li><b>毎日</b>更新・見直し</li><li><b>実額</b>で損益を公開</li></ul></div>
<div class="hero-art"><img src="/wp-content/uploads/2026/12/top-hero-couple.webp" alt="ノートパソコンのグラフを見ながら話す投資夫婦" width="1200" height="900" fetchpriority="high"></div>
</div></section>
<main class="wrap">
<h2 class="sec">何をお探しですか？</h2><div class="cats">{catcards}</div>{'<p><a class="btn sub" href="/guide/">文章で質問して探す（記事案内）</a></p>' if GUIDE_ON else ''}
<h2 class="sec">テーマ別のまとめ</h2><div class="hubs">{hubcards}</div>{toolstrip}
<h2 class="sec">まず読んでほしい記事</h2><div class="pgrid pop">{''.join(card(p, cats) for p in [q for s in POPULAR for q in live if q['slug'] == s])}</div>
<h2 class="sec">新着記事</h2><div class="pgrid newest">{''.join(card(p, cats) for p in live[:9])}</div>
<p class="more"><a class="btn sub" href="/articles/">すべての記事を見る（{len(live)}本）</a></p>
<section class="about-box"><b>このサイトについて</b><p>投資夫婦（FP2級・AFP、投資歴11年）が、新NISA・投資信託・ETFの実際の運用と家計を記録しています。記事は公的な資料と運用会社の公表データで確かめて書いています。詳しくは<a href="/profile/">運営者プロフィール</a>と<a href="/editorial-policy/">編集方針</a>をご覧ください。投資の判断はご自身でお願いします。</p></section>
{xfollow()}
</main>
{footer()}'''
    write('index.html', head(site['home_title'], site['home_description'], BASE + '/', 'website', None, ld) + body)

    # 記事一覧（検索・カテゴリーで絞り込み）
    write('articles/index.html', head(f'記事一覧｜キーワードとカテゴリーで探す – {SITE}', f'{SITE}の全{len(live)}記事を、キーワード検索とカテゴリーで絞り込んで探せます。新NISA・投資信託・カバードコール・配当・FIRE・家計の記事を、アイキャッチつきで一覧にしています。',
                                  BASE + '/articles/', 'website', None, [crumbs_ld([('ホーム', BASE + '/'), ('記事一覧', BASE + '/articles/')])]) + articles_html(site, live, cats))
    # 記事案内（一覧はいつも作る。ページは中継のURLが設定されているときだけ）
    gcat = guide_catalog(live, pages, cats)
    write('guide/catalog.json', json.dumps(gcat, ensure_ascii=False, separators=(',', ':')))
    if GUIDE_ON:
        write('guide/index.html', head(f'記事案内｜質問して記事を探す – {SITE}', f'知りたいことを文章で入力すると、{SITE}の記事と計算ツールから、答えの手がかりになるページを案内します。',
                                       BASE + '/guide/', 'website', None, [crumbs_ld([('ホーム', BASE + '/'), ('記事案内', BASE + '/guide/')])], extra=GUIDE_CSS) + guide_html(site, len(live), len(gcat['tools'])))
    # RSS
    items = ''.join(f'<item><title>{e(p["title"])}</title><link>{url(p["slug"])}</link><guid isPermaLink="true">{url(p["slug"])}</guid>'
                    f'<pubDate>{jdate(p["date"]).strftime("%a, %d %b %Y %H:%M:%S +0900")}</pubDate><description>{e(p["description"])}</description></item>\n' for p in live[:20])
    write('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{SITE}</title><link>{BASE}/</link><description>{e(site.get("home_description", ""))}</description><language>ja</language>\n{items}</channel></rss>\n')

    # 404
    write('404.html', head(f'ページが見つかりません – {SITE}', 'お探しのページは見つかりませんでした。', BASE + '/404.html', noindex=True) + f'''<body class="page">
{header(site)}<main class="wrap"><article class="post"><h1 class="entry-title">ページが見つかりません</h1>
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
    urls += [(url(p['slug']), p['modified']) for p in pages if p.get('status') != 'draft']
    urls += [(BASE + '/articles/', live[0]['modified'] if live else None)]
    if GUIDE_ON:
        urls += [(BASE + '/guide/', live[0]['modified'] if live else None)]
    urls += [(caturl(c['slug']), max([p['modified'] for p in live if c['slug'] in p['categories']] or [None])) for c in site['categories']]
    pimg = {url(p['slug']): BASE + webp(p['featured']['src']) for p in live if p.get('featured')}
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(
        f'<url><loc>{e(u)}</loc>' + (f'<lastmod>{jdate(m).isoformat()}</lastmod>' if m else '')
        + (f'<image:image><image:loc>{e(pimg[u])}</image:loc></image:image>' if u in pimg else '') + '</url>\n' for u, m in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /preview/\n\nSitemap: {BASE}/sitemap.xml\n')
    write('ads.txt', 'google.com, pub-8281951139160260, DIRECT, f08c47fec0942fa0\n')
    if not PREFIX:
        write('CNAME', 'mimikaki.org\n')
    write('.nojekyll', '')
    return len(live), len(pages)


def articles_html(site, live, cats):
    """全記事をアイキャッチつきのカードで並べ、キーワードとカテゴリーで絞り込めるページ。"""
    import unicodedata
    chips = '<button type="button" class="fchip on" data-cat="">すべて<span>{}</span></button>'.format(len(live)) + ''.join(
        f'<button type="button" class="fchip" data-cat="{e(s)}">{e(cats[s]["name"])}<span>{sum(1 for p in live if s in p["categories"])}</span></button>'
        for s in CAT_ORDER if s in cats)
    hubs = ''.join(f'<a class="qlink" href="/{quote(s)}/">{e(t)} ›</a>' for s, _, t, _ in HUBS)
    cards = []
    for p in live:
        catnames = ' '.join(cats[c]['name'] for c in p['categories'] if c in cats)
        key = unicodedata.normalize('NFKC', f'{p["title"]} {p["description"]} {catnames}').lower()
        cards.append(card(p, cats).replace('<a class="pcard"', f'<a class="pcard" data-cat="{e(" ".join(p["categories"]))}" data-key="{e(key)}" data-date="{p["date"][:10]}"', 1))
    return f'''<body class="archive">
{header(site)}<main class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="/">ホーム</a></nav>
<header class="lhead"><span class="ic big">記</span><div><h1>記事一覧</h1><p>キーワードやカテゴリーで、読みたい記事を探せます。</p></div></header>
<section class="finder">
  <label class="fsearch"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
  <input type="search" id="q" placeholder="キーワードで探す（例：NISA 暴落、配当、iDeCo）" autocomplete="off" aria-label="キーワードで探す"></label>
  <div class="fchips" role="group" aria-label="カテゴリーで絞り込む">{chips}</div>
  <div class="fbar"><span id="count" aria-live="polite"></span><select id="sort" aria-label="並び順"><option value="new">新しい順</option><option value="old">古い順</option></select></div>
  <div class="qlinks"><span>まとめから読む：</span>{hubs}</div>{'<div class="qlinks"><span>言葉が思いつかないときは：</span><a class="qlink" href="/guide/">文章で質問して探す（記事案内） ›</a></div>' if GUIDE_ON else ''}
</section>
<div class="pgrid" id="list">{''.join(cards)}</div>
<p class="empty" id="empty" hidden>見つかりませんでした。言葉を短くするか、別の言葉で探してみてください。</p>
</main>
<script>
(function(){{
  var list=document.getElementById('list'),q=document.getElementById('q'),sort=document.getElementById('sort'),count=document.getElementById('count'),empty=document.getElementById('empty');
  var cards=[].slice.call(list.children),cat='';
  var p=new URLSearchParams(location.search);
  if(p.get('q'))q.value=p.get('q');
  if(p.get('cat'))cat=p.get('cat');
  function norm(s){{return (s||'').normalize('NFKC').toLowerCase().trim();}}
  function run(){{
    var words=norm(q.value).split(/\\s+/).filter(Boolean),n=0;
    cards.forEach(function(c){{
      var ok=(!cat||(' '+c.dataset.cat+' ').indexOf(' '+cat+' ')>=0)&&words.every(function(w){{return c.dataset.key.indexOf(w)>=0;}});
      c.hidden=!ok;if(ok)n++;
    }});
    count.textContent=n+'件の記事';empty.hidden=n>0;
    document.querySelectorAll('.fchip').forEach(function(b){{b.classList.toggle('on',b.dataset.cat===cat);}});
    var u=new URLSearchParams();if(q.value)u.set('q',q.value);if(cat)u.set('cat',cat);
    history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:''));
  }}
  function order(){{
    var s=cards.slice().sort(function(a,b){{return sort.value==='old'?a.dataset.date.localeCompare(b.dataset.date):b.dataset.date.localeCompare(a.dataset.date);}});
    s.forEach(function(c){{list.appendChild(c);}});
  }}
  q.addEventListener('input',run);sort.addEventListener('change',order);
  document.querySelectorAll('.fchip').forEach(function(b){{b.addEventListener('click',function(){{cat=b.dataset.cat;run();}});}});
  run();
}})();
</script>
{footer()}'''


# ---- 記事案内（質問すると、記事と計算ツールを案内するページ）----
# content/site.json に "guide_api_url"（worker/ の中継のURL）があるときだけ、ページと入口を出す。
# 記事の一覧（guide/catalog.json）は中継が読むので、いつも作る。
GUIDE_ON = False
GUIDE_CHIPS = ['iDeCoとNISAはどっちを先にやる？', '暴落したら売ったほうがいい？', 'オルカンとS&P500の違いは？', 'FIREにはいくら必要？', '分配金だけで生活できる？', '住宅ローンは繰上げ返済すべき？']
GUIDE_PRIVACY = """<h2>記事案内（AIによる自動回答）について</h2>
<p>当サイトの「記事案内」では、入力された質問に答えるため、質問の文章を米国Anthropic社のAI（Claude）に送信します。送信は、当サイトが利用するCloudflare社のサーバーを経由します。</p>
<p>当サイトは質問の文章を保存しません。使いすぎを防ぐため、接続元のIPアドレスを復元できない形に変換した値と、その日の利用回数を、最長2日間保存します。同じ質問への回答は、最長1時間、再利用のために一時的に保存します。</p>
<p>Anthropic社に送信された内容は、同社の規約にもとづいて一定期間保存されることがあります。氏名・口座番号などの個人情報は入力しないでください。</p>
<p>回答はAIが自動で作成したもので、内容の正確さを保証するものではありません。個別の投資助言や税務相談ではありません。</p>"""
GUIDE_CSS = """<style>
.gask{display:flex;flex-direction:column;gap:12px}
.gask label{font-weight:700;font-size:15px;color:var(--ink2)}
.grow{display:flex;gap:10px;flex-wrap:wrap;align-items:stretch}
.grow textarea{flex:1 1 240px;min-width:0;font:inherit;font-size:16px;line-height:1.6;color:var(--ink);background:#fff;border:1.5px solid var(--brand-100);border-radius:12px;padding:10px 12px;min-height:58px;resize:vertical}
.grow textarea:focus{border-color:var(--brand);outline:none}
.grow button{flex:0 0 auto;margin:0;border:0;cursor:pointer;font:inherit;font-weight:700;min-height:58px;border-radius:12px}
.grow button[disabled]{opacity:.55;cursor:default}
.gchips{display:flex;flex-wrap:wrap;gap:8px}
.gchips button{font:inherit;font-size:15px;line-height:1.5;cursor:pointer;text-align:left;background:var(--brand-50);border:1px solid var(--brand-100);color:var(--brand-d);border-radius:999px;padding:5px 14px}
.gchips button:hover{background:var(--brand-100)}
.gnote{margin:0;font-size:15px;color:var(--ink2)}
#gans{margin:20px 0}
.gbox{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:18px 16px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:16px}
.gq{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
.gq span{font-size:15px;font-weight:700;background:var(--brand);color:#fff;border-radius:6px;padding:1px 8px;white-space:nowrap}
.gq strong{font-size:18px;line-height:1.5;overflow-wrap:anywhere}
.gtext{margin:0;font-size:17px;line-height:1.9;overflow-wrap:anywhere}
.gtext.wait{color:var(--muted)}
.gwarn{margin:0;font-size:15px;background:var(--brand-50);border:1px solid var(--brand-100);border-radius:10px;padding:8px 12px}
.gbox h2{font-size:16px;margin:0 0 8px;color:var(--ink2)}
.gcards{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.gcard{display:block;text-decoration:none;color:inherit;border:1px solid var(--line2);border-radius:12px;padding:12px 14px;background:#fff}
.gcard:hover{border-color:var(--brand)}
.gcard.tool{background:var(--brand-50);border-color:var(--brand-100)}
.gcard .m{display:flex;gap:10px;flex-wrap:wrap;font-size:15px;color:var(--muted)}
.gcard .m b{color:var(--brand)}
.gcard .t{display:block;font-weight:700;font-size:17px;line-height:1.55;color:var(--brand-d);overflow-wrap:anywhere}
.gcard .d{display:block;font-size:15px;line-height:1.7;color:var(--ink2);overflow-wrap:anywhere}
.gdisc{margin:0;font-size:15px;color:var(--muted);border-top:1px dashed var(--line2);padding-top:12px}
.gabout{font-size:15px;color:var(--ink2);margin:24px 0}
.gabout h2{font-size:18px;margin:0 0 8px}
.gabout ul{margin:0;padding-left:1.3em}
@media (max-width:520px){.grow button{flex:1 1 100%}}
</style>
"""
GUIDE_JS = r"""<script>
(function(){
"use strict";
var API=__API__, CHIPS=__CHIPS__;
var $=function(id){return document.getElementById(id)};
var qEl=$('gq'),goEl=$('ggo'),ansEl=$('gans'),busy=false,catalog=null;
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
function safe(u){return typeof u==='string'&&/^https:\/\/mimikaki\.org\//.test(u)}
function card(x,isTool){
  var a=el('a','gcard'+(isTool?' tool':''));a.href=x.u;
  if(!isTool){var m=el('span','m');m.appendChild(el('b',null,x.c||''));if(x.date)m.appendChild(el('span',null,String(x.date).replace(/^(\d+)-0?(\d+)-0?(\d+)$/,'$1年$2月$3日')));a.appendChild(m)}
  a.appendChild(el('span','t',x.t||''));
  var d=x.d||'';a.appendChild(el('span','d',isTool||d.length<=92?d:d.slice(0,90)+'…'));
  var li=el('li');li.appendChild(a);return li;
}
function render(s){
  ansEl.textContent='';
  var box=el('div','gbox'),q=el('div','gq');q.appendChild(el('span',null,'質問'));q.appendChild(el('strong',null,s.q));box.appendChild(q);
  if(s.warn)box.appendChild(el('p','gwarn',s.warn));
  box.appendChild(el('p','gtext'+(s.wait?' wait':''),s.wait?'記事を探しています…':s.body));
  if(!s.wait){
    var arts=(s.arts||[]).filter(function(x){return safe(x.u)}),tools=(s.tools||[]).filter(function(x){return safe(x.u)});
    [[arts,'くわしく読む',false],[tools,'自分の数字で計算する',true]].forEach(function(g){
      if(!g[0].length)return;var d=el('div');d.appendChild(el('h2',null,g[1]));var ul=el('ul','gcards');g[0].forEach(function(x){ul.appendChild(card(x,g[2]))});d.appendChild(ul);box.appendChild(d);
    });
    if(!arts.length&&!tools.length){var p=el('p','gtext');p.appendChild(document.createTextNode('記事は '));var a=el('a',null,'記事一覧');a.href='../articles/';p.appendChild(a);p.appendChild(document.createTextNode(' からも探せます。'));box.appendChild(p)}
    box.appendChild(el('p','gdisc','AIによる自動回答です。記事の内容をもとに案内しており、個別の投資判断や税金の相談にはお答えできません。投資の判断はご自身でお願いします。'));
  }
  ansEl.appendChild(box);
}
/* AIにつながらないとき：2文字ずつの一致で探す */
function grams(s){s=s.normalize('NFKC').toLowerCase().replace(/[\s、。?!｜・「」()【】]/g,'');var g=[];for(var i=0;i<s.length-1;i++){var b=s.slice(i,i+2);if(!/^[ぁ-ん]{2}$/.test(b))g.push(b)}return g}
function keyword(q,cat){
  var g=grams(q);if(!g.length)return{arts:[],tools:[]};
  function score(t,d){var s=0,T=t.normalize('NFKC').toLowerCase(),D=d.normalize('NFKC').toLowerCase();g.forEach(function(b){if(T.indexOf(b)>=0)s+=3;else if(D.indexOf(b)>=0)s+=1});return s/g.length}
  function top(list,max,min){return list.map(function(x){return[score(x.t,x.d+(x.i||'')),x]}).filter(function(p){return p[0]>=min}).sort(function(a,b){return b[0]-a[0]}).slice(0,max).map(function(p){return p[1]})}
  return{arts:top(cat.articles,4,0.9),tools:top(cat.tools,2,1.2)};
}
function fallback(q,why){
  return (catalog?Promise.resolve(catalog):fetch('catalog.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(c){catalog=c;return c}))
  .then(function(c){var r=keyword(q,c);render({q:q,warn:why,body:r.arts.length||r.tools.length?'質問の言葉に近い記事を並べました。':'質問の言葉に近い記事が見つかりませんでした。言葉を変えて試してください。',arts:r.arts,tools:r.tools})})
  .catch(function(){render({q:q,warn:why,body:'記事を探せませんでした。時間をおいて試してください。',arts:[],tools:[]})});
}
var WHY={slow_down:'続けて質問できる回数を超えました。1分ほど待ってから試してください。いまは言葉の一致で探しました。',daily_you:'今日使える回数に達しました。明日また使えます。いまは言葉の一致で探しました。',daily_all:'今日はAIの利用が上限に達しました。いまは言葉の一致で探しました。'};
function track(mode){try{if(window.gtag)gtag('event','guide_ask',{mode:mode})}catch(e){}}
function ask(q){
  q=q.trim().slice(0,200);
  if(q.length<2||busy)return;
  busy=true;goEl.disabled=true;goEl.textContent='探しています';
  render({q:q,wait:true});
  var ctl=new AbortController(),timer=setTimeout(function(){ctl.abort()},45000);
  fetch(API+'/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:q}),signal:ctl.signal})
  .then(function(r){return r.json().then(function(j){return{ok:r.ok,j:j}})})
  .then(function(x){
    if(!x.ok||typeof x.j.answer!=='string'){track('keyword');return fallback(q,WHY[x.j&&x.j.error]||'AIにつながらなかったため、言葉の一致で探しました。')}
    track('ai');render({q:q,body:x.j.answer,arts:x.j.articles,tools:x.j.tools});
  })
  .catch(function(){track('keyword');return fallback(q,'AIにつながらなかったため、言葉の一致で探しました。')})
  .then(function(){clearTimeout(timer);busy=false;goEl.disabled=false;goEl.textContent='記事を探す'});
}
$('gform').addEventListener('submit',function(e){e.preventDefault();ask(qEl.value)});
qEl.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();ask(qEl.value)}});
CHIPS.forEach(function(c){var b=el('button',null,c);b.type='button';b.addEventListener('click',function(){qEl.value=c;ask(c)});$('gchips').appendChild(b)});
var pre=new URLSearchParams(location.search).get('q');if(pre)qEl.value=pre.slice(0,200);
})();
</script>
"""


def guide_whole(d):
    """途中で切れている説明文は、最後の「。」までにする（固定ページの説明は55字で切れているものがある）。"""
    d = d.strip()
    if d.endswith(('。', '？', '！')) or '。' not in d:
        return d
    return d[:d.rindex('。') + 1]


def guide_catalog(live, pages, cats):
    """中継（worker/）とページの予備検索が読む、公開中の記事・まとめ・計算ツールの一覧。"""
    arts = [{'t': p['title'], 'u': url(p['slug']), 'd': p['description'], 'c': ' '.join(cats[c]['name'] for c in p['categories'] if c in cats) or '記事', 'date': p['date'][:10]} for p in live]
    byslug = {q['slug']: q for q in pages if q.get('status') == 'publish'}
    for s in [h[0] for h in HUBS] + ['start-here', 'glossary']:
        if s in byslug:
            arts.append({'t': byslug[s]['title'], 'u': url(s), 'd': guide_whole(byslug[s].get('description', '')), 'c': 'まとめ', 'date': ''})
    tools = []
    if 'tools' in byslug:
        for u, x in re.findall(r'<a\b[^>]*href="([^"]*)"[^>]*>(.*?)</a>', byslug['tools']['body'], re.S):
            parts = [t.strip() for t in html.unescape(re.sub(r'<[^>]+>', '|', x)).split('|') if t.strip()]
            if len(parts) >= 3 and parts[2].startswith('入れるもの'):
                tools.append({'t': parts[0], 'd': parts[1], 'i': parts[2], 'u': BASE + u if u.startswith('/') else u})
    data = {'articles': arts, 'tools': tools}
    data['version'] = hashlib.sha1(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
    return data


def guide_html(site, n_articles, n_tools):
    js = GUIDE_JS.replace('__API__', json.dumps(site['guide_api_url'].rstrip('/'))).replace('__CHIPS__', json.dumps(GUIDE_CHIPS, ensure_ascii=False))
    return f"""<body class="archive">
{header(site)}<main class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="/">ホーム</a></nav>
<header class="lhead"><span class="ic big">案</span><div><h1>記事案内</h1><p>知りたいことを文章で入力すると、このサイトの記事{n_articles}本と計算ツール{n_tools}本から、答えの手がかりになるページを案内します。</p></div></header>
<section class="finder"><form class="gask" id="gform">
  <label for="gq">質問（200文字まで）</label>
  <div class="grow"><textarea id="gq" maxlength="200" rows="2" placeholder="例：新NISAは一括と積立、どっちがいい？"></textarea><button class="btn" id="ggo" type="submit">記事を探す</button></div>
  <div class="gchips" id="gchips" aria-label="質問の例"></div>
  <p class="gnote">AIが記事の一覧を読んで答えます。使える回数には1日の上限があります。</p>
</form></section>
<section id="gans" aria-live="polite"></section>
<section class="gabout"><h2>記事案内について</h2><ul>
<li>答えの根拠は、このサイトの記事と計算ツールの説明だけです。AIによる自動回答のため、内容が正確でないことがあります。くわしくはリンク先の記事で確かめてください。</li>
<li>「この商品を買うべきか」「自分の税金はいくらか」のような個別の判断にはお答えできません。</li>
<li>入力した質問は、回答を作るために米国Anthropic社のAI（Claude）に送信されます。氏名・口座番号などの個人情報は入力しないでください。取り扱いは<a href="/privacy-policy-2/">プライバシーポリシー</a>をご覧ください。</li>
</ul></section>
</main>
{js}{footer()}"""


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
