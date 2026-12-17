#!/usr/bin/env python3
"""Pick a SMALL, curated showcase from the full catalogue: one flagship product per category.

Input : data/sources/full_catalogue.json   (all 2,909 products, built by tools/build_showcase.py)
        data/sources/full_catalog_compact.json
Output: data/products.json   (curated products with marketing copy, shades, sizes)
        data/report.json     (counts)

Rules (from the shop owner):
  * Paints: only Asian Paints, Shalimar Paints and British Paints; one product per paint category per brand,
    with its shades listed on that one product.
  * Sanitary and hardware: one product per type, from a few brands only.
  * No prices anywhere.
When the owner sends the final list of selected products, replace PAINT_PICKS / the auto-pick rules with that list.
"""
import json, os, re, collections
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

FULL = json.load(open(P('data/sources/full_catalogue.json')))
CMP = json.load(open(P('data/sources/full_catalog_compact.json')))
FIELDS = CMP['fields']
CI = {r[0]: dict(zip(FIELDS, r)) for r in CMP['items']}
BYID = {p['id']: p for p in FULL}
TYPES = CMP['types']

# ------------------------------------------------------------------ paints: one flagship per category per brand
PAINT_CATS = [  # key, tab, title used on the site
    ('interior', 'interior', 'Interior Emulsion'), ('luxury', 'interior', 'Luxury Interior Emulsion'),
    ('distemper', 'interior', 'Distemper'), ('exterior', 'exterior', 'Exterior Emulsion'),
    ('damp', 'waterproofing', 'Damp-proof & Waterproof Coat'), ('primer', 'primers', 'Wall Primer'),
    ('putty', 'primers', 'Wall Putty'), ('enamel', 'enamels', 'Enamel (Oil Paint)'), ('wood', 'enamels', 'Wood Finish'),
]
PAINT_PICKS = {  # (brand, category) -> (product id, display name)
    ('Asian Paints', 'interior'): ('asian-paints-tractor-emulsion', 'Tractor Emulsion'),
    ('Asian Paints', 'luxury'): ('asian-paints-royale-luxury-emulsion', 'Royale Luxury Emulsion'),
    ('Asian Paints', 'distemper'): ('asian-paints-tractor-acrylic-distemper', 'Tractor Acrylic Distemper'),
    ('Asian Paints', 'exterior'): ('asian-paints-apex-ultima', 'Apex Ultima'),
    ('Asian Paints', 'damp'): ('asian-paints-smartcare-damp-proof', 'SmartCare Damp Proof'),
    ('Asian Paints', 'primer'): ('asian-paints-trucare-interior-wall-primer-wt', 'Trucare Interior Wall Primer'),
    ('Asian Paints', 'putty'): ('asian-paints-trucare-wall-putty', 'Trucare Wall Putty'),
    ('Asian Paints', 'enamel'): ('asian-paints-apcolite-premium-gloss-enamel-w', 'Apcolite Premium Gloss Enamel'),
    ('Asian Paints', 'wood'): ('asian-paints-woodtech-touchwood', 'Woodtech Touchwood'),
    ('Shalimar Paints', 'interior'): ('shalimar-paints-superlac-stay-clean-interior-emulsion', 'Superlac Stay Clean Interior Emulsion'),
    ('Shalimar Paints', 'luxury'): ('shalimar-paints-signature-luxury-interior-emulsion', 'Signature Luxury Interior Emulsion'),
    ('Shalimar Paints', 'distemper'): ('shalimar-paints-no-1-premium-acrylic-distemper', 'No.1 Premium Acrylic Distemper'),
    ('Shalimar Paints', 'exterior'): ('shalimar-paints-xtra-tough-exterior-emulsion', 'Xtra Tough Exterior Emulsion'),
    ('Shalimar Paints', 'damp'): ('shalimar-paints-zero-damp', 'Zero Damp'),
    ('Shalimar Paints', 'primer'): ('shalimar-paints-mela-interior-wall-primer', 'Mela Interior Wall Primer'),
    ('Shalimar Paints', 'putty'): ('shalimar-paints-magic-acrylic-wall-putty', 'Magic Acrylic Wall Putty'),
    ('Shalimar Paints', 'enamel'): ('shalimar-paints-superlac-hi-gloss-enamel', 'Superlac Hi-Gloss Enamel'),
    ('Shalimar Paints', 'wood'): ('shalimar-paints-carewood-1k-pu', 'Carewood 1K PU'),
    ('British Paints', 'interior'): ('british-paints-opal-premium-interior-emulsion', 'Opal Premium Interior Emulsion'),
    ('British Paints', 'luxury'): ('british-paints-splendor-neo-luxury-int-emulsion', 'Splendor Neo Luxury Interior Emulsion'),
    ('British Paints', 'distemper'): ('british-paints-acri-silk-acrylic-distemper', 'Acri-Silk Acrylic Distemper'),
    ('British Paints', 'exterior'): ('british-paints-shingar-max-hi-sheen-exterior-emulsion', 'Shingar Max Hi-Sheen Exterior Emulsion'),
    ('British Paints', 'damp'): ('british-paints-britproof-advanced', 'Britproof Advanced'),
    ('British Paints', 'primer'): ('british-paints-wb-all-rounder-primer', 'All Rounder Primer (Water-Based)'),
    ('British Paints', 'putty'): ('british-paints-acrylic-wall-putty-cum-primer-poly-bucket', 'Acrylic Wall Putty cum Primer'),
    ('British Paints', 'enamel'): ('british-paints-glo-advanced-enamel', 'Glo Advanced Enamel'),
    ('British Paints', 'wood'): ('british-paints-elegante-italian-pu', 'Elegante Italian PU'),
}

