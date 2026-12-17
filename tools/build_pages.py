#!/usr/bin/env python3
"""Generate the static product-showcase pages from data/products.json + data/catalog.json.

  products/index.html                     products hub (3 category cards, search, brands, problem helper)
  products/<cat>/index.html               category page (hardware | sanitary | paints)
  products/<cat>/<tab>/index.html         one page per sub-category tab (own title / meta for SEO)
  products/<id>/index.html                one page per product (shareable URL, also used by the pop-up)
  sitemap.xml, robots.txt

Run after tools/build_showcase.py:   python3 tools/build_pages.py
No prices are ever written: the script refuses to finish if any page contains price words.
"""
import json, os, re, shutil, html, collections
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = 'https://manoj-hardware.vercel.app'
WA = '919229435381'
ADDR = '01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital, Ujjain'
E = lambda s: html.escape(str(s or ''), quote=True)

products = json.load(open(P('data/products.json')))
catalog = json.load(open(P('data/catalog.json')))
CATS = catalog['cats']
TYPES = catalog['types']
F = catalog['fields']
ITEMS = [dict(zip(F, r)) for r in catalog['items']]
BYID = {x['id']: x for x in ITEMS}
CAT_ORDER = ['hardware', 'sanitary', 'paints']
NO_LIST_BRANDS = ['Finolex', 'Joyson']          # brands we deal in but have no product list for yet

CAT_META = {
    'hardware': dict(
        title='Hardware, Tools, Adhesives & Dr. Fixit Waterproofing in Ujjain – Manoj Hardware',
        desc='Explore hand tools, power-tool accessories, Fevicol and Pidilite adhesives, Dr. Fixit waterproofing, tile adhesive, fasteners and site essentials at Manoj Hardware, Desai Nagar, Ujjain.',
        h1='Hardware <em>& tools</em>', lead='Tools, power-tool accessories, adhesives, waterproofing chemicals (Dr. Fixit and more), tile adhesive, gate & door hardware and everyday site essentials.',
        icons=('tool', 'adhesive')),
    'sanitary': dict(
        title='Bath Fittings, Taps, Showers, Sanitaryware & Pipes in Ujjain – Manoj Hardware',
        desc='CP taps, wall mixers, showers, health faucets, wash basins, bath accessories, CPVC / uPVC / SWR pipes and fittings from Arygold, Aexolla, ACS, Essco, Florex and Astral at Manoj Hardware, Ujjain.',
        h1='Sanitary <em>& plumbing</em>', lead='Taps and mixers, showers, sanitaryware, bath accessories, pipes, fittings and drainage – for a new bathroom or a quick repair.',
        icons=('tap', 'shower')),
    'paints': dict(
        title='Asian Paints, Shalimar & British Paints – Interior, Exterior & Waterproofing Paints in Ujjain – Manoj Hardware',
        desc='Interior and exterior emulsions, damp-proof and waterproof coatings, primers, putty, enamels, wood finishes and textures from Asian Paints, Shalimar Paints and British Paints at Manoj Hardware, Ujjain.',
        h1='Paints <em>for every wall</em>', lead='Interior and exterior paints, damp-proofing, primers and putty, enamels and wood finishes, textures and painting tools. Shades are tinted at the shop.',
        icons=('bucket', 'brush')),
}
TAB_LEAD = {
    'interior': 'Warm, soft finishes for bedrooms, halls and kitchens.', 'exterior': 'Made for sun and rain – keep the outside of your home bright.',
    'dampproof': 'Stop seepage and dampness – roofs, terraces, bathrooms and walls.', 'primers': 'The right base coat and putty for a smooth, long-lasting finish.',
    'enamels': 'Gloss for gates and grills, polish and PU for wood.', 'specialty': 'Textures, stainers, painting tools and special coatings.',
}

def brand_label(b):
    return 'Assorted / Local brands' if b == 'Assorted' else b

BRAND_COL = {}
for x in ITEMS:
    BRAND_COL.setdefault(x['b'], collections.Counter())[x['col']] += 1
