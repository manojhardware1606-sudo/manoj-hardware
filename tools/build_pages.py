#!/usr/bin/env python3
"""Generate the whole black & gold website from data/products.json (the curated list made by tools/curate.py).

Writes: index.html (home), products/index.html (collection), products/<category>/index.html,
products/<product-id>/index.html, small redirect pages for the old tab URLs, 404.html, sitemap.xml, robots.txt.
No prices are ever written: the build stops if a price word appears in any page.
"""
import json, os, re, shutil, html
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = 'https://manoj-hardware.vercel.app'
WA = '919229435381'
TEL = '+919229435381'
ADDR = '01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital, Ujjain'
MAPS = 'https://share.google/f7k8A4r72cHaI5VLV'
INSTA = 'https://www.instagram.com/manojhardware1997/'
ITEMS = json.load(open(P('data/products.json')))
REP = json.load(open(P('data/report.json')))
TABS = {c: [tuple(t) for t in v] for c, v in REP['tabs'].items()}
CATS = ['paints', 'sanitary', 'hardware']
CAT = {
    'paints': dict(name='Paints', title='The Paint Atelier', numeral='I',
                   lede='One flagship for every finish – from Asian Paints, Shalimar and British Paints – each tinted to your exact shade at our counter.',
                   short='Signature emulsions, enamels, primers and waterproofing from three great houses.'),
    'sanitary': dict(name='Bath & Plumbing', title='The Bath Collection', numeral='II',
                     lede='Taps, mixers, showers, sanitaryware and fine accessories – chosen for their finish, their feel and the years they will last.',
                     short='Chrome taps and mixers, rain showers, sanitaryware, pipes and fittings.'),
    'hardware': dict(name='Hardware', title='The Builder’s Edit', numeral='III',
                     lede='The trusted essentials behind every great finish – waterproofing, adhesives, tiling and the right tools for the job.',
                     short='Dr. Fixit, Fevicol, Roff and professional tools for every site.'),
}
TAB_LEDE = {
    ('paints', 'interior'): 'Colour that turns rooms into places you love to be.',
    ('paints', 'exterior'): 'A handsome face for your home, made for sun and rain.',
    ('paints', 'waterproofing'): 'Protection first – so beauty lasts.',
    ('paints', 'primers'): 'The quiet foundation behind every flawless wall.',
    ('paints', 'enamels'): 'Gloss for metal, warmth for wood.',
    ('sanitary', 'cp'): 'Sculpted chrome for kitchen and bath.',
    ('sanitary', 'showers'): 'Turn the everyday bath into a ritual.',
    ('sanitary', 'sanitaryware'): 'Clean lines in gleaming ceramic.',
    ('sanitary', 'accessories'): 'The finishing details that make a bathroom feel complete.',
    ('sanitary', 'pipes'): 'Reliable water lines, hidden in the walls.',
    ('sanitary', 'fittings'): 'Precise joints for a leak-free home.',
    ('sanitary', 'drainage'): 'Fresh, odour-free drains – beautifully finished.',
    ('hardware', 'chemicals'): 'Stop leaks and seepage at the source.',
    ('hardware', 'adhesives'): 'The bonds that professionals trust.',
    ('hardware', 'tiling'): 'Tiles laid firm, joints finished clean.',
    ('hardware', 'power'): 'Clean cuts and smooth finishes with your power tools.',
    ('hardware', 'tools'): 'Dependable tools for every job.',
    ('hardware', 'safety'): 'Protection for hands and plumbing joints.',
}
# old tab URLs from the first version of the site -> new anchors
OLD_TABS = {'paints': {'interior': 'interior', 'exterior': 'exterior', 'dampproof': 'waterproofing', 'primers': 'primers', 'enamels': 'enamels', 'specialty': ''},
            'sanitary': {k: k for k in ['cp', 'showers', 'sanitaryware', 'accessories', 'pipes', 'fittings', 'drainage']},
            'hardware': {'tools': 'tools', 'power': 'power', 'adhesives': 'adhesives', 'chemicals': 'chemicals', 'tiling': 'tiling', 'doorgate': '', 'fasteners': '', 'plastic': '', 'safety': 'safety'}}
FEATURED = ['asian-paints-royale-luxury-emulsion', 'shalimar-paints-signature-luxury-interior-emulsion', 'british-paints-splendor-neo-luxury-int-emulsion',
            'aexolla-designer-one-piece-closet-129', 'acs-tawy-centre-hole-table-mounted-mixer-1110', 'arygold-royal-telephonic-shower-4316']

e = lambda s: html.escape(str(s or ''), quote=True)
BYID = {o['id']: o for o in ITEMS}
img_url = lambda i: '' if not i else i if i.startswith('http') else '/img/' + i
wa_link = lambda o: f"https://wa.me/{WA}?text=" + quote(f"Hi Manoj Hardware, I'm interested in {o['name']} ({o['brand']}). Please share details.")

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=Jost:wght@300;400;500;600&display=swap" rel="stylesheet">')
WA_PATH = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wa_icon_path.txt')).read().strip()
ICON_WA = f'<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="{WA_PATH}"/></svg>'
ICON_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/></svg>'
CREST = ('<svg class="crest" viewBox="0 0 48 48" aria-hidden="true"><defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b8893a"/><stop offset=".45" stop-color="#f3d58a"/><stop offset="1" stop-color="#a87a2e"/></linearGradient></defs>'
         '<circle cx="24" cy="24" r="22.5" fill="none" stroke="url(#cg)" stroke-width="1.2"/><circle cx="24" cy="24" r="19" fill="none" stroke="url(#cg)" stroke-width=".6" opacity=".6"/>'
         '<text x="24" y="29.5" text-anchor="middle" font-family="Cinzel,Georgia,serif" font-size="15" font-weight="600" fill="url(#cg)" letter-spacing="1">MH</text></svg>')
DIALOG = ('<div class="dlg" id="dlg" aria-hidden="true"><div class="scrim" data-close></div><div class="panel" role="dialog" aria-modal="true" aria-label="Product details">'
          '<button class="x" data-close aria-label="Close">×</button><div class="grip"></div><div id="dlgbody"></div></div></div>\n')


def head(title, desc, path, extra='', og_img='/shop.webp'):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Manoj Hardware">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{e(og_img if og_img.startswith('http') else SITE + og_img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="/mark.webp">
{FONTS}
<link rel="stylesheet" href="/assets/lux.css">
{extra}</head>
'''


def header(active=''):
    nav = [('/products/paints/', 'Paints', 'paints'), ('/products/sanitary/', 'Bath &amp; Plumbing', 'sanitary'), ('/products/hardware/', 'Hardware', 'hardware'), ('/shalimar/', 'Shalimar', 'shalimar'),
           ('/colour/', 'Colour Studio', 'colour'), ('/#visit', 'Visit', 'visit')]
    links = ''.join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in nav)
    return f'''<header class="hdr"><div class="wrap">