# Indicative shade palettes (generic colour names – not brand shade codes; the full brand shade card is at the shop)
SHADES = {
    'interior': [('Ivory Silk', '#f3ead8'), ('Pearl White', '#f6f4ee'), ('Soft Peach', '#f6cdb3'), ('Sage Leaf', '#b9c9a7'), ('Powder Blue', '#b9d3e6'), ('Lavender Mist', '#cdc3e0'), ('Warm Sand', '#e2c9a0'), ('Terracotta', '#c8704f')],
    'luxury': [('Champagne', '#efe0bf'), ('Blush Rose', '#e9bdb5'), ('Royal Teal', '#2f6f73'), ('Midnight Blue', '#22314f'), ('Emerald', '#2f6b4f'), ('Burgundy', '#6e2530'), ('Mocha', '#7a5a46'), ('Dove Grey', '#bdb8b0')],
    'distemper': [('Milk White', '#f4f1e8'), ('Cream', '#f1e3c2'), ('Light Lemon', '#f3eaa9'), ('Mint', '#cfe6d2'), ('Sky', '#cfe3f1'), ('Lilac', '#ddd2ea'), ('Pink Blush', '#f2d2d0'), ('Biscuit', '#e5d0ad')],
    'exterior': [('Brilliant White', '#f7f7f3'), ('Sandstone', '#d9c19a'), ('Sunflower', '#f2c14e'), ('Sky Blue', '#8ec2e6'), ('Brick Red', '#a6473a'), ('Olive', '#8a8d5a'), ('Stone Grey', '#9a968e'), ('Ochre', '#c98d3a')],
    'damp': [('White', '#f7f7f3'), ('Light Grey', '#d6d6d2')],
    'primer': [('White', '#f7f7f3')],
    'putty': [('White', '#f7f7f3')],
    'enamel': [('Black', '#141414'), ('Brilliant White', '#f7f7f3'), ('Signal Red', '#c1272d'), ('Golden Yellow', '#f0b323'), ('Bus Green', '#1f6b3a'), ('Oxford Blue', '#1f3a5f'), ('Dark Brown', '#4a2c1d'), ('Smoke Grey', '#7d7f80')],
    'wood': [('Clear Gloss', '#e9d9b5'), ('Clear Matt', '#e3d6bc'), ('Natural Teak', '#b07a45'), ('Walnut', '#6b4428'), ('Mahogany', '#6a2f24'), ('Ebony', '#2a1d17')],
}
SHADE_NOTE = {
    'primer': 'Primer is a base coat – supplied in white.', 'putty': 'Putty is a base layer – supplied in white.',
    'damp': 'Usually applied as a white / neutral base; top-coat in your chosen shade.',
}

