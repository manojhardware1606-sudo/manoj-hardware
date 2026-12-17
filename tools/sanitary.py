#!/usr/bin/env python3
"""Bath & Plumbing segments: Arygold (only the codes on the selected price-list pages the shop sent),
Aexolla (bath catalogue) and Florex (pipes, PTMT taps and accessories – pictures only).

Product names, descriptions and uses come from data/sources/full_catalogue.json (built in round 1 from the
brand catalogues); photos from data/sources/img_archive. Neither is committed (the repo is public).
No price, MRP or rate is ever read from the lists – only item codes and names.
Run: python3 tools/sanitary.py   -> img/bath/*.webp + data/sanitary.json
"""
import collections, json, os, re, sys
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit.studio import studio   # AI upscale + clean cut-out + studio backdrop (see tools/imgkit)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
ARCH = P('data/sources/img_archive')
ARY_TXT = '/tmp/claude-0/s/462048153096/scratchpad/r3/arygold.txt'   # text of the selected Arygold pages
CAT = json.load(open(P('data/sources/full_catalogue.json')))
GAL_MAX = 16

SHELVES = {
    'Arygold': [['ary-showers', 'Overhead Showers', 'Stainless steel and ABS rain showers – square, round and bend-arm designs.'],
                ['ary-health', 'Health Faucets', 'Jet sprays in ABS and brass, with tube and hook.'],
                ['ary-telephonic', 'Hand Showers', 'Telephonic hand showers with flexible tubes.'],
                ['ary-taps', 'Taps & Spouts', 'PTMT tap collections, tall-boy pillar cocks and bath spouts.'],
                ['ary-drain', 'Drains, Jalis & Traps', 'Stainless steel jalis, cockroach traps, bottle traps and sink wastes.'],
                ['ary-pipes', 'Tubes & Connection Pipes', 'Shower tubes, health-faucet tubes and braided connection pipes.'],
                ['ary-access', 'Accessories & Fittings', 'Soap dispensers, grab bars, hooks, hinges and valves.']],
    'Aexolla': [['aex-taps', 'Tap Collections', 'Eleven chrome tap ranges – every tap type in each design.'],
                ['aex-sanitary', 'Closets & Urinals', 'One-piece, wall-hung and floor-mounted closets and urinals.'],
                ['aex-basins', 'Wash Basins', 'Table-top, pedestal, one-piece and designer basins.'],
                ['aex-more', 'Showers & Accessories', 'Showers, health faucets, bath accessory sets and seat covers.']],
    'Florex': [['flx-taps', 'PTMT Taps & Showers', 'Rust-free PTMT tap collections, showers and flushing cisterns.'],
               ['flx-pipes', 'Pipes & Fittings', 'CPVC, uPVC, SWR and agriculture pipes with their fittings.'],
               ['flx-more', 'Garden Pipes & Accessories', 'Garden pipes, connection pipes and bathroom accessories.']],
}