<a class="brand" href="/">{CREST}<span><b>MANOJ HARDWARE</b><small>Ujjain</small></span></a>
<nav id="nav" aria-label="Main">{links}</nav>
<a class="btn call" href="tel:{TEL}">{ICON_TEL}<span>Call the shop</span></a>
<button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18" stroke="currentColor" stroke-width="1.5" fill="none"/></svg></button>
</div></header>
'''


def footer():
    return f'''<footer class="ftr"><div class="wrap">
<div class="cols">
<div><a class="brand" href="/">{CREST}<span><b>MANOJ HARDWARE</b><small>Ujjain</small></span></a>
<p style="margin:22px 0 0;max-width:22em">Fine paints, bath fittings and hardware from India’s most trusted brands – with honest advice at the counter.</p></div>
<div><h2 class="fh">Collections</h2><ul><li><a href="/products/paints/">The Paint Atelier</a></li><li><a href="/products/sanitary/">The Bath Collection</a></li><li><a href="/products/hardware/">The Builder’s Edit</a></li><li><a href="/shalimar/">The Shalimar Collection</a></li><li><a href="/colour/">Colour Studio</a></li></ul></div>
<div><h2 class="fh">Visit</h2><ul><li>{e(ADDR)}</li><li><a href="{MAPS}" target="_blank" rel="noopener">Get directions</a></li></ul></div>
<div><h2 class="fh">Contact</h2><ul><li><a href="tel:{TEL}">+91 92294 35381</a></li><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a></li><li><a href="{INSTA}" target="_blank" rel="noopener">Instagram @manojhardware1997</a></li></ul></div>
</div>
<div class="base"><span>© Manoj Hardware, Ujjain</span><span>Brand names belong to their respective owners.</span></div>
</div></footer>
<a class="fab" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, ')}" target="_blank" rel="noopener" aria-label="WhatsApp: chat with Manoj Hardware">{ICON_WA}<span>WhatsApp</span></a>
'''


def tin(o):
    sh = o['shades'] or [{'hex': '#f4efe4'}]
    band = ''.join(f'<span style="background:{s["hex"]}"></span>' for s in sh[:5])
    return (f'<div class="stage"><div class="tin" role="img" aria-label="{e(o["brand"])} {e(o["name"])}"><div class="can"><span class="shine"></span><div class="lab">'
            f'<small>{e(o["brand"].replace(" Paints", ""))}</small><strong>{e(o["name"])}</strong><div class="band">{band}</div></div></div><div class="lid"></div></div></div>')


def visual(o, big=False):
    if o['categoryKey'] == 'paints':
        if big and o['image']:   # official pack photo over the tin; if it fails to load, the tin shows
            return tin(o) + f'<div class="packshot"><img src="{e(img_url(o["image"]))}" alt="{e(o["brand"])} {e(o["name"])} pack" onerror="this.parentNode.remove()"></div>'
        return tin(o)
    if o['image']:
        return f'<div class="plate"><img src="{e(img_url(o["image"]))}" alt="{e(o["brand"])} {e(o["name"])}" loading="lazy" decoding="async"></div>'
    return f'<div class="mono"><svg aria-hidden="true"><use href="/assets/icons.svg#i-{e(o["icon"])}"/></svg><strong>{e(o["name"])}</strong><b>{e(o["brand"])}</b></div>'


def card(o, h='h3'):
    dots = ''
    if len(o['shades']) > 1:
        dots = '<div class="dots">' + ''.join(f'<span style="background:{s["hex"]}"></span>' for s in o['shades'][:6]) + '<em>+ many more</em></div>'
    return (f'<a class="card rv" href="/products/{e(o["id"])}/" data-id="{e(o["id"])}" data-brand="{e(o["brand"])}">'
            f'<div class="vis">{visual(o)}</div><div class="body"><span class="br">{e(o["brand"])}</span><{h}>{e(o["name"])}</{h}>'
            f'<span class="tg">{e(o["tagline"])}</span>{dots}<span class="more">Discover <i aria-hidden="true">→</i></span></div></a>')


def detail(o):
    kind = o['kind'] if o['categoryKey'] == 'paints' else dict(TABS[o['categoryKey']]).get(o['tab'], '')
    s = [f'<article class="pd" id="pd" data-id="{e(o["id"])}">',
         f'<div class="vis">{visual(o, True)}</div>', '<div class="info">',
         f'<span class="eyebrow">{e(o["brand"])} · {e(kind)}</span>',
         f'<h1>{e(o["name"])}</h1>', f'<p class="tagline">{e(o["tagline"])}</p>', f'<p class="story">{e(o["story"])}</p>']
    if o['shades']:
        s.append('<h2>Shades</h2><div class="sw">' + ''.join(f'<div><span style="background:{x["hex"]}"></span>{e(x["name"])}</div>' for x in o['shades']) + '</div>')
        s.append(f'<p class="note">{e(o["shadeNote"])}</p>')
    if o['applications']:
        s.append('<h2>Where it shines</h2><div class="uses">' + ''.join(f'<span>{e(a)}</span>' for a in o['applications']) + '</div>')
    if o['highlights']:
        s.append('<h2>Why you’ll love it</h2><ul class="ticks">' + ''.join(f'<li>{e(a)}</li>' for a in o['highlights']) + '</ul>')
    if o['howToUse']:
        s.append('<h2>How to use</h2><ol class="steps">' + ''.join(f'<li><span>{e(a)}</span></li>' for a in o['howToUse']) + '</ol>')
    if o['sizes']:
        s.append('<h2>Pack sizes</h2><div class="sizes">' + ''.join(f'<span>{e(a)}</span>' for a in o['sizes']) + '</div>')
    if o.get('model'):
        s.append(f'<p class="also">Model {e(o["model"])}</p>')
    s.append(f'<div class="ctas"><a class="btn solid" href="{e(wa_link(o))}" target="_blank" rel="noopener">{ICON_WA}Enquire on WhatsApp</a>'
             f'<a class="btn" href="tel:{TEL}">{ICON_TEL}Call the shop</a></div>')
    if o['alsoFrom']:
        s.append(f'<p class="also">Also available from {e(", ".join(o["alsoFrom"]))} – ask us at the counter.</p>')
    s.append('</div></article>')
    return ''.join(s)


SCRIPT = '<script type="module" src="/assets/showcase.js"></script>\n'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>\n'


STORE = {"@context": "https://schema.org", "@type": "HardwareStore", "name": "Manoj Hardware", "url": SITE + "/", "image": SITE + "/shop.webp",
         "logo": SITE + "/mark.webp", "telephone": "+91-9229435381",
         "address": {"@type": "PostalAddress", "streetAddress": "01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital", "addressLocality": "Ujjain",
                     "addressRegion": "Madhya Pradesh", "addressCountry": "IN"}, "areaServed": "Ujjain"}


def crumbs_ld(items):
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]})


def write(path, text):
    for w in re.findall(r'₹|\bMRP\b|M\.R\.P|\bDPL\b|\bprice[sd]?\b|\brates?\b|\bdiscount', text, re.I):
        raise SystemExit(f'price word "{w}" in {path}')
    os.makedirs(os.path.dirname(P(path)) or ROOT, exist_ok=True)
    open(P(path), 'w').write(text)


COLL_CSS = '''<style>
.colls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.coll{position:relative;display:flex;flex-direction:column;text-decoration:none;border:1px solid var(--line);background:var(--s1);transition:transform .6s cubic-bezier(.2,.7,.2,1),border-color .4s}
.coll:hover{transform:translateY(-8px);border-color:var(--gold)}
.coll .vis{position:relative;aspect-ratio:4/3.4;overflow:hidden;container-type:inline-size}
.coll .vis .tin{width:40%}
.coll .cbody{padding:30px 30px 32px;display:flex;flex-direction:column;gap:10px;flex:1}
.coll .num{font:500 13px/1 var(--serif);color:var(--gold);letter-spacing:.3em}
.coll h3,.coll h2{font-size:clamp(24px,2.4vw,30px)}
.coll p{margin:0;color:var(--mute)}
.coll .more{margin-top:auto;padding-top:16px;font:500 12px/1 var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--gold-hi);display:flex;justify-content:space-between}
@media(max-width:900px){.colls{grid-template-columns:1fr}.coll .vis{aspect-ratio:16/10}.coll .vis .tin{width:28%}}
</style>
'''


def collection_tiles(h='h3'):
    out = []
    hero = {'paints': 'asian-paints-royale-luxury-emulsion', 'sanitary': 'aexolla-designer-one-piece-closet-129', 'hardware': 'dr-fixit-lw-plus'}
    for c in CATS:
        C = CAT[c]; n = sum(o['categoryKey'] == c for o in ITEMS)
        out.append(f'<a class="coll rv" href="/products/{c}/"><div class="vis">{visual(BYID[hero[c]])}</div><div class="cbody"><span class="num">{C["numeral"]}</span>'
                   f'<{h}>{e(C["title"])}</{h}><p>{e(C["short"])}</p><span class="more">{n} signature pieces <i aria-hidden="true">→</i></span></div></a>')
    return '<div class="colls">' + ''.join(out) + '</div>'


HELPER = '''<section class="sec helper" id="help"><div class="wrap">
<div class="sec-h"><span class="eyebrow">Ask the expert</span><h2>Tell us the <span class="gold">problem</span></h2>
<p class="lede">Seepage on a wall, a dripping tap, rust on the gate? Describe it in your own words and we’ll suggest the right fix.</p></div>
<div class="hbox"><label class="sr" for="hq">Describe your problem</label><textarea id="hq" placeholder="e.g. Dampness on the bedroom wall after rain"></textarea>
<div class="row-btns" style="justify-content:center"><button class="btn solid" type="button" id="hgo">Suggest a solution</button></div>
<div class="chips" id="hchips"></div></div>
<div id="hout" aria-live="polite"></div><div id="hres"></div>
</div></section>
'''


def spot():
    """Shalimar Collection spotlight banner (home page and Paints page)."""
    try:
        by = {x['id']: x for x in json.load(open(P('data/shalimar.json')))['items']}
        im = ''.join(f'<img src="{by[i]["image"]}" alt="" width="{by[i]["w"]}" height="{by[i]["h"]}" loading="lazy">' for i in ('hero-insignia', 'hero-titan-x16', 'zero-damp-titan-x16'))
    except (OSError, KeyError):
        im = ''
    return (f'<a class="spot rv" href="/shalimar/"><div class="sp-t"><span class="eyebrow">New · Interactive</span>'
            f'<h2>The <span class="gold">Shalimar</span> Collection</h2><p>India’s oldest paint brand, since 1902. Find your paint in two taps, compare warranties up to 16 years '
            f'and work out exactly how much you need.</p><span class="btn solid">Explore Shalimar</span></div><div class="sp-i" aria-hidden="true">{im}</div></a>')


# ------------------------------------------------------------------ pages
def page_category(c):
    C = CAT[c]
    items = [o for o in ITEMS if o['categoryKey'] == c]
    tabs = [(k, n) for k, n in TABS[c] if any(o['tab'] == k for o in items)]
    bar = ''.join(f'<a href="#{k}">{e(n)}</a>' for k, n in tabs)
    if c == 'paints':
        bar += '<span class="sep" aria-hidden="true"></span>' + ''.join(
            f'<button type="button" data-brand="{b}"{" class=on" if b == "" else ""} aria-pressed="{"true" if b == "" else "false"}">{n}</button>'
            for b, n in [('', 'All'), ('Asian Paints', 'Asian'), ('Shalimar Paints', 'Shalimar'), ('British Paints', 'British')])
    groups = ''.join(
        f'<section class="group" id="{k}"><div class="wrap"><div class="group-h rv"><h2>{e(n)}</h2><p>{e(TAB_LEDE.get((c, k), ""))}</p></div>'
        f'<div class="grid">{"".join(card(o) for o in items if o["tab"] == k)}</div></div></section>' for k, n in tabs)
    brands = sorted({o['brand'] for o in items})
    desc = f'{C["title"]} at Manoj Hardware, Ujjain: {C["short"]} Brands: {", ".join(brands)}.'
    t = head(f'{C["title"]} – {C["name"]} | Manoj Hardware, Ujjain', desc, f'/products/{c}/',
             crumbs_ld([('Home', '/'), ('Collections', '/products/'), (C['name'], f'/products/{c}/')]))
    t += f'<body data-page="cat" data-cat="{c}">\n' + header(c)
    t += (f'<main><section class="phero"><div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span><a href="/products/">Collections</a><span>/</span>{e(C["name"])}</div>'
          f'<span class="eyebrow">Collection {C["numeral"]}</span><h1><span class="gold">{e(C["title"])}</span></h1><p class="lede">{e(C["lede"])}</p></div></section>'
          f'<nav class="tabs" aria-label="Sections"><div class="wrap">{bar}</div></nav>{groups}'
          + (f'<section class="sec" style="padding-top:0"><div class="wrap">{spot()}</div></section>' if c == 'paints' else '') + '</main>\n')
    t += DIALOG + footer() + SCRIPT + '</body>\n</html>\n'
    write(f'products/{c}/index.html', t)


def page_product(o):
    c = o['categoryKey']
    rel = [x for x in ITEMS if x['categoryKey'] == c and x['tab'] == o['tab'] and x['id'] != o['id']]
    rel = (rel + [x for x in ITEMS if x['categoryKey'] == c and x['tab'] != o['tab']])[:4]
    title = f'{o["name"]} – {o["brand"]} | Manoj Hardware, Ujjain'
    desc = f'{o["brand"]} {o["name"]}: {o["tagline"]}. {o["story"]}'[:300]
    img = img_url(o['image']) if o['image'] else '/shop.webp'
    prod = {"@context": "https://schema.org", "@type": "Product", "name": o['name'], "brand": {"@type": "Brand", "name": o['brand']},
            "category": CAT[c]['name'], "description": o['story'], "image": img if img.startswith('http') else SITE + img}
    t = head(title, desc, f'/products/{o["id"]}/', ld(prod) + crumbs_ld([('Home', '/'), (CAT[c]['name'], f'/products/{c}/'), (o['name'], f'/products/{o["id"]}/')]), img)
    t += f'<body data-page="product" data-cat="{c}">\n' + header(c)
    t += (f'<main><div class="wrap" style="padding-top:clamp(36px,5vw,64px)"><div class="crumbs"><a href="/">Home</a><span>/</span>'
          f'<a href="/products/{c}/">{e(CAT[c]["title"])}</a><span>/</span>{e(o["name"])}</div>{detail(o)}</div>'
          f'<section class="related"><div class="wrap"><div class="sec-h"><span class="eyebrow">You may also like</span><h2>More from {e(CAT[c]["title"])}</h2></div>'
          f'<div class="grid">{"".join(card(x) for x in rel)}</div></div></section></main>\n')
    t += DIALOG + footer() + SCRIPT + '</body>\n</html>\n'
    write(f'products/{o["id"]}/index.html', t)


def page_hub():
    t = head('The Collection – Paints, Bath & Hardware | Manoj Hardware, Ujjain',
             'Explore a curated collection at Manoj Hardware, Ujjain: signature paints from Asian Paints, Shalimar and British Paints, ACS, Aexolla and Arygold bath fittings, and Dr. Fixit, Fevicol and Roff essentials.',
             '/products/', crumbs_ld([('Home', '/'), ('Collections', '/products/')]) + COLL_CSS)
    t += '<body data-page="hub">\n' + header('')
    feat = ''.join(card(BYID[i]) for i in FEATURED if i in BYID)
    t += ('<main><section class="phero"><div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Collections</div>'
          '<span class="eyebrow">Curated in Ujjain</span><h1><span class="gold">The Collection</span></h1>'
          '<p class="lede">Fewer products, finer choices. One flagship for every need – so choosing is a pleasure, not a puzzle.</p></div></section>'
          f'<section class="sec"><div class="wrap">{collection_tiles("h2")}</div></section>'
          f'<section class="sec" style="padding-top:0"><div class="wrap"><div class="sec-h"><span class="eyebrow">Signature pieces</span><h2>Our <span class="gold">favourites</span></h2></div><div class="grid">{feat}</div></div></section>'
          + HELPER + '</main>\n')
    t += DIALOG + footer() + SCRIPT + '</body>\n</html>\n'
    write('products/index.html', t)


HOME_CSS = '''<style>
.hero{position:relative;min-height:calc(100svh - 77px);display:grid;align-items:center;overflow:hidden;border-bottom:1px solid var(--line)}
.hero::before{content:"";position:absolute;inset:0;background:radial-gradient(60% 70% at 78% 40%,rgba(201,164,92,.18),transparent 70%),radial-gradient(40% 50% at 10% 90%,rgba(201,164,92,.08),transparent 70%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(30px,6vw,90px);align-items:center;padding-top:clamp(50px,8vw,90px);padding-bottom:clamp(60px,8vw,100px)}
.hero h1{font-size:clamp(40px,7vw,96px);line-height:1.02;margin-top:26px;letter-spacing:.02em}
.hero h1 em{font-family:var(--display);font-style:italic;font-weight:500;letter-spacing:0;display:block;font-size:.66em;margin-top:.14em;color:#efe6d0}
.hero .row-btns{margin-top:40px}
.hero .meta{display:flex;flex-wrap:wrap;gap:16px 40px;margin-top:44px;font-size:15px;color:var(--mute)}
.hero .meta b{display:block;font:500 11px/1 var(--sans);letter-spacing:.3em;color:var(--gold);text-transform:uppercase;margin-bottom:8px}
.arch{position:relative;justify-self:center;width:min(100%,440px)}
.arch .frame{position:relative;aspect-ratio:3/4;border-radius:999px 999px 0 0;border:1px solid var(--gold);background:#0f0f10}
.arch .frame>div{position:absolute;inset:12px;border-radius:999px 999px 0 0;overflow:hidden}
.arch img{width:100%;height:100%;object-fit:cover;filter:saturate(.9) contrast(1.05)}
.arch .frame>div::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(11,11,12,.75))}
.arch::before{content:"";position:absolute;inset:-18px 18px 18px -18px;border:1px solid var(--line);border-radius:999px 999px 0 0}
.arch .badge{position:absolute;left:-24px;bottom:34px;background:var(--bg);border:1px solid var(--gold);padding:16px 20px;max-width:240px}
.arch .badge b{display:block;font:600 15px/1.3 var(--serif);color:var(--gold-hi);letter-spacing:.06em}
.arch .badge span{font-size:14px;color:var(--mute)}
@media(max-width:900px){.hero{min-height:0}.hero .wrap{grid-template-columns:1fr}.arch{width:min(80%,360px)}.arch .badge{left:-12px}}
.mq{border-bottom:1px solid var(--line);overflow:hidden;padding:22px 0;background:#0d0d0e}
.mq .track{display:flex;align-items:center;gap:36px;width:max-content;animation:mq 50s linear infinite;font:500 clamp(15px,1.8vw,19px)/1 var(--serif);letter-spacing:.2em;text-transform:uppercase;color:#d8cfb9}
.mq span{white-space:nowrap}
.mq i{width:6px;height:6px;transform:rotate(45deg);background:var(--gold);flex:none}
@keyframes mq{to{transform:translateX(-50%)}}
.story{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(30px,6vw,90px);align-items:center}
.story .quote{font:italic 500 clamp(28px,3.6vw,44px)/1.25 var(--display);color:#efe6d0}
.story .quote::before{content:"“";display:block;font-size:2.4em;line-height:.6;color:var(--gold)}
.pillars{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 40px}
.pillars h3{font:500 24px/1.3 var(--display);letter-spacing:0;margin:10px 0 8px;color:#f3eee2}
.pillars p{margin:0;color:var(--mute);font-size:16px}
.pillars span{font:600 13px/1 var(--serif);color:var(--gold);letter-spacing:.3em}
@media(max-width:900px){.story{grid-template-columns:1fr}}
@media(max-width:520px){.pillars{grid-template-columns:1fr}}
.gallery{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px}
.gallery figure{margin:0;position:relative;aspect-ratio:3/4;overflow:hidden;border:1px solid var(--line)}
.gallery img{width:100%;height:100%;object-fit:cover;filter:saturate(.85) contrast(1.05);transition:transform 1s cubic-bezier(.2,.7,.2,1),filter .6s}
.gallery figure:hover img{transform:scale(1.06);filter:none}
.gallery figcaption{position:absolute;left:0;right:0;bottom:0;padding:40px 14px 14px;background:linear-gradient(transparent,rgba(0,0,0,.85));font:500 11px/1.3 var(--sans);letter-spacing:.22em;text-transform:uppercase;color:#e9dfc8}
@media(max-width:900px){.gallery{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:minmax(220px,62%);overflow-x:auto;scroll-snap-type:x mandatory}.gallery figure{scroll-snap-align:start}}
.bwall{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.bwall>div{border:1px solid var(--line);padding:30px}
.bwall h3{font:500 11.5px/1 var(--sans);letter-spacing:.3em;text-transform:uppercase;color:var(--gold);margin-bottom:20px}
.bwall ul{list-style:none;margin:0;padding:0;display:grid;gap:12px;font:500 22px/1.2 var(--display);color:#f0e8d6}
@media(max-width:900px){.bwall{grid-template-columns:1fr}}
.enq{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(30px,6vw,80px);align-items:start}
@media(max-width:900px){.enq{grid-template-columns:1fr}}
form{display:grid;gap:18px;border:1px solid var(--line);padding:clamp(22px,4vw,40px);background:var(--s1)}
form label{display:grid;gap:8px;font:500 11.5px/1 var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--gold)}
form input,form select,form textarea{font:300 17px/1.4 var(--sans);color:var(--ink);background:var(--bg);border:1px solid var(--line2);padding:14px 16px;min-height:52px;width:100%;border-radius:var(--r);letter-spacing:0;text-transform:none}
form textarea{min-height:110px;resize:vertical}
form .two{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:520px){form .two{grid-template-columns:1fr}}
.out{display:none;border:1px dashed var(--gold);padding:16px;white-space:pre-wrap;font-size:15px}.out.on{display:block}
.acts{display:none;flex-wrap:wrap;gap:12px}.acts.on{display:flex}
.nt{font-size:14px;color:var(--mute);min-height:1em}
.visit{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(30px,6vw,80px);align-items:center}
.visit address{font:italic 500 clamp(26px,3.2vw,38px)/1.35 var(--display);color:#f0e8d6;margin:24px 0 0}
.visit .ph{font:600 clamp(20px,2.4vw,26px)/1 var(--serif);letter-spacing:.1em;margin:26px 0 34px}
.seal{justify-self:center;width:min(100%,340px);aspect-ratio:1;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;position:relative}
.seal::before{content:"";position:absolute;inset:18px;border:1px solid var(--gold);border-radius:50%}
.seal svg{width:58%;height:58%}
@media(max-width:900px){.visit{grid-template-columns:1fr}.seal{width:min(64%,260px)}}
</style>
'''


def page_home():
    feat = ''.join(card(BYID[i]) for i in FEATURED[:3] if i in BYID)
    brands = [('Paint houses', ['Asian Paints', 'Shalimar Paints', 'British Paints']), ('Bath &amp; plumbing', ['ACS', 'Aexolla', 'Arygold', 'Florex']),
              ('Building essentials', ['Dr. Fixit', 'Fevicol', 'Roff', 'K2', 'Birla White', 'Builder'])]
    names = [b for _, bs in brands for b in bs]
    mq = ''.join(f'<span>{b}</span><i></i>' for b in names)
    gal = ''.join(f'<figure><img src="/{f}" alt="{e(c)}"><figcaption>{e(c)}</figcaption></figure>' for f, c in
                  [("g-counter.webp", "At the counter"), ("g-tools.webp", "Hand tools"), ("g-drills.webp", "Power tools"), ("g-brass.webp", "Brass fittings"), ("g-fasteners.webp", "Locks &amp; fasteners")])
    bw = ''.join(f'<div><h3>{g}</h3><ul>{"".join(f"<li>{b}</li>" for b in bs)}</ul></div>' for g, bs in brands)
    t = head('Manoj Hardware, Ujjain – Fine Paints, Bath Fittings & Hardware',
             'Manoj Hardware, Desai Nagar, Ujjain: signature paints from Asian Paints, Shalimar and British Paints; ACS, Aexolla and Arygold bath fittings and sanitaryware; Dr. Fixit, Fevicol and Roff. Call or WhatsApp +91 92294 35381.',
             '/', ld(STORE) + COLL_CSS + HOME_CSS)
    t += '<body data-page="home">\n' + header('')
    t += f'''<main>
<section class="hero" id="top"><div class="wrap">
<div>
<span class="eyebrow">Desai Nagar · Ujjain</span>
<h1><span class="gold">Finishes worthy</span><em>of the home you dream of.</em></h1>
<p class="lede">Signature paints, sculpted bath fittings and trusted building essentials – hand-picked from India’s finest brands, with honest advice at our counter.</p>
<div class="row-btns"><a class="btn solid" href="/products/">Explore the collection</a><a class="btn" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I would like some help choosing products.')}" target="_blank" rel="noopener">{ICON_WA}Speak to us</a></div>
<div class="meta"><span><b>Call</b><a href="tel:{TEL}" style="text-decoration:none">+91 92294 35381</a></span><span><b>Visit</b>Desai Nagar, opp. Bima Hospital</span></div>
</div>
<div class="arch"><div class="frame"><div><img src="/shop.webp" alt="Inside Manoj Hardware – tools, fittings and pipes on display" width="400" height="356"></div></div>
<div class="badge"><b>Paint tinting at the counter</b><span>Choose any shade from the card – we mix it for you.</span></div></div>
</div></section>
<div class="mq"><p class="sr">Brands we stock: {", ".join(names)}</p><div class="track" aria-hidden="true">{mq}{mq}</div></div>

<section class="sec" id="collections"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">The Collections</span><h2>Three worlds, <span class="gold">one address</span></h2>
<p class="lede">We keep the range focused – one outstanding product for every need – so you choose with confidence.</p></div>
{collection_tiles()}
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Signature finishes</span><h2>Luxury for your <span class="gold">walls</span></h2>
<p class="lede">The finest interior finish from each of our three paint houses – tinted to the exact shade you love.</p></div>
<div class="grid">{feat}</div>
<div class="row-btns" style="justify-content:center;margin-top:44px"><a class="btn" href="/products/paints/">Enter the Paint Atelier</a><a class="btn" href="/colour/">Try colours on a wall</a></div>
{spot()}
</div></section>

<section class="sec" style="background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap story">
<div class="rv"><span class="eyebrow">Our promise</span><p class="quote" style="margin-top:26px">Good materials make good homes. We help you choose them well.</p></div>
<div class="pillars rv">
<div><span>I</span><h3>Genuine brands only</h3><p>Asian Paints, Shalimar, British Paints, ACS, Aexolla, Arygold, Dr. Fixit, Fevicol and more.</p></div>
<div><span>II</span><h3>Advice before you buy</h3><p>Bring a photo or a measurement – we’ll recommend the right product and quantity.</p></div>
<div><span>III</span><h3>Shades, mixed for you</h3><p>Choose from the full shade card and we tint your paint at the counter.</p></div>
<div><span>IV</span><h3>Homes and sites alike</h3><p>From a single fitting to a complete project order – call or WhatsApp us.</p></div>
</div></div></section>

<section class="sec" id="photos"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Inside the store</span><h2>A glimpse of <span class="gold">the shop</span></h2></div>
<div class="gallery" tabindex="0" aria-label="Shop photos">{gal}</div>
</div></section>

<section class="sec" id="brands" style="padding-top:0"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Our houses</span><h2>Brands we <span class="gold">proudly stock</span></h2></div>
<div class="bwall rv">{bw}</div>
</div></section>

<section class="sec helper" style="text-align:center"><div class="wrap">
<span class="eyebrow">Ask the expert</span><h2 style="margin-top:18px">Seepage? A leaking tap? <span class="gold">Rust on the gate?</span></h2>
<p class="lede" style="margin-left:auto;margin-right:auto">Describe the problem in your own words and we’ll suggest the right solution.</p>
<div class="row-btns" style="justify-content:center;margin-top:34px"><a class="btn solid" href="/products/#help">Tell us your problem</a></div>
</div></section>

<section class="sec" id="enquiry"><div class="wrap enq">
<div class="rv"><span class="eyebrow">Enquiry</span><h2 style="margin-top:18px">Request a <span class="gold">quote</span></h2>
<p class="lede">Tell us what you need. We’ll turn it into a ready message you can send to us on WhatsApp.</p>
<p style="margin-top:22px">Or call us directly: <a href="tel:{TEL}">+91 92294 35381</a></p></div>
<form id="f">
<div class="two"><label>Your name<input id="nm" required autocomplete="name"></label><label>Area<input id="ar" placeholder="e.g. Freeganj"></label></div>
<label>Category<select id="ct"><option>Paints</option><option>Bath &amp; sanitary</option><option>Pipes &amp; fittings</option><option>Waterproofing &amp; adhesives</option><option>Tools &amp; hardware</option><option>Not sure</option></select></label>
<label>What do you need?<textarea id="it" required placeholder="e.g. Royale for two bedrooms, a single-lever basin mixer, 1 L Dr. Fixit LW+"></textarea></label>
<button class="btn solid" type="submit" style="justify-self:start">Prepare my message</button>
<div class="out" id="out"></div>
<div class="acts" id="acts"><a class="btn solid" id="wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON_WA}Send on WhatsApp</a><button class="btn" type="button" id="cp">Copy message</button></div>
<div class="nt" id="nt" aria-live="polite"></div>
</form>
</div></section>

<section class="sec" id="visit" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap visit">
<div class="rv"><span class="eyebrow">Visit us</span><h2 style="margin-top:18px">Come see the <span class="gold">shop</span></h2>
<address>01, Desai Nagar,<br>Near Shreeji Hospital,<br>Opp. Bima Hospital, Ujjain</address>
<p class="ph"><span class="gold">+91 92294 35381</span></p>
<div class="row-btns"><a class="btn solid" href="{MAPS}" target="_blank" rel="noopener">Open in Google Maps</a><a class="btn" href="tel:{TEL}">{ICON_TEL}Call now</a><a class="btn" href="{INSTA}" target="_blank" rel="noopener">Instagram</a></div></div>
<div class="seal" aria-hidden="true">{CREST.replace('class="crest" ', '').replace('id="cg"', 'id="cg2"').replace('url(#cg)', 'url(#cg2)')}</div>
</div></section>
</main>
<script>
{{const f=document.getElementById('f'),out=document.getElementById('out'),acts=document.getElementById('acts'),nt=document.getElementById('nt'),wa=document.getElementById('wa'),ct=document.getElementById('ct');let msg='';
f.addEventListener('submit',e=>{{e.preventDefault();const v=id=>document.getElementById(id).value.trim();
msg=`Hi Manoj Hardware,\\nI'd like a quote for:\\n${{v('it')}}\\n\\nCategory: ${{ct.value}}\\nName: ${{v('nm')}}`+(v('ar')?`\\nArea: ${{v('ar')}}`:'');
out.textContent=msg;out.classList.add('on');acts.classList.add('on');wa.href='https://wa.me/{WA}?text='+encodeURIComponent(msg);nt.textContent='Tap "Send on WhatsApp", or copy the message.';}});
document.getElementById('cp').addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(msg);nt.textContent='Copied. Paste it in WhatsApp to +91 92294 35381.'}}catch(err){{nt.textContent='Copy was blocked. Please select the message above and copy it.'}}}});}}
</script>
'''
    t += DIALOG + footer() + SCRIPT + '</body>\n</html>\n'
    write('index.html', t)


def page_redirect(path, to):
    write(path, f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved – Manoj Hardware</title><meta name="robots" content="noindex">'
                f'<link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0;url={to}"></head><body><a href="{to}">Continue</a></body></html>\n')


def page_404():
    t = head('Page not found | Manoj Hardware, Ujjain', 'This page has moved. Explore the Manoj Hardware collection.', '/404.html', '<meta name="robots" content="noindex">\n' + COLL_CSS)
    t += '<body data-page="404">\n' + header('')
    t += ('<main><section class="phero" style="border:0"><div class="wrap"><span class="eyebrow">Our range has been refined</span>'
          '<h1><span class="gold">This page has moved</span></h1><p class="lede">We now show a curated selection – one flagship for every need. The product you were looking for may still be in the shop: just ask us.</p>'
          f'<div class="row-btns" style="justify-content:center;margin-top:36px"><a class="btn solid" href="/products/">See the collection</a><a class="btn" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON_WA}Ask on WhatsApp</a></div></div></section>'
          f'<section class="sec" style="padding-top:0"><div class="wrap">{collection_tiles()}</div></section></main>\n')
    t += footer() + SCRIPT + '</body>\n</html>\n'
    write('404.html', t)


SH_ICON = {
    'shield': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/></svg>',
    'drop': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/></svg>',
    'area': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M4 4h16v16H4zM4 9h16M9 4v16"/></svg>',
}
FINDER_WHERE = [('inside', 'Inside walls'), ('outside', 'Outside walls'), ('roof', 'Roof &amp; damp walls'), ('wood', 'Wood'), ('metal', 'Metal, doors &amp; gates')]
FINDER_WANT = [('finish', 'The most beautiful finish'), ('protect', 'The longest protection'), ('value', 'Best value for money')]


def page_shalimar():
    D = json.load(open(P('data/shalimar.json')))
    items, ranges = D['items'], D['ranges']
    by = {x['id']: x for x in items}

    def sc(x):
        meta = []
        if x['warranty']:
            meta.append(f'<span>{SH_ICON["shield"]}{x["warranty"]}-yr warranty</span>')
        if x['shades']:
            meta.append(f'<span>{SH_ICON["drop"]}{e(x["shades"])} shades</span>')
        if x['cov']:
            c = x['cov']
            meta.append(f'<span>{SH_ICON["area"]}{c["lo"] if c["lo"] == c["hi"] else str(c["lo"]) + "–" + str(c["hi"])} {e(c["area"])}/{"kg" if c["unit"] == "kg" else "L"}</span>')
        rib = f'<span class="ribbon{" new" if x["badge"] == "New" else ""}">{e(x["badge"])}</span>' if x['badge'] else ''
        tier = f'<span class="tierchip">{e(x["tierName"])}</span>' if x['tierName'] else ''
        return (f'<article class="sc rv" style="--a:{x["accent"]}" id="p-{x["id"]}"><div class="stg">{rib}{tier}'
                f'<img src="{x["image"]}" alt="Shalimar {e(x["name"])}" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async"></div>'
                f'<div class="bd"><h3>{e(x["name"])}</h3><p class="tg">{e(x["tagline"])}</p>'
                f'{"<div class=meta>" + "".join(meta) + "</div>" if meta else ""}'
                f'<div class="ft"><button class="cmp" type="button" data-cmp="{x["id"]}" aria-pressed="false"><i></i>Compare</button>'
                f'<button class="go" type="button" data-open="{x["id"]}" aria-label="Discover {e(x["name"])}">Discover →</button></div></div></article>')

    rsecs = ''.join(
        f'<section class="group" id="r-{k}"><div class="wrap"><div class="group-h rv"><h2>{e(n)}</h2><p>{e(l)}</p></div>'
        f'<div class="grid sgrid">{"".join(sc(x) for x in items if x["range"] == k)}</div></div></section>' for k, n, l in ranges)
    tabs = ''.join(f'<a href="#r-{k}">{e(n)}</a>' for k, n, _ in ranges)
    wr = [(k, n) for k, n, _ in ranges if sum(1 for x in items if x['range'] == k and x['warranty']) >= 2]
    chart_btns = ''.join(f'<button class="opt" type="button" data-chart="{k}" aria-pressed="{"true" if k == "exterior" else "false"}">{e(n)}</button>' for k, n in wr)
    where = ''.join(f'<button class="opt" type="button" data-q="where" data-v="{k}" aria-pressed="false">{t}</button>' for k, t in FINDER_WHERE)
    want = ''.join(f'<button class="opt" type="button" data-q="want" data-v="{k}" aria-pressed="false">{t}</button>' for k, t in FINDER_WANT)
    trio = ''.join(f'<img class="{c}" src="{by[i]["image"]}" alt="Shalimar {e(by[i]["name"])}" width="{by[i]["w"]}" height="{by[i]["h"]}"{" fetchpriority=high" if c == "t2" else ""}>'
                   for c, i in [('t1', 'hero-insignia'), ('t2', 'hero-titan-x16'), ('t3', 'zero-damp-titan-x16')])
    maxw = max(x['warranty'] for x in items)
    marks = ''.join(f'<span>{e(h)}</span>' for h in D['heritage'])
    data = json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    desc = ('The Shalimar Paints collection at Manoj Hardware, Ujjain: interior and exterior emulsions, waterproofing, primers, enamels and wood finishes. '
            'Find the right paint, compare warranties and work out how much you need.')
    ldj = ld({"@context": "https://schema.org", "@type": "ItemList", "name": "The Shalimar Collection at Manoj Hardware",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": x['name'], "brand": {"@type": "Brand", "name": "Shalimar Paints"},
                                                                                  "image": SITE + x['image'], "description": x['tagline']}} for i, x in enumerate(items)]})
    t = head('The Shalimar Collection – Shalimar Paints | Manoj Hardware, Ujjain', desc, '/shalimar/',
             '<link rel="stylesheet" href="/assets/shalimar.css">\n' + crumbs_ld([('Home', '/'), ('Paints', '/products/paints/'), ('Shalimar', '/shalimar/')]) + ldj,
             og_img=by['hero-titan-x16']['image'])
    t += '<body data-page="shalimar">\n' + header('shalimar')
    t += f'''<main>
<section class="sh-hero"><div class="wrap">
<div><div class="crumbs"><a href="/">Home</a><span>/</span><a href="/products/paints/">Paints</a><span>/</span>Shalimar</div>
<span class="eyebrow" style="margin-top:26px">Authorised stockist · Ujjain</span>
<h1><span class="gold">The Shalimar Collection</span><em>India’s oldest paint brand – painting the nation since 1902.</em></h1>
<p class="lede">From the luxury sheen of Hero Insignia to the 16-year armour of Hero Titan X16 – every Shalimar finish, explained beautifully. Find yours in two taps.</p>
<div class="row-btns"><a class="btn solid" href="#finder">Find my paint</a><a class="btn" href="#range">Explore the range</a></div></div>
<div class="trio" aria-hidden="false">{trio}</div>
</div></section>
<div class="stats">
<div><b class="gold" data-count="1902" data-from="1850">1902</b><span>Founded</span></div>
<div><b class="gold" data-count="{2026 - 1902}" data-suffix="+">{2026 - 1902}+</b><span>Years of colour</span></div>
<div><b class="gold" data-count="2500" data-suffix="+">2500+</b><span>Shades</span></div>
<div><b class="gold" data-count="{maxw}" data-suffix=" yrs">{maxw} yrs</b><span>Longest warranty</span></div>
<div><b class="gold" data-count="{len(items)}">{len(items)}</b><span>Products</span></div>
</div>
<section class="sec" style="padding-bottom:clamp(40px,6vw,70px)"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">A legacy in landmarks</span>
<h2>Trusted on the <span class="gold">nation’s icons</span></h2><p class="lede">Shalimar has coloured some of India’s most famous structures. The same quality is now on our shelves in Ujjain.</p></div>
<div class="landmarks rv">{marks}</div></div></section>

<section class="sec" id="finder" style="background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Paint finder</span><h2>Two questions. <span class="gold">Your perfect paint.</span></h2>
<p class="lede">Tell us what you are painting and what matters most – we’ll pick the Shalimar product we would recommend at the counter.</p></div>
<div class="finder rv"><div class="q"><h3>1 · What are you painting?</h3><div class="opts">{where}</div></div>
<div class="q"><h3>2 · What matters most?</h3><div class="opts">{want}</div></div>
<div class="fres" id="fres" aria-live="polite"></div></div>
</div></section>

<div id="range"></div>
<nav class="tabs" aria-label="Ranges"><div class="wrap">{tabs}</div></nav>
{rsecs}

<section class="sec" id="warranty" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Warranty at a glance</span><h2>Protection, <span class="gold">measured in years</span></h2>
<p class="lede">Every bar is a promise from Shalimar. Tap one to see the product.</p></div>
<div class="wchart"><div class="opts">{chart_btns}</div><div class="bars" id="bars"></div>
<p class="wnote">Warranty periods as published by Shalimar Paints; terms and conditions apply.</p></div>
</div></section>

<section class="sec" id="calculator"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Paint calculator</span><h2>How much will <span class="gold">you need?</span></h2>
<p class="lede">Enter your room size and we’ll work it out from Shalimar’s published coverage – so you buy just enough.</p></div>
<div class="calc rv"><div class="in">
<label>Product<select id="cProd"></select></label>
<div class="mode"><button class="opt" type="button" data-mode="room" aria-pressed="true">Room size</button><button class="opt" type="button" data-mode="area" aria-pressed="false">Wall area</button></div>
<div id="roomIn"><div class="three"><label>Length (ft)<input id="cL" type="number" min="0" inputmode="decimal" value="12"></label><label>Width (ft)<input id="cW" type="number" min="0" inputmode="decimal" value="10"></label><label>Height (ft)<input id="cH" type="number" min="0" inputmode="decimal" value="10"></label></div>
<label class="chk" style="margin-top:16px"><input type="checkbox" id="cCeil"> Include the ceiling</label></div>
<div id="areaIn" hidden><label>Area to paint (sq ft)<input id="cA" type="number" min="0" inputmode="decimal" placeholder="e.g. 800"></label></div>
</div>
<div class="out" aria-live="polite"><span class="unit">You will need about</span><b class="big gold" id="cBig">—</b><span class="unit" id="cUnit"></span><p class="packs" id="cPacks"></p>
<a class="btn solid" id="cWa" href="https://wa.me/{WA}" target="_blank" rel="noopener" style="margin-top:14px;align-self:flex-start">Reserve on WhatsApp</a>
<small>An estimate from Shalimar’s published coverage. Doors and windows are not subtracted, so you will have a little extra. Rough or porous surfaces need more.</small></div>
</div></div></section>

<section class="sec" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap" style="text-align:center">
<div class="sec-h rv"><span class="eyebrow">At our shop</span><h2>Any shade, <span class="gold">mixed while you wait</span></h2>
<p class="lede">We tint Shalimar shades on our colour machine in Ujjain. Bring a photo, a fabric or an idea – we’ll match it.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I want help choosing a Shalimar shade. Please share details.')}" target="_blank" rel="noopener">Ask for a shade</a>
<a class="btn" href="/colour/">Open the Colour Studio</a><a class="btn" href="tel:{TEL}">Call the shop</a></div>
<p class="wnote" style="max-width:52em;margin:40px auto 0">Product details, warranty periods and coverage are as published by Shalimar Paints in its Deco Handbook 2026. Warranty terms apply; actual coverage depends on the surface and application. Shalimar is a trademark of its owner.</p>
</div></section>
</main>
<div class="tray" id="tray" aria-live="polite"><div class="thumbs"></div><span class="lbl">0 of 3 selected</span><button class="btn solid" type="button" id="cmpgo" disabled>Compare</button><button class="clr" type="button" aria-label="Clear comparison">×</button></div>
<script type="application/json" id="shdata">{data}</script>
'''
    t += DIALOG + footer() + '<script type="module" src="/assets/shalimar.js"></script>\n</body>\n</html>\n'
    for w in re.findall(r'token|coupon|loyalty|\bpoints?\b', t, re.I):
        raise SystemExit(f'trade word "{w}" in shalimar page')
    write('shalimar/index.html', t)


def main():
    pd = P('products')
    if os.path.isdir(pd):
        shutil.rmtree(pd)   # remove pages of products that are no longer shown
    page_home(); page_hub(); page_404(); page_shalimar()
    for c in CATS:
        page_category(c)
        for old, new in OLD_TABS[c].items():
            page_redirect(f'products/{c}/{old}/index.html', f'/products/{c}/' + (f'#{new}' if new else ''))
    for o in ITEMS:
        page_product(o)
    urls = ['/', '/products/', '/shalimar/', '/colour/'] + [f'/products/{c}/' for c in CATS] + [f'/products/{o["id"]}/' for o in ITEMS]
    open(P('sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(P('robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('product pages:', len(ITEMS), 'sitemap urls:', len(urls))


if __name__ == '__main__':
    main()
