#!/usr/bin/env python3
"""Generate the whole Oxford blue & gold website from the brand data in data/ (tools/paints.py, shalimar.py, sanitary.py, hardware.py).

Writes: index.html (home), products/index.html (collections), products/paints/ (+ one page per paint house),
products/sanitary/, products/hardware/, redirect pages for old URLs, data/index.json (helper search), 404.html, sitemap.xml, robots.txt.
No prices are ever written: the build stops if a price word appears in any page.
"""
import json, os, re, shutil, html, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hindi import add_hi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = 'https://manoj-hardware.vercel.app'
WA = '919229435381'
TEL = '+919229435381'
ADDR = '01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital, Ujjain'
MAPS = 'https://share.google/f7k8A4r72cHaI5VLV'
INSTA = 'https://www.instagram.com/manojhardware1997/'
EMAIL = 'manojhardware@gmail.com'
CATS = ['paints', 'sanitary', 'hardware']
e = lambda s: html.escape(str(s or ''), quote=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=Manrope:wght@400;500;600;700&family=Mukta:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@500;600;700&display=swap" rel="stylesheet">')
# reveal-on-scroll safety: content is only hidden once JS is running, and shown anyway if scripts are slow
RVJS = '<script>document.documentElement.classList.add("js");setTimeout(function(){if(!window.__rv)document.documentElement.classList.remove("js")},2500)</script>'
WA_PATH = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wa_icon_path.txt')).read().strip()
ICON_WA = f'<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="{WA_PATH}"/></svg>'
ICON_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/></svg>'
LOGO = '<img class="crest" src="/img/logo-s.webp" width="96" height="50" alt="">'
LOGO_DK = '<img class="crest" src="/img/logo-dk-s.webp" width="96" height="50" alt="">'
CREST = ('<svg class="crest" viewBox="0 0 48 48" aria-hidden="true"><defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b8893a"/><stop offset=".45" stop-color="#f3d58a"/><stop offset="1" stop-color="#a87a2e"/></linearGradient></defs>'
         '<circle cx="24" cy="24" r="22.5" fill="none" stroke="url(#cg)" stroke-width="1.2"/><circle cx="24" cy="24" r="19" fill="none" stroke="url(#cg)" stroke-width=".6" opacity=".6"/>'
         '<text x="24" y="29.5" text-anchor="middle" font-family="Cinzel,Georgia,serif" font-size="15" font-weight="600" fill="url(#cg)" letter-spacing="1">MH</text></svg>')
ICON_SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
GA4 = ''   # Google Analytics 4 measurement ID (G-XXXXXXXXXX); leave empty until the shop has one
SEARCH_JS = '<script type="module" src="/assets/track.js' + (f'?ga={GA4}' if GA4 else '') + '"></script><script type="module" src="/assets/search.js"></script><script type="module" src="/assets/list.js"></script><script type="module" src="/assets/lang.js"></script><script type="module" src="/assets/cursor.js"></script>\n'
BIGSEARCH = ('<form class="bigsearch" data-searchform role="search">' + ICON_SEARCH +
             '<input type="search" name="q" placeholder="Search 300+ products – try “Fevicol”, “health faucet”, “nal”" aria-label="Search products">'
             '<button type="submit">Search</button></form>'
             '<div class="popq"><span>Popular:</span>' + ''.join(f'<button type="button" data-search="{q}">{t}</button>' for q, t in
             [('nal tapakna', 'Leaking tap'), ('chhat tapakna', 'Roof leakage'), ('Fevicol', 'Fevicol'), ('exterior paint', 'Exterior paint'),
              ('tile adhesive', 'Tile fixing'), ('health faucet', 'Health faucet'), ('cutting wheel', 'Cutting wheel')]) + '</div>')


def howto(what='product'):
    return ('<ol class="howto"><li><span><b>Browse or search</b>Scroll the sections or use Search at the top.</span></li>'
            f'<li><span><b>Tap a picture</b>See all designs, what it does and where it is used.</span></li>'
            f'<li><span><b>Enquire in one tap</b>WhatsApp us about that {what} – we reply with sizes and availability.</span></li></ol>')


DIALOG = ('<div class="dlg" id="dlg" aria-hidden="true"><div class="scrim" data-close></div><div class="panel" role="dialog" aria-modal="true" aria-label="Product details">'
          '<div class="dlg-bar"><div class="grip"></div><button class="x" data-close aria-label="Close">×</button></div><div id="dlgbody"></div></div></div>\n')


def head(title, desc, path, extra='', og_img='/img/og.jpg'):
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
<meta name="theme-color" content="#FAF7F2">
<link rel="icon" href="/mark.webp">
{FONTS}
{RVJS}
<link rel="stylesheet" href="/assets/lux.css">
{extra}</head>
'''


def header(active=''):
    nav = [('/products/paints/', 'Paints', 'paints'), ('/products/sanitary/', 'Bath &amp; Sanitary', 'sanitary'), ('/products/pipes/', 'Pipes &amp; Plumbing', 'pipes'),
           ('/products/fix-waterproof/', 'Fix &amp; Waterproof', 'fix'), ('/products/hardware/', 'Tools &amp; Hardware', 'hardware'), ('/colour/', 'Colour Studio', 'colour'),
           ('/ideas/', 'Ideas &amp; Guides', 'ideas'), ('/visit/', 'Visit Us', 'visit')]
    links = ''.join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in nav)
    return f'''<header class="hdr"><div class="wrap">
<a class="brand" href="/" aria-label="Manoj Hardware, Ujjain – home">{LOGO}<span><b>MANOJ HARDWARE</b><small>Est. 1997 · Ujjain</small></span></a>
<nav id="nav" aria-label="Main">{links}</nav>
<button class="lang" type="button" data-lang lang="hi" title="हिंदी में देखें" aria-pressed="false">हिंदी</button>
<button class="sbtn" type="button" data-search aria-label="Search products">{ICON_SEARCH}<span>Search</span><kbd>/</kbd></button>
<a class="btn call" href="tel:{TEL}" aria-label="Call the shop">{ICON_TEL}<span>Call</span></a>
<button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18" stroke="currentColor" stroke-width="1.5" fill="none"/></svg></button>
</div></header>
'''


def footer():
    return f'''<footer class="ftr"><div class="wrap">
<div class="cols">
<div><a class="brand" href="/" aria-label="Manoj Hardware – home">{LOGO_DK}<span><b>MANOJ HARDWARE</b><small>Est. 1997 · Ujjain</small></span></a>
<p class="ftag">Your trusted hardware partner</p>
<p style="margin:10px 0 0;max-width:24em">Paints, bath fittings, pipes, waterproofing and tools from India’s most trusted brands – with honest advice at the counter and shades tinted while you wait.</p></div>
<div><h2 class="fh">Shop</h2><ul><li><a href="/products/paints/">Paints</a></li><li><a href="/products/sanitary/">Bath &amp; Sanitary</a></li><li><a href="/products/pipes/">Pipes &amp; Plumbing</a></li><li><a href="/products/fix-waterproof/">Fix &amp; Waterproof</a></li><li><a href="/products/hardware/">Tools &amp; Hardware</a></li><li><a href="/colour/">Colour Studio</a></li><li><a href="/ideas/">Ideas &amp; Guides</a></li><li><a href="/products/#help">Tell us your problem</a></li></ul></div>
<div><h2 class="fh">Visit</h2><ul><li>{e(ADDR)} (MP)</li><li><a href="{MAPS}" target="_blank" rel="noopener">Get directions</a></li><li>Shalimar tinting machine in the shop</li></ul></div>
<div><h2 class="fh">Contact</h2><ul><li><a href="tel:{TEL}">+91 92294 35381</a></li><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp us</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{INSTA}" target="_blank" rel="noopener">Instagram @manojhardware1997</a></li></ul></div>
</div>
<div class="base"><span>© Manoj Hardware, Ujjain · Since 1997</span><span>Brand names and logos belong to their respective owners.</span></div>
</div></footer>
<a class="fab" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, ')}" target="_blank" rel="noopener" aria-label="WhatsApp: chat with Manoj Hardware">{ICON_WA}<span>WhatsApp</span></a>
''' + SEARCH_JS


SCRIPT = '<script type="module" src="/assets/showcase.js"></script>\n'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>\n'


STORE = {"@context": "https://schema.org", "@type": "HardwareStore", "name": "Manoj Hardware", "url": SITE + "/", "image": SITE + "/img/og.jpg",
         "logo": SITE + "/img/logo-full.png", "telephone": "+91-9229435381", "email": "manojhardware@gmail.com", "foundingDate": "1997",
         "slogan": "Your trusted hardware partner", "sameAs": ["https://www.instagram.com/manojhardware1997/"],
         "address": {"@type": "PostalAddress", "streetAddress": "01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital", "addressLocality": "Ujjain",
                     "addressRegion": "Madhya Pradesh", "addressCountry": "IN"}, "areaServed": "Ujjain",
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "09:00", "closes": "21:00"}]}


def crumbs_ld(items):
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]})


def write(path, text):
    for w in re.findall(r'₹|\bMRP\b|M\.R\.P|\bDPL\b|\bprice[sd]?\b|\brates?\b|\bdiscount', text, re.I):
        raise SystemExit(f'price word "{w}" in {path}')
    os.makedirs(os.path.dirname(P(path)) or ROOT, exist_ok=True)
    if path.endswith('.html') and 'data-lang' in text:
        text = add_hi(text)
    open(P(path), 'w').write(text)


COLL_CSS = '''<style>
.colls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.coll{position:relative;display:flex;flex-direction:column;text-decoration:none;border:1px solid var(--line);background:var(--s1);transition:transform .6s cubic-bezier(.2,.7,.2,1),border-color .4s}
.coll:hover{transform:translateY(-8px);border-color:var(--gold)}
.coll .vis{position:relative;aspect-ratio:4/3.4;overflow:hidden;container-type:inline-size}
.coll .vis .tin{width:40%}
.coll .cbody{padding:30px 30px 32px;display:flex;flex-direction:column;gap:10px;flex:1}
.coll .num{font:500 14.5px/1 var(--serif);color:var(--gold);letter-spacing:.19em}
.coll h3,.coll h2{font-size:clamp(24px,2.4vw,30px)}
.coll p{margin:0;color:var(--mute)}
.coll .more{margin-top:auto;padding-top:16px;font:500 14px/1 var(--sans);letter-spacing:.15em;text-transform:uppercase;color:var(--gold-hi);display:flex;justify-content:space-between}
@media(max-width:900px){.colls{grid-template-columns:1fr}.coll .vis{aspect-ratio:16/10}.coll .vis .tin{width:28%}}
</style>
'''


HELPER = '''<section class="sec helper" id="help"><div class="wrap">
<div class="sec-h"><span class="eyebrow">Ask the expert</span><h2>Tell us the <span class="gold">problem</span></h2>
<p class="lede">Seepage on a wall, a dripping tap, rust on the gate? Describe it in your own words and we’ll suggest the right fix.</p></div>
<div class="hbox"><label class="sr" for="hq">Describe your problem</label><textarea id="hq" placeholder="e.g. Dampness on the bedroom wall after rain"></textarea>
<div class="row-btns" style="justify-content:center"><button class="btn solid" type="button" id="hgo">Suggest a solution</button></div>
<div class="chips" id="hchips"></div></div>
<div id="hout" aria-live="polite"></div><div id="hres"></div>
</div></section>
'''


HOME_CSS = '''<style>
.hero{position:relative;min-height:calc(100svh - 77px);display:grid;align-items:center;overflow:hidden;border-bottom:1px solid var(--line)}
.hero::before{content:"";position:absolute;inset:0;background:radial-gradient(60% 70% at 78% 40%,var(--line),transparent 70%),radial-gradient(40% 50% at 10% 90%,rgba(201,164,92,.08),transparent 70%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(30px,6vw,90px);align-items:center;padding-top:clamp(50px,8vw,90px);padding-bottom:clamp(60px,8vw,100px)}
.hero h1{font-size:clamp(40px,7vw,96px);line-height:1.02;margin-top:26px;letter-spacing:.02em}
.hero h1 em{font-family:var(--display);font-style:italic;font-weight:500;letter-spacing:0;display:block;font-size:.66em;margin-top:.14em;color:var(--ink)}
.hero .row-btns{margin-top:40px}
.hero .meta{display:flex;flex-wrap:wrap;gap:16px 40px;margin-top:44px;font-size:16.5px;color:var(--mute)}
.hero .meta b{display:block;font:600 14px/1 var(--sans);letter-spacing:.19em;color:var(--gold);text-transform:uppercase;margin-bottom:8px}
.arch{position:relative;justify-self:center;width:min(100%,440px)}
.arch .frame{position:relative;aspect-ratio:3/4;border-radius:999px 999px 0 0;border:1px solid var(--gold);background:#001d40}
.arch .frame>div{position:absolute;inset:12px;border-radius:999px 999px 0 0;overflow:hidden}
.arch img{width:100%;height:100%;object-fit:cover}
.arch .frame>div::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 70%,rgba(11,31,58,.35))}
.arch::before{content:"";position:absolute;inset:-18px 18px 18px -18px;border:1px solid var(--line);border-radius:999px 999px 0 0}
.arch .badge{position:absolute;left:-24px;bottom:34px;background:var(--bg);border:1px solid var(--gold);padding:16px 20px;max-width:240px}
.arch .badge b{display:block;font:600 16.5px/1.3 var(--serif);color:var(--gold-hi);letter-spacing:.06em}
.arch .badge span{font-size:15.5px;color:var(--mute)}
@media(max-width:900px){.hero{min-height:0}.hero .wrap{grid-template-columns:1fr}.arch{width:min(80%,360px)}.arch .badge{left:-12px}}
.mq{border-bottom:1px solid var(--line);overflow:hidden;padding:22px 0;background:#001d40}
.mq .track{display:flex;align-items:center;gap:36px;width:max-content;animation:mq 50s linear infinite;font:500 clamp(15px,1.8vw,19px)/1 var(--serif);letter-spacing:.12em;text-transform:uppercase;color:var(--ink2)}
.mq span{white-space:nowrap}
.mq i{width:6px;height:6px;transform:rotate(45deg);background:var(--gold);flex:none}
@keyframes mq{to{transform:translateX(-50%)}}
.story{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(30px,6vw,90px);align-items:center}
.story .quote{font:italic 500 clamp(28px,3.6vw,44px)/1.25 var(--display);color:var(--ink)}
.story .quote::before{content:"“";display:block;font-size:2.4em;line-height:.6;color:var(--gold)}
.pillars{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 40px}
.pillars h3{font:500 24px/1.3 var(--display);letter-spacing:0;margin:10px 0 8px;color:var(--ink)}
.pillars p{margin:0;color:var(--mute);font-size:17.5px}
.pillars span{font:600 14.5px/1 var(--serif);color:var(--gold);letter-spacing:.19em}
@media(max-width:900px){.story{grid-template-columns:1fr}}
@media(max-width:520px){.pillars{grid-template-columns:1fr}}
.gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.gallery figure.ph{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:20px;text-align:center;background:repeating-linear-gradient(135deg,#FBF8F3 0 14px,#F5EFE5 14px 28px);border:1.5px dashed rgba(154,114,48,.55);border-radius:14px}
.gallery .ph svg{width:44px;height:44px;color:#8A6420}
.gallery .ph b{font:600 20px/1.25 var(--display);color:var(--ink)}
.gallery .ph span{font:700 13.5px/1 var(--sans);letter-spacing:.06em;white-space:nowrap;text-transform:uppercase;color:#8A6420;background:#fff;border:1px solid var(--line2);border-radius:999px;padding:7px 10px}
.gallery .ph small{font-size:14.5px;color:var(--mute);line-height:1.4}
.gallery figure{margin:0;position:relative;aspect-ratio:3/4;overflow:hidden;border:1px solid var(--line)}
.gallery img{width:100%;height:100%;object-fit:cover;filter:saturate(.85) contrast(1.05);transition:transform 1s cubic-bezier(.2,.7,.2,1),filter .6s}
.gallery figure:hover img{transform:scale(1.06);filter:none}
.gallery figcaption{position:absolute;left:0;right:0;bottom:0;padding:40px 14px 14px;background:linear-gradient(transparent,rgba(0,0,0,.85));font:500 14px/1.3 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#F7F2E8}
@media(max-width:900px){.gallery{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:minmax(220px,62%);overflow-x:auto;scroll-snap-type:x mandatory}.gallery figure{scroll-snap-align:start}}
.bwall{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.bwall>div{border:1px solid var(--line);padding:30px}
.bwall h3{font:600 14px/1 var(--sans);letter-spacing:.19em;text-transform:uppercase;color:var(--gold);margin-bottom:20px}
.bwall ul{list-style:none;margin:0;padding:0;display:grid;gap:12px;font:500 22px/1.2 var(--display);color:var(--ink)}
@media(max-width:900px){.bwall{grid-template-columns:1fr}}
.enq{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(30px,6vw,80px);align-items:start}
@media(max-width:900px){.enq{grid-template-columns:1fr}}
form{display:grid;gap:18px;border:1px solid var(--line);padding:clamp(22px,4vw,40px);background:var(--s1)}
form label{display:grid;gap:8px;font:600 14px/1 var(--sans);letter-spacing:.15em;text-transform:uppercase;color:var(--gold)}
form input,form select,form textarea{font:400 18px/1.4 var(--sans);color:var(--ink);background:var(--bg);border:1px solid var(--line2);padding:14px 16px;min-height:52px;width:100%;border-radius:var(--r);letter-spacing:0;text-transform:none}
form textarea{min-height:110px;resize:vertical}
form .two{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:520px){form .two{grid-template-columns:1fr}}
.out{display:none;border:1px dashed var(--gold);padding:16px;white-space:pre-wrap;font-size:16.5px}.out.on{display:block}
.acts{display:none;flex-wrap:wrap;gap:12px}.acts.on{display:flex}
.nt{font-size:15.5px;color:var(--mute);min-height:1em}
.visit{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(30px,6vw,80px);align-items:center}
.visit address{font:italic 500 clamp(26px,3.2vw,38px)/1.35 var(--display);color:var(--ink);margin:24px 0 0}
.visit .ph{font:600 clamp(20px,2.4vw,26px)/1 var(--serif);letter-spacing:.1em;margin:26px 0 34px}
.seal{justify-self:center;width:min(100%,340px);aspect-ratio:1;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;position:relative}
.seal::before{content:"";position:absolute;inset:18px;border:1px solid var(--gold);border-radius:50%}
.seal svg{width:58%;height:58%}
@media(max-width:900px){.visit{grid-template-columns:1fr}.seal{width:min(64%,260px)}}
</style>
'''


LIFE = json.load(open(P('data/life.json')))


def life(k, alt='', sizes='100vw', lazy=True):
    m = LIFE[k]
    return (f'<img src="/img/life/{k}.sm.webp" srcset="/img/life/{k}.sm.webp 800w, /img/life/{k}.webp 1600w" sizes="{sizes}" '
            f'alt="{alt}" width="{m["w"]}" height="{m["h"]}"{" loading=lazy" if lazy else " fetchpriority=high"} decoding="async">')


def ph_bg(k):
    return f'<div class="ph-bg" aria-hidden="true">{life(k, lazy=False)}</div>'


ROOMS = [('living', 'Living room', 'Warm, washable finishes and the right sheen for every wall.', '/colour/', 'Try colours'),
         ('bedroom-sage', 'Bedroom', 'Calm shades, low-odour emulsions and an accent wall that feels yours.', '/products/paints/', 'Find a paint'),
         ('exterior', 'Outside walls', 'Weather-proof exterior paints that stay bright through the monsoon.', '/products/paints/shalimar/#finder', 'Exterior paints'),
         ('bathroom', 'Bathroom', 'Showers, taps, basins and closets – chrome that lasts.', '/products/sanitary/', 'Bath fittings'),
         ('kitchen', 'Kitchen', 'Sink taps, wall mixers and fittings for a kitchen that works hard.', '/products/sanitary/', 'Kitchen taps'),
         ('pipes', 'Leaks &amp; repairs', 'Roof leaks, damp walls, dripping joints – fixed with the right product.', '/products/fix-waterproof/', 'Fix a problem')]


def room_tiles():
    return '<div class="rooms">' + ''.join(
        f'<a class="room rv" href="{u}"><div class="ri">{life(k, sizes="(max-width:700px) 92vw, (max-width:1100px) 46vw, 400px")}</div>'
        f'<div class="rt"><h3>{t}</h3><p>{d}</p><span class="more">{c} <i aria-hidden="true">→</i></span></div></a>' for k, t, d, u, c in ROOMS) + '</div>'


SHOTS = [('storefront', 'Storefront &amp; signboard', 'The shop from across the road, signboard readable'),
         ('tinting', 'Shalimar tinting machine', 'The machine mixing a shade, a tin under the nozzle'),
         ('counter', 'At the counter', 'The counter with a customer being helped'),
         ('owner', 'Meet the owner', 'You at the counter, smiling, shelves behind'),
         ('paint-shelves', 'Paint shelves', 'Asian, Shalimar and British Paints tins in rows'),
         ('bath-display', 'Bath display', 'Showers, taps and basins on display'),
         ('pipes', 'Pipes &amp; fittings', 'Pipe racks and fittings bins')]
ICON_CAM = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" d="M4 8h3l2-2h6l2 2h3v11H4zM12 16.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z"/></svg>'


def shop_gallery():
    out = []
    for key, title, hint in SHOTS:
        f = f'img/shop/{key}.webp'
        if os.path.exists(P(f)):
            out.append(f'<figure><img src="/{f}" alt="{title} at Manoj Hardware, Ujjain" loading="lazy"><figcaption>{title}</figcaption></figure>')
        # no placeholder boxes: a section only appears once real shop photos are in img/shop/ (see SHOT-LIST.md)
    return ''.join(out)


REVIEWS = json.load(open(P('data/reviews.json')))   # real Google reviews only, copied with the reviewer's name as shown on Google
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4L2.8 9.5l6.4-.8z"/></svg>'


def reviews_band():
    cards = ''.join(f'<figure class="rvw rv"><div class="st" aria-label="{r["stars"]} out of 5 stars">{STAR * int(r["stars"])}</div><blockquote>{e(r["text"])}</blockquote>'
                    f'<figcaption>{e(r["name"])}<small>Google review{(" · " + e(r["date"])) if r.get("date") else ""}</small></figcaption></figure>' for r in REVIEWS)
    lede = ('What our customers say on Google.' if REVIEWS else
            'Bought from us? A quick Google review helps other families in Ujjain find a shop they can trust – it takes a minute.')
    return f"""<section class="sec revband" id="reviews"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Reviews</span><h2>Review us <span class="gold">on Google</span></h2><p class="lede">{lede}</p></div>
{f'<div class="rvws">{cards}</div>' if cards else f'<div class="stars5 rv" aria-hidden="true">{STAR * 5}</div>'}
<div class="row-btns rv" style="justify-content:center;margin-top:26px"><a class="btn solid" href="{MAPS}" target="_blank" rel="noopener" data-review="write">Write a Google review</a><a class="btn" href="{MAPS}" target="_blank" rel="noopener" data-review="read">Read our reviews</a></div>
</div></section>
"""


def page_home():
    brands = [('Paint houses', ['Asian Paints', 'Shalimar Paints', 'British Paints']), ('Bath &amp; sanitary', ['Arygold', 'Aexolla', 'Florex']), ('Pipes &amp; plumbing', ['Astral', 'Finolex', 'Infra.Market']),
              ('Tools &amp; hardware', ['Builder', 'Cumi', 'Anchor', 'Surie Polex']),
              ('Fix &amp; waterproof', ['Dr. Fixit', 'K2', 'M-Seal', 'Fevicol', 'Roff', 'Araldite', 'Zero Damp'])]
    names = [b for _, bs in brands for b in bs]
    mq = ''.join(f'<span>{b}</span><i></i>' for b in names)
    gal = shop_gallery()
    gal_sec = ('<section class="sec" id="photos"><div class="wrap">\n<div class="sec-h rv"><span class="eyebrow">Inside the store</span><h2>A glimpse of <span class="gold">the shop</span></h2><p class="lede">Our counter, shelves and Shalimar tinting machine.</p></div>\n'
               f'<div class="gallery" tabindex="0" aria-label="Shop photos">{gal}</div>\n</div></section>') if gal else ''
    bw = ''.join(f'<div><h3>{g}</h3><ul>{"".join(f"<li>{b}</li>" for b in bs)}</ul></div>' for g, bs in brands)
    t = head('Manoj Hardware, Ujjain – Fine Paints, Bath Fittings & Hardware',
             'Manoj Hardware, Desai Nagar, Ujjain: Asian Paints, Shalimar and British Paints; Arygold, Aexolla and Florex bath fittings, sanitaryware and pipes; Builder tools and everyday hardware. Call or WhatsApp +91 92294 35381.',
             '/', ld(STORE) + BRAND_CSS + HOME_CSS)
    t += '<body data-page="home">\n' + header('')
    t += f'''<main>
<section class="hero" id="top"><div class="wrap">
<div>
<span class="eyebrow">Desai Nagar · Ujjain</span>
<h1><span class="gold">Finishes worthy</span><em>of the home you dream of.</em></h1>
<p class="lede">Signature paints, sculpted bath fittings and trusted building essentials – hand-picked from India’s finest brands, with honest advice at our counter.</p>
{BIGSEARCH}
<div class="row-btns"><a class="btn solid" href="/products/">Explore the collection</a><a class="btn" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I would like some help choosing products.')}" target="_blank" rel="noopener">{ICON_WA}Speak to us</a></div>
<div class="meta"><span><b>Call</b><a href="tel:{TEL}" style="text-decoration:none">+91 92294 35381</a></span><span><b>Visit</b>Desai Nagar, opp. Bima Hospital</span></div>
</div>
<div class="arch"><div class="frame"><div><img src="/img/hero-packs.webp" srcset="/img/hero-packs.sm.webp 450w, /img/hero-packs.webp 900w" sizes="(max-width:900px) 80vw, 440px" alt="British Paints Shingar, Dr. Fixit LW+, Fevicol Marine and M-Seal – genuine brands at Manoj Hardware" width="900" height="1200" fetchpriority="high"></div></div>
<div class="badge"><b>Paint tinting at the counter</b><span>Choose any shade from the card – we mix it for you.</span></div></div>
</div></section>
<div class="mq"><p class="sr">Brands we stock: {", ".join(names)}</p><div class="track" aria-hidden="true">{mq}{mq}</div></div>

<section class="sec" id="collections"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">The Collections</span><h2>Everything for your home, <span class="gold">one address</span></h2>
<p class="lede">Paints, bath fittings, pipes, waterproofing and tools – shown beautifully, explained simply. Tap any product to see where it is used and enquire in one tap.</p></div>
{collection_tiles()}
</div></section>

<section class="sec" id="rooms" style="padding-top:0"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Room by room</span><h2>What are you <span class="gold">working on?</span></h2>
<p class="lede">Start with the room. We’ll show you the paints, fittings and fixes that suit it.</p></div>
{room_tiles()}
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Signature finishes</span><h2>Luxury for your <span class="gold">walls</span></h2>
<p class="lede">Three great paint houses under one roof – explore each one, find your paint in two taps and work out exactly how much you need.</p></div>
{paint_tiles()}
<div class="row-btns" style="justify-content:center;margin-top:44px"><a class="btn" href="/products/paints/">Enter the Paint Atelier</a><a class="btn" href="/colour/">Try colours on a wall</a></div>
</div></section>

<section class="sec" style="background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap story">
<div class="rv"><span class="eyebrow">Our promise</span><p class="quote" style="margin-top:26px">Good materials make good homes. We help you choose them well.</p></div>
<div class="pillars rv">
<div><span>I</span><h3>Genuine brands only</h3><p>Asian Paints, Shalimar, British Paints, Arygold, Aexolla, Florex, Builder and more.</p></div>
<div><span>II</span><h3>Advice before you buy</h3><p>Bring a photo or a measurement – we’ll recommend the right product and quantity.</p></div>
<div><span>III</span><h3>Shades, mixed for you</h3><p>Choose from the full shade card and we tint your paint at the counter.</p></div>
<div><span>IV</span><h3>Homes and sites alike</h3><p>From a single fitting to a complete project order – call or WhatsApp us.</p></div>
</div></div></section>

{gal_sec}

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
<label>What do you need?<textarea id="it" required placeholder="e.g. Royale for two bedrooms, a health faucet, a 4\" diamond blade"></textarea></label>
<button class="btn solid" type="submit" style="justify-self:start">Prepare my message</button>
<div class="out" id="out"></div>
<div class="acts" id="acts"><a class="btn solid" id="wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON_WA}Send on WhatsApp</a><button class="btn" type="button" id="cp">Copy message</button></div>
<div class="nt" id="nt" aria-live="polite"></div>
</form>
</div></section>

{services_band()}
{reviews_band()}
<section class="sec" id="visit" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap visit">
<div class="rv"><span class="eyebrow">Visit us</span><h2 style="margin-top:18px">Come see the <span class="gold">shop</span></h2>
<address>01, Desai Nagar,<br>Near Shreeji Hospital,<br>Opp. Bima Hospital, Ujjain</address>
<p class="ph"><span class="gold">+91 92294 35381</span></p>
<p style="margin:6px 0 18px"><b>{HOURS}</b> · <span class="opennow" data-open-now style="margin:0">{HOURS}</span></p>
<div class="row-btns"><a class="btn solid" href="{MAPS}" target="_blank" rel="noopener">Open in Google Maps</a><a class="btn" href="tel:{TEL}">{ICON_TEL}Call now</a><a class="btn" href="/visit/">Hours, map &amp; services</a></div></div>
<div class="seal" aria-hidden="true"><img src="/img/logo-full.webp" width="450" height="297" alt="" loading="lazy"></div>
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
    t += footer() + SCRIPT + OPEN_JS + '</body>\n</html>\n'
    write('index.html', t)


def page_redirect(path, to):
    write(path, f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved – Manoj Hardware</title><meta name="robots" content="noindex">'
                f'<link rel="canonical" href="{SITE}{to}"><script>location.replace("{to}"+location.hash)</script><meta http-equiv="refresh" content="0;url={to}"></head><body><a href="{to}">Continue</a></body></html>\n')


def page_404():
    t = head('Page not found | Manoj Hardware, Ujjain', 'This page has moved. Explore the Manoj Hardware collection.', '/404.html', '<meta name="robots" content="noindex">\n' + BRAND_CSS)
    t += '<body data-page="404">\n' + header('')
    t += ('<main><section class="phero" style="border:0"><div class="wrap"><span class="eyebrow">Our range has been refined</span>'
          '<h1><span class="gold">This page has moved</span></h1><p class="lede">Our range has a new home. The product you were looking for may still be in the shop: just ask us.</p>'
          f'<div class="row-btns" style="justify-content:center;margin-top:36px"><a class="btn solid" href="/products/">See the collection</a><a class="btn" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON_WA}Ask on WhatsApp</a></div></div></section>'
          f'<section class="sec" style="padding-top:0"><div class="wrap">{collection_tiles()}</div></section></main>\n')
    t += footer() + SCRIPT + '</body>\n</html>\n'
    write('404.html', t)


BRAND_CSS = '<link rel="stylesheet" href="/assets/brand.css">\n'
BRAND_JS = '<script type="module" src="/assets/brand.js"></script>\n'
SH_ICON = {
    'shield': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/></svg>',
    'drop': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/></svg>',
    'area': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M4 4h16v16H4zM4 9h16M9 4v16"/></svg>',
}
FINDER_WHERE = [('inside', 'Inside walls', 'interior'), ('outside', 'Outside walls', 'exterior'), ('roof', 'Roof &amp; damp walls', 'waterproofing'),
                ('wood', 'Wood', 'wood'), ('metal', 'Metal, doors &amp; gates', 'enamel')]
FINDER_WANT = [('finish', 'The most beautiful finish'), ('protect', 'The longest protection'), ('value', 'Best value for money')]
TRAY = ('<div class="tray" id="tray" aria-live="polite"><div class="thumbs"></div><span class="lbl">0 of 3 selected</span>'
        '<button class="btn solid" type="button" id="cmpgo" disabled>Compare</button><button class="clr" type="button" aria-label="Clear comparison">×</button></div>\n')
NOTE_BATH = 'Photos are from the brand catalogues; finish and colour may vary slightly. Ask us for the exact model and size you need.'
NOTE_HW = 'Uses are general guidance. Tell us your job and we will suggest the right size and type.'

# ------------------------------------------------------------------ paint houses
PAINTS = [
    dict(key='asian-paints', brand='Asian Paints', short='Asian', file='data/paints_asian.json', calc='royale-luxury-emulsion',
         title='The Asian Paints Collection', em='India’s largest paint company – Royale, Apcolite, Tractor, Apex and Ace.',
         lede='Royale luxury, Apcolite premium and Tractor value inside – Apex Ultima, Apex and Ace outside. Every finish explained simply, with the right base coat and putty for each.',
         hero=['royale-shyne', 'apex-ultima-protek', 'royale-glitz'], tile='Royale, Apcolite, Tractor, Apex Ultima, Apex and Ace – warranties up to 12 years.',
         stats=[(21, '', 'Products'), (12, ' yrs', 'Longest warranty'), (2200, '+', 'Shades'), (3, '', 'Ranges')]),
    dict(key='shalimar', brand='Shalimar Paints', short='Shalimar', file='data/shalimar.json', calc='hero-5-in-1', valueRank=3,
         skip=['carewood-thinner', 'zero-damp-crack-fix', 'zero-damp-2k', 'mela-red-oxide'],
         title='The Shalimar Collection', em='India’s oldest paint brand – painting the nation since 1902.',
         lede='From the luxury sheen of Hero Insignia to the 16-year armour of Hero Titan X16 – every Shalimar finish, explained beautifully. Find yours in two taps.',
         hero=['hero-insignia', 'hero-titan-x16', 'zero-damp-titan-x16'], tile='Hero Insignia to Hero Titan X16 – India’s oldest paint brand, warranties up to 16 years.',
         stats=[(1902, '', 'Founded'), (2026 - 1902, '+', 'Years of colour'), (2500, '+', 'Shades'), (16, ' yrs', 'Longest warranty')],
         note='Warranty, coverage and features as published by Shalimar Paints (Deco Handbook 2026); warranty terms apply. Actual coverage depends on the surface. Shades are tinted at our shop.'),
    dict(key='british-paints', brand='British Paints', short='British', file='data/paints_british.json', calc='splendor-neo',
         title='The British Paints Collection', em='Adding colour to lives since 1919.',
         lede='Founded in 1919 and in India since 1947 – E-Levate luxury, Optima weatherproofing, Terrace Master roof protection and fine wood finishes. Every product, explained beautifully.',
         hero=['splendor-neo', 'elevate-luxury-interior-emulsion', 'terrace-master-pro'], tile='E-Levate, Splendor, Optima, Terrace Master and wood finishes – 53 products.',
         stats=[(1919, '', 'Founded'), (1947, '', 'In India since'), (53, '', 'Products'), (6, '', 'Ranges')]),
]


def load_paint(B):
    D = json.load(open(P(B['file'])))
    for x in D['items']:
        x.update(brand=B['brand'], brandShort=B['short'], page=f'/products/paints/{B["key"]}/')
    D['notes'] = {B['brand']: B.get('note') or D.get('footnote', '')}
    return D


PD = {B['key']: load_paint(B) for B in PAINTS}


def srcset(src, w):
    """srcset/sizes for a product image when a 640px '.sm.webp' copy exists."""
    sm = src[:-5] + '.sm.webp' if src.endswith('.webp') else ''
    if sm and os.path.exists(P(sm.lstrip('/'))):
        return f' src="{sm}" srcset="{sm} 640w, {src} {w}w" sizes="(max-width:640px) 92vw, (max-width:1100px) 45vw, 300px"'
    return f' src="{src}"'


def pimg(x, cls='', extra=''):
    return f'<img{" class=" + cls if cls else ""}{srcset(x["image"], x["w"])} alt="{e(x.get("brandShort", x["brand"]))} {e(x["name"])}" width="{x["w"]}" height="{x["h"]}"{extra}>'


def paint_card(x):
    meta = []
    if x.get('warranty'):
        meta.append(f'<span>{SH_ICON["shield"]}{x["warranty"]}-yr warranty</span>')
    if x.get('shades'):
        meta.append(f'<span>{SH_ICON["drop"]}{e(x["shades"])} shades</span>')
    if x.get('cov'):
        c = x['cov']
        meta.append(f'<span>{SH_ICON["area"]}{c["lo"] if c["lo"] == c["hi"] else str(c["lo"]) + "–" + str(c["hi"])} {e(c["area"])}/{"kg" if c["unit"] == "kg" else "L"}</span>')
    rib = f'<span class="ribbon{" new" if x["badge"] == "New" else ""}">{e(x["badge"])}</span>' if x.get('badge') else ''
    tier = f'<span class="tierchip">{e(x["tierName"])}</span>' if x.get('tierName') else ''
    return (f'<article class="sc rv" style="--a:{x["accent"]}" id="p-{x["id"]}" data-id="{x["id"]}" data-open="{x["id"]}"><div class="stg">{rib}{tier}'
            f'{pimg(x, extra=" loading=lazy decoding=async")}</div>'
            f'<div class="bd"><h3>{e(x["name"])}</h3><p class="tg">{e(x["tagline"])}</p>'
            f'{"<div class=meta>" + "".join(meta) + "</div>" if meta else ""}'
            f'<div class="ft"><button class="cmp" type="button" data-cmp="{x["id"]}" aria-pressed="false"><i></i>Compare</button>'
            f'<button class="go" type="button" data-open="{x["id"]}" aria-label="Discover {e(x["name"])}">Discover →</button></div></div></article>')


def gcard(x, tag=True, brandtag=True):
    n = x.get('types', 1)
    word = 'designs' if re.search('tap|faucet|shower|basin|closet|urinal|collection', x['name'], re.I) else 'types'
    cnt = f'<span class="count">{n} {word}</span>' if n > 1 else ''
    alt = (x['brand'] + ' ' if x['brand'] != 'Hardware' else '') + x['name']
    bt = f'<span class="brandtag">{e(x["brand"])}</span>' if brandtag else ''
    tg = f'<p class="tg">{e(x["tagline"])}</p>' if tag else ''
    return (f'<article class="sc rv" id="p-{x["id"]}" data-id="{x["id"]}" data-open="{x["id"]}"><div class="stg {x.get("stage", "")}">'
            f'<img{srcset(x["image"], x["w"])} alt="{e(alt)}" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async">{cnt}</div>'
            f'<div class="bd">{bt}<h3>{e(x["name"])}</h3>{tg}'
            f'<div class="ft"><span></span><button class="go" type="button" data-open="{x["id"]}" aria-label="View {e(x["name"])}">View →</button></div></div></article>')


def embed(D):
    return '<script type="application/json" id="shdata">' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n'


def finder_html(ranges, intro):
    have = {r[0] for r in ranges}
    where = ''.join(f'<button class="opt" type="button" data-q="where" data-v="{k}" aria-pressed="false">{t}</button>' for k, t, r in FINDER_WHERE if r in have)
    want = ''.join(f'<button class="opt" type="button" data-q="want" data-v="{k}" aria-pressed="false">{t}</button>' for k, t in FINDER_WANT)
    return f'''<section class="sec" id="finder" style="background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Paint finder</span><h2>Two questions. <span class="gold">Your perfect paint.</span></h2>
<p class="lede">{intro}</p></div>
<div class="finder rv"><div class="q"><h3>1 · What are you painting?</h3><div class="opts">{where}</div></div>
<div class="q"><h3>2 · What matters most?</h3><div class="opts">{want}</div></div>
<div class="fres" id="fres" aria-live="polite"></div></div>
</div></section>
'''


def calc_html(src):
    return f'''<section class="sec" id="calculator"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Paint calculator</span><h2>How much will <span class="gold">you need?</span></h2>
<p class="lede">Enter your room size and we’ll work it out from {src} published coverage – so you buy just enough.</p></div>
<div class="calc rv"><div class="in">
<label>Product<select id="cProd"></select></label>
<div class="mode"><button class="opt" type="button" data-mode="room" aria-pressed="true">Room size</button><button class="opt" type="button" data-mode="area" aria-pressed="false">Wall area</button></div>
<div id="roomIn"><div class="three"><label>Length (ft)<input id="cL" type="number" min="0" inputmode="decimal" value="12"></label><label>Width (ft)<input id="cW" type="number" min="0" inputmode="decimal" value="10"></label><label>Height (ft)<input id="cH" type="number" min="0" inputmode="decimal" value="10"></label></div>
<label class="chk" style="margin-top:16px"><input type="checkbox" id="cCeil"> Include the ceiling</label></div>
<div id="areaIn" hidden><label>Area to paint (sq ft)<input id="cA" type="number" min="0" inputmode="decimal" placeholder="e.g. 800"></label></div>
</div>
<div class="out" aria-live="polite"><span class="unit">You will need about</span><b class="big gold" id="cBig">—</b><span class="unit" id="cUnit"></span><p class="packs" id="cPacks"></p>
<a class="btn solid" id="cWa" href="https://wa.me/{WA}" target="_blank" rel="noopener" style="margin-top:14px;align-self:flex-start">Reserve on WhatsApp</a>
<small>An estimate from the brand’s published coverage. Doors and windows are not subtracted, so you will have a little extra. Rough or porous surfaces need more.</small></div>
</div></div></section>
'''


def shade_cta(brand):
    return f'''<section class="sec" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap" style="text-align:center">
<div class="sec-h rv"><span class="eyebrow">At our shop</span><h2>Any shade, <span class="gold">mixed while you wait</span></h2>
<p class="lede">We tint {brand} shades on our colour machine in Ujjain. Bring a photo, a fabric or an idea – we’ll match it.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid" href="https://wa.me/{WA}?text={quote(f'Hi Manoj Hardware, I want help choosing a {brand} shade. Please share details.')}" target="_blank" rel="noopener">Ask for a shade</a>
<a class="btn" href="/colour/">Open the Colour Studio</a><a class="btn" href="tel:{TEL}">Call the shop</a></div>
'''


def page_paint_brand(B):
    D = PD[B['key']]
    items, ranges = D['items'], D['ranges']
    by = {x['id']: x for x in items}
    path = f'/products/paints/{B["key"]}/'
    rsecs = ''.join(
        f'<section class="group" id="r-{k}"><div class="wrap"><div class="group-h rv"><h2>{e(n)}</h2><p>{e(l)}</p></div>'
        f'<div class="grid sgrid">{"".join(paint_card(x) for x in items if x["range"] == k)}</div></div></section>' for k, n, l in ranges)
    tabs = ''.join(f'<a href="#r-{k}">{e(n)}</a>' for k, n, _ in ranges)
    wr = [(k, n) for k, n, _ in ranges if sum(1 for x in items if x['range'] == k and x.get('warranty')) >= 2]
    nwar = sum(1 for x in items if x.get('warranty'))
    first = 'exterior' if any(k == 'exterior' for k, _ in wr) else (wr[0][0] if wr else '')
    chart = ''
    if wr and nwar >= 4:
        btns = ''.join(f'<button class="opt" type="button" data-chart="{k}" aria-pressed="{"true" if k == first else "false"}">{e(n)}</button>' for k, n in wr)
        chart = f'''<section class="sec" id="warranty" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Warranty at a glance</span><h2>Protection, <span class="gold">measured in years</span></h2>
<p class="lede">Every bar is a promise from {e(B["brand"])}. Tap one to see the product.</p></div>
<div class="wchart"><div class="opts">{btns}</div><div class="bars" id="bars"></div>
<p class="wnote">Warranty periods as published by {e(B["brand"])}; terms and conditions apply.</p></div>
</div></section>
'''
    trio = ''.join(pimg(by[i], c, ' fetchpriority=high' if c == 't2' else '') for c, i in zip(('t1', 't2', 't3'), B['hero']))
    stats = ''.join(f'<div><b class="gold" data-count="{v}"{" data-from=1850" if v > 1800 else ""}{f" data-suffix={chr(34)}{s}{chr(34)}" if s else ""}>{v}{s}</b><span>{e(l)}</span></div>' for v, s, l in B['stats'])
    stats += f'<div><b class="gold" data-count="{len(items)}">{len(items)}</b><span>Products</span></div>' if not any(l == 'Products' for _, _, l in B['stats']) else ''
    marks = ''
    if D.get('heritage'):
        marks = (f'<section class="sec" style="padding-bottom:clamp(40px,6vw,70px)"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">A legacy in landmarks</span>'
                 f'<h2>Trusted on the <span class="gold">nation’s icons</span></h2><p class="lede">Shalimar has coloured some of India’s most famous structures. The same quality is now on our shelves in Ujjain.</p></div>'
                 f'<div class="landmarks rv">{"".join(f"<span>{e(h)}</span>" for h in D["heritage"])}</div></div></section>')
    data = dict(ranges=ranges, items=items, notes=D['notes'], skip=B.get('skip', []), valueRank=B.get('valueRank', 2), calcDefault=B['calc'])
    desc = (f'The {B["brand"]} collection at Manoj Hardware, Ujjain: ' + ', '.join(n.lower() for _, n, _ in ranges) +
            '. Find the right paint, compare products and work out how much you need.')
    ldj = ld({"@context": "https://schema.org", "@type": "ItemList", "name": f'{B["title"]} at Manoj Hardware',
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": x['name'], "brand": {"@type": "Brand", "name": B['brand']},
                                                                                  "image": SITE + x['image'], "description": x['tagline']}} for i, x in enumerate(items)]})
    t = head(f'{B["title"]} – {B["brand"]} | Manoj Hardware, Ujjain', desc, path,
             BRAND_CSS + crumbs_ld([('Home', '/'), ('Paints', '/products/paints/'), (B['brand'], path)]) + ldj, og_img=by[B['hero'][1]]['image'])
    t += '<body data-page="brand">\n' + header('paints')
    t += f'''<main>
<section class="sh-hero"><div class="wrap">
<div><div class="crumbs"><a href="/">Home</a><span>/</span><a href="/products/paints/">Paints</a><span>/</span>{e(B["short"])}</div>
<span class="eyebrow" style="margin-top:26px">Authorised stockist · Ujjain</span>
<h1><span class="gold">{e(B["title"])}</span><em>{e(B["em"])}</em></h1>
<p class="lede">{e(B["lede"])}</p>
<div class="row-btns"><a class="btn solid" href="#finder">Find my paint</a><a class="btn" href="#range">Explore the range</a></div></div>
<div class="trio">{trio}</div>
</div></section>
<div class="stats">{stats}</div>
{marks}
{finder_html(ranges, f"Tell us what you are painting and what matters most – we’ll pick the {e(B['brand'])} product we would recommend at the counter.")}
<div id="range"></div>
<nav class="tabs" aria-label="Ranges"><div class="wrap">{tabs}<span class="sep" aria-hidden="true"></span>{"".join(f'<a href="/products/paints/{o["key"]}/">{e(o["short"])}</a>' for o in PAINTS if o is not B)}</div></nav>
{rsecs}
{chart}
{calc_html(e(B["brand"]) + "’s")}
{shade_cta(e(B["brand"]))}<p class="wnote" style="max-width:52em;margin:40px auto 0">{e(D["notes"][B["brand"]])} {e(B["brand"])} is a trademark of its owner.</p>
</div></section>
</main>
{TRAY}{embed(data)}'''
    t += DIALOG + footer() + BRAND_JS + '</body>\n</html>\n'
    for w in re.findall(r'token|coupon|loyalty|\bpoints?\b', t, re.I):
        raise SystemExit(f'trade word "{w}" in {path}')
    write(path.strip('/') + '/index.html', t)


def paint_tiles(h='h3'):
    out = []
    for B in PAINTS:
        by = {x['id']: x for x in PD[B['key']]['items']}
        im = ''.join(pimg(by[i], extra=' loading="lazy"') for i in B['hero'])
        out.append(f'<a class="btile rv" href="/products/paints/{B["key"]}/"><div class="im">{im}</div><div class="bt"><span class="eyebrow">{len(by)} products</span>'
                   f'<{h}>{e(B["brand"])}</{h}><p>{e(B["tile"])}</p><span class="more">Explore {e(B["short"])} <i aria-hidden="true">→</i></span></div></a>')
    return '<div class="btiles">' + ''.join(out) + '</div>'


def page_paints():
    items, ranges = [], {}
    for B in PAINTS:
        for x in PD[B['key']]['items']:
            y = {k: v for k, v in x.items() if k != 'how'}
            items.append(y)
        for r in PD[B['key']]['ranges']:
            ranges.setdefault(r[0], r)
    ids = [x['id'] for x in items]
    assert len(ids) == len(set(ids)), 'duplicate paint ids'
    notes = {}
    for B in PAINTS:
        notes.update(PD[B['key']]['notes'])
    data = dict(multi=True, brands=[[B['brand'], B['short']] for B in PAINTS], ranges=list(ranges.values()), items=items, notes=notes,
                skip=sum((B.get('skip', []) for B in PAINTS), []), valueRank=2, calcDefault='royale-luxury-emulsion')
    path = '/products/paints/'
    t = head('The Paint Atelier – Asian Paints, Shalimar & British Paints | Manoj Hardware, Ujjain',
             'Paints at Manoj Hardware, Ujjain: Asian Paints, Shalimar Paints and British Paints. Find the right paint from each house, compare warranties and work out how much you need.',
             path, BRAND_CSS + crumbs_ld([('Home', '/'), ('Paints', path)]))
    t += '<body data-page="paints">\n' + header('paints')
    t += f'''<main>
<section class="phero has-bg">{ph_bg("bedroom-accent")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Paints</div>
<span class="eyebrow">Collection I</span><h1><span class="gold">The Paint Atelier</span></h1>
<p class="lede">Three great paint houses under one roof – Asian Paints, Shalimar and British Paints. Choose a house to explore its full range, or let us find the right paint from each.</p>
<div class="row-btns" style="justify-content:center;margin-top:30px"><a class="btn solid" href="#finder">Find my paint</a><a class="btn" href="#calculator">Paint calculator</a></div></div></section>
<section class="sec"><div class="wrap">{paint_tiles('h2')}</div></section>
{finder_html(list(ranges.values()), 'Tell us what you are painting and what matters most – we’ll show the product we would recommend from each paint house.')}
{calc_html("each brand’s")}
{shade_cta('any')}</div></section>
</main>
{TRAY}{embed(data)}'''
    t += DIALOG + footer() + BRAND_JS + '</body>\n</html>\n'
    write('products/paints/index.html', t)


# ------------------------------------------------------------------ trimmed range (Dec 2026)
# Products kept in the data but not shown: near-duplicates, trade/industrial items and weak photos.
# Delete an id here to bring that product back.
HIDE_ARY = {
    'ary-liva-overhead-shower', 'ary-curve-overhead-shower', 'ary-maze-bend-shower', 'ary-liva-bend-shower', 'ary-square-bend-shower',
    'ary-recto-overhead-shower', 'ary-star-overhead-shower', 'ary-square-melon-overhead-shower', 'ary-platina-overhead-shower',
    'ary-slim-overhead-shower', 'ary-zoom-overhead-shower', 'ary-ary-health-faucet', 'ary-jaquar-fcp-health-faucet', 'ary-jet-conti-health-faucet',
    'ary-classic-health-faucet', 'ary-sleek-health-faucet', 'ary-nozzle-health-faucet', 'ary-taper-health-faucet', 'ary-oscar-health-faucet',
    'ary-dolphin-health-faucet', 'ary-eco-square-health-faucet', 'ary-eco-health-faucet', 'ary-square-health-faucet', 'ary-roman-hand-shower',
    'ary-parko-hand-shower', 'ary-redlay-hand-shower', 'ary-tarim-cp-hand-shower', 'ary-plumber-hand-shower', 'ary-royal-hand-shower',
    'ary-arya-pillar-cock', 'ary-prime-ptmt-taps', 'ary-square-s-s-wall-flange', 'ary-jaquar-wall-flange', 'ary-apollo-jali', 'ary-double-hole-jali',
    'ary-fancy-jali', 'ary-classic-grating', 'ary-hinges-jali', 'ary-round-lock-jali', 'ary-square-lock-jali', 'ary-round-vertical-jali',
    'ary-matka-abs-bottle-trap', 'ary-royal-bottle-trap', 'ary-sunflower-abs-bottle-trap', 'ary-mini-solo-bottle-trap-ss-pipe',
    'ary-hindware-type-bottle-trap-brass-pipe', 'ary-bath-tub-over-flow-set', 'ary-connection-pipes', 'ary-coat-hooks',
    'ary-toilet-seat-cover-hinges', 'ary-chrome-bottle-trap', 'ary-teflon-tape', 'ary-plumber-telephonic-shower', 'ary-bath-spout-9802',
    'ary-bath-spout-9803', 'ary-bath-spout-9811', 'ary-arya-ptmt-taps', 'ary-royal-ptmt-taps', 'ary-round-cockroach-trap', 'ary-recto-cockroach-trap',
    'ary-parko-wall-flange', 'ary-soap-dishes',
}
HIDE_HW = {
    'b-red-cut-off-wheel', 'b-diamond-saw-blade-12-seg', 'b-diamond-blade-blue', 'b-turbo-diamond-blade', 'b-anchor-110-diamond-blade',
    'b-super-samrat-hacksaw-blade', 'b-buffing-wheel', 'b-fiber-disc', 'b-pvc-backing-disc', 'b-anchor-aluminium-oxide-roll',
    'b-silicon-carbide-paper', 'b-electro-coated-waterproof-paper', 'b-diamond-polishing-pads', 'b-stone-polishing-wheel', 'b-cumi-combination-stone',
    'b-crimped-cup-brush', 'b-trishul-bits', 'b-s4-sds-bits', 'b-core-drill-bit', 'b-hole-saw-6pc', 'b-chuck-key', 'b-magnetic-nut-setter',
    'b-magnetic-screw-bit-holder', 'b-wall-plug-35mm', 'b-ab-washer-l-nut-pana', 'b-angle-grinder-pana', 'b-pvc-disc-nut', 'b-paint-brush-444',
    'b-jyoti-brush', 'b-paint-brush-half-inch', 'b-yellow-line-roller', 'b-masking-tape', 'b-rubber-mallet', 'b-crv-pliers', 'b-clear-level-pipe',
    'b-rubber-gloves-laxmisafe', 'b-mini-gloves', 'b-fingertip-gloves', 'b-welding-holders', 'b-a2-ptfe-tape', 'b-centring-tape', 'b-binding-twines',
    'j-phawda', 'j-plaster-foam', 'j-funner-karni', 'j-paint-brush-std', 'j-cover-block', 'j-grease-turpentine', 'j-bhawarkadi', 'j-gi-patti-fan-box',
    'j-gate-patti', 'j-hacksaw', 'j-cutting-blades-wheels', 'j-flap-cup', 'j-pliers-cutters', 'j-hammers', 'j-measure-level', 'j-aluminium-rip',
    'j-welding-safety', 'j-rubber-gloves-std', 'j-needle-misc',
}
HIDE_K2 = {
    'k2-polycrete', 'k2-wm-proof', 'k2-elastomeric', 'k2-expel-swr', 'k2-uniprime', 'k2-conproof', 'k2-polyseal', 'k2-newfix', 'k2-ultrafix',
    'k2-tilefix', 'k2-whitefix', 'k2-jaylastic-t', 'k2-epoxyfil-2k', 'k2-glitter', 'k2-tileoadd', 'k2-chromeclean', 'k2-soft-clean', 'k2-primecrete',
    'k2-bitucoat', 'k2-metaprime', 'k2-japoxy-ec', 'k2-resibond-er', 'k2-resigrout', 'k2-grout-nsff',
}
HIDE = HIDE_ARY | HIDE_HW | HIDE_K2

# ------------------------------------------------------------------ bath & plumbing
BATH = [S for S in json.load(open(P('data/sanitary.json'))) if S['key'] != 'florex']   # Florex: text mention only (catalogue photos not clear enough)
for S in BATH:
    S['items'] = [x for x in S['items'] if x['id'] not in HIDE]
    for x in S['items']:
        x['page'] = '/products/sanitary/'
HW = json.load(open(P('data/hardware.json')))
HW['items'] = [x for x in HW['items'] if x['id'] not in HIDE]
for x in HW['items']:
    x['page'] = '/products/hardware/'
PID = json.load(open(P('data/pidilite.json')))
K2 = json.load(open(P('data/k2.json')))
K2['items'] = [x for x in K2['items'] if x['id'] not in HIDE]
for x in PID['items']:
    x['page'] = '/products/fix-waterproof/'
NOTE_PID = 'Product names, descriptions and pack photos are from Pidilite’s official website (pidilite.com). Uses are general guidance – ask us for the right product and pack size for your job.'
BATH_TILE = {'arygold': ['ary-curve-bend-shower', 'ary-royal-health-faucet', 'ary-square-vertical-jali'],
             'aexolla': ['aex-designer-wash-basin-with-pedestal', 'aex-ellen-range', 'aex-one-piece-closet'],
}


def tile_imgs(items, ids):
    by = {x['id']: x for x in items}
    xs = [by[i] for i in ids if i in by] or items[:3]
    return ''.join(f'<img src="{x["image"]}" alt="" width="{x["w"]}" height="{x["h"]}" loading="lazy">' for x in xs[:3])


def page_bath():
    items, ranges = [], []
    for S in BATH:
        items += S['items']; ranges += S['ranges']
    tiles = ''.join(f'<a class="btile rv" href="#{S["key"]}"><div class="im studio">{tile_imgs(S["items"], BATH_TILE[S["key"]])}</div><div class="bt"><span class="eyebrow">{len(S["items"])} product families</span>'
                    f'<h2>{e(S["brand"])}</h2><p>{e(S["lede"])}</p><span class="more">See {e(S["brand"])} <i aria-hidden="true">→</i></span></div></a>' for S in BATH)
    segs = ''
    for S in BATH:
        florex = S['key'] == 'florex'
        n = sum(x.get('types', 1) for x in S['items'])
        sub = ''.join(f'<a href="#{k}">{e(t)}</a>' for k, t, _ in S['ranges'])
        shelves = ''.join(f'<div class="shelf" id="{k}"><h3 class="sh">{e(t)}</h3><p class="sl">{e(l)}</p><div class="sgrid tight">'
                          f'{"".join(gcard(x, tag=False, brandtag=False) for x in S["items"] if x["range"] == k)}</div></div>' for k, t, l in S['ranges'])
        segs += (f'<section class="seg" id="{S["key"]}"><div class="wrap"><div class="seg-h rv"><div><span class="eyebrow">{"Pictures only · " if florex else ""}Bath &amp; Sanitary</span>'
                 f'<h2><span class="gold">{e(S["brand"])}</span></h2><p>{e(S["lede"])}</p></div><b class="n gold">{n}<small>items shown</small></b></div>'
                 f'<nav class="subtabs" aria-label="{e(S["brand"])} sections">{sub}</nav>{shelves}</div></section>')
    data = dict(ranges=ranges, items=items, notes={S['brand']: NOTE_BATH for S in BATH})
    path = '/products/sanitary/'
    t = head('The Bath Collection – Arygold & Aexolla, plus Florex | Manoj Hardware, Ujjain',
             'Bath fittings, sanitaryware and pipes at Manoj Hardware, Ujjain: Arygold showers, health faucets and jalis; Aexolla taps, basins and closets; we also deal in Florex. Tap any product to see where it is used.',
             path, BRAND_CSS + crumbs_ld([('Home', '/'), ('Bath & Sanitary', path)]))
    t += '<body data-page="bath">\n' + header('sanitary')
    t += f'''<main>
<section class="phero has-bg">{ph_bg("bathroom")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Bath &amp; Sanitary</div>
<span class="eyebrow">Collection II</span><h1><span class="gold">The Bath Collection</span></h1>
<p class="lede">Showers, taps, basins, closets and jalis from Arygold and Aexolla – and we also deal in Florex. Tap any picture to see every design, where it is used – and enquire in one tap.</p>
{howto('design')}</div></section>
<nav class="tabs" aria-label="Brands"><div class="wrap">{"".join(f'<a href="#{S["key"]}">{e(S["brand"])}</a>' for S in BATH)}<a href="#florex">Florex</a></div></nav>
<section class="sec"><div class="wrap"><div class="btiles">{tiles}</div></div></section>
{segs}
<section class="sec" id="florex" style="padding-top:0"><div class="wrap"><div class="flxband rv"><div><span class="eyebrow">We also deal with</span><h2><span class="gold">Florex</span></h2>
<p>One of the best companies in this industry – PTMT taps and showers, flushing cisterns, bathroom accessories, and CPVC, uPVC, SWR and agriculture pipes and fittings. Ask us for the Florex range and we’ll share the designs.</p></div>
<div class="row-btns"><a class="btn solid wa" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, please share the Florex range (taps, showers, pipes and fittings).')}" target="_blank" rel="noopener">{ICON_WA}Ask about Florex</a><a class="btn" href="/products/pipes/">Pipes &amp; Plumbing</a></div></div></div></section>
<section class="sec" style="text-align:center"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">Can’t see it?</span><h2>We stock <span class="gold">much more</span></h2>
<p class="lede">These are the designs we show online. Send us a photo of what you need – we’ll find the matching model, size and finish.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I am looking for a bath fitting. Please share details.')}" target="_blank" rel="noopener">{ICON_WA}Send a photo</a><a class="btn" href="tel:{TEL}">Call the shop</a></div>
<p class="wnote" style="max-width:52em;margin:40px auto 0">{e(NOTE_BATH)} Arygold, Aexolla and Florex are trademarks of their owners.</p></div></section>
</main>
{embed(data)}'''
    t += DIALOG + footer() + BRAND_JS + '</body>\n</html>\n'
    write('products/sanitary/index.html', t)


def page_hardware():
    items, ranges = HW['items'], HW['ranges']
    nb = sum(1 for x in items if x['brand'] == 'Builder')
    shelves = ''.join(f'<section class="group" id="{k}"><div class="wrap"><div class="group-h rv"><h2>{e(t)}</h2><p>{e(l)}</p></div><div class="sgrid tight">'
                      f'{"".join(gcard(x) for x in items if x["range"] == k)}</div></div></section>' for k, t, l in ranges)
    tabs = ''.join(f'<a href="#{k}">{e(t)}</a>' for k, t, _ in ranges)
    by = {x['id']: x for x in items}
    hero = ''.join(f'<img src="{by[i]["image"]}" alt="" width="{by[i]["w"]}" height="{by[i]["h"]}">' for i in ('b-flap-disc', 'b-magnetic-spirit-level', 'b-hole-saw-11pc') if i in by)
    data = dict(ranges=ranges, items=items, notes={'Builder': NOTE_HW, 'Hardware': NOTE_HW})
    path = '/products/hardware/'
    t = head('The Builder’s Edit – Tools & Hardware | Manoj Hardware, Ujjain',
             'Tools and hardware at Manoj Hardware, Ujjain: Builder cutting wheels, diamond blades, drill bits, brushes, rollers, gloves and testers, plus everyday hardware – hinges, bolts, tapes, ropes and pipes. See where each is used.',
             path, BRAND_CSS + crumbs_ld([('Home', '/'), ('Tools & Hardware', path)]))
    t += '<body data-page="hardware">\n' + header('hardware')
    t += f'''<main>
<section class="phero has-bg">{ph_bg("carpenter")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Tools &amp; Hardware</div>
<span class="eyebrow">Collection III</span><h1><span class="gold">The Builder’s Edit</span></h1>
<p class="lede">{nb} Builder 2026 tools and abrasives, plus the everyday hardware every home and site needs. Tap any product to see what it does and where it is used.</p>
{howto('tool')}</div></section>
<nav class="tabs" aria-label="Sections"><div class="wrap">{tabs}</div></nav>
<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="btiles" style="grid-template-columns:1fr"><a class="btile rv" href="#cutting"><div class="im" style="background:#001229">{hero}</div>
<div class="bt"><span class="eyebrow">New for 2026</span><h2>Builder <span class="gold">Abrasives &amp; Tools</span></h2><p>Cutting wheels, diamond blades, flap discs, hole saws, drill bits, brushes, rollers, levels and safety gear – chosen for professional results.</p><span class="more">See the range <i aria-hidden="true">→</i></span></div></a></div></div></section>
{shelves}
<section class="sec" style="text-align:center;background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">Not sure what you need?</span><h2>Tell us the <span class="gold">job</span></h2>
<p class="lede">Cutting tiles, fixing a gate, sealing a leak? Describe the job and we’ll suggest the right tool and size.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I need a tool for this job: ')}" target="_blank" rel="noopener">{ICON_WA}Ask on WhatsApp</a><a class="btn" href="/products/#help">Tell us your problem</a></div>
<p class="wnote" style="max-width:52em;margin:40px auto 0">{e(NOTE_HW)} Builder product pictures are from the Builder Catalogue 2026. Brand names belong to their owners.</p></div></section>
</main>
{embed(data)}'''
    t += DIALOG + footer() + BRAND_JS + '</body>\n</html>\n'
    write('products/hardware/index.html', t)


# ------------------------------------------------------------------ pipes & plumbing
def _ico(d):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="{d}"/></svg>'


JI = {'hot': _ico('M12 3c3 4 5 6.5 5 10a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5.3 1.6 1 2.5 2 3 0-3 0-5.5 1-8.5z'),
      'cold': _ico('M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z'),
      'drain': _ico('M4 4h6v7a4 4 0 0 0 4 4h6M14 19h6M10 4v0M17 12v6'),
      'bore': _ico('M12 3v18M9 6h6M9 10h6M9 14h6M9 18h6M5 21h14'),
      'farm': _ico('M12 21V11M12 11c0-4 3-6 7-6 0 4-3 6-7 6zM12 14c0-3-2.5-5-6-5 0 3 2.5 5 6 5zM4 21h16'),
      'tank': _ico('M6 7c0-2 12-2 12 0v12c0 2-12 2-12 0zM6 7c0 2 12 2 12 0M6 12c0 1.5 12 1.5 12 0'),
      'roof': _ico('M3 11l9-7 9 7M5 10v10h14V10M12 13c1.4 1.8 2 2.8 2 3.6a2 2 0 0 1-4 0c0-.8.6-1.8 2-3.6z'),
      'wall': _ico('M3 5h18v14H3zM3 10h18M3 15h18M9 5v5M15 10v5M9 15v4M14 15c.8 1 1.2 1.6 1.2 2.1a1.2 1.2 0 0 1-2.4 0c0-.5.4-1.1 1.2-2.1z'),
      'bath': _ico('M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4zM6 12V6a2 2 0 0 1 4 0M8 19l-1 2M16 19l1 2'),
      'leak': _ico('M3 9h8v6H3zM11 11h10M11 13h10M7 15v2M7 19.5c-.8-1-1.2-1.6-1.2-2.1'),
      'wood': _ico('M3 8l9-4 9 4-9 4zM3 8v8l9 4 9-4V8M12 12v8'),
      'tile': _ico('M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z'),
      'quick': _ico('M13 3L5 13h6l-1 8 8-10h-6z')}


PIPE_JOBS = [
    ('hot', 'Hot water', 'Geyser &amp; solar heater lines', 'For hot water, use <b>CPVC</b> (or <b>PPR</b>) pipes and fittings. They are made for hot and cold water, so many homes use CPVC for the whole house.',
     ['Join CPVC only with CPVC solvent cement – not uPVC cement.', 'Use brass-threaded adaptors where the pipe meets a geyser, tap or mixer.', 'Tell us how many bathrooms and the kitchen points – we will list the pipes and fittings.'],
     ['pp-hot', 'pp-join'], ['ast-cpvc-pro', 'fin-cpvc', 'ast-hytherm-ppr', 'fin-cpvc-cement']),
    ('cold', 'Cold water &amp; tank', 'Overhead tank to taps', 'For cold water from the tank to the taps, <b>lead-free uPVC</b> pipes are the usual choice. CPVC also works if you want one system for hot and cold.',
     ['Join uPVC with uPVC solvent cement.', 'Pipes running on a roof or outside should be the brand’s UV-protected range – ask us.', 'Fit a ball valve near the tank so you can shut off water for repairs.'],
     ['pp-cold', 'pp-join'], ['ast-aquarius', 'fin-astm', 'ast-ball-valve', 'fin-pvcu-cement']),
    ('drain', 'Drainage', 'Toilet, bath &amp; kitchen waste', 'For toilets, bathrooms, kitchen waste and rain-water, use <b>SWR</b> (soil, waste and rain-water) pipes with their bends, tees and traps.',
     ['Choose a low-noise range (like Astral Silencio) where drain pipes pass near bedrooms.', 'Drainage pipes are not for pressure water lines – keep the two separate.', 'Tell us the number of toilets and floors – we will suggest sizes and fittings.'],
     ['pp-drain'], ['ast-drainmaster', 'ast-drain-pro', 'ast-silencio', 'fin-swr']),
    ('bore', 'Borewell', 'Submersible pump &amp; casing', 'A borewell needs <b>casing pipes</b> to line the bore and <b>column pipes</b> to hang the submersible pump and bring water up.',
     ['Share the bore depth, pump make and pump size – column pipes are chosen to match.', 'Screen (slotted) casing lets water in while keeping soil out.', 'Ask us about the right column-pipe grade before buying.'],
     ['pp-bore'], ['ast-borewell', 'fin-column', 'ast-casewell', 'fin-casing']),
    ('farm', 'Farm &amp; garden', 'Irrigation &amp; field lines', 'For pump-to-field lines and irrigation, use <b>agriculture pressure pipes</b> with their fittings.',
     ['Tell us the pump size and the length of the line.', 'Ask us for garden pipes too.'],
     ['pp-agri'], ['ast-aquasafe', 'fin-agri']),
    ('tank', 'Water tank', 'Roof-top storage', 'For roof-top storage, choose a <b>multi-layer</b> water tank. Astral’s Cleo has 4 layers with an Anti-Viral Copper Shield, Vito has 3 layers and Sylo has 2.',
     ['Tell us how many people live in the house – we will suggest the right capacity.', 'Add a ball valve and a float valve for the inlet.'],
     ['pp-tank'], ['ast-cleo', 'ast-vito', 'ast-sylo']),
]

PIPES = json.load(open(P('data/pipes.json')))
for x in PIPES['items']:
    x['page'] = '/products/pipes/'


def pipe_items():
    xs = list(PIPES['items'])
    order = [r[0] for r in PIPES['ranges']]
    return sorted(xs, key=lambda x: (order.index(x['range']), {'Astral': 0, 'Finolex': 1}.get(x['brand'], 2)))


def jg_pick(x):
    return (f'<button class="jg-pick" type="button" data-open="{x["id"]}"><img{srcset(x["image"], x["w"])} alt="" width="58" height="58" loading="lazy">'
            f'<span>{e(x["name"])}<small>{e(x["brand"])} · tap for details</small></span></button>')


def page_pipes():
    items = pipe_items(); by = {x['id']: x for x in items}
    ranges = PIPES['ranges']
    tabs = ''.join(f'<a href="#{k}">{e(t)}</a>' for k, t, _ in ranges)
    shelves = ''.join(f'<section class="group" id="{k}"><div class="wrap"><div class="group-h rv"><h2>{e(t)}</h2><p>{e(l)}</p></div><div class="sgrid tight">'
                      f'{"".join(gcard(x) for x in items if x["range"] == k)}</div></div></section>' for k, t, l in ranges)
    jt = ''.join(f'<button class="jg-t" type="button" role="tab" data-j="{k}" aria-selected="false">{JI[k]}{t}<small>{s}</small></button>' for k, t, s, *_ in PIPE_JOBS)
    jp = ''
    for k, t, s, use, tips, rs, picks in PIPE_JOBS:
        see = ''.join(f'<a class="btn" href="#{r}">See {e(dict((a, b) for a, b, _ in ranges)[r].lower())}</a>' for r in rs)
        jp += (f'<div class="jg-p" data-j="{k}" role="tabpanel"><span class="eyebrow">{s}</span><h3>{t}</h3><p class="use">{use}</p>'
               f'<div class="jg-picks">{"".join(jg_pick(by[i]) for i in picks if i in by)}</div>'
               f'<ul class="tips">{"".join(f"<li>{e(x)}</li>" for x in tips)}</ul>'
               f'<div class="row-btns"><button class="btn solid" type="button" data-ask="{re.sub("<.*?>|&amp;", "", t).replace("  ", " ")}">Ask for this</button>{see}</div></div>')
    jobs = ''.join(f'<option>{re.sub("&amp;", "&", t)}</option>' for k, t, *_ in PIPE_JOBS) + '<option>Other / not sure</option>'
    sizes = ''.join(f'<button class="opt" type="button" aria-pressed="false">{s}</button>' for s in ['½"', '¾"', '1"', '1¼"', '1½"', '2"', '2½"', '3"', '4"', '6"', 'Not sure – advise me'])
    fits = ''.join(f'<button class="opt" type="button" aria-pressed="false">{s}</button>' for s in ['Elbows', 'Tees', 'Sockets / couplers', 'Reducers', 'End caps', 'Threaded adaptors', 'Ball valves', 'Solvent cement', 'Clamps'])
    brands = ''.join(f'<button class="opt" type="button" aria-pressed="{str(b == "Any").lower()}">{b}</button>' for b in ['Any', 'Astral', 'Finolex', 'Florex', 'Infra.Market'])
    dl = ''.join(f'<button class="opt" type="button" aria-pressed="false">{b}</button>' for b in ['I will pick up', 'Deliver to my site'])
    data = dict(ranges=ranges, items=items, notes={'Astral': PIPES['notes']['Astral'], 'Finolex': PIPES['notes']['Finolex']})
    path = '/products/pipes/'
    t = head('Pipes & Plumbing – Astral, Finolex, Florex | Manoj Hardware, Ujjain',
             'Pipes and plumbing at Manoj Hardware, Ujjain: Astral and Finolex CPVC, uPVC, SWR drainage, borewell column and casing pipes, water tanks, valves and solvent cement, plus Florex and Infra.Market. Find the right pipe for hot water, cold water, drainage or borewell.',
             path, BRAND_CSS + crumbs_ld([('Home', '/'), ('Pipes & Plumbing', path)]), og_img=by['ast-cpvc-pro']['image'])
    t += '<body data-page="pipes">\n' + header('pipes')
    t += f'''<main>
<section class="phero has-bg">{ph_bg("pipes")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Pipes &amp; Plumbing</div>
<span class="eyebrow">Astral · Finolex · Florex · Infra.Market</span><h1><span class="gold">Pipes &amp; Plumbing</span></h1>
<p class="lede">CPVC and uPVC water lines, SWR drainage, borewell column and casing pipes, water tanks, valves and solvent cement – from the brands plumbers trust. Not sure which pipe? Start with the guide below.</p>
<div class="row-btns" style="margin-top:22px;justify-content:center"><a class="btn solid" href="#guide">Which pipe do I need?</a><a class="btn" href="#enquiry">Send a pipe list</a></div></div></section>
<nav class="tabs" aria-label="Sections"><div class="wrap"><a href="#guide">Pipe guide</a>{tabs}<a href="#enquiry">Enquiry</a></div></nav>
<section class="sec" id="guide"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Pipe guide</span><h2>Which pipe <span class="gold">do I need?</span></h2>
<p class="lede">Pick the job. We’ll show the right type of pipe, the products to look at and what to tell us so you get the right sizes.</p></div>
<div class="jg" data-jg><div class="jg-tabs" role="tablist" aria-label="Pipe jobs">{jt}</div>{jp}</div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="brandrow">
<div class="bc rv"><b>Astral</b><p>CPVC Pro, Aquarius, Drainmaster, Silencio, bore-well pipes and Cleo, Vito &amp; Sylo tanks.</p><a href="#pp-hot">See Astral pipes →</a></div>
<div class="bc rv"><b>Finolex</b><p>CPVC, ASTM, SWR, column and casing pipes, agriculture pipes and solvent cements.</p><a href="#pp-bore">See Finolex pipes →</a></div>
<div class="bc rv"><b>Florex</b><p>We also deal with Florex – one of the best companies in this industry – for CPVC, uPVC, SWR and agriculture pipes and fittings.</p><a href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, please share details of Florex pipes and fittings.')}" target="_blank" rel="noopener">Ask about Florex →</a></div>
<div class="bc rv"><b>Infra.Market</b><p>We also stock Infra.Market pipes and fittings. Ask us for the range and sizes.</p><a href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, please share details of Infra.Market pipes and fittings.')}" target="_blank" rel="noopener">Ask on WhatsApp →</a></div>
</div></div></section>
{shelves}
<section class="sec" id="enquiry" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Enquiry helper</span><h2>Send us your <span class="gold">pipe list</span></h2>
<p class="lede">Tap what you need – sizes, quantity, fittings – and send it on WhatsApp. We’ll reply with what’s in stock and keep it ready.</p></div>
<form class="enq rv" data-enq data-title="pipe enquiry">
<div class="two"><label>What is it for?<select data-l="Job">{jobs}</select></label>
<div class="fl">Brand<div class="chips" data-l="Brand">{brands}</div></div></div>
<div class="fl">Pipe size (tap all you need)<div class="chips" data-l="Sizes" data-multi>{sizes}</div></div>
<div class="two"><label>How much?<input data-l="Quantity" placeholder="e.g. 10 lengths of 1&quot;, 40 ft of ¾&quot;"></label>
<div class="fl">Delivery<div class="chips" data-l="Delivery">{dl}</div></div></div>
<div class="fl">Fittings<div class="chips" data-l="Fittings" data-multi>{fits}</div></div>
<div class="two"><label>Anything else?<textarea data-l="Notes" placeholder="Number of bathrooms, bore depth, pump size…"></textarea></label>
<label>Your area / colony<input data-l="Area" placeholder="e.g. Freeganj, Ujjain"></label></div>
<div class="fl">Your message<p class="enq-pv" aria-live="polite"></p></div>
<div class="send"><button class="btn solid wa" type="submit">{ICON_WA}Send on WhatsApp</button><a class="btn" href="tel:{TEL}">Or call the shop</a></div>
</form>
<p class="wnote" style="max-width:52em;margin:40px auto 0;text-align:center">{e(PIPES["notes"]["Astral"])} {e(PIPES["notes"]["Finolex"])} The guide is general advice – your plumber and we will confirm sizes for your site. Astral, Finolex, Florex and Infra.Market are trademarks of their owners; Manoj Hardware is a retailer.</p>
</div></section>
</main>
{embed(data)}'''
    t += DIALOG + footer() + BRAND_JS + GUIDE_JS + '</body>\n</html>\n'
    write('products/pipes/index.html', t)


GUIDE_JS = '<script type="module" src="/assets/guide.js"></script>\n'


# ------------------------------------------------------------------ fix & waterproof (by job)
FIX = '/products/fix-waterproof/'
FIX_RANGES = [
    ['fw-roof', 'Stop roof & terrace leakage', 'Roof coatings from Shalimar, British Paints, Dr. Fixit and K2 – seal the terrace before the rains.'],
    ['fw-damp', 'Stop wall dampness & seepage', 'Damp-proof coats for inside walls, waterproof coatings for outside walls, and crack fillers – Zero Damp, Dr. Fixit and K2.'],
    ['fw-bath', 'Bathroom & tank waterproofing', 'Dr. Fixit and K2 coatings and admixtures for bathrooms, tanks and wet areas, plus M-Seal gap fillers.'],
    ['fw-leak', 'Fix pipe leaks', 'M-Seal putties, thread sealants, PTFE tape and solvent cements, plus K2 Insta Plug to stop running water.'],
    ['fw-wood', 'Wood & laminate gluing', 'Fevicol – the carpenter’s first choice for furniture, plywood, laminate, PVC and WPC.'],
    ['fw-tile', 'Tile & stone fixing', 'Tile adhesives, epoxy grout, stone fillers, tile tools and cleaners – from Roff, K2 and Araldite.'],
    ['fw-build', 'Concrete, plaster & repair', 'K2 wall putty, block-fixing adhesive and anti-crack fibre – for new walls, plaster and renovations.'],
    ['fw-quick', 'Instant repairs', 'Fevikwik and Araldite – the quick fix at home and the strong, clear bond.'],
    ['fw-craft', 'Home, school & craft', 'Fevicol MR, Fevistik and Fevicryl – for school projects, crafts and hobbies.'],
]
FIX_PAINT = [('shalimar', 'zero-damp-titan-x16', 'fw-roof'), ('shalimar', 'zero-damp', 'fw-roof'), ('shalimar', 'zero-damp-smart', 'fw-roof'),
             ('british-paints', 'terrace-master-pro', 'fw-roof'), ('british-paints', 'terrace-master', 'fw-roof'),
             ('shalimar', 'zero-damp-interior', 'fw-damp'), ('british-paints', 'damp-control', 'fw-damp'),
             ('shalimar', 'zero-damp-crack-fix', 'fw-damp'), ('british-paints', 'crax-fix-paste', 'fw-damp')]
PID_JOB = {'pid-drfixit-roofseal-classic': 'fw-roof', 'pid-drfixit-raincoat': 'fw-damp', 'pid-drfixit-raincoat-star': 'fw-damp',
           'pid-drfixit-lw-plus': 'fw-bath', 'pid-drfixit-urp': 'fw-bath', 'pid-drfixit-pidifin-2k': 'fw-bath', 'pid-drfixit-fastflex': 'fw-bath',
           'pid-drfixit-all-seal': 'fw-bath', 'pid-mseal-bathroom-kitchen': 'fw-bath', 'pid-mseal-sanitary': 'fw-bath', 'pid-araldite-klad-x': 'fw-tile'}
PID_RANGE_JOB = {'pid-wood': 'fw-wood', 'pid-instant': 'fw-quick', 'pid-plumb': 'fw-leak', 'pid-water': 'fw-bath', 'pid-tile': 'fw-tile', 'pid-craft': 'fw-craft'}
NOTE_FIX = K2['note'] + ' ' + 'Pidilite product names, descriptions and pack photos are from pidilite.com; Shalimar and British Paints details are from their official websites. Coverage figures are as published by each brand. Uses are general guidance – ask us for the right product and pack size for your job.'

# (key, title, sub, use, tips, picks[(id, 'small'|'big'|'small big')])
FIX_JOBS = [
    ('roof', 'Roof &amp; terrace leakage', 'Terrace leaking in the rains', 'Clean the terrace, fill the cracks, then apply a <b>roof waterproofing coating</b> over the whole surface. For a single crack, a crack filler is enough until you can coat the roof.',
     ['Do it in dry weather, before the monsoon.', 'Fill cracks first – the coating goes on top.', 'Use the calculator below to work out how much you need.'],
     [('zero-damp-titan-x16', 'big'), ('terrace-master-pro', 'big'), ('pid-drfixit-roofseal-classic', 'big'), ('zero-damp', 'big'), ('terrace-master', 'big'),
      ('zero-damp-smart', 'big'), ('k2-smartcoat', 'big'), ('k2-sealcoat', 'big'), ('k2-heat-guard', 'big'), ('zero-damp-crack-fix', 'small'), ('k2-bituseal', 'small'), ('crax-fix-paste', 'small'), ('pid-drfixit-urp', 'small')]),
    ('wall', 'Wall dampness &amp; seepage', 'Patches, peeling paint, salt marks', 'First stop the water at its source – a leaking pipe, roof or outside wall. Then use a <b>damp-proof coat</b> on inside walls, or a <b>waterproof coating</b> on outside walls.',
     ['Scrape off loose paint and salt before you start.', 'Cracks in outside walls let rain in – fill them first.', 'Send us a photo of the wall – we will tell you the cause and the fix.'],
     [('zero-damp-interior', 'big'), ('damp-control', 'big'), ('pid-drfixit-raincoat', 'big'), ('pid-drfixit-raincoat-star', 'big'), ('k2-dampcoat', 'big'), ('k2-hydroseal', 'big'),
      ('zero-damp-crack-fix', 'small'), ('crax-fix-paste', 'small'), ('k2-krack-seal', 'small')]),
    ('bath', 'Bathroom &amp; tank waterproofing', 'Leaks to the room below', 'For a bathroom, terrace tank or sunken area, use a <b>waterproof coating</b> before tiling. Small gaps around basins and sinks need a <b>sanitary sealant</b>.',
     ['Waterproof the floor and the lower part of the walls before tiling.', 'Seal gaps around the closet, basin and sink to stop seepage.', 'Fill tile joints with epoxy grout to keep water out.'],
     [('pid-drfixit-pidifin-2k', 'big'), ('pid-drfixit-fastflex', 'big'), ('pid-drfixit-lw-plus', 'big'), ('pid-drfixit-all-seal', 'big'), ('k2-brushgard', 'big'), ('k2-flexigard', 'big'), ('k2-bond-sbr', 'small big'),
      ('pid-mseal-sanitary', 'small'), ('pid-mseal-bathroom-kitchen', 'small'), ('pid-roff-starlike', 'small big')]),
    ('leak', 'Pipe leaks', 'Dripping joints, cracked pipe', 'Seal a leaking joint or hole with <b>M-Seal epoxy putty</b>. For threaded joints, use <b>PTFE tape</b> or a liquid thread sealant. When you replace a section, use the right <b>solvent cement</b> for the pipe.',
     ['Turn off the water and dry the area before applying putty.', 'CPVC, uPVC and PVC each need their own solvent cement.', 'A burst or cracked pipe is best replaced – see Pipes &amp; Plumbing.'],
     [('k2-insta-plug', 'small'), ('pid-mseal-phataphat', 'small'), ('pid-mseal-super', 'small'), ('pid-mseal-ptfe-tape', 'small'), ('pid-mseal-plumber', 'small'), ('k2-polyseal', 'small'),
      ('pid-mseal-pvseal-cpvc', 'big'), ('pid-mseal-pvseal-upvc', 'big'), ('pid-mseal-pvseal-pvc', 'big')]),
    ('wood', 'Wood &amp; laminate gluing', 'Furniture, plywood, laminate', 'For furniture and plywood, use <b>Fevicol SH</b>. For laminate, kitchens and wet areas, choose a <b>waterproof</b> Fevicol.',
     ['Kitchens and bathrooms need a waterproof adhesive.', 'Large laminate sheets need an anti-bubble adhesive.', 'Tell us the job – your carpenter and we will pick the right one.'],
     [('pid-fevicol-sh', 'small big'), ('pid-fevicol-marine', 'small big'), ('pid-fevicol-hi-per-star', 'big'), ('pid-fevicol-hi-per', 'big'),
      ('pid-fevicol-heat-x', 'big'), ('pid-fevicol-speedx', 'small')]),
    ('tile', 'Tile &amp; stone fixing', 'New tiles, loose tiles, stone', 'Fix tiles with a <b>tile adhesive</b> instead of cement for a stronger bond. Use <b>epoxy grout</b> for clean, stain-free joints, and a marble filler for stone.',
     ['New tiles over old? Use a tile-on-tile adhesive.', 'Outside walls and balconies need an exterior-grade adhesive.', 'Clean cement stains off new tiles with a tile cleaner.'],
     [('pid-roff-nsa', 'big'), ('pid-roff-vitrofix', 'big'), ('pid-roff-extrofix', 'big'), ('pid-roff-nca', 'big'), ('k2-unifix', 'big'), ('k2-superfix', 'big'), ('pid-araldite-klad-x', 'big'),
      ('pid-roff-starlike', 'small big'), ('pid-roff-tenax-mastic', 'small'), ('pid-roff-cera-clean', 'small'), ('k2-epoxyfil-tjf', 'small big'), ('k2-jaymastic', 'small'), ('k2-tile-tools', 'small big')]),
    ('quick', 'Instant repairs', 'Broken handle, toy, ornament', 'For a quick fix, use <b>Fevikwik</b>. For a strong, lasting bond on metal, glass or stone, use <b>Araldite</b> epoxy.',
     ['Clean and dry both surfaces first.', 'Clear Araldite is best where the joint should not show.'],
     [('pid-fevikwik-gel', 'small'), ('pid-fevikwik-advanced', 'small'), ('pid-fevikwik-precision-pro', 'small'), ('pid-araldite-standard', 'small big'),
      ('pid-araldite-klear-5', 'small'), ('pid-araldite-klear-20', 'big'), ('pid-mseal-ezyseal', 'big')]),
]


def fix_items():
    xs = []
    for x in PID['items']:
        xs.append(dict(x, range=PID_JOB.get(x['id'], PID_RANGE_JOB[x['range']]), page=FIX))
    for b, i, r in FIX_PAINT:
        y = {z['id']: z for z in PD[b]['items']}.get(i)
        if y:
            xs.append(dict(y, range=r, page=FIX))
    xs += [dict(x, page=FIX) for x in K2['items']]
    order = [r[0] for r in FIX_RANGES]
    return sorted(xs, key=lambda x: order.index(x['range']))


def page_fix():
    items = fix_items(); by = {x['id']: x for x in items}
    ranges = FIX_RANGES
    tabs = ''.join(f'<a href="#{k}">{e(t)}</a>' for k, t, _ in ranges)

    def card(x):
        return paint_card(x) if x.get('cov') or x.get('warranty') or x.get('tierName') else gcard(x).replace(
            '<div class="ft"><span></span>', f'<div class="ft"><button class="cmp" type="button" data-cmp="{x["id"]}" aria-pressed="false"><i></i>Compare</button>')
    shelves = ''.join(f'<section class="group" id="{k}"><div class="wrap"><div class="group-h rv"><h2>{e(t)}</h2><p>{e(l)}</p></div><div class="sgrid tight">'
                      f'{"".join(card(x) for x in items if x["range"] == k)}</div></div></section>' for k, t, l in ranges)
    jt = ''.join(f'<button class="jg-t" type="button" role="tab" data-j="{k}" aria-selected="false">{JI[k]}{t}<small>{s}</small></button>' for k, t, s, *_ in FIX_JOBS)
    jp = ''
    for k, t, s, use, tips, picks in FIX_JOBS:
        pk = ''.join(jg_pick(by[i]).replace('<button class="jg-pick"', f'<button class="jg-pick" data-s="{sc}"', 1) for i, sc in picks if i in by)
        jp += (f'<div class="jg-p" data-j="{k}" role="tabpanel"><span class="eyebrow">{s}</span><h3>{t}</h3><p class="use">{use}</p>'
               f'<div class="jg-q"><span>2 · How big is the job?</span><button class="opt jg-s" type="button" data-s="small" aria-pressed="false">A crack, joint or patch</button>'
               f'<button class="opt jg-s" type="button" data-s="big" aria-pressed="false">A whole roof, wall or room</button></div>'
               f'<div class="jg-picks">{pk}</div><ul class="tips">{"".join(f"<li>{x}</li>" for x in tips)}</ul>'
               f'<div class="row-btns"><button class="btn solid" type="button" data-ask="{re.sub("&amp;", "&", t)}">Ask about this job</button></div></div>')
    jobs = ''.join(f'<option>{re.sub("&amp;", "&", t)}</option>' for k, t, *_ in FIX_JOBS) + '<option>Something else</option>'
    where = ''.join(f'<button class="opt" type="button" aria-pressed="false">{b}</button>' for b in ['Roof / terrace', 'Inside wall', 'Outside wall', 'Bathroom', 'Kitchen', 'Water tank', 'Furniture', 'Floor'])
    size = ''.join(f'<button class="opt" type="button" aria-pressed="false">{b}</button>' for b in ['Small patch', 'One room / wall', 'Whole roof', 'Whole house'])
    data = dict(ranges=ranges, items=items, cmpAll=True, cmpTitle='Compare products',
                notes={b: NOTE_FIX for b in {x['brand'] for x in items}})
    t = head('Fix & Waterproof – Dr. Fixit, K2, M-Seal, Fevicol, Roff, Zero Damp | Manoj Hardware, Ujjain',
             'Stop roof leakage and wall dampness, waterproof bathrooms and tanks, fix pipe leaks, glue wood and fix tiles. Dr. Fixit, K2, M-Seal, Fevicol, Roff, Araldite, Shalimar Zero Damp and British Paints Terrace Master at Manoj Hardware, Ujjain.',
             FIX, BRAND_CSS + crumbs_ld([('Home', '/'), ('Fix & Waterproof', FIX)]), og_img=by['pid-drfixit-lw-plus']['image'])
    t += '<body data-page="fix">\n' + header('fix')
    t += f"""<main>
<section class="phero has-bg">{ph_bg("repair")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Fix &amp; Waterproof</div>
<span class="eyebrow">Dr. Fixit · K2 · M-Seal · Fevicol · Roff · Araldite · Zero Damp</span><h1><span class="gold">Fix &amp; Waterproof</span></h1>
<p class="lede">Leaking roof? Damp wall? Dripping pipe? Loose tile? Tell us the job and we’ll show you exactly what fixes it – from the brands every mistri trusts.</p>
<div class="row-btns" style="margin-top:22px;justify-content:center"><a class="btn solid" href="#jobs">What’s the job?</a><a class="btn" href="#fix-calc">How much do I need?</a></div></div></section>
<nav class="tabs" aria-label="Sections"><div class="wrap"><a href="#jobs">Job finder</a>{tabs}<a href="#fix-calc">Calculator</a><a href="#enquiry">Ask us</a></div></nav>
<section class="sec" id="jobs"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Job finder</span><h2>What’s <span class="gold">the job?</span></h2>
<p class="lede">1 · Pick the problem. 2 · Tell us how big it is. We’ll show the products that fix it – tap any one for details or to compare.</p></div>
<div class="jg" data-jg><div class="jg-tabs" role="tablist" aria-label="Jobs">{jt}</div>{jp}</div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="brandrow">
<div class="bc rv"><b>Dr. Fixit</b><p>Roof, wall, bathroom and tank waterproofing.</p><a href="#fw-bath">See Dr. Fixit →</a></div>
<div class="bc rv"><b>Shalimar Zero Damp</b><p>Roof and wall waterproofing, damp-proof coats and crack fillers.</p><a href="#fw-roof">See Zero Damp →</a></div>
<div class="bc rv"><b>M-Seal</b><p>Epoxy putty, PTFE tape, sealants and solvent cements.</p><a href="#fw-leak">See M-Seal →</a></div>
<div class="bc rv"><b>Fevicol · Roff · Araldite</b><p>Wood and laminate adhesives, tile adhesives and grout, epoxy.</p><a href="#fw-wood">See adhesives →</a></div>
<div class="bc rv"><b>K2</b><p>Terrace coatings, tank waterproofing, tile adhesives, epoxy grout and repair products.</p><a href="#fw-tile">See K2 →</a></div>
</div>
<div class="soon rv"><span class="soon-tag">Coming soon</span><div><span class="eyebrow">New at Manoj Hardware</span><h3>MR. SEALER</h3>
<p>One of the best waterproofing and multipurpose waterproofing compounds – it helps improve your colour’s binding and shine, and much more. Arriving at our counter soon.</p></div>
<a class="btn solid" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, please tell me when MR. SEALER is available.')}" target="_blank" rel="noopener">Tell me when it arrives</a></div>
</div></section>
{shelves}
<div id="fix-calc" style="scroll-margin-top:80px"></div>
{calc_html("each brand’s").replace('Paint calculator', 'Coverage calculator').replace('How much will <span class="gold">you need?</span>', 'How much <span class="gold">waterproofing?</span>').replace('Enter your room size', 'Enter your roof or room size')}
<section class="sec" id="enquiry" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Not sure?</span><h2>Tell us <span class="gold">the problem</span></h2>
<p class="lede">Answer a few taps and send it on WhatsApp – add a photo in the chat and we’ll suggest the right fix and quantity.</p></div>
<form class="enq rv" data-enq data-title="I need help with a repair">
<div class="two"><label>What’s the job?<select data-l="Job">{jobs}</select></label>
<div class="fl">How big?<div class="chips" data-l="Size">{size}</div></div></div>
<div class="fl">Where is it?<div class="chips" data-l="Where" data-multi>{where}</div></div>
<div class="two"><label>Describe it<textarea data-l="Details" placeholder="e.g. roof leaks near the water tank in heavy rain"></textarea></label>
<label>Area (if you know)<input data-l="Area" placeholder="e.g. 600 sq ft terrace"></label></div>
<div class="fl">Your message<p class="enq-pv" aria-live="polite"></p></div>
<div class="send"><button class="btn solid wa" type="submit">{ICON_WA}Send on WhatsApp</button><a class="btn" href="tel:{TEL}">Or call the shop</a></div>
</form>
<p class="wnote" style="max-width:52em;margin:40px auto 0;text-align:center">{e(NOTE_FIX)} Brand names are trademarks of their owners; Manoj Hardware is a retailer.</p></div></section>
</main>
{TRAY}{embed(data)}"""
    t += DIALOG + footer() + BRAND_JS + GUIDE_JS + '</body>\n</html>\n'
    write('products/fix-waterproof/index.html', t)
    page_redirect('products/pidilite/index.html', FIX)


# ------------------------------------------------------------------ services, visit us, ideas & guides
HOURS = 'Open every day · 9 AM – 9 PM'
SERVICES = [
    ('drop', 'Shades tinted while you wait', 'Pick any shade – our Shalimar tinting machine mixes it in the shop in minutes.'),
    ('truck', 'Home &amp; site delivery', 'Paint, pipes and bulky orders delivered to your home or site in Ujjain.'),
    ('people', 'Painter &amp; plumber referral', 'Need someone for the job? We can put you in touch with painters and plumbers we know.'),
    ('box', 'Bulk &amp; project orders', 'Building or renovating? Send your list – we’ll keep the full order ready.'),
]
SV_ICON = {'drop': _ico('M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z'),
           'truck': _ico('M3 6h11v10H3zM14 9h4l3 3v4h-7M7 19a2 2 0 1 0 0-.01M17 19a2 2 0 1 0 0-.01'),
           'people': _ico('M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M16 4.5a3.5 3.5 0 0 1 0 6.5M18 14c2 .6 3 2.8 3 6'),
           'box': _ico('M3 8l9-4 9 4v9l-9 4-9-4zM3 8l9 4 9-4M12 12v9')}


def services_band(h='h2'):
    cards = ''.join(f'<div class="svc rv">{SV_ICON[k]}<h3>{t}</h3><p>{d}</p></div>' for k, t, d in SERVICES)
    return (f'<section class="sec svcs"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">How we help</span><{h}>More than a <span class="gold">shop counter</span></{h}>'
            f'<p class="lede">{HOURS}. Ask on WhatsApp or drop in – here’s what we do for you.</p></div><div class="svcgrid">{cards}</div></div></section>')


OPEN_JS = '''<script>{const o=document.querySelectorAll('[data-open-now]');if(o.length){const d=new Date(new Date().toLocaleString('en-US',{timeZone:'Asia/Kolkata'})),h=d.getHours(),on=h>=9&&h<21;o.forEach(x=>{x.textContent=on?'Open now · closes 9 PM':'Closed now · opens 9 AM';x.classList.add(on?'on':'off')})}}</script>\n'''


def page_visit():
    path = '/visit/'
    t = head('Visit Us – Manoj Hardware, Desai Nagar, Ujjain · Open 9 AM – 9 PM',
             'Visit Manoj Hardware at 01 Desai Nagar, near Shreeji Hospital, opp. Bima Hospital, Ujjain. Open every day 9 AM – 9 PM. Shade tinting while you wait, home and site delivery, bulk orders.',
             path, ld(STORE) + crumbs_ld([('Home', '/'), ('Visit Us', path)]) + BRAND_CSS + HOME_CSS)
    t += '<body data-page="visit">\n' + header('visit')
    q = quote('Manoj Hardware, Desai Nagar, Ujjain')
    t += f'''<main>
<section class="phero has-bg">{ph_bg("exterior")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Visit Us</div>
<span class="eyebrow">Desai Nagar · Ujjain · Since 1997</span><h1><span class="gold">Visit the shop</span></h1>
<p class="lede">{HOURS}. Come in for honest advice, see the products in person and get your shade tinted while you wait.</p>
<p class="opennow" data-open-now>{HOURS}</p></div></section>
<section class="sec"><div class="wrap visitgrid">
<div class="vcard rv"><span class="eyebrow">Address</span><address>01, Desai Nagar,<br>Near Shreeji Hospital,<br>Opp. Bima Hospital,<br>Ujjain, Madhya Pradesh</address>
<div class="row-btns"><a class="btn solid" href="{MAPS}" target="_blank" rel="noopener">Get directions</a><a class="btn" href="tel:{TEL}">{ICON_TEL}Call</a></div>
<dl class="vlist"><dt>Hours</dt><dd>Monday to Sunday, 9 AM – 9 PM</dd><dt>Phone &amp; WhatsApp</dt><dd><a href="tel:{TEL}">+91 92294 35381</a></dd>
<dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd><dt>Instagram</dt><dd><a href="{INSTA}" target="_blank" rel="noopener">@manojhardware1997</a></dd></dl></div>
<div class="vmap rv"><iframe title="Map: Manoj Hardware, Desai Nagar, Ujjain" src="https://www.google.com/maps?q={q}&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>
{services_band()}
{reviews_band()}
{('<section class="sec" id="gallery" style="background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">Inside the shop</span><h2>See <span class="gold">the store</span></h2>' + '<p class="lede">Our counter, shelves and Shalimar tinting machine.</p></div><div class="gallery">' + shop_gallery() + '</div></div></section>') if shop_gallery() else ''}
<section class="sec" style="text-align:center"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">Before you come</span><h2>Send your <span class="gold">list first</span></h2>
<p class="lede">WhatsApp us what you need – we’ll check stock and keep it ready at the counter.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid wa" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, please keep these ready for me: ')}" target="_blank" rel="noopener">{ICON_WA}Send my list</a><a class="btn" href="/products/#help">Tell us your problem</a></div></div></section>
</main>
'''
    t += footer() + SCRIPT + OPEN_JS + '</body>\n</html>\n'
    write('visit/index.html', t)


GUIDES = [
    ('paint-qty', 'How much paint do I need?', 'living', 'Paints',
     'Buying the right quantity saves money and a second trip.',
     ['Measure each wall: length × height, in feet. Add the walls together (and the ceiling if you are painting it).',
      'Look up the coverage the brand publishes for your paint – we show it on every product.',
      'Divide the area by the coverage per litre, then multiply by the number of coats (usually two).',
      'Rough, porous or freshly plastered walls drink more paint – keep a little extra.'],
     [('/products/paints/#calculator', 'Use the paint calculator'), ('/colour/', 'Try colours first')]),
    ('in-out', 'Interior or exterior paint?', 'exterior', 'Paints',
     'They are made for different jobs – don’t swap them.',
     ['Interior emulsions are made to look good and be washable inside the home.',
      'Exterior emulsions are made to face sun, rain and dust – they resist fading, algae and dampness.',
      'For damp-prone outside walls, look for a waterproofing exterior or a damp-proof base coat.',
      'Use the paint finder: tell it where you are painting and what matters most.'],
     [('/products/paints/#finder', 'Open the paint finder')]),
    ('sheen', 'Matt, satin or gloss?', 'bedroom-sage', 'Paints',
     'The sheen changes how a colour looks and how easy the wall is to clean.',
     ['Matt hides small marks on the wall and looks soft – great for living rooms and bedrooms.',
      'Satin or soft sheen is easier to wipe – good for kids’ rooms, passages and kitchens.',
      'Gloss and enamel finishes are the toughest – for doors, grills, windows and metal.',
      'Ask us for a small tinted sample to see the colour on your wall.'],
     [('/products/paints/', 'See paints'), ('/colour/', 'Colour Studio')]),
    ('repaint', 'Repainting checklist', 'painter', 'Paints',
     'A good finish is mostly preparation.',
     ['Scrape off loose and peeling paint, then sand the wall smooth.',
      'Fix cracks and damp patches first – paint will not hide them for long.',
      'Fill dents with wall putty, then apply a primer so the paint grips evenly.',
      'Apply two coats of paint, letting the first dry as the brand advises.',
      'Cover floors and furniture, and keep rollers, brushes and tape ready – we stock them all.'],
     [('/products/hardware/', 'Brushes, rollers &amp; tools'), ('/products/paints/', 'Primers &amp; paints')]),
    ('damp', 'How to stop dampness on walls', 'bedroom-accent', 'Fix &amp; Waterproof',
     'Damp patches come back unless you stop the water first.',
     ['Find the source: a leaking pipe inside the wall, a leaking roof, cracks in the outside wall, or damp rising from the ground.',
      'Fix the source – repair the pipe, seal the roof or fill outside cracks.',
      'Let the wall dry, scrape off salt and loose paint.',
      'Apply a damp-proof coat on the inside wall before repainting, or a waterproof coating outside.'],
     [('/products/fix-waterproof/#jobs', 'Open the job finder'), ('/products/fix-waterproof/#enquiry', 'Send us a photo')]),
    ('terrace', 'Waterproof your terrace before the monsoon', 'repair', 'Fix &amp; Waterproof',
     'The best time to stop a roof leak is in dry weather.',
     ['Sweep and wash the terrace; remove moss and loose material.',
      'Fill cracks and gaps with a crack filler.',
      'Apply the roof waterproofing coating in the coats the brand recommends – cover parapets and corners too.',
      'Clear the rain-water outlets so water doesn’t stand on the roof.'],
     [('/products/fix-waterproof/#fw-roof', 'Roof coatings'), ('/products/fix-waterproof/#fix-calc', 'How much do I need?')]),
    ('pipes', 'Which pipe do I need?', 'pipes', 'Pipes &amp; Plumbing',
     'Hot water, cold water, drainage and borewells each need a different pipe.',
     ['Hot and cold water: CPVC (or PPR).', 'Cold water from the tank: lead-free uPVC.',
      'Toilets, bathrooms and kitchen waste: SWR drainage pipes.', 'Borewells: casing pipes for the bore and column pipes for the submersible pump.',
      'Always use the solvent cement made for your pipe.'],
     [('/products/pipes/#guide', 'Open the pipe guide'), ('/products/pipes/#enquiry', 'Send a pipe list')]),
    ('bathroom', 'Bathroom fitting checklist', 'bathroom', 'Bath &amp; Sanitary',
     'Plan everything before the tiles go on.',
     ['Concealed valves and diverters are fixed before tiling – choose them first.',
      'Wash basin, closet and health faucet, with angle valves and connection pipes.',
      'Shower and shower arm, mixer or taps.',
      'Waste couplings, bottle trap and floor drain or cockroach trap.',
      'Waterproof the floor before tiling, then add accessories – towel rods, soap dish, mirror shelf.'],
     [('/products/sanitary/', 'See bath fittings'), ('/products/fix-waterproof/#jobs', 'Bathroom waterproofing')]),
    ('kitchen', 'Kitchen refresh on a budget', 'kitchen', 'Ideas',
     'Small changes, big difference.',
     ['Repaint walls with a washable finish that wipes clean.',
      'Replace an old tap with a sink mixer or swan-neck tap.',
      'Re-grout tiles with epoxy grout for clean, stain-free joints.',
      'Seal the gap between platform and wall tiles with a kitchen sealant.'],
     [('/products/sanitary/', 'Kitchen taps'), ('/products/fix-waterproof/#fw-tile', 'Grout &amp; sealants')]),
]


GFILT = {'Paints': 'paint', 'Fix &amp; Waterproof': 'water', 'Pipes &amp; Plumbing': 'plumb', 'Bath &amp; Sanitary': 'bath', 'Ideas': 'bath'}
MYTHS = [('Painting over a damp wall will hide the damp.', 'myth', 'The patch comes back and the paint peels. Stop the water first, let the wall dry, then use a damp-proof coat.'),
         ('More coats always give a better finish.', 'myth', 'Two coats are usual. Follow the coats the brand recommends – very thick layers can crack or peel.'),
         ('Primer is an optional extra.', 'myth', 'Primer helps paint grip evenly and stops patchy colour – especially on new plaster and putty.'),
         ('Cement is as good as tile adhesive.', 'myth', 'Tile adhesive gives a stronger bond with a thin bed – important for large vitrified tiles and tile-on-tile work.'),
         ('All plastic pipes are the same.', 'myth', 'CPVC is made for hot water, uPVC for cold water and SWR pipes for drainage. Each needs its own solvent cement.'),
         ('Terrace waterproofing is best done before the rains.', 'fact', 'Coatings need a dry surface to bond. Plan it for May and early June, before the monsoon arrives.')]
SEASONS = [('Jan – Feb', 'Cool &amp; dry', 'Best weather for interior painting and woodwork – paint dries evenly and the smell clears fast.', '/products/paints/', 'Plan a repaint', [0, 1]),
           ('Mar – Apr', 'Before the heat', 'Paint outside walls and fill cracks before peak summer sun.', '/products/paints/#finder', 'Exterior paints', [2, 3]),
           ('May – Jun', 'Pre-monsoon', 'Waterproof the terrace, clear the rain-water outlets and seal cracks while it is dry.', '/products/fix-waterproof/#fw-roof', 'Roof coatings', [4, 5]),
           ('Jul – Sep', 'Monsoon', 'Watch for damp patches and leaks – note where water comes in, and fix pipe leaks now.', '#g-damp', 'Dampness guide', [6, 7, 8]),
           ('Oct – Nov', 'Festive season', 'Diwali repaint and home refresh. Pick shades early – we tint them while you wait.', '/colour/', 'Try colours', [9, 10]),
           ('Dec', 'Year-end upgrades', 'Weddings and guests – a good time for new bath fittings and a kitchen refresh.', '/products/sanitary/', 'Bath fittings', [11])]
QUIZ_ROOMS = ['Bedroom', 'Living room', 'Kids’ room', 'Kitchen', 'Bathroom', 'Outside wall']
QUIZ_WANT = ['A soft, elegant look', 'Easy to wipe clean', 'Hiding small wall marks']


def page_ideas():
    path = '/ideas/'
    def mins(x): return max(1, round(len(re.sub('<[^>]+>', '', ' '.join([x[4]] + x[5])).split()) / 160))
    chips = ''.join(f'<button class="opt" type="button" data-f="{k}" aria-pressed="{str(k == "all").lower()}">{l}</button>'
                    for k, l in [('all', 'Everything'), ('paint', 'Painting'), ('water', 'Leaks &amp; damp'), ('plumb', 'Plumbing'), ('bath', 'Bath &amp; kitchen')])
    cards = ''.join(f'<a class="ixc rv{" big" if n == 0 else ""}" href="#g-{k}" data-g="{k}" data-f="{GFILT[cat]}" data-cur="Read"><div class="ixi">{life(img, sizes="(max-width:700px) 92vw, " + ("760px" if n == 0 else "380px"))}'
                    f'<span class="ixb">{len(steps)} steps · {mins((k, t, img, cat, lede, steps))}-min read</span></div><div class="ixt"><span class="eyebrow">{cat}</span><h2>{t}</h2><p>{lede}</p>'
                    f'<span class="more">Open guide <i aria-hidden="true">→</i></span></div></a>' for n, (k, t, img, cat, lede, steps, links) in enumerate(GUIDES))
    lib = ''.join(f'<article id="g-{k}" data-g="{k}" data-cat="{cat}" data-img="{img}"><h2>{t}</h2><p>{lede}</p><ol>{"".join(f"<li>{x}</li>" for x in steps)}</ol>'
                  f'<p>{" · ".join(f"<a href={chr(34)}{u}{chr(34)}>{l}</a>" for u, l in links)}</p></article>' for k, t, img, cat, lede, steps, links in GUIDES)
    rooms = ''.join(f'<button class="opt" type="button" data-v="{r}">{r}</button>' for r in QUIZ_ROOMS)
    wants = ''.join(f'<button class="opt" type="button" data-v="{w}">{w}</button>' for w in QUIZ_WANT)
    myths = ''.join(f'<button class="myth rv" type="button" aria-pressed="false" data-cur="Flip"><span class="mf"><small>Myth or fact?</small><b>“{q}”</b><i>Tap to find out</i></span>'
                    f'<span class="mb {v}"><small>{v.title()}</small><b>{a}</b></span></button>' for q, v, a in MYTHS)
    seas = ''.join(f'<div class="sz" data-m="{",".join(map(str, ms))}"><span class="szm">{m}</span><h3>{t}</h3><p>{d}</p><a href="{u}">{l} →</a></div>' for m, t, d, u, l, ms in SEASONS)
    t = head('Ideas & Guides – painting, waterproofing, pipes & bathrooms | Manoj Hardware, Ujjain',
             'Simple guides from Manoj Hardware, Ujjain: how much paint you need, matt or gloss, stopping dampness, waterproofing a terrace, choosing pipes, a bathroom fitting checklist, a paint-finish quiz and a season planner.',
             path, crumbs_ld([('Home', '/'), ('Ideas & Guides', path)]) + BRAND_CSS)
    t += '<body data-page="ideas">\n' + header('ideas')
    t += f"""<main>
<section class="phero has-bg">{ph_bg("living")}<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Ideas &amp; Guides</div>
<span class="eyebrow">Plain advice from our counter</span><h1><span class="gold">Ideas &amp; Guides</span></h1>
<p class="lede">Painting a room, stopping a leak or planning a bathroom? Pick a guide, tick off the steps, take the quiz – and we’re a WhatsApp away if you get stuck.</p>
<div class="row-btns" style="margin-top:22px;justify-content:center"><a class="btn solid" href="#guides">Browse guides</a><a class="btn" href="#quiz">Take the finish quiz</a></div></div></section>
<nav class="tabs" aria-label="Sections"><div class="wrap"><a href="#guides">Guides</a><a href="#quiz">Finish quiz</a><a href="#myths">Myth or fact</a><a href="#seasons">Season planner</a><a href="#ask">Ask us</a></div></nav>
<section class="sec" id="guides"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Step-by-step</span><h2>What are you <span class="gold">planning?</span></h2><p class="lede">Open a guide to get a checklist you can tick off – it remembers your progress on this phone.</p></div>
<div class="ixf rv" role="group" aria-label="Filter guides">{chips}</div>
<div class="ixgrid">{cards}</div>
</div></section>
<section class="sec ixquiz" id="quiz"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">60-second quiz</span><h2>Find your <span class="gold">perfect finish</span></h2><p class="lede">Three taps and we’ll tell you which paint finish suits your wall.</p></div>
<div class="qz rv" data-quiz>
<div class="qz-bar" aria-hidden="true"><i></i></div>
<div class="qz-s" data-q="room"><span class="qz-n">1 / 3</span><h3>Which space are you painting?</h3><div class="qz-o">{rooms}</div></div>
<div class="qz-s" data-q="want" hidden><span class="qz-n">2 / 3</span><h3>What matters most?</h3><div class="qz-o">{wants}</div></div>
<div class="qz-s" data-q="new" hidden><span class="qz-n">3 / 3</span><h3>Is the wall freshly plastered or puttied?</h3><div class="qz-o"><button class="opt" type="button" data-v="yes">Yes, it’s new</button><button class="opt" type="button" data-v="no">No, it’s painted before</button></div></div>
<div class="qz-r" hidden aria-live="polite"></div>
</div></div></section>
<section class="sec" id="myths"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Before you buy</span><h2>Myth or <span class="gold">fact?</span></h2><p class="lede">Six things we hear at the counter every week. Tap a card to flip it.</p></div>
<div class="myths">{myths}</div></div></section>
<section class="sec ixseas" id="seasons"><div class="wrap">
<div class="sec-h rv"><span class="eyebrow">Ujjain season planner</span><h2>The right job, <span class="gold">at the right time</span></h2><p class="lede">Our weather decides when paint and waterproofing work best. This season is highlighted.</p></div>
<div class="szs rv" tabindex="0" aria-label="Season planner" data-cur="Drag">{seas}</div></div></section>
<section class="sec" id="ask" style="text-align:center;background:var(--bg2);border-top:1px solid var(--line)"><div class="wrap"><div class="sec-h rv"><span class="eyebrow">Still not sure?</span><h2>Ask <span class="gold">the counter</span></h2>
<p class="lede">Tell us what you’re working on – we’ve been helping Ujjain homes since 1997.</p></div>
<div class="row-btns rv" style="justify-content:center"><a class="btn solid wa" href="https://wa.me/{WA}?text={quote('Hi Manoj Hardware, I need some advice: ')}" target="_blank" rel="noopener">{ICON_WA}Ask on WhatsApp</a><a class="btn" href="/products/#help">Tell us your problem</a></div></div></section>
<div class="glib" hidden>{lib}</div>
<dialog class="gdlg" id="gdlg" aria-labelledby="gdlg-t"><div class="gd-in"><button class="gd-x" type="button" aria-label="Close">×</button>
<div class="gd-img"></div><div class="gd-b"><span class="eyebrow gd-cat"></span><h2 id="gdlg-t"></h2><p class="gd-lede"></p>
<div class="gd-pr"><div class="gd-bar"><i></i></div><span class="gd-cnt"></span></div><ol class="gd-steps"></ol><div class="gd-links row-btns"></div>
<div class="gd-f"><a class="btn solid wa gd-wa" target="_blank" rel="noopener">{ICON_WA}Send checklist on WhatsApp</a><span class="gd-nav"><button class="btn gd-prev" type="button">← Previous</button><button class="btn gd-next" type="button">Next guide →</button></span></div></div></div></dialog>
</main>
"""
    t += footer() + SCRIPT + '<script type="module" src="/assets/ideas.js"></script>\n</body>\n</html>\n'
    write('ideas/index.html', t)


# ------------------------------------------------------------------ collections hub, helper index, redirects
COLLS = [('/products/paints/', 'paints', 'Paints', 'Asian Paints, Shalimar and British Paints – find your paint in two taps.', 'bedroom-accent'),
         ('/products/sanitary/', 'sanitary', 'Bath &amp; Sanitary', 'Arygold, Aexolla and Florex – showers, taps, basins and closets.', 'bathroom-white'),
         ('/products/pipes/', 'pipes', 'Pipes &amp; Plumbing', 'Astral and Finolex – CPVC, uPVC, drainage, borewell pipes and tanks.', 'pipes'),
         ('/products/fix-waterproof/', 'fix', 'Fix &amp; Waterproof', 'Stop leaks and damp, fix tiles, glue wood – Dr. Fixit, K2, M-Seal, Fevicol, Zero Damp.', 'repair'),
         ('/products/hardware/', 'hardware', 'Tools &amp; Hardware', 'Builder 2026 tools and abrasives, plus everyday hardware.', 'carpenter'),
         ('/colour/', 'colour', 'Colour Studio', 'Try wall colours on a room or your own photo – then get it tinted in the shop.', 'living')]


def collection_tiles(h='h3'):
    pp = {x['id']: x for x in PIPES['items']}
    imgs = {'paints': ''.join(pimg({x['id']: x for x in PD[k]['items']}[i], extra=' loading="lazy"') for k, i in [('asian-paints', 'royale-glitz'), ('shalimar', 'hero-titan-x16'), ('british-paints', 'splendor-neo')]),
            'sanitary': tile_imgs(BATH[1]['items'], BATH_TILE['aexolla']),
            'pipes': tile_imgs(PIPES['items'], ['ast-cpvc-pro', 'fin-column', 'ast-cleo']),
            'fix': tile_imgs(PID['items'], ['pid-drfixit-lw-plus', 'pid-mseal-phataphat', 'pid-fevicol-sh']),
            'hardware': tile_imgs(HW['items'], ['b-flap-disc', 'b-hole-saw-11pc', 'b-magnetic-spirit-level']),
            'colour': ''}
    out = []
    for url, c, title, short, photo in COLLS:
        chips = f'<div class="chips3">{imgs[c]}</div>' if imgs[c] else ''
        out.append(f'<a class="btile life rv" href="{url}"><div class="im lifeim">{life(photo, sizes="(max-width:700px) 92vw, 420px")}{chips}</div>'
                   f'<div class="bt"><{h}>{title}</{h}><p>{short}</p><span class="more">Explore <i aria-hidden="true">→</i></span></div></a>')
    return '<div class="btiles six">' + ''.join(out) + '</div>'


def fav_card(x, url):
    return (f'<a class="sc rv" href="{url}#p={x["id"]}" style="--a:{x.get("accent", "#c9a45c")};text-decoration:none"><div class="stg {x.get("stage", "")}">'
            f'<img src="{x["image"]}" alt="" width="{x["w"]}" height="{x["h"]}" loading="lazy"></div><div class="bd"><span class="brandtag">{e(x.get("brandShort", x["brand"]))}</span>'
            f'<h3>{e(x["name"])}</h3><p class="tg">{e(x["tagline"])}</p></div></a>')


FAV = [('asian-paints', 'royale-glitz'), ('shalimar', 'hero-titan-x16'), ('british-paints', 'elevate-luxury-interior-emulsion'),
       ('bath', 'aex-designer-table-top-basin'), ('bath', 'ary-curve-bend-shower'), ('hw', 'b-supercut-diamond-blade'),
       ('pid', 'pid-fevicol-hi-per-star'), ('pid', 'pid-drfixit-raincoat'), ('pid', 'pid-roff-starlike')]


def page_hub():
    allb = {x['id']: x for S in BATH for x in S['items']}
    favs = ''
    for src, i in FAV:
        if src == 'bath':
            x = allb.get(i); u = '/products/sanitary/'
        elif src == 'pid':
            x = {y['id']: y for y in PID['items']}.get(i); u = '/products/fix-waterproof/'
        elif src == 'hw':
            x = {y['id']: y for y in HW['items']}.get(i); u = '/products/hardware/'
        else:
            x = {y['id']: y for y in PD[src]['items']}.get(i); u = f'/products/paints/{src}/'
        if x:
            favs += fav_card(x, u)
    t = head('The Collection – Paints, Bath, Pipes, Waterproofing & Tools | Manoj Hardware, Ujjain',
             'Explore the collection at Manoj Hardware, Ujjain: Asian Paints, Shalimar and British Paints; Arygold, Aexolla and Florex bath fittings; Builder tools and everyday hardware.',
             '/products/', crumbs_ld([('Home', '/'), ('Collections', '/products/')]) + BRAND_CSS)
    t += '<body data-page="hub">\n' + header('')
    t += ('<main><section class="phero has-bg">' + ph_bg('living') + '<div class="wrap"><div class="crumbs"><a href="/">Home</a><span>/</span>Collections</div>'
          '<span class="eyebrow">Curated in Ujjain</span><h1><span class="gold">The Collection</span></h1>'
          '<p class="lede">Paints, bath fittings, pipes, waterproofing and tools from the brands we trust – shown beautifully, explained simply.</p>' + BIGSEARCH + '</div></section>'
          f'<section class="sec"><div class="wrap">{collection_tiles("h2")}</div></section>'
          f'<section class="sec" style="padding-top:0"><div class="wrap"><div class="sec-h"><span class="eyebrow">Signature pieces</span><h2>Our <span class="gold">favourites</span></h2></div><div class="sgrid">{favs}</div></div></section>'
          + HELPER + '</main>\n')
    t += footer() + SCRIPT + '</body>\n</html>\n'
    write('products/index.html', t)


def small(src):
    sm = src[:-5] + '.sm.webp' if src.endswith('.webp') else ''
    return sm if sm and os.path.exists(P(sm.lstrip('/'))) else src


def helper_index():
    out = []
    def add(x, cat, url, sub):
        out.append(dict(id=x['id'], name=x['name'], brand=x.get('brand', ''), category=cat, sub=sub, image=small(x['image']), url=f'{url}#p={x["id"]}', tagline=x['tagline'],
                        description=' '.join([x['tagline']] + x.get('features', []) + x.get('best', []) + [g.get('label', '') for g in x.get('gallery', [])])))
    for B in PAINTS:
        R = dict((r[0], r[1]) for r in PD[B['key']]['ranges'])
        for x in PD[B['key']]['items']:
            add(x, 'Paints', f'/products/paints/{B["key"]}/', R[x['range']] + ' paint')
    for S in BATH:
        R = dict((r[0], r[1]) for r in S['ranges'])
        for x in S['items']:
            add(x, 'Bath & Sanitary', '/products/sanitary/', R[x['range']])
    R = dict((r[0], r[1]) for r in HW['ranges'])
    for x in HW['items']:
        add(x, 'Tools & Hardware', '/products/hardware/', R[x['range']])
    R = dict((r[0], r[1]) for r in PID['ranges'])
    for x in PID['items']:
        add(x, 'Fix & Waterproof', '/products/fix-waterproof/', R[x['range']])
    R = dict((r[0], r[1]) for r in FIX_RANGES)
    for x in K2['items']:
        add(x, 'Fix & Waterproof', '/products/fix-waterproof/', R[x['range']])
    R = dict((r[0], r[1]) for r in PIPES['ranges'])
    for x in PIPES['items']:
        add(x, 'Pipes & Plumbing', '/products/pipes/', R[x['range']] + ' pipe')
    json.dump(out, open(P('data/index.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return out


def share_pages(idx):
    """One tiny page per product at /p/<id>/ whose link preview carries the product photo, so a WhatsApp
    enquiry shows the shop exactly which product the customer means. Visitors are sent on to the product."""
    from PIL import Image
    if os.path.isdir(P('p')):
        shutil.rmtree(P('p'))
    os.makedirs(P('img/wa'), exist_ok=True)
    keep = set()
    for x in idx:
        i = x['id']; jpg = f'img/wa/{i}.jpg'; keep.add(f'{i}.jpg')
        src = P(x['image'].lstrip('/'))
        if not os.path.exists(P(jpg)) or os.path.getmtime(P(jpg)) < os.path.getmtime(src):
            im = Image.open(src).convert('RGBA'); im.thumbnail((400, 400), Image.LANCZOS)
            card = Image.new('RGBA', (800, 420), (250, 247, 242, 255))
            card.alpha_composite(im, ((800 - im.width) // 2, (420 - im.height) // 2))
            card.convert('RGB').save(P(jpg), quality=80, optimize=True)
        name = html.escape(x['name'] + (f" ({x['brand']})" if x.get('brand') and x['brand'] not in x['name'] and x['brand'] != 'Hardware' else ''))
        tag = html.escape(x.get('tagline', ''))
        to = html.escape(x['url'])
        write(f'p/{i}/index.html', f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | Manoj Hardware, Ujjain</title><meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{to.split('#')[0]}">
<meta name="description" content="{tag}"><meta property="og:type" content="product"><meta property="og:site_name" content="Manoj Hardware, Ujjain">
<meta property="og:title" content="{name}"><meta property="og:description" content="{tag}"><meta property="og:url" content="{SITE}/p/{i}/">
<meta property="og:image" content="{SITE}/{jpg}"><meta property="og:image:width" content="800"><meta property="og:image:height" content="420">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/mark.webp">
<style>body{{margin:0;font:18px/1.5 system-ui,sans-serif;background:#FAF7F2;color:#0B1F3A;text-align:center;padding:40px 20px}}img{{max-width:min(90vw,400px);height:auto}}a{{color:#8A6420}}</style>
<script>location.replace("{to}")</script></head>
<body><img src="/{jpg}" alt="{name}" width="800" height="420"><h1 style="font-size:22px">{name}</h1><p><a href="{to}">See this product at Manoj Hardware →</a></p></body></html>
""")
    for f in os.listdir(P('img/wa')):
        if f not in keep:
            os.remove(P('img/wa', f))


def old_redirects():
    """The previous version had one page per product (/products/<id>/) and /shalimar/ – send them to the new homes."""
    page_redirect('shalimar/index.html', '/products/paints/shalimar/')
    old = json.load(open(P('data/products.json'))) if os.path.exists(P('data/products.json')) else []
    for o in old:
        if o['categoryKey'] == 'paints':
            to = {'Asian Paints': '/products/paints/asian-paints/', 'Shalimar Paints': '/products/paints/shalimar/', 'British Paints': '/products/paints/british-paints/'}.get(o['brand'], '/products/paints/')
        elif o['categoryKey'] == 'sanitary':
            to = '/products/sanitary/' + ({'Arygold': '#arygold', 'Aexolla': '#aexolla', 'Florex': ''}.get(o['brand'], ''))
        else:
            to = '/products/hardware/'
        page_redirect(f'products/{o["id"]}/index.html', to)
    for c, tabs in {'paints': ['interior', 'exterior', 'dampproof', 'primers', 'enamels', 'specialty'],
                    'sanitary': ['cp', 'showers', 'sanitaryware', 'accessories', 'pipes', 'fittings', 'drainage'],
                    'hardware': ['tools', 'power', 'adhesives', 'chemicals', 'tiling', 'doorgate', 'fasteners', 'plastic', 'safety']}.items():
        for k in tabs:
            page_redirect(f'products/{c}/{k}/index.html', f'/products/{c}/')
    return len(old)


def page_colour():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'colour_app.html')).read()
    css, rest = src.split('<!--APP-->\n'); app, js = rest.split('<!--JS-->\n')
    app = app.replace('WHATSAPP_ICON', ICON_WA)
    t = head('Colour Studio – try wall colours | Manoj Hardware, Ujjain',
             'Try wall colours on a room or on a photo of your own home, then get the shade tinted on our Shalimar colour machine at Manoj Hardware, Ujjain.',
             '/colour/', ld(STORE) + crumbs_ld([('Home', '/'), ('Colour Studio', '/colour/')]) + css)
    t += '<body data-page="colour">\n' + header('colour') + app + footer() + SCRIPT + js + '</body>\n</html>\n'
    write('colour/index.html', t)


def main():
    pd = P('products')
    if os.path.isdir(pd):
        shutil.rmtree(pd)
    for B in PAINTS:
        page_paint_brand(B)
    page_paints(); page_bath(); page_hardware(); page_pipes(); page_fix(); page_visit(); page_ideas(); page_hub(); page_home(); page_404(); page_colour()
    n_old = old_redirects()
    idx = helper_index()
    share_pages(idx)
    urls = ['/', '/products/', '/products/paints/'] + [f'/products/paints/{B["key"]}/' for B in PAINTS] + ['/products/sanitary/', '/products/hardware/', '/products/fix-waterproof/', '/products/pipes/', '/colour/', '/ideas/', '/visit/']
    open(P('sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(P('robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('products shown:', len(idx), '· old product URLs redirected:', n_old, '· sitemap urls:', len(urls))


if __name__ == '__main__':
    main()
