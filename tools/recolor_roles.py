"""記事内の囲み・帯・背景の色を4つの役割の色に、角の丸みを2種類にそろえる。
グラフ（svg）・計算ツール（script）・style の中は触らない。灰色・濃い文字色はそのまま。
使い方: python3 recolor.py [--write]
"""
import json, glob, re, sys, colorsys, collections

FAM = {
    #        強い色（枠・帯・文字）  文字・塗り用（白文字がのる）  うすい背景   中間（細い枠）
    'main': dict(strong='#0d6b58', solid='#0d6b58', tint='#eef6f2', mid='#cfe3d9'),
    'info': dict(strong='#2e78aa', solid='#2e78aa', tint='#eef6fc', mid='#cbdfee'),
    'warn': dict(strong='#b0463c', solid='#b0463c', tint='#fdf1ef', mid='#efcdc8'),
    'gold': dict(strong='#d4a62a', solid='#8a6a12', tint='#fff8e6', mid='#ecdba8'),
}


def family(h):
    deg = h * 360
    if 85 <= deg < 185: return 'main'
    if 185 <= deg < 238: return 'info'
    if 238 <= deg < 300: return 'main'      # 紫（判定の答えなど）は、メインの緑に
    if deg >= 330 or deg < 22: return 'warn'
    if 22 <= deg < 62: return 'gold'
    return None


def target(hexc, prop):
    r, g, b = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    fam = family(h)
    if not fam: return None
    f = FAM[fam]
    if 0.36 <= l <= 0.72 and s >= 0.35:
        if prop.startswith('border'): return f['strong']
        return f['solid']                      # 文字色・塗り（白文字のバッジなど）
    if 0.92 <= l < 0.975 and s >= 0.4 and prop.startswith('background'): return f['tint']
    if 0.78 <= l < 0.92 and s >= 0.3 and prop.startswith('border'): return f['mid']
    return None


PROP = re.compile(r'((?:border(?:-left|-right|-top|-bottom)?|background(?:-color)?|color)\s*:\s*[^;"\']*?)(#[0-9a-fA-F]{6})\b')
SKIP = re.compile(r'<(svg|script|style)\b.*?</\1>', re.S | re.I)
stats = collections.Counter(); changed_files = 0


STYLE = re.compile(r'style=(\\?")(.*?)\1', re.S)
BAR = re.compile(r'width:\s*[\d.]+%')
SWATCH = re.compile(r'width:\s*(\d+)px[^"]*?height:\s*(\d+)px|height:\s*(\d+)px[^"]*?width:\s*(\d+)px')


def is_chart(st):
    if 'background' not in st: return False
    if BAR.search(st): return True                       # 横棒グラフの棒
    m = SWATCH.search(st)
    if m:
        nums = [int(x) for x in m.groups() if x]
        if max(nums) <= 24 and not ('border-radius:50%' in st and 'margin-top' in st):
            return True                                  # 凡例の色見本（箇条書きの点は色をそろえる）
    return False


def recolor_part(s):
    def rs(m):
        st = m.group(2)
        if is_chart(st): return m.group(0)
        return 'style=' + m.group(1) + recolor_style(st) + m.group(1)
    return STYLE.sub(rs, s)


def recolor_style(s):
    def rp(m):
        prop = m.group(1).split(':')[0].strip().lower()
        old = m.group(2).lower(); new = target(old, prop)
        if new and new != old:
            stats[(old, new)] += 1
            return m.group(1) + new
        return m.group(0)
    s = PROP.sub(rp, s)
    # 角の丸みも「定型」にそろえる：小さめ 8px・ふつう 12px（999px・50%・4px以下は変えない）
    def rr(m):
        n = int(m.group(1)); new = 8 if 5 <= n <= 7 else 12 if 9 <= n <= 16 else n
        if new != n: stats[(f'radius {n}', f'{new}')] += 1
        return f'border-radius:{new}px'
    return re.sub(r'border-radius:\s*(\d+)px(?![\d ])', rr, s)


def recolor(body):
    out, pos = [], 0
    for m in SKIP.finditer(body):
        out.append(recolor_part(body[pos:m.start()])); out.append(m.group(0)); pos = m.end()
    out.append(recolor_part(body[pos:]))
    return ''.join(out)


if __name__ == '__main__':
    for f in sorted(glob.glob('content/posts/*.json') + glob.glob('content/pages/*.json')):
        o = json.load(open(f, encoding='utf-8'))
        nb = recolor(o['body'])
        if nb != o['body']:
            changed_files += 1
            if '--write' in sys.argv:
                o['body'] = nb
                json.dump(o, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('files', changed_files, 'replacements', sum(stats.values()), 'distinct', len(stats))
    for (a, b), n in stats.most_common(40): print(n, a, '->', b)
