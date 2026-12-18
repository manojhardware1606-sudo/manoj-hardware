"""Catalogue cut-out -> studio shot: AI upscale, clean mask, soft studio backdrop, contact shadow."""
import numpy as np, os, sys, hashlib
from PIL import Image, ImageFilter, ImageDraw, ImageChops
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
from up import upscale

CACHE = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sources', 'upscaled'); os.makedirs(CACHE, exist_ok=True)


def flat(path):
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    return im.convert('RGB')


def big(path, model='rrdb', minside=900):
    """Upscaled copy (cached)."""
    if max(Image.open(path).size) >= 300: model = 'srvgg'
    key = hashlib.md5((path + model).encode()).hexdigest()[:16]
    c = os.path.join(CACHE, key + '.png')
    if os.path.exists(c): return Image.open(c).convert('RGB')
    im = flat(path)
    # pad with white so edge objects upscale cleanly
    p = 8; pad = Image.new('RGB', (im.width + 2 * p, im.height + 2 * p), 'white'); pad.paste(im, (p, p))
    out = upscale(pad, model)
    out = out.crop((4 * p, 4 * p, out.width - 4 * p, out.height - 4 * p))
    if max(out.size) < minside:
        out = upscale(out.resize((out.width // 2, out.height // 2), Image.LANCZOS), 'srvgg')
    out.save(c)
    return out


def strip_lines(fg):
    """Remove thin straight catalogue rules/frames (horizontal or vertical), even where they touch the product."""
    H, W = fg.shape; k = max(5, int(min(H, W) * 0.014))
    hrun = ndimage.binary_opening(fg, structure=np.ones((1, int(W * 0.22)), bool))   # long horizontal runs
    vrun = ndimage.binary_opening(fg, structure=np.ones((int(H * 0.22), 1), bool))   # long vertical runs
    thick_v = ndimage.binary_opening(fg, structure=np.ones((k, 1), bool))           # vertically thick body
    thick_h = ndimage.binary_opening(fg, structure=np.ones((1, k), bool))           # horizontally thick body
    line = (hrun & ~thick_v) | (vrun & ~thick_h)
    line = ndimage.binary_dilation(line, iterations=2) & fg
    fg = fg & ~line
    # drop specks left behind
    lab, n = ndimage.label(fg)
    if n:
        sizes = ndimage.sum(fg, lab, range(1, n + 1)); keep = np.zeros(n + 1, bool); keep[1:] = sizes >= sizes.max() * 0.004
        fg = keep[lab]
    return fg


def mask_white(im, thr=246, lines=False):
    """Background = near-white pixels connected to the border."""
    a = np.asarray(im, np.int16)
    mn = a.min(axis=2)
    border = np.concatenate([mn[:4].ravel(), mn[-4:].ravel(), mn[:, :4].ravel(), mn[:, -4:].ravel()])
    bgv = np.percentile(border, 40)
    if 200 < bgv < thr + 4:
        thr = int(bgv - 7)   # off-white catalogue page
    white = (mn >= thr) & ((a.max(axis=2) - mn) < 16)
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=1)
    # drop specks
    lab2, n2 = ndimage.label(fg)
    if n2:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1)); keep = np.zeros(n2 + 1, bool)
        keep[1:] = sizes >= max(sizes.max() * 0.004, 30)
        H, W = fg.shape
        for i, sl in enumerate(ndimage.find_objects(lab2), 1):
            bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if (bw > 0.45 * W or bh > 0.45 * H) and sizes[i - 1] / (bh * bw) < 0.05:
                keep[i] = False  # catalogue frame / rule line
            elif (bw > 0.2 * W and bh < 0.015 * H) or (bh > 0.2 * H and bw < 0.015 * W):
                keep[i] = False  # long thin rule line
            elif lines and bw > 0.25 * W and bh < 0.05 * H and sizes[i - 1] / (bh * bw) > 0.55:
                keep[i] = False  # flat catalogue bar under the product
        # rule lines touching an object: clear near-empty rows/columns at the outer edges
        fg = keep[lab2]
        if lines: fg = strip_lines(fg)
    fg = ndimage.binary_fill_holes(fg) if False else fg
    m = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    # soft alpha: also let near-white edge pixels fade (anti-alias halo removal)
    lum = Image.fromarray(np.clip((255 - a.min(axis=2)) * 6, 0, 255).astype(np.uint8))
    return ImageChops.multiply(m, Image.eval(lum, lambda v: 255 if v > 0 else 0).filter(ImageFilter.MaxFilter(3))) if False else m