# marketing copy per paint category (our own words – no figures we cannot verify)
PAINT_COPY = {
    'interior': dict(tag='Everyday elegance for every room', story='A smooth, washable water-based finish that turns plain walls into a calm, beautiful backdrop for family life. Easy to apply, quick to refresh, and tinted to the exact shade you love.',
                     high=['Smooth, even finish', 'Water-based with a mild smell', 'Tinted to your shade at our shop', 'Ideal for bedrooms, halls and kitchens']),
    'luxury': dict(tag='Rich colour. Silken touch.', story='A premium interior emulsion for the rooms you are proudest of. Deep, true colour with a refined finish that feels as good as it looks – the choice for living rooms, master bedrooms and feature walls.',
                   high=['Rich, luxurious finish', 'Deep colour that stays true', 'Easy to wipe clean', 'Perfect for living rooms and feature walls']),
    'distemper': dict(tag='Fresh colour, gentle on the budget', story='A light, economical finish that brightens rooms quickly – ideal for rental homes, ceilings and quick makeovers before festivals.',
                      high=['Economical, quick to apply', 'Fresh, soft-matt look', 'Good for ceilings and inner walls', 'Tinted in many light shades']),
    'exterior': dict(tag='Made to face sun and rain', story='An exterior emulsion that dresses the face of your home with bold, lasting colour. Built for the outdoors, it helps your walls stay handsome through hot summers and heavy monsoons.',
                     high=['Made for outside walls', 'Bold colour for the facade', 'Helps resist weathering', 'Elevations, boundary walls and balconies']),
    'damp': dict(tag='A shield against seepage', story='Stops dampness before it spoils your paint. Apply it as a base coat on walls that face rain or moisture, and enjoy a finish that stays clean and fresh for longer.',
                 high=['Helps block water seepage', 'Protects your top-coat', 'For damp-prone walls, parapets and terraces', 'Ask us for the right system for your wall']),
    'primer': dict(tag='The secret behind a flawless finish', story='A good primer is what makes good paint look great. It seals the wall, helps the top-coat grip and spread evenly, and gives your colour its full richness.',
                   high=['Seals and prepares the wall', 'Better grip for the top-coat', 'Helps colour look even', 'Water-thinnable and easy to apply']),
    'putty': dict(tag='Glass-smooth walls start here', story='Wall putty fills fine dents and pores and leaves a smooth, even base – so your paint looks polished, not patchy.',
                  high=['Fills dents and pores', 'Smooth base for paint', 'Easy to sand', 'Interior walls and ceilings']),
    'enamel': dict(tag='Brilliant gloss for metal and wood', story='A hard-wearing oil paint with a mirror-like shine for gates, grills, doors and windows. It guards metal against rust and gives woodwork a rich, glossy finish.',
                   high=['High-gloss, durable finish', 'Protects metal from rust (with primer)', 'For gates, grills, doors and windows', 'Wide range of classic colours']),
    'wood': dict(tag='Let the grain shine', story='A polished wood finish that brings out the natural beauty of furniture, doors and panelling, while protecting the surface from daily wear.',
                 high=['Brings out the wood grain', 'Protective, elegant coat', 'Matt or gloss looks', 'Furniture, doors and wall panels']),
}
PAINT_HOW = {
    'interior': ['Make the wall clean, dry and smooth; use putty where needed.', 'Apply one coat of interior primer.', 'Finish with two coats in your chosen shade, as directed on the pack.'],
    'luxury': ['Prepare a smooth wall with putty and primer.', 'Apply two coats with a good roller for an even finish.', 'Our team can suggest shades and an applicator.'],
    'distemper': ['Clean the wall and remove loose material.', 'Apply a coat of primer if the wall is new.', 'Apply two coats, following the dilution on the pack.'],
    'exterior': ['Wash off dust and algae; repair cracks.', 'Apply one coat of exterior primer.', 'Finish with two coats in dry weather.'],
    'damp': ['Find and fix the source of water first.', 'Scrape loose paint and let the wall dry.', 'Apply as a base coat as directed, then putty / paint.'],
    'primer': ['Clean the wall and let it dry fully.', 'Dilute as directed on the pack.', 'Apply one even coat with brush or roller.'],
    'putty': ['Wet the wall lightly and apply with a putty blade.', 'Apply two thin coats.', 'Sand smooth and follow with primer.'],
    'enamel': ['Remove rust / old paint and sand the surface.', 'Apply a suitable primer (red oxide for metal, wood primer for wood).', 'Finish with two coats of enamel.'],
    'wood': ['Sand the wood smooth and remove dust.', 'Apply sealer / filler as needed.', 'Apply the finish as per the pack – ask us about the right system.'],
}

