#!/usr/bin/env python3
"""Shalimar Paints collection – built from Shalimar's Deco Handbook 2026 (data/sources/Shalimar_Deco_Handbook_2026.pdf).

Writes data/shalimar.json and the product photos img/shalimar/<id>.webp (cut out from the handbook, transparent background).
Only customer-facing facts from the handbook are used (features, warranty, coverage, pack sizes, shades).
Painter-loyalty tokens/coupons and all commercial figures are deliberately left out.
"""
import json, os, colorsys
import pymupdf as fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
PDF = P('data/sources/Shalimar_Deco_Handbook_2026.pdf')
STD = ['1 L', '4 L', '9/10 L', '18/20 L']

RANGES = [
    ('interior', 'Interior Walls', 'Colour, comfort and a finish you will want to touch.'),
    ('exterior', 'Exterior Walls', 'Armour for your home against sun, rain and dust.'),
    ('waterproofing', 'Waterproofing', 'Stop seepage and cracks before they spoil your walls.'),
    ('primers', 'Primers & Putty', 'The invisible foundation of a flawless finish.'),
    ('enamel', 'Enamel & Metal', 'Brilliant gloss and rust protection for doors, grills and gates.'),
    ('wood', 'Wood Finishes', 'Bring out the grain – and protect it for years.'),
    ('kit', 'Painter’s Kit', 'Stainers, brushes, rollers and everything for a neat job.'),
]
TIERS = {'sl': 'Super Luxury', 'l': 'Luxury', 'sp': 'Super Premium', 'b': 'Basic', 'v': 'Value'}


def item(id, name, rng, tier, tag, feats, img, warranty=0, cov=None, packs=None, shades='', badge='', best=None, note=''):
    return dict(id=id, name=name, range=rng, tier=tier, tierName=TIERS.get(tier, ''), tagline=tag, features=feats, img=img,
                warranty=warranty, cov=cov, packs=packs or [], shades=shades, badge=badge, best=best or [], note=note)


def cov(lo, hi, unit='L', coats=2, area='sq ft', label=None):
    return dict(lo=lo, hi=hi, unit=unit, coats=coats, area=area, label=label or f'{lo}–{hi} {area} per {"litre" if unit == "L" else "kg"} ({coats} coat{"s" if coats > 1 else ""})')