BRAND_COL = {b: c.most_common(1)[0][0] for b, c in BRAND_COL.items()}
BRAND_COL.update({'Assorted': '#5f6b7a', 'Finolex': '#0b4ea2', 'Joyson': '#c0392b'})

def img_src(i):
    return '' if not i else (i if i.startswith('http') else '/img/' + i)

def icon(x):
    return TYPES.get(x['k'], {}).get('i', 'bucket')

def ph_html(x):
    return (f'<div class="ph" data-c="{x["c"]}"><svg aria-hidden="true"><use href="/assets/icons.svg#i-{icon(x)}"/></svg>'
            f'<b>{E(x["n"])}</b><i>{E(brand_label(x["b"]))}</i></div>')

def card(x, i=0, lazy=True):
    src = img_src(x['i'])
    page = ' page' if x['fl'] & 2 else ''
    if src:
        alt = f'{x["n"]} – {brand_label(x["b"])}'
        im = (f'<img src="{E(src)}" alt="{E(alt)}" width="400" height="400" {"loading=lazy " if lazy else ""}decoding="async" '
              f'referrerpolicy="no-referrer">')
    else:
        im = ph_html(x)
    tabn = dict((t['k'], t['n']) for t in CATS[x['c']]['tabs'])[x['t']]
    sub = x['g'] if x['g'] and x['g'] not in ('Other Paints & Coatings',) else tabn
    return (f'<a class="pcard" href="/products/{x["id"]}/" data-id="{x["id"]}" style="--i:{i % 24};--bc:{x["col"]}">'
            f'<div class="pimg{page}" data-ic="{icon(x)}" data-c="{x["c"]}">{im}</div>'
            f'<span class="bchip-s">{E(brand_label(x["b"]))}</span>'
            f'<div class="pbody"><h3>{E(x["n"])}</h3><p>{E(sub)}</p><span class="more">View details →</span></div></a>')

def rank(x):
    i = x['i']
    return 0 if (i and not i.startswith('http') and not x['fl'] & 2) else 1 if i else 2

HEAD_JS = ("<script>addEventListener('error',function(e){var t=e.target;if(t.tagName!=='IMG')return;var w=t.closest('.pimg,.gal');"
           "if(!w||w.querySelector('.ph'))return;var c=t.closest('[data-id]')||w,n=t.alt.split(' – ');"
           "var d=document.createElement('div');d.className='ph';d.dataset.c=w.dataset.c||'';"
           "d.innerHTML='<svg aria-hidden=\"true\"><use href=\"/assets/icons.svg#i-'+(w.dataset.ic||'bucket')+'\"/></svg><b></b><i></i>';"
           "d.querySelector('b').textContent=n[0];d.querySelector('i').textContent=n[1]||'';t.replaceWith(d)},true)</script>")

def ld_business():
    return {"@context": "https://schema.org", "@type": "HardwareStore", "name": "Manoj Hardware", "url": SITE + '/',
            "image": SITE + '/shop.webp', "logo": SITE + '/mark.webp', "telephone": "+91-9229435381",
            "address": {"@type": "PostalAddress", "streetAddress": "01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital",
                        "addressLocality": "Ujjain", "addressRegion": "Madhya Pradesh", "addressCountry": "IN"},
            "areaServed": "Ujjain", "sameAs": ["https://share.google/f7k8A4r72cHaI5VLV"]}

def ld(*objs):
    return ''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in objs)

def crumbs_ld(parts):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(parts)]}