# ------------------------------------------------------------------ sanitary + hardware: one per type
SAN_BRANDS = ['ACS', 'Aexolla', 'Arygold', 'Florex']
SAN_KEEP = {  # tab: [types in display order]
    'cp': ['bib_cock', 'two_in_one_bib', 'angle_cock', 'pillar_cock', 'swan_neck', 'sink_cock', 'sink_mixer', 'centre_hole_mixer', 'wall_mixer_2in1', 'wall_mixer_3in1', 'bath_spout', 'concealed_kit', 'ptmt_tap'],
    'showers': ['overhead_shower', 'hand_shower', 'health_faucet', 'shower_arm'],
    'sanitaryware': ['one_piece', 'wall_hung', 'ewc', 'indian_pan', 'table_top', 'basin_pedestal', 'wash_basin', 'cistern', 'seat_cover'],
    'accessories': ['towel_rod', 'towel_ring', 'towel_rack', 'robe_hook', 'soap_dish', 'dispenser', 'tumbler', 'shelf', 'paper_holder', 'grab_bar'],
    'pipes': ['cpvc', 'swr', 'agri', 'garden_pipe'],
    'fittings': ['cpvc', 'upvc', 'swr'],
    'drainage': ['bottle_trap', 'cockroach_trap', 'grating', 'ball_valve', 'connection_pipe'],
}
HW_BRANDS = ['Pidilite (Dr. Fixit)', 'Pidilite (Fevicol)', 'Pidilite (Roff)', 'Pidilite', 'Builder Abrasives', 'K2 (Konkem)', 'Birla White']
HW_KEEP = {
    'chemicals': ['waterproof_chem', 'repair_chem'],
    'adhesives': ['adhesive_wood', 'epoxy', 'instant', ('sealant', r'seal')],
    'tiling': ['tile_adhesive', ('tile_adhesive', r'grout'), ('tiling_tool', r'spacer'), 'white_cement'],
    'power': ['cutting_wheel', 'saw_blade', 'drill_bit', 'abrasive'],
    'tools': [('hand_tool', r'hammer'), ('hand_tool', r'measuring tape'), ('hand_tool', r'spirit level'), ('hand_tool', r'pliers')],
    'safety': ['gloves', 'tape'],
}

TABS = {
    'paints': [('interior', 'Interior'), ('exterior', 'Exterior'), ('waterproofing', 'Waterproofing'), ('primers', 'Primers & Putty'), ('enamels', 'Enamel & Wood')],
    'sanitary': [('cp', 'Taps & Mixers'), ('showers', 'Showers'), ('sanitaryware', 'Sanitaryware'), ('accessories', 'Bath Accessories'), ('pipes', 'Pipes'), ('fittings', 'Pipe Fittings'), ('drainage', 'Drainage')],
    'hardware': [('chemicals', 'Waterproofing'), ('adhesives', 'Adhesives'), ('tiling', 'Tiling'), ('power', 'Power-tool Accessories'), ('tools', 'Hand Tools'), ('safety', 'Safety & Site')],
}
CAT_NAME = {'paints': 'Paints', 'sanitary': 'Sanitary & Plumbing', 'hardware': 'Hardware'}