INT_BEST = ['Living rooms', 'Bedrooms', 'Dining & hall']
EXT_BEST = ['Outer walls', 'Elevations', 'Boundary walls']
D = [
    # ---------------- interior
    item('hero-insignia', 'Hero Insignia', 'interior', 'l', 'Luxury that stays spotless', ['High stain resistance', 'High-sheen luxury finish', 'Scuff-resistant formula', 'Zero-VOC assurance'],
         (8, 162), 10, cov(140, 160), STD, best=['Living rooms', 'Master bedrooms', 'Feature walls'], note='performance warranty'),
    item('signature', 'Signature Luxury Emulsion', 'interior', 'l', 'A silken finish for signature spaces', ['Luxurious silky finish', 'Excellent washability & stain resistance', 'High sheen', '2000+ vibrant shades'],
         (9, 173), 6, cov(140, 160), STD, '2000+', best=['Living rooms', 'Bedrooms', 'Pooja rooms']),
    item('stay-clean', 'Superlac Stay Clean', 'interior', 'sp', 'Wipe it. It stays beautiful.', ['Superior stain resistance', '1800+ scrub cycles', 'Low VOC', '2500+ vibrant shades'],
         (10, 184), 8, cov(120, 130), STD, '2500+', best=['Kids’ rooms', 'Kitchens & dining', 'High-traffic walls']),
    item('hero-5-in-1', 'Hero 5 in 1', 'interior', 'sp', 'Five benefits in every coat', ['Zero VOC – no paint smell', 'Anti-viral formula with silver-ion technology', 'Best-in-class washability & stain resistance', 'Rich sheen finish', '2000+ vibrant shades'],
         (11, 206), 5, cov(200, 200, coats=1, label='Up to 200 sq ft per litre (1 coat)'), STD, '2000+', 'Best Seller', best=['Homes with children', 'Bedrooms', 'Living rooms']),
    item('silk-sign', 'Silk Sign Emulsion', 'interior', 'b', 'Soft sheen, smart choice', ['Excellent whiteness', 'Smooth, soft-sheen finish', '2× the coverage of distemper', '500+ vibrant shades'],
         (12, 217), 4, cov(110, 130), STD, '500+', best=INT_BEST),
    item('no1-silk', 'No.1 Silk Acrylic Emulsion', 'interior', 'b', 'A rich matt look for every room', ['Smooth, rich matt finish', 'Low VOC', '2× the coverage of distemper', '500+ vibrant shades'],
         (13, 228), 4, cov(100, 120), STD, '500+', best=INT_BEST),
    item('silk-eco', 'Silk Eco Emulsion', 'interior', 'v', 'Emulsion quality, everyday value', ['Higher opacity', 'Smooth finish', 'Low VOC', '2× the coverage of distemper', '1000+ vibrant shades'],
         (14, 239), 0, cov(100, 120), STD, '1000+', best=['Rental homes', 'Bedrooms', 'Quick makeovers']),
    item('no1-distemper', 'No.1 Premium Acrylic Distemper', 'interior', 'v', 'Bright walls on a budget', ['Excellent whiteness', 'Non-chalking', 'Smooth finish', 'Better opacity', '800+ shades'],
         (15, 250), 0, cov(50, 55), [], '800+', best=['Ceilings', 'Inner walls', 'Budget repaints']),
    item('mela-distemper', 'Mela Acrylic Distemper', 'interior', 'v', 'Pure whiteness, pure value', ['Pure whiteness', 'Easy to apply', 'Ideal for ceilings and quick refreshes'],
         (28, 475), 0, cov(80, 90, 'kg', 1), ['5 kg', '10 kg', '20 kg'], 'White', best=['Ceilings', 'Utility rooms', 'Budget repaints']),
    # ---------------- exterior
    item('hero-titan-x16', 'Hero Titan X16', 'exterior', 'sl', 'Sixteen years of armour', ['16-year warranty', 'Heat Guard – up to 25° cooler surfaces*', 'Water & dust repellent', 'High sheen', '2000+ shades'],
         (16, 268), 16, cov(60, 70), STD, '2000+', 'New', best=['Bungalows & villas', 'Sun-facing walls', 'Premium elevations']),
    item('weather-guard-12', 'Hero Weather Guard 12', 'exterior', 'l', 'Twelve years of all-weather beauty', ['12-year performance warranty', 'Excellent dirt-pick-up resistance', 'Water repellent', 'Heat-protection formula (white)', 'High sheen'],
         (17, 283), 12, cov(60, 70), STD, best=EXT_BEST, note='performance warranty'),
    item('weather-pro-plus', 'Weather Pro+', 'exterior', 'l', 'All-weather. All-season.', ['All-weather protection', 'UV-resistant with Sun Reflect technology', 'Algae & fungus resistance', '100% pure acrylic emulsion', '8-year performance warranty'],
         (18, 292), 8, cov(60, 70), STD, best=EXT_BEST, note='performance warranty'),
    item('hero-7-in-1', 'Hero 7 in 1', 'exterior', 'sp', 'Stretches over cracks, keeps it cool', ['Up to 3× stretch & crack-bridging ability', 'Surface temperature reduction up to 10°C', 'Superior dust & water repellency', 'Long-lasting rich sheen', '10-year performance warranty'],
         (20, 315), 10, cov(50, 60), STD, best=['Walls with hairline cracks', 'Top floors', 'Sun-facing walls'], note='performance warranty'),
    item('xtra-tough-hi-sheen', 'Xtra Tough Hi-Sheen', 'exterior', 'sp', 'Tough outside, glossy too', ['High-sheen finish', 'Dust repellency', 'All-weather protection', '2000+ shades', '8-year warranty'],
         (21, 331), 8, cov(50, 60), STD, '2000+', 'New', best=EXT_BEST),
    item('xtra-tough', 'Xtra Tough', 'exterior', 'sp', 'The trusted exterior favourite', ['UV & Sun Reflect technology', 'Algae & fungus resistance', 'Dirt-pick-up resistance', '2500+ shades', '8-year warranty'],
         (22, 342), 8, cov(50, 60), STD, '2500+', 'Best Seller', best=EXT_BEST),
    item('hero-floor-shield', 'Hero Floor Shield', 'exterior', 'l', 'Beauty for floors and terraces', ['Highly washable', 'Algae & fungus resistant', 'Soft-sheen finish'],
         (19, 304), 0, cov(60, 70), ['1 L', '4 L'], best=['Terraces', 'Parking areas', 'Courtyards & walkways']),
    item('shaktiman-sign', 'Super Shaktiman Sign', 'exterior', 'b', 'Sheen and strength for less', ['Sheen finish', 'Anti-flaking', 'Algae & fungus resistance', '500+ vibrant shades', '4-year warranty'],
         (23, 353), 4, cov(50, 60), STD, '500+', best=EXT_BEST),
    item('super-shaktiman', 'Super Shaktiman', 'exterior', 'b', 'Tough, durable, dependable', ['Tough and durable', 'Algae & fungus resistance', 'Anti-flaking', '2000+ vibrant shades', '4-year warranty'],
         (24, 364), 4, cov(50, 60), STD, '2000+', best=EXT_BEST),
    item('shaktiman-eco', 'Shaktiman Eco', 'exterior', 'v', 'Smart protection, honest value', ['Best-in-class scrubbability', 'Algae & fungus resistance', 'Anti-flaking & chalking resistance', '650+ vibrant shades'],
         (25, 370), 0, cov(45, 55), STD, '650+', 'Value Choice', best=['Boundary walls', 'Rental properties', 'Budget projects']),
    item('smart-bharat-vastu', 'Smart Bharat Vastu 2 in 1', 'exterior', 'v', 'Vastu shades with a sandalwood fragrance', ['Inside & outside – one paint', 'Special Vastu shades', 'Sandalwood fragrance', '2-year warranty'],
         (26, 391), 2, cov(90, 110, 'kg', 2, label='90–110 sq ft per kg inside · 35–45 outside (2 coats)'), ['5 kg', '10 kg', '20 kg'], 'Vastu shades', 'New', best=['New homes', 'Griha pravesh', 'Inside & outside']),
    item('smart-bharat', 'Smart Bharat 2 in 1', 'exterior', 'v', 'One paint, inside and out', ['Best-in-class whiteness & smooth finish', '20% more coverage than distemper*', '800+ shades', '2-year warranty'],
         (27, 397), 2, cov(90, 110, 'kg', 2, label='90–110 sq ft per kg inside · 35–45 outside (2 coats)'), ['2 kg', '5 kg', '10 kg', '20 kg'], '800+', best=['Inside & outside', 'Budget projects', 'Quick refresh']),
    # ---------------- waterproofing
    item('zero-damp-titan-x16', 'Zero Damp Titan X16', 'waterproofing', 'sl', 'The ultimate shield for roofs and walls', ['16-year warranty', 'Thermal barrier', '4× crack bridging – up to 3 mm', 'UV & weather resistant', 'Superior adhesion'],
         (36, 1311), 16, cov(10, 11, label='Roofs: 10–11 sq ft per litre (2 coats) · Walls: about 25 sq ft per litre'), STD, '', 'New', best=['Roofs & terraces', 'Sun-facing walls', 'Parapets']),
    item('zero-damp-advance', 'Zero Damp Advance', 'waterproofing', 'l', 'Double seepage defence', ['Double (interior + exterior) seepage resistance', 'Crack bridging up to 3 mm', 'Stretches up to 300%', 'Surface temperature reduction up to 10°C', '12-year performance warranty'],
         (37, 591), 12, cov(10, 12, coats=3, label='Roofs: 10–12 sq ft per litre (3 coats) · Walls: about 25 sq ft per litre (2 coats)'), ['1 L', '4 L', '10 L', '20 L'], best=['Roofs & terraces', 'Damp walls', 'Bathroom outer walls'], note='performance warranty'),
    item('zero-damp', 'Zero Damp', 'waterproofing', 'sp', 'Ten years without damp worries', ['Crack bridging up to 2 mm', 'Prevents flaking', 'Enhances paint life', 'Surface temperature reduction up to 5°C', '10-year performance warranty'],
         (38, 600), 10, cov(10, 11, coats=3, label='Roofs: 10–11 sq ft per litre (3 coats) · Walls: 25–30 sq ft per litre (2 coats)'), ['1 L', '4 L', '10 L', '20 L'], best=['Roofs & terraces', 'Exterior walls', 'Parapets'], note='performance warranty'),
    item('zero-damp-smart', 'Zero Damp Smart', 'waterproofing', 'b', 'Waterproofing that fits the budget', ['Crack bridging up to 1 mm', 'High tensile strength', 'Surface temperature reduction up to 4°C', '5-year performance warranty'],
         (39, 611), 5, cov(15, 16, coats=3, label='Roofs: 15–16 sq ft per litre (3 coats) · Walls: about 45 sq ft per litre (2 coats)'), ['1 L', '4 L', '10 L', '20 L'], best=['Small terraces', 'Budget projects', 'Exterior walls'], note='performance warranty'),
    item('zero-damp-interior', 'Zero Damp Interior', 'waterproofing', 'b', 'Dry, bright inside walls', ['Advanced interior waterproofing', 'Excellent whiteness & opacity', 'Water resistant', '4-year performance warranty'],
         (40, 619), 4, cov(9, 10, coats=1, area='sq m'), ['1 L', '4 L', '10 L', '20 L'], best=['Damp inner walls', 'Bathroom walls', 'Ground-floor rooms'], note='performance warranty'),
    item('zero-damp-crack-fix', 'Zero Damp Crack Fix', 'waterproofing', 'sp', 'Fill it, seal it, paint it', ['Premium wall-repair compound', 'Bridges cracks up to 12 mm', 'Interior & exterior', 'Paintable', '2-year warranty'],
         (41, 625), 2, None, ['500 g', '1 kg'], '', 'New', best=['Wall cracks', 'Plaster gaps', 'Before repainting']),
    item('zero-damp-2k', 'Zero Damp 2K System', 'waterproofing', 'sp', 'Wet areas, roofs and tanks – sealed', ['Multipurpose waterproof coating', 'Highly flexible', 'For wet areas, roofs & water tanks'],
         (41, 627), 0, None, ['3 kg'], '', 'New', best=['Bathrooms & wet areas', 'Water tanks', 'Roofs']),
    # ---------------- primers & putty
    item('hero-primer', 'Hero Interior-Exterior Primer', 'primers', 'sp', 'One primer, inside and out', ['2-in-1 for interior & exterior', 'Excellent whiteness & high opacity', 'Improves top-coat coverage', 'Non-chalking'],
         (32, 539), 0, cov(140, 160, coats=1, label='Inside: 140–160 · Outside: 100–120 sq ft per litre (1 coat)'), STD, best=['New plaster', 'Repaints', 'Inside & outside']),
    item('seal-proof', 'Seal Proof Primer', 'primers', 'sp', 'Seals out seepage from the start', ['Water-seepage resistance', 'Superior alkali & efflorescence resistance', 'Excellent hiding, whiteness & brightness', 'Quick drying, excellent inter-coat adhesion'],
         (33, 550), 0, cov(110, 120, coats=1), ['1 L', '4 L'], best=['Damp-prone walls', 'New plaster', 'Exterior walls']),
    item('acrylic-primer', 'Interior-Exterior Acrylic Wall Primer', 'primers', 'b', 'Even, patch-free base coats', ['2-in-1 for interior & exterior', 'Reduced patchiness', 'Quick drying for faster recoating', 'Excellent whiteness & coverage'],
         (34, 558), 0, cov(170, 180, coats=1, label='Smooth inside walls: 170–180 · Rough outside walls: 100–120 sq ft per litre (1 coat)'), [], best=['Inside & outside', 'Repaints']),
    item('cement-primer', 'Super Water-Thinnable Cement Primer', 'primers', 'v', 'Grip for plaster, concrete and more', ['Acrylic-emulsion based', 'Good adhesion & whiteness', 'Quick drying', 'For plaster, concrete & asbestos'],
         (35, 566), 0, cov(200, 270, coats=1), [], best=['Plaster', 'Concrete', 'Asbestos sheets']),
    item('mela-wall-primer', 'Mela Interior Wall Primer', 'primers', 'v', 'Strong adhesion, smooth start', ['Strong adhesion', 'Interior walls'],
         (28, 479), 0, cov(170, 190, coats=1), [], best=['Interior walls', 'Before distemper or emulsion']),
    item('magic-putty', 'Magic Acrylic Wall Putty', 'primers', 'sp', 'Glass-smooth walls, ready to use', ['Ready-to-use putty', 'Excellent whiteness & smoothness', 'Excellent adhesion', 'Quick drying', 'Anti-flaking'],
         (42, 638), 0, cov(48, 60, 'kg', 1), ['1 kg', '5 kg', '10 kg', '20 kg', '40 kg'], best=['Interior walls', 'Ceilings', 'Before luxury paints']),
    item('waterproof-putty', 'Waterproof Putty', 'primers', 'sp', 'Smoothness with a moisture shield', ['Moisture-resistant barrier against dampness', 'Indoor & outdoor use', 'Smooth finish', 'Increases paint life', 'Doesn’t flake easily'],
         (43, 649), 0, cov(15, 18, 'kg', 1, label='15–18 sq ft per kg (depends on thickness)'), ['20 kg', '30 kg'], best=['Damp-prone walls', 'Exterior walls', 'Bathrooms']),
    item('shakti-putty', 'Shakti Wall Guard Putty', 'primers', 'b', 'Smooth walls, guarded against fungus', ['Anti-fungal', 'Good adhesion & excellent smoothness', 'Increases top-coat coverage', 'Excellent whiteness', 'Anti-flaking'],
         (44, 660), 0, cov(9, 15, 'kg', 1), ['5 kg', '20 kg', '40 kg'], best=['Interior walls', 'Exterior walls']),
    # ---------------- enamel & metal
    item('pu-gloss', 'Superlac Enamel PU Gloss', 'enamel', 'l', 'A mirror-like PU gloss', ['Super-glossy finish', 'Tough & durable', 'Excellent washability', 'Fast drying', '2-year warranty'],
         (30, 520), 2, cov(140, 150, coats=1), [], best=['Doors & windows', 'Grills & gates', 'Furniture']),
    item('pu-satin', 'Superlac Enamel PU Satin', 'enamel', 'l', 'Quiet luxury in satin', ['Premium satin finish', 'Excellent shade retention over time', 'Excellent washability', 'Stain resistant', '2-year warranty'],
         (29, 509), 2, cov(140, 150, coats=1), [], best=['Wooden doors', 'Wardrobes', 'Metal furniture']),
    item('hi-gloss', 'Superlac Premium Hi-Gloss Enamel', 'enamel', 'sp', 'Classic gloss that lasts', ['High opacity', 'High coverage', 'Durable, long-lasting finish'],
         (31, 528), 0, cov(120, 160, coats=1), ['50 ml', '100 ml', '200 ml', '500 ml', '1 L', '4 L', '10 L', '20 L'], best=['Gates & grills', 'Doors & windows', 'Railings']),
    item('mela-enamel', 'Mela Advanced Enamel', 'enamel', 'v', 'Pure gloss, everyday value', ['Pure gloss finish', '7 shades'],
         (28, 473), 0, cov(70, 75), ['500 ml', '1 L', '4 L'], '7', best=['Grills', 'Gates', 'Window frames']),
    item('mela-red-oxide', 'Mela Red Oxide Metal Primer', 'enamel', 'v', 'Stops rust before it starts', ['Anti-rust formula', 'Strong adhesion', 'Base coat for metal'],
         (28, 477), 0, cov(120, 140, coats=1), ['500 ml', '1 L', '4 L'], best=['Iron gates', 'Grills', 'Before enamel']),
    item('single-pack-epoxy', 'Single Pack Epoxy', 'enamel', 'sp', 'Rust protection in one step', ['Anti-corrosion coating', 'Goes directly on metal – no primer needed', 'Quick drying', 'For gates, railings & metal structures'],
         (49, 721), 0, cov(12, 14, coats=1, area='sq m'), ['500 ml', '1 L', '4 L'], best=['Gates & railings', 'Metal structures', 'Shutters']),
    # ---------------- wood
    item('carewood-melamine', 'CareWood Melamine', 'wood', 'l', '7H hardness for furniture that lasts', ['7H hardness', 'Resists scratches, stains & heat', 'Gloss, matt & sealer variants', 'Smooth finish', '2-pack system'],
         (45, 677), 0, cov(8, 10, coats=1, area='sq m'), [], 'Gloss · Matt · Sealer', best=['Furniture', 'Doors', 'Wooden panelling']),
    item('carewood-1k-pu', 'CareWood 1K PU', 'wood', 'sp', 'Harder than French polish, easier to apply', ['Harder than ordinary French polish', 'Self-priming & sealing', 'Gloss finish', 'Resists scratches, stains & heat', 'Easy application'],
         (46, 688), 0, cov(8, 10, coats=1, area='sq m'), ['500 ml', '1 L', '4 L'], best=['Furniture', 'Doors & frames', 'Cabinets']),
    item('carewood-lacquer', 'CareWood NC Clear Lacquer', 'wood', 'b', 'A quick, glossy wood finish', ['Premium gloss finish', 'Fast drying', 'Excellent flow & levelling', 'Protects & enhances wood', 'Economical'],
         (47, 699), 0, cov(8, 10, coats=1, area='sq m'), ['500 ml', '1 L', '4 L'], best=['Furniture', 'Doors', 'Wooden décor']),
    item('carewood-thinner', 'CareWood Multi-Purpose Thinner', 'wood', 'v', 'The right consistency, every time', ['Quick consistency reduction', 'Fast drying', 'Excellent flow & levelling'],
         (48, 710), 0, None, ['1 L', '5 L', '20 L'], best=['Wood finishes', 'Lacquers']),
    # ---------------- painter's kit
    item('hi-tint', 'Superlac Hi-Tint Universal Stainer', 'kit', '', 'Mix your own shade', ['Highest pigment concentration in its category', 'Effortless mixing & excellent colour fastness', '13 colours', 'Bright, non-fading colours'],
         (50, 732), 0, None, ['50 ml', '100 ml', '200 ml'], '13 colours', best=['Tinting distemper & emulsion', 'Custom shades']),
    item('magic-brush-roller', 'Magic Brush & Roller', 'kit', '', 'Better tools, better finish', ['Light, strong virgin-plastic handle', 'Smoother, high-quality filaments', 'Better paint coverage', 'Brushes 1–5 inch · Rollers 4, 6 & 9 inch'],
         (51, 744), 0, None, ['1"', '2"', '3"', '4"', '5"', '6" roller', '9" roller'], best=['Walls', 'Enamel work', 'DIY']),
    item('gp-thinner', 'General Purpose Thinner', 'kit', '', 'Pure MTO for smooth enamel work', ['Premium drying thinner', 'Consistent film formation', '100% pure MTO'],
         (51, 742), 0, None, ['500 ml', '1 L', '5 L', '20 L'], best=['Enamels', 'Cleaning brushes']),
    item('magic-spray', 'Magic Spray Paint', 'kit', '', 'Instant colour for small jobs', ['Quick drying', 'Glossy finish', 'Wood & metal', '6 shades: Glossy White, Off White, Glossy Black, Matt Black, Gold, Silver'],
         (54, 978), 0, None, [], '6', best=['Touch-ups', 'Décor & crafts', 'Metal fittings']),
    item('sand-paper', 'Magic Sand Paper – Dry and Wet & Dry', 'kit', '', 'The secret of a smooth surface', ['For wood, paint & plaster', 'Flexible and re-usable', 'Long-lasting abrasive', 'Grits 80 to 320'],
         (52, 821), 0, None, ['80', '100', '120', '150', '180', '220', '320'], best=['Wood', 'Putty sanding', 'Old paint']),
]