def page(title, desc, path, body, *, og_img='/shop.webp', extra_head='', ldjson='', body_attr='', script=True):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Manoj Hardware">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{E(og_img if og_img.startswith('http') else SITE + og_img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1e3d">
<link rel="icon" href="/mark.webp">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Archivo:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/showcase.css">
{HEAD_JS}{extra_head}{ldjson}
</head>
<body{body_attr}>
<header class="top" id="hdr"><div class="in">
  <a class="logo" href="/"><img src="/mark.webp" alt="MHW – Manoj Hardware logo" width="44" height="44"><span>Manoj Hardware<small>Your trusted hardware partner</small></span></a>
  <nav aria-label="Main"><a href="/">Home</a><a href="/products/"{' class="on"' if path == '/products/' else ''}>Products</a><a href="/products/hardware/"{' class="on"' if path.startswith('/products/hardware/') else ''}>Hardware</a><a href="/products/sanitary/"{' class="on"' if path.startswith('/products/sanitary/') else ''}>Sanitary</a><a href="/products/paints/"{' class="on"' if path.startswith('/products/paints/') else ''}>Paints</a><a href="/colour/">Colour visualizer</a></nav>
  <button class="snd" id="snd" aria-pressed="true">🔊 Sound</button>
</div></header>
{body}
<footer><div class="in">
  <div><b style="color:#fff">Manoj Hardware</b><br>{ADDR}</div>
  <div><a href="tel:+919229435381">📞 +91 92294 35381</a> · <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a> · <a href="https://share.google/f7k8A4r72cHaI5VLV" target="_blank" rel="noopener">Directions</a></div>
  <div class="fnote">Brand names and logos belong to their owners. Photos are for reference; ask us to confirm the exact model, size and shade.</div>
</div></footer>
{'<script type="module" src="/assets/showcase.js"></script>' if script else ''}
</body>
</html>
'''

DLG = ('<div class="dlg" id="dlg" role="dialog" aria-modal="true" aria-label="Product details" hidden>'
       '<div class="box" id="dbox"><div class="grab" id="grab" aria-hidden="true"></div>'
       '<button class="x" id="dx" aria-label="Close">×</button><div id="dbody"></div></div></div>')

def buckets_svg():
    # three playful paint buckets with colour splashes; colours come from the tab's mood (CSS vars)
    def bucket(x, y, s, cls, col):
        return (f'<g transform="translate({x} {y}) scale({s})"><g class="bk {cls}">'
                f'<path class="spl {col}" d="M10 8 C 30 -14, 70 -14, 90 8 C 96 18, 84 22, 80 30 C 76 40, 88 52, 78 56 C 70 60, 66 46, 62 40 L 38 40 C 34 46, 30 62, 20 58 C 10 54, 22 42, 18 32 C 14 22, 4 18, 10 8 Z"/>'
                f'<path d="M12 22 h76 l-8 74 a6 6 0 0 1 -6 5 h-48 a6 6 0 0 1 -6 -5 z" fill="#fff"/>'
                f'<path d="M15 46 h70 l-3 28 h-64 z" class="spl {col}"/>'
                f'<ellipse cx="50" cy="22" rx="38" ry="8" fill="#e9edf5"/><ellipse cx="50" cy="22" rx="32" ry="5.5" class="spl {col}"/>'
                f'<path d="M12 22 C 12 -6, 88 -6, 88 22" fill="none" stroke="#c9d1e1" stroke-width="3"/></g></g>')
    dots = ''.join(f'<circle class="dot spl {c}" cx="{x}" cy="{y}" r="{r}"/>' for x, y, r, c in
                   [(40, 40, 9, 's1'), (330, 30, 7, 's2'), (380, 110, 10, 's3'), (10, 140, 6, 's3'), (210, 10, 8, 's1'), (300, 170, 5, 's2'), (120, 20, 5, 's2')])
    return ('<div class="buckets" aria-hidden="true"><svg viewBox="0 0 400 240">' + dots +
            bucket(30, 92, 1.25, 'bk1', 's1') + bucket(150, 58, 1.6, 'bk2', 's2') + bucket(290, 104, 1.1, 'bk3', 's3') + '</svg></div>')

def cat_art(c):
    a, b = CAT_META[c]['icons']
    return (f'<span class="art" aria-hidden="true"><svg viewBox="0 0 100 100"><g class="ic"><use href="/assets/icons.svg#i-{a}" x="6" y="4" width="60" height="60"/></g>'
            f'<g class="ic2"><use href="/assets/icons.svg#i-{b}" x="46" y="40" width="48" height="48"/></g></svg></span>')

counts = collections.Counter(x['c'] for x in ITEMS)

def cat_cards(h='h2'):
    out = '<div class="cats3">'
    for c in CAT_ORDER:
        m = CAT_META[c]
        out += (f'<a class="ccard {c}" href="/products/{c}/" data-par>{cat_art(c)}<span class="cnt">{counts[c]:,} products</span>'
                f'<{h}>{E(CATS[c]["n"])}</{h}><p>{E(m["lead"])}</p><span class="go">Explore {E(CATS[c]["n"])} <span aria-hidden="true">→</span></span></a>')
    return out + '</div>'

def brand_strip(items=None, cat=''):
    cnt = collections.Counter(x['b'] for x in (items or ITEMS))
    bs = [b for b, _ in cnt.most_common() if b != 'Assorted'] + (['Assorted'] if 'Assorted' in cnt else [])
    if not items: bs += NO_LIST_BRANDS
    s = '<div class="brands" id="brands" role="group" aria-label="Filter by brand">'
    for b in bs:
        n = cnt.get(b, 0)
        s += (f'<button class="bchip" type="button" data-brand="{E(b)}" style="--bc:{BRAND_COL.get(b, "#0f1e3d")}" aria-pressed="false">'
              f'<b>{E(brand_label(b))}</b><span>{f"{n:,} products" if n else "Ask us for the range"}</span></button>')
    return s + '</div>'

def helper_html():
    return '''<section class="helper" id="help" aria-labelledby="hh">
  <div>
    <h2 id="hh">Tell us your problem 🧑‍🔧</h2>
    <p style="margin:0 0 10px;color:var(--mut)">Write in Hindi or English, e.g. “deewar mein seelan hai” or “gate par jang lag gaya”. We will suggest what to use.</p>
    <label class="sr" for="hq">Your problem</label>
    <textarea id="hq" placeholder="Apni problem likhiye…"></textarea>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:12px"><button class="btn gold" id="hgo" type="button">Suggest products</button></div>
    <div class="chips" id="hchips" style="margin-top:12px"></div>
  </div>
  <div id="hout"><div class="adv"><h3>How it works</h3><p>Our helper reads your words, finds the problem (seepage, rust, cracks, leaking tap, loose tiles and more), gives shop advice and shows the products that solve it. For anything else, our team answers on WhatsApp.</p></div></div>
  <div id="hres"></div>