# short marketing taglines for sanitary / hardware types (benefit-led, no unverifiable specs)
TAG = {
    'bib_cock': 'The everyday tap, beautifully made', 'two_in_one_bib': 'Two outlets, one elegant tap', 'angle_cock': 'Neat control for basin and cistern lines',
    'pillar_cock': 'A graceful tap for your wash basin', 'swan_neck': 'A tall, sculpted spout for the kitchen', 'sink_cock': 'Swivel spout, effortless kitchen work',
    'sink_mixer': 'Hot and cold, mixed with a single touch', 'centre_hole_mixer': 'Single-lever luxury for your basin', 'wall_mixer_2in1': 'Bath and shower, one stylish control',
    'wall_mixer_3in1': 'Three outlets, one refined mixer', 'bath_spout': 'A clean, generous flow for bucket and tub', 'concealed_kit': 'Hidden plumbing, refined finish',
    'ptmt_tap': 'Rust-free, light and dependable', 'overhead_shower': 'Turn every bath into a rain shower', 'hand_shower': 'Freedom of a hand-held spray',
    'health_faucet': 'Hygiene with a gentle touch', 'shower_arm': 'The perfect reach for your shower', 'one_piece': 'Seamless lines, easy to keep spotless',
    'wall_hung': 'Floating design, modern bathrooms', 'ewc': 'Comfort-height western toilet', 'indian_pan': 'Classic, durable and easy to clean',
    'table_top': 'A sculpted basin for the vanity', 'basin_pedestal': 'Timeless basin on an elegant pedestal', 'wash_basin': 'Simple, sturdy and space-wise',
    'cistern': 'Reliable flushing, neat fit', 'seat_cover': 'The finishing touch for your toilet', 'towel_rod': 'Keep towels neat, dry and in reach',
    'towel_ring': 'A compact home for the hand towel', 'towel_rack': 'Space for towels, style for the wall', 'robe_hook': 'Small detail, big convenience',
    'soap_dish': 'Keeps soap dry and the basin tidy', 'dispenser': 'Just the right amount of liquid soap', 'tumbler': 'A stylish stand for brushes and paste',
    'shelf': 'Elegant storage for toiletries', 'paper_holder': 'Tidy, within easy reach', 'grab_bar': 'Safety and support, beautifully finished',
    'cpvc': 'Built for hot and cold water lines', 'swr': 'Clean, quiet drainage for the home', 'agri': 'Strong water lines for farm and borewell',
    'garden_pipe': 'Flexible water wherever you need it', 'upvc': 'Rust-free plumbing for cold water lines', 'bottle_trap': 'Odour-free basins and sinks',
    'cockroach_trap': 'Keeps drains clean and pests out', 'grating': 'Stainless floor drains that look smart', 'ball_valve': 'Quarter-turn control of your water line',
    'connection_pipe': 'Flexible, leak-free connections', 'waterproof_chem': 'Stop leaks before they start', 'repair_chem': 'Strong repairs for concrete and plaster',
    'adhesive_wood': 'The trusted bond for wood and laminate', 'epoxy': 'Two-part strength for tough repairs', 'instant': 'Fixes small things in seconds',
    'sealant': 'Seal gaps and joints neatly', 'tile_adhesive': 'Tiles fixed firm, for years', 'tiling_tool': 'Even joints, professional finish',
    'white_cement': 'Bright white for finishing work', 'cutting_wheel': 'Clean, fast cuts with your grinder', 'saw_blade': 'Precise cuts in wood, stone and tile',
    'drill_bit': 'Accurate holes in wall, wood and metal', 'abrasive': 'Smooth surfaces, ready for paint', 'hand_tool': 'A dependable tool for every job',
    'painting_tool': 'Neat, even painting', 'gloves': 'Protection for working hands', 'tape': 'Seal, mask and protect',
}

