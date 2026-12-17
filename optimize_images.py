#!/usr/bin/env python3
"""public/wp-content/uploads の PNG・JPEG から、軽い WebP（同じ名前で拡張子だけ .webp）を作る。
build.py は、WebP があれば本文の画像をそちらに差し替える。新しい画像を足したら、もう一度実行する。"""
import os, glob
from PIL import Image
ROOT = os.path.dirname(os.path.abspath(__file__))
made = saved = 0
for f in glob.glob(os.path.join(ROOT, 'public/wp-content/uploads/**/*'), recursive=True):
    base, ext = os.path.splitext(f)
    if ext.lower() not in ('.png', '.jpg', '.jpeg') or os.path.exists(base + '.webp'):
        continue
    im = Image.open(f)
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGBA' if 'transparency' in im.info else 'RGB')
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(base + '.webp', 'WEBP', quality=82, method=6)
    a, b = os.path.getsize(f), os.path.getsize(base + '.webp')
    if b >= a:
        os.remove(base + '.webp')
        continue
    made += 1; saved += a - b
print(f'webp {made} files, saved {saved/1e6:.1f} MB')