</section>'''

def write(path, s):
    full = P(path.lstrip('/'), 'index.html') if path.endswith('/') else P(path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(s)
    WRITTEN.append(full)

WRITTEN = []

# ---------------------------------------------------------------- hub
def build_hub():
    body = f'''<div class="shero"><span class="blob b1"></span><span class="blob b2"></span><div class="in">
  <div class="crumbs"><a href="/">Home</a> › Products</div>
  <h1>Explore our <em>products</em></h1>
  <p>{len(ITEMS):,} products in three ranges – hardware, sanitary &amp; plumbing, and paints. Tap any product to see what it is, where to use it and how, then ask us on WhatsApp.</p>
</div></div>
<main class="wrap">
  <form class="sbar" role="search" id="sform" onsubmit="return false"><svg aria-hidden="true"><use href="/assets/icons.svg#i-search"/></svg>
    <label class="sr" for="q">Search products</label><input id="q" type="search" autocomplete="off" placeholder="Search by name, brand or use – Royale, CPVC elbow, seepage, shower…">
    <button class="clr" type="button" id="qx" aria-label="Clear search" hidden>×</button></form>
  {cat_cards()}
  <div class="sh"><h2>Brands we deal in</h2><p>Tap a brand to see its products</p></div>
  {brand_strip()}
  <div id="results" hidden>
    <div class="subbar"><span class="count" id="count" aria-live="polite"></span><button class="chip" type="button" id="reset">Clear filters</button></div>
    <div class="pgrid" id="grid"></div>
    <div class="moreb"><button class="btn navy" id="more" type="button" hidden>Show more products</button></div>
  </div>
  {helper_html()}