DISPLAY = {   # full-catalogue id -> cleaner display name
    'aexolla-oranamix-sink-mixer-wall-mounted-2409': 'Oranamix Wall-Mounted Sink Mixer', 'aexolla-oranamix-exposed-parts-kit-for-concealed-stop-cock-flush-2417': 'Oranamix Concealed Stop Cock Trim',
    'arygold-curve-bend-shower-4-x4': 'Curve Overhead Shower', 'arygold-regular-9': 'Shower Arm', 'arygold-fusion-sink-cock-7385': 'Fusion Sink Tap',
    'acs-warna-bib-cock-2301': 'Warna Bib Cock', 'acs-penna-2-way-bib-cock-1911': 'Penna Two-way Bib Cock',
    'acs-tawy-centre-hole-table-mounted-mixer-1110': 'Tawy Single-lever Basin Mixer', 'acs-penna-concealed-upper-parts-1918': 'Penna Concealed Stop Cock',
    'acs-penna-bath-tub-plain-spout-1915': 'Penna Bath Spout', 'florex-angular-stop-cock-ladybird-collection-15-mm': 'Ladybird PTMT Angle Cock',
    'aexolla-overhead-shower-with-arm-and-flange-3-model-205': 'Overhead Rain Shower with Arm', 'arygold-royal-telephonic-shower-4316': 'Royal Hand Shower',
    'aexolla-health-faucet-with-1-m-tube-stand-abs-model-254': 'Health Faucet Set', 'aexolla-shower-arm-round-210': 'Round Shower Arm',
    'aexolla-designer-one-piece-closet-129': 'Designer One-Piece Closet', 'aexolla-wall-hung-closet-5205': 'Wall-Hung Closet',
    'aexolla-water-closet-e-w-c-s-trap-5301': 'Western Closet (EWC)', 'aexolla-indian-pan-5703': 'Indian Pan', 'aexolla-table-top-basin-5605': 'Table-Top Basin',
    'aexolla-wash-basin-with-pedestal-5809': 'Wash Basin with Pedestal', 'aexolla-wash-basin-5514': 'Wall-Mounted Wash Basin',
    'arygold-flush-tank-3-pcs-bend-pipe-long': 'Flush Tank', 'aexolla-european-toilet-seat-cover-sc-251': 'Toilet Seat Cover',
    'aexolla-hexa-series-towel-rod-356': 'Hexa Towel Rod', 'aexolla-hexa-series-napkin-ring-353': 'Hexa Napkin Ring', 'aexolla-square-series-towel-rack-301': 'Square Towel Rack',
    'aexolla-hexa-series-robe-hook-355': 'Hexa Robe Hook', 'aexolla-square-series-double-soap-dish-307': 'Square Double Soap Dish',
    'aexolla-hexa-series-liquid-dispenser-359': 'Hexa Liquid Soap Dispenser', 'aexolla-hexa-series-soap-dish-with-tumbler-holder-358': 'Hexa Soap Dish & Tumbler Holder',
    'arygold-single-shelf-with-rod': 'Bathroom Shelf with Rod', 'aexolla-square-series-paper-holder-310': 'Square Paper Holder', 'arygold-grab-bar-9-s-s': 'Stainless Steel Grab Bar',
    'florex-c-pvc-plumbing-pipe-sdr-13-5-3-mtr': 'CPVC Plumbing Pipe (SDR 13.5)', 'florex-swr-self-fit-pipes-swr-self-fit-type-a': 'SWR Self-Fit Drainage Pipe',
    'florex-agriculture-pipe-20-feet-non-isi-10-kg-cm': 'Agriculture Pipe', 'florex-garden-pipe-suction-pipe-30-mtr': 'Suction & Garden Pipe',
    'florex-c-pvc-plain-fittings-as-per-astm-d-2846-step-over-ben': 'CPVC Fittings', 'florex-u-pvc-plain-fittings-bend': 'uPVC Fittings',
    'florex-swr-ring-fit-fittings-door-cap-rubber-ring': 'SWR Ring-Fit Fittings', 'arygold-parko-with-12-brass-pipe': 'Parko Bottle Trap',
    'arygold-5-cockroach-trap-rd-37': 'Cockroach Trap', 'arygold-classic-drainer-without-border-4-x12': 'Classic Linear Floor Drain',
    'arygold-ball-valve-1-2': 'Ball Valve', 'arygold-s-s-braided-connection-30': 'Braided Connection Pipe',
    'jilani-enterprises-dr-fixit-101-lw': 'Dr. Fixit LW+', 'pidilite-dr-fixit-dr-fixit-urp-301-polymer-bonding-agent': 'Dr. Fixit URP',
    'pidilite-fevicol-fevicol-sh-synthetic-resin-adhesive': 'Fevicol SH', 'pidilite-m-seal-general-purpose-epoxy-compound': 'M-Seal Epoxy Compound',
    'pidilite-fevikwik-instant-adhesive': 'Fevikwik Instant Adhesive', 'pidilite-roff-roff-ceramic-tile-adhesive': 'Roff Tile Adhesive',
    'pidilite-roff-roff-tile-grout': 'Roff Tile Grout', 'k2-konkem-k2-tile-spacers': 'K2 Tile Spacers', 'birla-white-birla-white-cement': 'Birla White Cement',
    'builder-abrasives-builder-4-metal-cutting-wheel-107x1-2x16-m': 'Metal Cutting Wheel', 'builder-abrasives-builder-4-diamond-saw-blade-12-seg': 'Diamond Saw Blade',
    'builder-abrasives-ceramic-tile-drill-bit-6-mm': 'Tile Drill Bit', 'builder-abrasives-anchor-aluminium-oxide-cloth-roll-4': 'Abrasive Cloth Roll',
    'builder-abrasives-builder-1-lb-claw-hammer': 'Claw Hammer', 'builder-abrasives-pm-measuring-tape-3-m': 'Measuring Tape',
    'builder-abrasives-medium-range-pliers': 'Pliers', 'builder-abrasives-fingertip-gloves': 'Work Gloves', 'builder-abrasives-a2-ptfe-thread-sealing-tape': 'PTFE Thread Tape',
}
BRAND_SHOW = {'Pidilite (Dr. Fixit)': 'Dr. Fixit', 'Pidilite (Fevicol)': 'Fevicol', 'Pidilite (Roff)': 'Roff', 'K2 (Konkem)': 'K2', 'Builder Abrasives': 'Builder'}
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def img_res(i):
    if not i or i.startswith('http'): return 0
    try:
        f = P('img', i) if os.path.exists(P('img', i)) else P('data/sources/img_archive', i)
        w, h = Image.open(f).size; return w * h
    except Exception: return 0

