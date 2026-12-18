"""Shop logo (2026 gold line monogram): cut out of its black background into transparent files.
Source: data/sources/logo/mhw-2026.jpg (gitignored). Writes img/logo*.webp, img/logo-full*.webp/.png,
mark.webp (favicon) and refreshes the logo on img/og.jpg."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'imgkit'))
from up import upscale

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SRC = P('data/sources/logo/mhw-2026.jpg')

GOLD_LIGHT = (214, 188, 140)   # on navy / dark areas – the logo's own gold
GOLD_DEEP = (138, 100, 32)     # on the ivory header – same gold, deep enough to read
NAVY = (11, 31, 58)

MONO = (166, 256, 872, 630)    # monogram box in the 1024px source (with a small margin)
FULL = (126, 256, 898, 770)    # monogram + "MANOJ HARDWARE" (the corner sparkle is left out)


def alpha(box):
    """Upscale the crop 4x and turn brightness above the black background into opacity."""
    im = Image.open(SRC).convert('RGB').crop(box)
    big = upscale(im, 'rrdb')
    L = np.asarray(big.convert('L')).astype(np.float32)
    a = np.clip((L - 34) / (176 - 34), 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


def paint(a, rgb):
    out = Image.new('RGBA', a.size, rgb + (0,)); out.putalpha(a); return out


def trim(im):
    return im.crop(im.getchannel('A').point(lambda v: 255 if v > 10 else 0).getbbox())


def fit_w(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def main():
    mono, full = alpha(MONO), alpha(FULL)
    sizes = {}
    for name, a in (('logo', mono), ('logo-full', full)):
        for suf, rgb in (('', GOLD_DEEP), ('-dk', GOLD_LIGHT)):
            im = trim(paint(a, rgb))
            big = fit_w(im, 1200 if name == 'logo-full' else 900)
            big.save(P('img', f'{name}{suf}.webp'), 'WEBP', quality=92, method=6)
            sizes[f'{name}{suf}'] = big.size
            if name == 'logo':
                fit_w(im, 240).save(P('img', f'logo{suf}-s.webp'), 'WEBP', quality=92, method=6)
            else:
                big.save(P('img', f'{name}{suf}.png'), optimize=True)   # transparent PNG for print / sharing
    # favicon: gold monogram on a navy tile
    m = trim(paint(mono, GOLD_LIGHT)); tile = Image.new('RGBA', (256, 256), NAVY + (255,))
    mm = fit_w(m, 220); tile.alpha_composite(mm, ((256 - mm.width) // 2, (256 - mm.height) // 2))
    tile.save(P('mark.webp'), 'WEBP', quality=92)
    # social share image: clear the old logo (blend the plain background across) and place the new one
    og = np.asarray(Image.open(P('img/og.jpg')).convert('RGB')).astype(np.float32)
    x0, x1 = 20, 650
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    og[:, x0:x1] = og[:, x0:x0 + 1] * (1 - t) + og[:, x1:x1 + 1] * t
    og = Image.fromarray(og.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0)).convert('RGBA')
    lf = fit_w(trim(paint(full, GOLD_LIGHT)), 520)
    og.alpha_composite(lf, (60 + (560 - lf.width) // 2, (630 - lf.height) // 2))
    og.convert('RGB').save(P('img/og.jpg'), quality=88)
    print(sizes)


if __name__ == '__main__':
    main()