def backdrop(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.42
    r = np.sqrt(((x - cx) / W) ** 2 + ((y - cy) / H) ** 2)
    top = np.array([252, 252, 251], np.float32); edge = np.array([226, 230, 236], np.float32)
    t = np.clip(r / 0.75, 0, 1)[..., None] ** 1.3
    img = top * (1 - t) + edge * t
    # faint floor: slightly darker band below the horizon
    floor = np.clip((y - H * 0.80) / (H * 0.2), 0, 1)[..., None]
    img = img * (1 - 0.035 * floor)
    noise = np.random.default_rng(7).normal(0, 0.8, img.shape)
    return Image.fromarray(np.clip(img + noise, 0, 255).astype(np.uint8))


def cutout(path, model='rrdb'):
    """(RGB, mask). Uses the photo's own transparency when it has one, else separates it from the white page."""
    src = Image.open(path)
    if src.mode in ('RGBA', 'LA', 'P') and src.convert('RGBA').getchannel('A').getextrema()[0] < 20:
        src = src.convert('RGBA'); a = src.getchannel('A')
        bb = a.point(lambda v: 255 if v > 8 else 0).getbbox(); src = src.crop(bb); a = src.getchannel('A')
        rgb = Image.new('RGB', src.size, 'white'); rgb.paste(src.convert('RGB'), mask=a)
        if max(src.size) < 700:
            key = hashlib.md5((path + model + 'a').encode()).hexdigest()[:16]; c = os.path.join(CACHE, key + '.png')
            if os.path.exists(c): big_rgb = Image.open(c).convert('RGB')
            else: big_rgb = upscale(rgb, model if max(src.size) < 420 else 'srvgg'); big_rgb.save(c)
            a = a.resize(big_rgb.size, Image.LANCZOS); rgb = big_rgb
        if os.path.basename(path).startswith(('JIL', 'FLX')):
            keep = strip_lines(np.asarray(a) > 40)
            a = ImageChops.multiply(a, Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))
        return rgb, a
    im = big(path, model)
    b = os.path.basename(path)
    return im, mask_white(im, lines=b.startswith(('JIL', 'FLX')))


def studio(path, out, W=1200, H=1200, fill=0.74, model='rrdb', base_y=0.86):
    im, m = cutout(path, model)
    return compose(im, m, out, W, H, fill, base_y)


def from_rgba(path, out, W=1200, H=1200, fill=0.74, model='rrdb', base_y=0.86):
    """Official pack shot that already has a transparent background: upscale it and place it on the studio backdrop."""
    src = Image.open(path).convert('RGBA')
    a = src.getchannel('A'); bb = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    p = 6; bb = (max(0, bb[0] - p), max(0, bb[1] - p), min(src.width, bb[2] + p), min(src.height, bb[3] + p))
    src = src.crop(bb); a = src.getchannel('A')
    flat_ = Image.new('RGB', src.size, 'white'); flat_.paste(src, mask=a)
    key = hashlib.md5((path + model + 'rgba').encode()).hexdigest()[:16]
    c = os.path.join(CACHE, key + '.png')
    if os.path.exists(c):
        im = Image.open(c).convert('RGB')
    else:
        im = upscale(flat_, model); im.save(c)
    m = a.resize(im.size, Image.LANCZOS)
    return compose(im, m, out, W, H, fill, base_y)


def compose(im, m, out, W=1200, H=1200, fill=0.74, base_y=0.86):
    bb = m.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb: return None
    im, m = im.crop(bb), m.crop(bb)
    s = min(W * fill / im.width, H * fill / im.height)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    im = im.resize((nw, nh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 40, 2))
    m = m.resize((nw, nh), Image.LANCZOS)
    canvas = backdrop(W, H).convert('RGBA')
    x0 = (W - nw) // 2; y0 = int(H * base_y) - nh
    y0 = max(y0, (H - nh) // 2 - int(H * 0.04)) if nh > H * 0.7 else y0
    # contact shadow: an ellipse under the object + soft blurred silhouette
    sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
    by = y0 + nh
    d.ellipse((x0 + nw * 0.08, by - nh * 0.025 - 6, x0 + nw * 0.92, by + nh * 0.035 + 8), fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(max(10, nw * 0.035)))
    sil = Image.new('L', (W, H), 0); sil.paste(m.point(lambda v: v * 0.30), (x0 + int(nw * 0.02), y0 + int(nh * 0.03)))
    sil = sil.filter(ImageFilter.GaussianBlur(max(14, nw * 0.05)))
    shadow = ImageChops.lighter(sh, sil)
    dark = Image.new('RGBA', (W, H), (20, 30, 48, 255)); dark.putalpha(shadow.point(lambda v: v * 0.55))
    canvas.alpha_composite(dark)
    # faint reflection
    refl = im.transpose(Image.FLIP_TOP_BOTTOM); rm = m.transpose(Image.FLIP_TOP_BOTTOM)
    rh = int(nh * 0.22)
    if rh > 4:
        g = Image.linear_gradient('L').resize((nw, rh)).point(lambda v: int((255 - v) * 0.10))
        rmask = ImageChops.multiply(rm.crop((0, 0, nw, rh)), g)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); r = refl.crop((0, 0, nw, rh)).convert('RGBA'); r.putalpha(rmask)
        layer.paste(r, (x0, by + 2)); canvas.alpha_composite(layer)
    obj = im.convert('RGBA'); obj.putalpha(m)
    canvas.alpha_composite(obj, (x0, y0))
    canvas = canvas.convert('RGB')
    canvas.save(out, 'WEBP', quality=84, method=6)
    return dict(w=W, h=H)