def is_packshot(url):
    return bool(url) and '/packshots/' in url

def compose_from_full(p, typ):
    t = TYPES.get(typ, {})
    return p['description'], p['applications'], p['howToUse'], p['features']

def main():
    out = []
    # paints
    for brand in ['Asian Paints', 'Shalimar Paints', 'British Paints']:
        for key, tab, title in PAINT_CATS:
            pid, name = PAINT_PICKS[(brand, key)]
            p, c = BYID[pid], CI[pid]
            img = c['i'] if (c['i'] or '').startswith('http') else ''
            cp = PAINT_COPY[key]
            out.append(dict(id=pid, icon='bucket', model='', name=name, brand=brand, category='Paints', categoryKey='paints', tab=tab, kind=title,
                            image=img, tagline=cp['tag'], story=cp['story'], highlights=cp['high'],
                            applications=p['applications'], howToUse=PAINT_HOW[key], sizes=p['variants'],
                            shades=[dict(name=n, hex=h) for n, h in SHADES[key]], shadeNote=SHADE_NOTE.get(key, 'Indicative shades – choose from the full shade card at our shop; we tint it on our machine.'),
                            alsoFrom=[]))
    # sanitary
    def pick(cands, prefs):
        cands = [x for x in cands if x['b'] in prefs]
        if not cands: return None
        ph = lambda x: 0 if x['fl'] & 2 else img_res(x['i'])
        # best photo first (largest real product photo), brand preference only breaks ties
        return sorted(cands, key=lambda x: (-(ph(x) > 0), -min(ph(x), 400 * 400) // 20000, prefs.index(x['b']), -ph(x)))[0]
    for tab, types in SAN_KEEP.items():
        for typ in types:
            cands = [x for x in CI.values() if x['c'] == 'sanitary' and x['t'] == tab and x['k'] == typ and not x['fl'] & 2
                     and (typ == 'concealed_kit' or not re.search(r'\bbody\b|upper parts', x['n'], re.I))]
            x = pick(cands, SAN_BRANDS)
            if not x: continue
            out.append(card_item(x, 'sanitary', tab, typ, sorted({y['b'] for y in cands if y['b'] in SAN_BRANDS and y['b'] != x['b']})))
    # hardware
    for tab, types in HW_KEEP.items():
        for spec in types:
            typ, rx = spec if isinstance(spec, tuple) else (spec, None)
            cands = [x for x in CI.values() if x['c'] == 'hardware' and x['k'] == typ and (not rx or re.search(rx, x['n'], re.I))]
            x = pick(cands, HW_BRANDS)
            if not x or any(o['id'] == x['id'] for o in out): continue
            out.append(card_item(x, 'hardware', tab, typ, []))
    # guard: no price words
    blob = json.dumps(out, ensure_ascii=False)
    bad = re.findall(r'₹|\bMRP\b|M\.R\.P|\bDPL\b|\bprice|\brate\b', blob, re.I)
    assert not bad, bad[:5]
    # make sure every chosen photo is in the deployed img/ folder (the rest stay in data/sources/img_archive, not deployed)
    import shutil
    for o in out:
        i = o['image']
        if i and not i.startswith('http') and not os.path.exists(P('img', i)):
            shutil.copy(P('data/sources/img_archive', i), P('img', i))
    json.dump(out, open(P('data/products.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    cnt = collections.Counter(o['category'] for o in out)
    tabc = collections.Counter(f"{o['category']} › {dict(TABS[o['categoryKey']])[o['tab']]}" for o in out)
    json.dump(dict(total=len(out), perCategory=cnt, perTab=tabc, brands=sorted({o['brand'] for o in out}),
                   tabs=TABS, catNames=CAT_NAME), open(P('data/report.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(out), dict(cnt))
    for o in out: print(f"  {o['categoryKey']:8} {o['tab']:13} {o['brand']:20} {o['name'][:48]:48} img={'Y' if o['image'] else '-'}")

def card_item(x, cat, tab, typ, also):
    p = BYID[x['id']]
    name = DISPLAY.get(x['id'], re.sub(r'\s*–\s*Model\s+\S+$', '', p['name']))
    model = next((v[6:] for v in p['variants'] if v.startswith('Model ')), '')
    sizes = [v for v in p['variants'] if not v.startswith('Model ') and v != '1 Pc']
    brand = BRAND_SHOW.get(x['b'], x['b'])
    nid = x['id'] if not x['id'].startswith('jilani') else slug(name) + '-plus'   # keep existing URLs; never expose the distributor's name
    return dict(id=nid, icon=TYPES.get(typ, {}).get('i', 'tool'), model=model, name=name, brand=brand, category=CAT_NAME[cat], categoryKey=cat, tab=tab, kind=p['group'] if p['group'] not in ('Other Paints & Coatings',) else '',
                image=x['i'] if x['i'] and not x['i'].startswith('http') and not x['fl'] & 2 else '', tagline=TAG.get(typ, ''), story=p['description'],
                highlights=p['features'], applications=p['applications'], howToUse=p['howToUse'], sizes=sizes, shades=[], shadeNote='',
                alsoFrom=[BRAND_SHOW.get(b, b) for b in also])

if __name__ == '__main__':
    main()
