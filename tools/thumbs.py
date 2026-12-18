"""Make a 640px-wide '.sm.webp' copy of every large product image, for fast product grids on 4G.
Run after the image tools and before build_pages.py:  python3 tools/thumbs.py"""
import os, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 640
n = 0
for f in glob.glob(os.path.join(ROOT, 'img', '**', '*.webp'), recursive=True):
    if f.endswith('.sm.webp') or '/logo' in f:
        continue
    out = f[:-5] + '.sm.webp'
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(f):
        continue
    im = Image.open(f)
    if im.width <= W + 80:
        if os.path.exists(out):
            os.remove(out)
        continue
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).save(out, quality=80, method=6)
    n += 1
print('small copies made:', n)