</main>
{DLG}'''
    write('/products/', page('Products – Hardware, Sanitary & Paints in Ujjain – Manoj Hardware',
                             f'Explore {len(ITEMS):,} products at Manoj Hardware, Ujjain: hardware and tools, Dr. Fixit waterproofing, taps, showers, sanitaryware, pipes, and Asian Paints, Shalimar and British Paints. Ask on WhatsApp.',
                             '/products/', body, ldjson=ld(ld_business()), body_attr=' data-page="hub"'))

# ---------------------------------------------------------------- category + tab pages
def tab_title(c, t, items):
    tn = dict((x['k'], x['n']) for x in CATS[c]['tabs'])[t]
    bc = [b for b, _ in collections.Counter(x['b'] for x in items).most_common() if b != 'Assorted']
    br = bc[:1] if c == 'paints' else bc[:2] if c == 'sanitary' else []
    lead = (' & '.join(br) + ' ') if br else ''
    return f'{lead}{tn} in Ujjain – Manoj Hardware', tn, bc

def build_cat(c, t=None):
    m = CAT_META[c]
    items = sorted([x for x in ITEMS if x['c'] == c and (t is None or x['t'] == t)], key=rank)
    tabs = CATS[c]['tabs']
    if t:
        title, tn, bc = tab_title(c, t, items)
        desc = (f'{tn} at Manoj Hardware, Desai Nagar, Ujjain – {len(items)} products' + (f' from {", ".join(bc[:4])}' if bc else '') +
                '. See what each product is for and how to use it, then ask us on WhatsApp.')
        path = f'/products/{c}/{t}/'
        h1 = E(tn)
        lead = TAB_LEAD.get(t, m['lead'])
        crumbs = f'<a href="/">Home</a> › <a href="/products/">Products</a> › <a href="/products/{c}/">{E(CATS[c]["n"])}</a> › {E(tn)}'
        bl = [('Home', '/'), ('Products', '/products/'), (CATS[c]['n'], f'/products/{c}/'), (tn, path)]
    else:
        title, desc, path, h1, lead = m['title'], m['desc'], f'/products/{c}/', m['h1'], m['lead']
        crumbs = f'<a href="/">Home</a> › <a href="/products/">Products</a> › {E(CATS[c]["n"])}'
        bl = [('Home', '/'), ('Products', '/products/'), (CATS[c]['n'], path)]
    tcount = collections.Counter(x['t'] for x in ITEMS if x['c'] == c)
    tabs_html = (f'<a class="tab{"" if t else " on"}" href="/products/{c}/" data-tab="all"{"" if t else " aria-current=page"}>All <small>{counts[c]:,}</small></a>' +
                 ''.join(f'<a class="tab{" on" if t == x["k"] else ""}" href="/products/{c}/{x["k"]}/" data-tab="{x["k"]}"{" aria-current=page" if t == x["k"] else ""}>{E(x["n"])} <small>{tcount[x["k"]]}</small></a>' for x in tabs))
    mood = f' data-mood="{t or "all"}"' if c == 'paints' else ''
    grid = ''.join(card(x, i, lazy=i >= 4) for i, x in enumerate(items[:24]))
    body = f'''<div class="shero" data-cat="{c}"><span class="blob b1"></span><span class="blob b2"></span>{buckets_svg() if c == 'paints' else ''}<div class="in">
  <div class="crumbs">{crumbs}</div>
  <h1 id="h1">{h1}</h1>
  <p id="lead">{E(lead)}</p>
  {'<p class="moodline"><i></i><span id="moodname">Colour mood changes with each tab</span></p>' if c == 'paints' else ''}
