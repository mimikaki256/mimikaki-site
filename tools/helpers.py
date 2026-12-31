"""記事の本文（HTML）を作る部品。content/posts/*.json の body に入れる。
使い方：import sys; sys.path.insert(0,'tools'); from helpers import *
図の文字は15px以上。<table>は使わない。"""
import html as _h
def e(s): return _h.escape(str(s),quote=True)
def S(t): return f'<strong>{t}</strong>'
def A(url,text):
    ext = not url.startswith('https://mimikaki.org')
    return f'<a href="{url}"'+(' target="_blank" rel="noopener noreferrer"' if ext else '')+f'>{text}</a>'
def P(t): return f'<p>{t}</p>\n'
def H2(t): return f'<h2 class="wp-block-heading cc-post-h2">{t}</h2>\n'
def H3(t): return f'<h3 class="wp-block-heading">{t}</h3>\n'
def TALK(who,t,mood='neutral'):
    """who: 'husband' か 'wife'。夫婦の気持ち・予定はユーザーが言ったことだけ。"""
    return f'<div class="tp-talk {who} {mood}"><p>{t}</p></div>\n'
def BOX(title,items,color='#0d6b58',bg='#eef6f2',border='#cfe3d9'):
    li=''.join(f'<li>{x}</li>' for x in items)
    return (f'<div style="background:{bg};border:1px solid {border};border-left:5px solid {color};padding:16px 18px;border-radius:9px;margin:16px 0 22px;line-height:1.85">'
            f'<strong style="display:block;font-size:17px;margin-bottom:6px">{title}</strong><ul style="margin:0;padding-left:1.3em">{li}</ul></div>\n')
def _card(title,inner,note=None):
    n=f'<div style="font-size:15px;color:#555;margin-top:8px">{note}</div>' if note else ''
    return f'<div style="border:1px solid #d8e2dd;border-radius:14px;background:#fff;padding:16px;margin:18px 0"><div style="font-weight:700;font-size:17px;margin-bottom:10px">{title}</div>{inner}{n}</div>\n'
def BARS(title,rows,unit='',note=None):
    """rows: [(ラベル, 値, 色)]。値は0以上。対数グラフは使わない。"""
    mx=max(abs(v) for _,v,_ in rows) or 1; out=''
    for lab,v,c in rows:
        w=max(1,round(abs(v)/mx*100))
        out+=(f'<div style="margin:9px 0"><div style="display:flex;justify-content:space-between;font-size:15px"><span>{lab}</span><strong>{v:,}{unit}</strong></div>'
              f'<div style="background:#eef3f1;border-radius:6px;height:16px"><div style="width:{w}%;height:16px;border-radius:6px;background:{c}"></div></div></div>')
    return _card(title,out,note)
def EQ(title,terms,result,note=None):
    """terms: [(上の文字, 太字, 前の記号)]、result: (上の文字, 太字)"""
    box=lambda a,b,bg='#eef3f1',fg='': (f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:12px;padding:10px 12px;min-width:96px;text-align:center;background:{bg}{fg}">'
                                        f'<span style="font-size:15px">{a}</span><strong style="font-size:19px">{b}</strong></div>')
    op=lambda s: f'<span style="font-size:22px;font-weight:700;color:#0d6b58">{s}</span>'
    inner=''.join((op(o) if o else '')+box(a,b) for a,b,o in terms)+op('＝')+box(result[0],result[1],'#0d6b58',';color:#fff')
    n=f'<div style="font-size:15px;color:#555;margin-top:10px">{note}</div>' if note else ''
    return f'<div style="border:1px solid #d8e2dd;border-radius:14px;background:#fff;padding:16px;margin:18px 0"><div style="font-weight:700;font-size:17px;margin-bottom:12px">{title}</div><div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">{inner}</div>{n}</div>\n'
def CHECK(title,items,tag='確認'):
    """items: [(見出し, 説明)]"""
    out=''.join(f'<div style="display:flex;gap:10px;align-items:flex-start;padding:10px 0;border-top:1px solid #e3ebe7"><span style="flex:none;padding:2px 10px;border-radius:999px;background:#0d6b58;color:#fff;font-size:15px;font-weight:700">{tag}</span><div style="font-size:15px"><strong>{a}</strong><br>{b}</div></div>' for a,b in items)
    return f'<div style="border:1px solid #d8e2dd;border-radius:14px;background:#fff;padding:16px;margin:18px 0"><div style="font-weight:700;font-size:17px;margin-bottom:8px">{title}</div>{out}</div>\n'
def TILES(title,tiles):
    """tiles: [(上, 大きい数字, 下)]"""
    out=''.join(f'<div style="background:#eef6f2;border-radius:12px;padding:12px;text-align:center"><div style="font-size:15px;color:#40564c">{a}</div><div style="font-size:24px;font-weight:800;color:#0d6b58;line-height:1.4">{b}</div><div style="font-size:15px;color:#40564c">{c}</div></div>' for a,b,c in tiles)
    return _card(title,f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px">{out}</div>')
def CARD(slug,title,text):
    """まとめページ用のカード"""
    return (f'<a href="https://mimikaki.org/{slug}/" style="display:block;border:2px solid #3d8b6e;border-radius:12px;padding:14px 16px;margin:12px 0;text-decoration:none;color:inherit;background:#fff">'
            f'<div style="font-weight:700;font-size:16px;color:#0d6b58">{title}</div><div style="font-size:15px;color:#40564c;margin-top:4px">{text}</div></a>\n')
def LC(slug):
    """リンクカードを置く印。build.py が、公開中の記事ならアイキャッチ・タイトル・説明つきのカードにする（未公開なら出ない）。
    本文の文中リンク（https://mimikaki.org/スラッグ/）も、build.py がその段落のあとに自動でカードを付ける。"""
    return f'<div class="lc-slot"><a href="https://mimikaki.org/{slug}/">{slug}</a></div>\n'
def COMPARE(title, items):
    """言葉で比べる図。items: [(名前, 特徴, 向く人・結果)]。スマホでは縦に1列、広い画面では横に並ぶ。"""
    cols = ['#0d6b58', '#b0463c', '#2e78aa', '#8a6a12']
    out = ''.join(
        f'<div style="background:#fff;border:2px solid {cols[i % 4]};border-radius:12px;padding:12px 14px">'
        f'<div style="font-size:17px;font-weight:800;color:{cols[i % 4]}">{a}</div>'
        f'<div style="font-size:16px;font-weight:700;color:#1f2b26;margin-top:4px;line-height:1.6">{b}</div>'
        f'<div style="font-size:15px;color:#40564c;margin-top:2px;line-height:1.6">→ {c}</div></div>'
        for i, (a, b, c) in enumerate(items))
    return _card(title, f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px">{out}</div>')