def small(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    im = bg.convert('RGB')
    k = 2 if max(im.size) >= 300 else 3
    im = im.resize((im.width * k, im.height * k), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
    im.thumbnail((1000, 1000), Image.LANCZOS)
    return im


done = {}


def photo(src):
    base = os.path.basename(src or '')
    f = os.path.join(ARCH, base)
    if not base or not os.path.exists(f):
        return None
    if base not in done:
        os.makedirs(P('img/bath'), exist_ok=True)
        name = base[:-5].lower()
        out = P('img/bath', name + '.webp')
        r = studio(f, out, 1000, 1000)
        if r is None:
            small(f).save(out, 'WEBP', quality=86, method=6); r = dict(zip('wh', Image.open(out).size))
        done[base] = dict(src=f'/img/bath/{name}.webp', w=r['w'], h=r['h'])
    return done[base]


def size_strip(n):
    n = re.sub(r'\b\d+(\.\d+)?\s*(["”″]|mm|MM|inch|cm)?\s*[xX×]\s*\d+(\.\d+)?\s*(["”″]|mm|MM)?', '', n)
    n = re.sub(r'\b\d+(\.\d+)?\s*(["”″]|mm|MM|Mm|inch|cm|Mtr|mtr|ft|Ft)', '', n)
    n = re.sub(r'\b\d+/\d+\s*["”]?|\s\d/$|\s[\d½¼¾]+"', '', n)
    n = re.sub(r'\s*With\s+(Tube\s*)?[\d.]*\s*MTR\.?.*$', '', n, flags=re.I)
    n = re.sub(r'\s*\(\d+\)|\s*[\d.]+MTR\.?|\s+(HY|Med|MD)\.?$|\s*\((White|Black|M|Hy\.)\)|\s+\d\s*Point', '', n, flags=re.I)
    n = re.sub(r'\s*/\s*', ' / ', n)
    return re.sub(r'\s+', ' ', n).strip(' -,.')


def card(id, brand, rng, name, xs, tagline=None):
    gal, seen = [], set()
    for x in xs:
        ph = photo(x['image'])
        if ph and ph['src'] not in seen:
            seen.add(ph['src']); gal.append(dict(ph, label=x['name']))
    if not gal:
        return None
    feats, uses, vars_ = [], [], []
    for x in xs:
        feats += [f for f in x['features'] if f not in feats]
        uses += [u for u in x['applications'] if u not in uses]
        vars_ += [v for v in x['variants'] if v not in vars_ and not re.search(r'\d{3,}|pc', v, re.I)]
    desc = xs[0]['shortDescription']
    return dict(id=id, name=name, brand=brand, range=rng, tagline=tagline or desc, features=feats[:4], best=uses[:4],
                packs=vars_[:10] if len(xs) == 1 else [], types=len(xs), image=gal[0]['src'], w=gal[0]['w'], h=gal[0]['h'],
                gallery=gal[:GAL_MAX] if len(gal) > 1 else [], stage='studio', how=xs[0].get('howToUse', [])[:4])


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


SPARE = re.compile(r'washer|disc\b|disc |internal fitting|concealed fitting|rising fitting|nipple|flange for|rack bolt|fastner|aerator|bracket|legs|plug|adopter|nozzle (male|female)|\btee\b|elbow|ball cock|spreader|hex|bt pipe|marvel|continental|l&k|parry|ess-ess|clutch|tumbler|lsd bottle|lsd pump|^s\.s|^imported|pullout|tap nozzle|waste pipe|mixer l bend|regular brass|jaquar abs', re.I)


def arygold():
    t = open(ARY_TXT).read()
    codes = set(re.findall(r'(?m)^\s*([0-9]{3,5}[A-Z]?|[A-Z]{1,3}-?[0-9]{2,4})\s+[A-Z(]', t))
    sel = []
    for x in CAT:
        if x['brand'] != 'Arygold':
            continue
        c = re.sub(r'^/img/ARY-|\.webp$', '', x['image'] or '')
        if c in codes or set(re.findall(r'[0-9]{3,5}[A-Z]?', ' '.join(x['variants']) + ' ' + x['id'])) & codes:
            sel.append(x)

    def shelf(x):
        g, n = x['group'], x['name']
        if 'LSD' in n: return 'ary-access'
        if 'Health Faucet' in g: return 'ary-health'
        if 'Telephonic' in g: return 'ary-telephonic'
        if 'Overhead' in g: return 'ary-showers'
        if 'PTMT' in g or 'Spout' in g or 'Pillar' in n or 'Spout' in n or 'Angle' in n or 'Ball Valve' in n: return 'ary-taps'
        if 'Jet Spray' in g or 'Braided' in n: return 'ary-pipes'
        if re.search(r'Jali|Drainer|Flange|Bottle|Waste|Trap|Grating', g + n): return 'ary-drain'
        return 'ary-access'

    def family(x):
        g, n = x['group'], x['name']
        if 'PTMT Collection' in g: return g.replace(' Collection', ' PTMT Taps').replace(' PTMT PTMT', ' PTMT')
        if 'Hinges' in g: return 'Toilet Seat Cover Hinges'
        if 'Internal Fittings' in g: return 'Tap Cartridges & Internal Fittings'
        if 'Jet Spray' in g:
            return 'Shower Tubes' if 'Shower Tube' in n else 'Connection Pipes' if re.search(r'Connection|PVC|Jumbo|Braided', n) else 'Health Faucet Tubes'
        if re.search(r'Teflon', n): return 'Teflon Tape'
        if re.search(r'Ball Valve', n): return 'Ball Valves'
        if 'Coat Hook' in n: return 'Coat Hooks'
        if 'Grab Bar' in n: return 'Grab Bars'
        if 'Soap Dish' in n: return 'Soap Dishes'
        if 'LSD' in n: return 'Liquid Soap Dispensers'
        if 'Cockroach' in n: return n
        if re.search(r'Sink Waste|Sink Coupling|Royal Sink', n): return 'Sink Wastes & Couplings'
        f = size_strip(n)
        if 'Health Faucet' in g and 'Health' not in f: f += ' Health Faucet'
        if 'Telephonic' in g and 'Telephonic' not in f and 'Shower' not in f: f += ' Hand Shower'
        if 'Overhead' in g and 'Shower' not in f and 'O/H' not in f and 'Oh' not in f: f += ' Overhead Shower'
        if 'Jali' in g and f in ('Square Vertical', 'Round Vertical'): f += ' Jali'
        f = {'Queen': 'Queen Wall Flange', 'Jaquar': 'Jaquar Wall Flange', 'Square S.S': 'Square S.S. Wall Flange', 'Parko Flange': 'Parko Wall Flange',
             'Royal': 'Royal Bottle Trap', 'Matka ABS': 'Matka ABS Bottle Trap', 'Sun Flower ABS': 'Sunflower ABS Bottle Trap', 'Apollo': 'Apollo Jali',
             'Mini Solo With SS Pipe': 'Mini Solo Bottle Trap (SS pipe)', 'Hindware With Brass Pipe': 'Hindware-type Bottle Trap (brass pipe)',
             'Jaquar With Brass Pipe': 'Jaquar-type Bottle Trap (brass pipe)', 'Spout': 'Bath Spout', 'Heavy Braided': 'Connection Pipes',
             'Tarim CP Hand Shower': 'Tarim Cp Hand Shower', 'ABS Telephonic': 'ABS Telephonic Hand Showers', 'Bottle Trap': 'Chrome Bottle Trap'}.get(f, f)
        f = re.sub(r'^Spout (\d+)$', r'Bath Spout \1', f)
        return f.replace(' O / H', ' Overhead').replace(' O/H', ' Overhead').replace(' Oh ', ' Overhead ').replace('Oh Shower', 'Overhead Shower')

    F = collections.OrderedDict()
    for x in sel:
        if SPARE.search(x['name']) and 'Internal Fittings' not in x['group']:
            continue
        F.setdefault(family(x), []).append(x)
    out = []
    for name, xs in F.items():
        c = card('ary-' + slug(name), 'Arygold', shelf(xs[0]), name, xs)
        if c: out.append(c)
    return out


def aexolla():
    xs = [x for x in CAT if x['brand'] == 'Aexolla']
    G = collections.OrderedDict()
    for x in xs: G.setdefault(x['group'], []).append(x)
    out = []
    for g, v in G.items():
        if g.endswith('Range'):
            rng, name, tag = 'aex-taps', f'{g.replace(" Range", "")} Tap Collection', f'{len(v)} matching chrome taps – bib cocks, pillar cocks, angle valves, mixers and more.'
        elif re.search(r'Closet|Urinal|Concealed & Diverters', g):
            rng, name, tag = 'aex-sanitary', ('Floor-Mount Closets & EWC' if 'Diverters' in g else g + 's' if not g.endswith('s') else g), None
        elif 'Basin' in g:
            rng, name, tag = 'aex-basins', g + 's' if not g.endswith('s') else g, None
        elif 'Concealed Bodies' in g:
            rng, name, tag = 'aex-taps', 'Concealed Bodies & Flush Valves', None
        else:
            rng, name, tag = 'aex-more', ('Bath Accessories – ' + g if 'Series' in g else g), None
        if tag is None and len(v) > 2:
            tag = f'{len(v)} designs to choose from. ' + v[0]['shortDescription']
        c = card('aex-' + slug(g), 'Aexolla', rng, name, v, tag)
        if c: out.append(c)
    return out


def florex():
    xs = [x for x in CAT if x['brand'] == 'Florex']
    F = collections.OrderedDict()
    for x in xs:
        g = x['group']
        if g == 'PTMT Taps':
            m = re.search(r'\(([^)]*Collection[^)]*)\)', x['name'])
            c = m.group(1).replace('PTMT ', '').split(' (')[0] if m else 'All Taps Collection'
            c = c.replace('Pp Faucets', 'PP Faucets – Lego Collection') if 'Pp Faucets' in c else c
            k = ('flx-taps', 'PTMT ' + c)
        elif g in ('Showers', 'Flushing Cistern & Seat Cover'):
            k = ('flx-taps', g)
        elif g in ('Garden Pipe', 'Bathroom Accessories', 'FRP Covers'):
            k = ('flx-more', {'Garden Pipe': 'Garden Pipes', 'FRP Covers': 'FRP Manhole Covers'}.get(g, g))
        else:
            k = ('flx-pipes', g)
        F.setdefault(k, []).append(x)
    out = []
    for (rng, name), v in F.items():
        c = card('flx-' + slug(name), 'Florex', rng, name, v, f'{len(v)} items in this range. ' + v[0]['shortDescription'] if len(v) > 2 else None)
        if c:
            c['packs'] = []   # pictures and names only for Florex
            out.append(c)
    return out


TAG = {
    'Shower Tubes': 'Flexible stainless steel tubes for hand showers.',
    'Connection Pipes': 'Flexible connection pipes for basins, sinks, geysers and cisterns.',
    'Health Faucet Tubes': 'Replacement tubes for health faucets – PVC and stainless steel.',
    'Bath Tub Over Flow Set': 'Waste and overflow set with plug and chain for bath tubs.',
    'Liquid Soap Dispensers': 'Wall-mounted liquid soap dispensers – press for the right amount.',
    'FRP Manhole Covers': 'Strong FRP covers for manholes and drainage chambers.',
    'Bathroom Accessories': 'Connection pipes, health faucets, collapsible pipes and small bath accessories.',
    'Showers': 'Overhead showers in ABS and stainless steel.',
    'Garden Pipes': 'Zebra, transparent, braided and heavy-duty garden pipes.',
    'Brass Fittings': 'Brass-threaded CPVC fittings for taps, geysers and valves.',
}


def main():
    segs = []
    for brand, fn, lede in [
        ('Arygold', arygold, 'Premium bath fittings – stainless steel showers, health faucets, PTMT taps, jalis and accessories. Tap any picture to see where it fits and send an enquiry.'),
        ('Aexolla', aexolla, 'Chrome tap collections, elegant basins and closets – see every design in each range and pick the one you love.'),
        ('Florex', florex, 'Pipes, fittings, PTMT taps and bathroom accessories from Florex – everything for a leak-free home.')]:
        items = fn()
        segs.append(dict(key=brand.lower(), brand=brand, lede=lede, ranges=[r for r in SHELVES[brand] if any(x['range'] == r[0] for x in items)], items=items))
        print(brand, len(items), 'cards', sum(len(x['gallery']) or 1 for x in items), 'photos')
    for sg in segs:
        for x in sg['items']:
            x['tagline'] = TAG.get(x['name'], x['tagline'])
    blob = json.dumps(segs, ensure_ascii=False)
    bad = re.findall(r'₹|\bMRP\b|M\.R\.P|\bDPL\b|\bprices?\b|\brates?\b|discount', blob, re.I)
    assert not bad, bad
    ids = [x['id'] for s in segs for x in s['items']]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    json.dump(segs, open(P('data/sanitary.json'), 'w'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