</div></div>
<main class="wrap">
  <form class="sbar" role="search" onsubmit="return false"><svg aria-hidden="true"><use href="/assets/icons.svg#i-search"/></svg>
    <label class="sr" for="q">Search in {E(CATS[c]["n"])}</label><input id="q" type="search" autocomplete="off" placeholder="Search {E(CATS[c]["n"].lower())} by name, brand or use…">
    <button class="clr" type="button" id="qx" aria-label="Clear search" hidden>×</button></form>
  <div class="tabs" id="tabs"><nav class="chips scroll" aria-label="{E(CATS[c]["n"])} sections">{tabs_html}</nav></div>
  <div class="subbar">
    <div class="chips scroll" id="bchips" role="group" aria-label="Filter by brand" style="flex:1 1 300px"></div>
    <label class="sr" for="grp">Collection</label><select id="grp" hidden></select>
  </div>
  <div class="subbar" style="margin-top:4px"><span class="count" id="count" aria-live="polite">{len(items):,} products</span></div>
  <h2 class="sr">Products</h2>
  <div class="pgrid" id="grid" data-ssr="{len(items[:24])}">{grid}</div>
  <div class="moreb"><button class="btn navy" id="more" type="button"{'' if len(items) > 24 else ' hidden'}>Show more products</button></div>
  <noscript><p>Showing the first products. Turn on JavaScript to see the full list, or browse <a href="/sitemap.xml">all product pages</a>.</p></noscript>
</main>
{DLG}'''
    write(path, page(title, desc, path, body, ldjson=ld(ld_business(), crumbs_ld(bl)),
                     body_attr=f' data-page="cat" data-cat="{c}" data-tab="{t or "all"}"{mood}'))

# ---------------------------------------------------------------- product pages
def related_for(x, n=10):
    same = [y for y in ITEMS if y['c'] == x['c'] and y['t'] == x['t'] and y['id'] != x['id']]
    same.sort(key=lambda y: (y['g'] != x['g'], y['b'] != x['b'], rank(y)))
    return same[:n]

def detail_html(p, x, heading='h1'):
    tabn = p['subcategory']
    src = img_src(x['i'])
    pageimg = bool(x['fl'] & 2)
    if src:
        alt = f'{p["name"]} – {brand_label(p["brand"])}'
        gal = (f'<img src="{E(src)}" alt="{E(alt)}" width="600" height="600" decoding="async" referrerpolicy="no-referrer">'
               f'<span class="note">{"Catalogue page – your product is shown on it" if pageimg else "Photo for reference"}</span>')
    else:
        gal = ph_html(x) + '<span class="note">Photo coming soon – ask us on WhatsApp for pictures</span>'
    msg = f"Hi Manoj Hardware, I'm interested in {p['name']} ({brand_label(p['brand'])}). Please share details."
    wa = f'https://wa.me/{WA}?text={quote(msg)}'
    var = ''.join(f'<span>{E(v)}</span>' for v in p['variants'])
    if x['fl'] & 4: var += '<span>Many shades – tinted at the shop</span>'
    grp = p['group'] if p['group'] and p['group'] not in ('Other Paints & Coatings', tabn) else ''
    li = lambda a: ''.join(f'<li>{E(v)}</li>' for v in a)
    d3 = json.dumps(dict(name=p['name'], brand=brand_label(p['brand']), color=x['col'], shape=x['sh'] or 'box',
                         img=src if src and not src.startswith('http') and not pageimg else '', packs=p['variants'][:5]), ensure_ascii=False)
    return f'''<article class="pd" id="pd" data-id="{p['id']}" style="--bc:{x['col']}">
  <div class="gal{' page' if pageimg else ''}" data-ic="{icon(x)}" data-c="{x['c']}">{gal}
    <button class="btn ghost v3d" type="button" data-3d='{E(d3)}'>↻ View in 3D</button>
    <div class="stage"></div></div>
  <div class="info">
    <div class="badges"><a class="badge c-{x['c']}" href="/products/{x['c']}/">{E(p['category'])}</a><a class="badge" href="/products/{x['c']}/{x['t']}/">{E(tabn)}</a>{f'<span class="badge">{E(grp)}</span>' if grp else ''}</div>
    <div class="brand">{E(brand_label(p['brand']))}</div>
    <{heading} class="t">{E(p['name'])}</{heading}>
    <h2 class="s">What is it</h2><p>{E(p['description'])}</p>
    <h2 class="s">Applications</h2><ul>{li(p['applications'])}</ul>
    <h2 class="s">How to use</h2><ol>{li(p['howToUse'])}</ol>
    <h2 class="s">Key features</h2><ul>{li(p['features'])}</ul>
    {f'<h2 class="s">Sizes / variants</h2><div class="vars">{var}</div>' if var else ''}
    <div class="cta2"><a class="btn wa" href="{E(wa)}" target="_blank" rel="noopener" data-wa><svg aria-hidden="true"><use href="/assets/icons.svg#i-wa"/></svg>Enquire on WhatsApp</a>
      <a class="btn navy" href="tel:+919229435381"><svg aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg>Call Shop</a></div>
    <p class="small">Ask us to confirm the exact model, size, colour/shade and availability before you buy.</p>
  </div>
  <section class="related" aria-label="Related products"><h2>More in {E(tabn)}</h2><div class="rrow">{''.join(card(y, 0) for y in related_for(x))}</div></section>