HERITAGE = ['Rashtrapati Bhavan', 'Howrah Bridge', 'Vidyasagar Setu', 'Salt Lake Stadium', 'Chenab Rail Bridge']


def accent(im):
    px = [p for p in list(im.convert('RGBA').resize((60, 60)).get_flattened_data()) if p[3] > 200]
    best = []
    for r, g, b, a in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > .35 and .25 < v < .95 and not (h < .03 or h > .97) or (s > .5 and .3 < v):
            best.append((h, s, v))
    if not best:
        return '#c9a45c'
    # most common hue bucket
    from collections import Counter
    c = Counter(int(h * 24) for h, s, v in best).most_common(1)[0][0]
    sel = [x for x in best if int(x[0] * 24) == c]
    h = sum(x[0] for x in sel) / len(sel); s = min(.85, sum(x[1] for x in sel) / len(sel)); v = .62
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))


def main():
    d = fitz.open(PDF)
    os.makedirs(P('img/shalimar'), exist_ok=True)
    out = []
    for x in D:
        pg, xref = x.pop('img')
        smask = next((i[1] for i in d[pg - 1].get_images(full=True) if i[0] == xref), 0)
        pix = fitz.Pixmap(d, xref)
        if pix.n - pix.alpha > 3: pix = fitz.Pixmap(fitz.csRGB, pix)
        if smask: pix = fitz.Pixmap(pix, fitz.Pixmap(d, smask))
        im = Image.frombytes('RGBA' if pix.alpha else 'RGB', (pix.width, pix.height), pix.samples).convert('RGBA')
        bb = im.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox()
        if bb: im = im.crop(bb)
        x['accent'] = accent(im)
        # 2x Lanczos resample + light sharpening so the small handbook photos stay crisp on phone screens
        from PIL import ImageFilter
        big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        big.save(P('img/shalimar', x['id'] + '.webp'), 'WEBP', quality=90, method=6)
        x['image'] = f'/img/shalimar/{x["id"]}.webp'; x['w'], x['h'] = im.size
        out.append(x)
    blob = json.dumps(dict(ranges=RANGES, heritage=HERITAGE, items=out), ensure_ascii=False)
    import re
    bad = re.findall(r'₹|\bMRP\b|\bDPL\b|\bprice|\brates?\b|discount|token|coupon|points', blob, re.I)
    assert not bad, bad
    open(P('data/shalimar.json'), 'w').write(blob)
    print(len(out), 'products')


if __name__ == '__main__':
    main()