</article>'''

def build_product(p):
    x = BYID[p['id']]
    path = f'/products/{p["id"]}/'
    src = img_src(x['i'])
    title = f'{p["name"]} ({brand_label(p["brand"])}) in Ujjain – Manoj Hardware'
    desc = (p['shortDescription'].rstrip('.') + f'. {brand_label(p["brand"])} {p["subcategory"].lower()} at Manoj Hardware, Desai Nagar, Ujjain. Ask on WhatsApp.')[:300]
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": p['name'], "description": p['description'],
               "category": f'{p["category"]} > {p["subcategory"]}', "url": SITE + path}
    if p['brand'] != 'Assorted': prod_ld["brand"] = {"@type": "Brand", "name": p['brand']}
    if src: prod_ld["image"] = src if src.startswith('http') else SITE + src
    bl = crumbs_ld([('Home', '/'), ('Products', '/products/'), (p['category'], f'/products/{x["c"]}/'), (p['subcategory'], f'/products/{x["c"]}/{x["t"]}/'), (p['name'], path)])
    body = f'''<main class="ppage">
  <div class="crumbs" style="color:var(--mut);padding:14px 4px 10px"><a href="/products/" style="color:var(--navy)">Products</a> › <a href="/products/{x['c']}/" style="color:var(--navy)">{E(p['category'])}</a> › <a href="/products/{x['c']}/{x['t']}/" style="color:var(--navy)">{E(p['subcategory'])}</a></div>
  {detail_html(p, x)}
</main>'''
    write(path, page(title, desc, path, body, og_img=src or '/shop.webp', ldjson=ld(prod_ld, bl), body_attr=' data-page="product"'))

# ---------------------------------------------------------------- run
def clean_old():
    # remove previously generated product dirs (keep the hand-made products/index.html out of it – we regenerate it anyway)
    base = P('products')
    if not os.path.isdir(base): return
    for d in os.listdir(base):
        full = os.path.join(base, d)
        if os.path.isdir(full) and os.path.exists(os.path.join(full, 'index.html')):
            shutil.rmtree(full)

def main():
    clean_old()
    build_hub()
    for c in CAT_ORDER:
        build_cat(c)
        for t in CATS[c]['tabs']:
            build_cat(c, t['k'])
    for p in products:
        build_product(p)
    urls = ['/', '/products/', '/colour/'] + [f'/products/{c}/' for c in CAT_ORDER] + \
           [f'/products/{c}/{t["k"]}/' for c in CAT_ORDER for t in CATS[c]['tabs']] + [f'/products/{p["id"]}/' for p in products]
    open(P('sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(P('robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    # price guard
    bad = re.compile(r'₹|\bMRP\b|\bDPL\b|\bRs\.?\s*\d|\bprice\b|\bnet rate\b|\brate (?:list|chart)\b', re.I)
    hits = [f for f in WRITTEN if bad.search(open(f).read())]
    if hits:
        raise SystemExit(f'PRICE WORDS FOUND in {len(hits)} pages, e.g. {hits[:3]}')
    print(f'pages written: {len(WRITTEN)} (+ sitemap.xml with {len(urls)} urls)')

if __name__ == '__main__':
    main()
