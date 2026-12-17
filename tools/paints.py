#!/usr/bin/env python3
"""Asian Paints and British Paints data for the paint brand segments.

Sources:
- Asian Paints: the shop's own "Asian Paints Product Guide" (features, coverage, warranty, how to apply);
  pack photos from asianpaints.com (kept in data/sources/brand_img/asian/, not committed).
- British Paints: britishpaints.in product pages, feature panels and technical data sheets;
  pack photos from the same site (data/sources/brand_img/british/, not committed).

Writes data/paints_asian.json and data/paints_british.json in the same shape as data/shalimar.json,
and img/paints/<brand>/<id>.webp. Run: python3 tools/paints.py && python3 tools/build_pages.py
Never put a price, MRP or rate in here.
"""
import colorsys, json, os, re
from collections import Counter
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)


def cov(lo, hi, unit='L', coats=2, area='sq ft', label=None):
    u = 'litre' if unit == 'L' else 'kg'
    return dict(lo=lo, hi=hi, unit=unit, coats=coats, area=area,
                label=label or (f'{lo}–{hi}' if lo != hi else f'Up to {hi}') + f' {area} per {u} ({coats} coat{"s" if coats > 1 else ""})')


def item(id, name, rng, rank, tier, tag, feats, best=(), warranty=0, c=None, packs=(), shades='', badge='', how=(), note='', src=None):
    return dict(id=id, name=name, range=rng, rank=rank, tier='', tierName=tier, tagline=tag, features=list(feats), best=list(best), warranty=warranty,
                cov=c, packs=list(packs), shades=shades, badge=badge, how=list(how), note=note or ('warranty' if warranty else ''), src=src or id)


AP_STD = ['1 L', '4 L', '10 L', '20 L']
ASIAN = dict(
    key='asian-paints', brand='Asian Paints', short='Asian',
    title='The Asian Paints Collection', since='India’s No. 1 paint company',
    lede='Royale luxury, Apcolite premium and Tractor value inside – Apex Ultima, Apex and Ace outside. Every finish, explained simply, with the right primer and putty for a lasting job.',
    stats=[('21', 'Products'), ('12', 'yrs longest warranty'), ('2200+', 'Shades'), ('3', 'Finishes levels')],
    hero=['royale-glitz', 'apex-ultima-protek', 'apcolite-all-protek-shyne'],
    ranges=[['interior', 'Interior Walls', 'Luxury, Premium and Economy emulsions – pick a level, we tint your shade.'],
            ['exterior', 'Exterior Walls', 'Ultima, Apex and Ace – protection for every budget and weather.'],
            ['enamel', 'Enamel & Metal', 'Mirror-like gloss for doors, windows, grills and gates.']],
    footnote='Features, coverage and warranty as given in our Asian Paints product guide (from Asian Paints product information); warranty terms apply. Actual coverage depends on the surface.',
    items=[
        item('royale-glitz', 'Royale Glitz', 'interior', 0, 'Luxury', 'Ultra-sheen luxury with a silky, crème look',
             ['Ultra-sheen finish with a silky crème look', 'Teflon surface protector – tough stains wipe off', 'Stain repellent and washable', 'Crack-free performance'],
             ['Living & dining rooms', 'Master bedrooms', 'Feature walls'], 8, cov(260, 280, coats=1), AP_STD, badge='Top of the range',
             how=['Royale Wall Base Coat (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Royale Wall Base Coat (1 coat)', 'Royale Glitz – 2 coats, diluted 30–35% with water']),
        item('royale-shyne', 'Royale Shyne Luxury Emulsion', 'interior', 0, 'Luxury', 'High sheen with best-in-class washability',
             ['High sheen, best-in-class washability', 'Superior stain resistance', 'Teflon surface protector', 'Low VOC – meets IGBC LEED VOC criteria'],
             ['Living rooms', 'Kids’ rooms', 'Passages'], 8, cov(140, 160), AP_STD,
             how=['Royale Wall Base Coat (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Royale Wall Base Coat (1 coat)', 'Royale Shyne – 2 coats, diluted 40–45% with water']),
        item('royale-luxury-emulsion', 'Royale Luxury Emulsion', 'interior', 0, 'Luxury', 'Soft-sheen elegance with Teflon protection',
             ['Soft-sheen finish', 'Teflon surface protector for easy washing', 'Best-in-class washability and durability', 'Lead-free, low VOC and low odour'],
             ['Bedrooms', 'Living rooms', 'Family homes'], 8, cov(140, 160), AP_STD, badge='Best Seller',
             how=['Royale Wall Base Coat (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Royale Wall Base Coat (1 coat)', 'Royale Luxury Emulsion – 2 coats']),
        item('apcolite-all-protek-shyne', 'Apcolite All Protek Shyne', 'interior', 1, 'Premium', 'All-round protection with the Lotus Effect',
             ['Lotus Effect – water beads off, stains repel', 'Flame retardancy (Class 0, tested to BS 476)', 'Washable shyne finish', '2200+ shades'],
             ['Kids’ rooms', 'Dining areas', 'Offices, shops & clinics'], 6, cov(130, 140), AP_STD, shades='2200+',
             how=['Decoprime Interior Wall Primer Advanced (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'All Protek Shyne – 2 coats, diluted 30–40%']),
        item('apcolite-advanced-shyne', 'Apcolite Advanced Shyne', 'interior', 1, 'Premium', 'A shiny, easy-to-clean wall at a mid-range budget',
             ['Advanced Stain Guard – spills wipe off easily', 'Anti-fungal shield', 'Sheen finish', 'Low VOC'],
             ['Family homes', 'Humid rooms prone to fungus', 'Bedrooms & halls'], 6, None, AP_STD,
             how=['Decoprime Interior Wall Primer Advanced (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Apcolite Advanced Shyne – 2 coats']),
        item('apcolite-premium-emulsion', 'Apcolite Premium Emulsion', 'interior', 1, 'Premium', 'Washable matt with stain and fungus protection',
             ['Advanced Stain Guard', 'Anti-fungal shield', 'High washability', '2200+ shades'],
             ['Bedrooms', 'Halls', 'Any room that suits matt'], 5, cov(130, 150), AP_STD, shades='2200+',
             how=['Trucare Interior Wall Primer WT (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Apcolite Premium Emulsion – 2 coats, diluted 60–70%']),
        item('tractor-emulsion-shyne', 'Tractor Emulsion Shyne', 'interior', 2, 'Economy', 'The affordable emulsion with a soft sheen',
             ['Soft-sheen finish at an economy level', 'Anti-fade – resists colour loss from sunlight', 'Better washability than distemper', 'Green Pro certified'],
             ['Upgrading from distemper', 'Budget homes', 'Rented flats'], 4, cov(130, 150), AP_STD,
             how=['Trucare Sparc Interior Primer WT (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Tractor Emulsion Shyne – 2 coats, diluted 50–60%']),
        item('tractor-emulsion', 'Tractor Emulsion', 'interior', 2, 'Economy', 'The smart upgrade from distemper',
             ['About 1.5× the coverage of distemper', 'Anti-fade technology', 'Better washability than distemper', 'Lead-free, water-based'],
             ['Rented flats', 'New constructions', 'Budget repainting'], 4, cov(130, 150), AP_STD, badge='Best Seller',
             how=['Trucare Sparc Interior Primer WT (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Tractor Emulsion – 2 coats, diluted 50–60%']),
        item('tractor-sparc-shyne', 'Tractor Sparc Shyne', 'interior', 3, 'Economy', 'Affordable sheen, close to distemper budgets',
             ['Affordable sheen finish', 'About 1.5× the coverage of distemper', 'Smooth finish with superior hiding', 'Water-based'],
             ['Moving up from distemper', 'Tight budgets', 'Quick repaints'], 2, None, AP_STD,
             how=['Trucare Sparc Interior Primer WT (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Tractor Sparc Shyne – 2 coats']),
        item('tractor-sparc', 'Tractor Sparc', 'interior', 3, 'Economy', 'Value-for-money economy emulsion',
             ['About 1.5× the coverage of distemper', 'Smooth finish', 'Improved whiteness', 'Most economical emulsion in the range'],
             ['Low-touch areas', 'Rental properties', 'Quick budget repaints'], 2, cov(120, 140), AP_STD, badge='Value Choice',
             note='warranty · not a washable paint',
             how=['Trucare Sparc Interior Primer WT (1 coat)', 'Acrylic Wall Putty (2 coats)', 'Primer (1 coat)', 'Tractor Sparc – 2 coats, diluted 50–60%']),
        item('apex-ultima-protek', 'Apex Ultima Protek', 'exterior', 0, 'Ultima', 'Graphene-powered ‘home lamination’ for exteriors',
             ['Lamination Guard – barrier against rain, dust and sun', 'Fibre technology bridges cracks up to 2 mm', 'Anti-algal, resists dust pick-up', 'No added lead, mercury, arsenic or chromium'],
             ['Premium bungalows', 'Heavy rain & sun', 'Walls with hairline cracks'], 12, cov(55, 65, label='Top coat: 55–65 sq ft per litre (2 coats)'), AP_STD, badge='Top of the range',
             note='warranty (10 yrs waterproofing)',
             how=['Clean with a water jet and wire brush', 'Base coat: 1st coat with 30% water, 2nd undiluted', 'Top coat: 2 coats with 40% water', 'Not for terraces, horizontal surfaces or interiors; wall putty not recommended']),
        item('apex-ultima-stretch', 'Apex Ultima Stretch', 'exterior', 0, 'Ultima', 'Elastomeric paint that covers hairline cracks',
             ['Elastomeric Flex-Armour covers hairline cracks', 'Powered by PU Serum', 'Dirt pick-up resistance and anti-algal', 'Rich sheen, 2200+ shades'],
             ['Older buildings', 'Walls with hairline cracks', 'Flexible paint film needed'], 8, cov(55, 65), AP_STD, shades='2200+',
             how=['Trucare Exterior Wall Primer (1 coat, diluted 90–110%)', 'Apex Ultima Stretch – 2 coats, diluted 40%']),
        item('apex-ultima', 'Apex Ultima Weatherproof', 'exterior', 0, 'Ultima', '100% acrylic premium exterior with PU Serum',
             ['Powered by PU Serum for durability', 'Colour Stay Pro and UV protection', 'Anti-algal formula and dust resistance', 'Low VOC'],
             ['Homes wanting a lasting high sheen', 'Sunny elevations', 'Bright, clean exteriors'], 8, cov(55, 65), AP_STD,
             how=['Trucare Exterior Wall Primer (1 coat, diluted 90–110%)', 'Apex Ultima – 2 coats, diluted 40% with water']),
        item('apex-shyne-dust-proof', 'Apex Shyne Dust Proof', 'exterior', 1, 'Apex', 'High sheen that keeps dust off',
             ['High-sheen, washable finish', 'Dust-proof technology with Nano Block', 'Anti-algal – prevents black spots', 'No lead, arsenic or mercury; low VOC'],
             ['Dusty roads', 'Open areas', 'Glossy exteriors'], 6, cov(55, 65), AP_STD,
             how=['Trucare Wall Putty (1 coat)', 'Trucare Exterior Wall Primer (1 coat)', 'Apex Shyne – 2 coats, diluted 40% with water']),
        item('apex-advanced-dust-proof', 'Apex Advanced Dust Proof', 'exterior', 1, 'Apex', 'Smooth finish with Twin Power and Silicon Boost',
             ['Twin Power – about 10% better coverage and hiding', 'Silicon Boost for durability', 'Dust-proof and anti-algal', 'No lead, arsenic or mercury'],
             ['Mid-budget exteriors', 'Good coverage & hiding', 'Smooth finish'], 6, cov(55, 65), AP_STD,
             how=['Trucare Wall Putty (1 coat)', 'Trucare Exterior Wall Primer (1 coat)', 'Apex Advanced Dust Proof – 2 coats']),
        item('apex-dust-proof', 'Apex Dust Proof', 'exterior', 1, 'Apex', 'Trusted Apex protection, now dust-proof',
             ['Dust-proof technology with Nano Block', 'UV protection keeps shades bright', 'Anti-algal properties', 'Lead-free; low VOC'],
             ['Homes & shops', 'Weather and algae protection', 'Standard exteriors'], 6, cov(55, 65), AP_STD, badge='Best Seller',
             how=['Trucare Wall Putty (1 coat)', 'Trucare Exterior Wall Primer (1 coat)', 'Apex Dust Proof – 2 coats, diluted 40% with water']),
        item('ace-shyne', 'Ace Shyne', 'exterior', 2, 'Ace', 'Affordable exterior emulsion with a high sheen',
             ['High-sheen finish', 'Weather Guard – resists chalking, cracking and peeling', 'Water resistant', '1400+ shades'],
             ['Budget exteriors', 'Shine instead of cement-paint look', 'Homes & shops'], 4, cov(50, 60), AP_STD, shades='1400+',
             how=['Trucare Wall Putty (2 coats)', 'Trucare Exterior Wall Primer (1 coat)', 'Ace Shyne – 2 coats']),
        item('ace-exterior-emulsion', 'Ace Exterior Emulsion', 'exterior', 2, 'Ace', 'Better than cement paint, at a value budget',
             ['Water-resistance technology', 'More resistant to chalking and cracking than cement paint', 'No curing required – saves time', 'Anti-fade and anti-algal formula'],
             ['Upgrading from cement paint', 'Boundary walls', 'Commercial exteriors'], 4, cov(50, 60), AP_STD,
             how=['Trucare Wall Putty (2 coats)', 'Trucare Exterior Wall Primer (1 coat)', 'Ace Exterior Emulsion – 2 coats']),
        item('ace-sparc-shyne', 'Ace Sparc Shyne', 'exterior', 3, 'Ace', 'Entry-level exterior with an affordable sheen',
             ['Affordable sheen finish', 'Water-resistant technology', 'Weather Guard vs chalking, cracking, peeling', 'Wide shade range'],
             ['Low-budget exteriors', 'Some shine wanted', 'Boundary walls'], 2, None, AP_STD,
             how=['Trucare Wall Putty (2 coats)', 'Trucare Exterior Wall Primer (1 coat)', 'Ace Sparc Shyne – 2 coats']),
        item('ace-sparc', 'Ace Sparc', 'exterior', 3, 'Ace', 'The most economical Asian Paints exterior emulsion',
             ['Plastic-paint-like finish', 'Weather Guard vs chalking, cracking, weathering', 'Washable', 'No curing needed on new surfaces'],
             ['Boundary walls', 'Rental buildings', 'Step up from cement paint'], 2, cov(54, 65), AP_STD, badge='Value Choice',
             how=['Trucare Wall Putty (2 coats)', 'Trucare Exterior Wall Primer (1 coat)', 'Ace Sparc – 2 coats, diluted 75% with water']),
        item('apcolite-premium-gloss-enamel', 'Apcolite Premium Gloss Enamel', 'enamel', 0, 'Premium', 'Mirror-like gloss for wood, metal and walls',
             ['High gloss, mirror-like finish', 'Tough, durable oil-based film', 'Stain Guard – highly washable', '1737 shades'],
             ['Doors & windows', 'Grills, gates & railings', 'Furniture & metal work'], 2, cov(95, 110), ['50 ml', '100 ml', '200 ml', '500 ml', '1 L', '4 L', '10 L', '20 L'],
             shades='1737', badge='Best Seller', note='warranty (on pack)',
             how=['Metal: Red Oxide or Yellow Metal Primer', 'Knifing Paste Filler, then primer again', '2 coats of enamel (wood: wood primer first)', 'Thin with MTO – about 8–10% for brush']),
    ])

BP = lambda *p: [x.replace('LTR', 'L').replace('ML', 'ml').replace('KG', 'kg').replace('5kg', '5 kg') for x in p]
BP4 = BP('1 LTR', '4 LTR', '10 LTR', '20 LTR')
BRITISH = dict(
    key='british-paints', brand='British Paints', short='British',
    title='The British Paints Collection', since='Adding colour to lives since 1919',
    lede='Founded in London in 1919 and in India since 1947 – British Paints brings E-Levate luxury, Optima weatherproofing and Terrace Master roof protection. Every product, explained beautifully.',
    stats=[('1919', 'Founded'), ('1947', 'In India since'), ('53', 'Products'), ('6', 'Ranges')],
    hero=['elevate-luxury-interior-emulsion', 'optima-7-waterproofing-exterior-emulsion', 'terrace-master-pro'],
    ranges=[['interior', 'Interior Walls', 'Luxury sheen to smart economy – colour for every room.'],
            ['exterior', 'Exterior Walls', 'Weather, dust and algae protection for the outside of your home.'],
            ['waterproofing', 'Waterproofing', 'Terraces, damp walls and cracks – stop water before it spoils the paint.'],
            ['primers', 'Primers & Putty', 'The base that makes every top coat look better and last longer.'],
            ['enamel', 'Enamel & Metal', 'Gloss and satin enamels, metal primers and special coatings.'],
            ['wood', 'Wood Finishes', 'PU, melamine and fillers that bring out the grain and protect it.']],
    footnote='Product details, features and coverage as published by British Paints on britishpaints.in (product pages and technical data sheets); warranty terms apply. Actual coverage depends on the surface.',
    items=[
        # interior
        item('elevate-luxury-interior-emulsion', 'E-Levate Luxury Interior Emulsion', 'interior', 0, 'Luxury', 'Luxurious silky hi-sheen for the finest rooms',
             ['Luxurious silky hi-sheen finish', 'Advance stain-resistant formula', 'Duckback effect – water rolls off', 'Excellent washability', 'Anti-fungal & anti-bacterial', 'APEO & formaldehyde free'],
             ['Living rooms', 'Master bedrooms', 'Feature walls'], c=cov(130, 160, label='130–160 sq ft per litre (2 coats)'), packs=BP4, badge='Top of the range'),
        item('splendor-neo', 'Splendor Neo', 'interior', 0, 'Luxury', 'Super HD luxury finish – brighter, more beautiful walls',
             ['High sheen & superior finish', 'Advance stain-resistant formula', 'Water resistance', 'Anti-fungal & anti-bacterial', 'Efflorescence resistance', 'APEO free'],
             ['Living rooms', 'Bedrooms', 'Dining & hall'], c=cov(140, 160), packs=BP4, badge='Best Seller'),
        item('sheer-class-metallics-eco', 'Sheer Class Metallics ECO', 'interior', 0, 'Luxury', 'A smooth metallic shimmer for statement walls',
             ['Smooth metallic finish', 'Pure acrylic emulsion', 'Inside and outside walls', 'Premium quality', 'Excellent durability'],
             ['Feature walls', 'Pillars & niches', 'Shop fronts'], packs=BP('200 ML', '500 ML', '1 LTR')),
        item('glamour-mystique', 'Glamour Mystique', 'interior', 1, 'Premium', 'Anti-stain sheen with a sweet fragrance',
             ['Advanced stain-resistant formula', 'High sheen & superior finish', 'Water resistance', 'Anti-bacterial & anti-fungal', 'Efflorescence resistance', 'Sweet fragrance'],
             ['Kids’ rooms', 'Living rooms', 'Bedrooms'], c=cov(120, 140, coats=1), packs=BP('200 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR')),
        item('glamour-advanced-hi-sheen', 'Glamour Advanced Hi-Sheen', 'interior', 1, 'Premium', 'Mood-creating shades with a rich, washable sheen',
             ['High sheen & superior finish', 'Stain proof', 'Excellent washability', 'Anti-fungal & anti-bacterial', 'Sheen helps reduce dirt pick-up'],
             ['Living rooms', 'Bedrooms', 'Dream-home interiors'], packs=BP4, src='glamour-advanced-hi-sheen-premium-acrylic-emulsion'),
        item('opal-premium-interior', 'Opal Premium Interior', 'interior', 1, 'Premium', 'A soft opal sheen with a premium look',
             ['Opal soft-sheen finish', 'Washable', 'Germ block', 'Efflorescence resistance'],
             ['Bedrooms', 'Halls', 'Family homes'], c=cov(120, 130), packs=BP4),
        item('british-emulsion-advanced-hi-sheen', 'British Advanced Hi-Sheen Emulsion', 'interior', 2, 'Economy', 'Smooth sheen that fits your pocket',
             ['Smooth & sheen finish', 'Rose fragrance', 'Water-based, odour-free', 'Alkali resistance', 'Economical'],
             ['Bedrooms', 'Rented homes', 'Budget repaints']),
        item('master-blaster-smart', 'MasterBlaster Smart Interior Emulsion', 'interior', 2, 'Economy', 'An emulsion finish near distemper budgets',
             ['20% higher coverage than distemper', 'Better hiding', 'Smooth & matt finish', 'Exceptional durability', 'Economical'],
             ['Upgrading from distemper', 'Rented flats', 'New constructions'], packs=BP4, badge='Value Choice', src='master-blaster-smart-interior-emulsion'),
        item('british-interior-emulsion', 'British Interior Emulsion', 'interior', 2, 'Economy', 'Smooth, elegant walls on an economy budget',
             ['Smooth & matt finish', 'Water and alkali resistant', 'Anti-fungal & anti-bacterial', 'Excellent durability'],
             ['Bedrooms', 'Halls', 'Budget homes'], packs=BP4, src='british-interior-emulsion-new'),
        item('nikhar-latex-interior', 'Nikhar Latex Interior Paint', 'interior', 3, 'Economy', 'Better than distemper – coverage, finish and wash',
             ['Higher coverage than distemper', 'Higher washability than distemper', 'Smooth & matt finish', '500+ shades', 'Latex-based paint'],
             ['Rented homes', 'Ceilings', 'Budget repaints'], c=cov(90, 110, unit='kg'), packs=BP('1.5 KG', '5 KG', '12 KG', '25 KG'), shades='500+', src='nikhar-latex-interior-paint'),
        item('acri-silk-distemper', 'Acri-Silk Acrylic Distemper', 'interior', 4, 'Economy', 'Pastel shades and tinted whites, easy on the budget',
             ['Easy application', 'Excellent covering capacity', 'Smooth and matt finish', 'Surface-dry in about 30 minutes', 'Excellent durability'],
             ['Ceilings', 'Store rooms', 'Quick refresh'], packs=BP('1 KG', '2 KG', '5 KG', '10 KG', '20 KG'), src='acri-silk-acrylic-distemper'),
        # exterior
        item('optima-7', 'Optima 7 Waterproofing Exterior Emulsion', 'exterior', 0, 'Luxury', 'Waterproof armour against lashing rain',
             ['Waterproof against dampness from lashing rain', 'Anti-carbonation certified', 'Cool roof certified', 'Colour retention technology', 'Anti-algae, anti-fungal & anti-bacterial'],
             ['Rain-facing walls', 'Premium homes', 'Long-lasting colour'], packs=BP4, badge='Top of the range', src='optima-7-waterproofing-exterior-emulsion'),
        item('optima-allrounder', 'Optima All Rounder', 'exterior', 0, 'Luxury', 'Rich hi-sheen for inside and outside walls',
             ['Rich hi-sheen finish', 'Water proofing', 'Dirt pick-up resistant', 'UV resistance', 'Anti-stain', 'Efflorescence resistance'],
             ['Exteriors & interiors', 'Elevations', 'Rich sheen wanted'], packs=BP4),
        item('expa-cool', 'Expa Cool Advanced Hi-Sheen', 'exterior', 1, 'Premium', 'Hi-sheen that keeps your home cooler',
             ['Cool roof certified – reduces temperature by up to 5°C', 'Hi-sheen and smooth finish', 'Dust resistance technology', 'Anti-peeling', 'Anti-fungal & anti-algae'],
             ['Sun-facing walls', 'Top floors', 'Hot climates'], packs=BP4, src='expa-cool-advanced-hi-sheen-exterior-emulsion'),
        item('shingar-max', 'Shingar Max Hi-Sheen', 'exterior', 1, 'Premium', 'Smooth hi-sheen with silicon protection',
             ['Smooth hi-sheen finish', 'Elastomeric property', 'UV resistance', 'Anti-algal & anti-fungal'],
             ['Outer walls', 'Elevations', 'Dry to moderate humidity'], packs=BP4, src='shingar-max-hi-sheen-exterior-emulsion'),
        item('opal-premium-exterior', 'Opal Premium Exterior', 'exterior', 1, 'Premium', 'Elegant sheen with added silicon',
             ['Elegant sheen', 'Water & dust resistant', 'Elastomeric', 'Added silicon protection', 'Weather resistant', 'Colour retention'],
             ['Outer walls', 'Boundary walls', 'Dry to moderate humidity'], c=cov(80, 100), packs=BP4),
        item('shingar-dual', 'Shingar Dual', 'exterior', 2, 'Economy', 'One paint for exterior and interior walls',
             ['For exterior & interior walls', 'Weather & UV resistant', 'Water resistant', 'Anti-algal & anti-fungal', 'Soft and smooth finish'],
             ['Whole-house jobs', 'Outer and inner walls', 'Budget projects'], c=cov(80, 100), packs=BP4),
        item('shingar-advanced', 'Shingar Advanced Exterior Emulsion', 'exterior', 2, 'Economy', 'Silicon protection with a 3-year warranty',
             ['3-year warranty', 'Silicon protection', 'Anti-peeling', 'Anti-fungal & anti-algae'],
             ['Outer walls', 'Dry to moderate humidity', 'Better than cement paint'], 3, packs=BP4, src='shingar-advanced-exterior-emulsion'),
        item('shingar-smart', 'Shingar Smart Emulsion', 'exterior', 3, 'Economy', 'Smart protection, better than cement paint',
             ['2-year warranty', 'Excellent adhesion', 'Anti-fungal & anti-algae', 'Excellent durability'],
             ['Boundary walls', 'Rental buildings', 'Step up from cement paint'], 2, packs=BP4, badge='Value Choice', src='shingar-smart-emulsion'),
        item('nikhar-latex-exterior', 'Nikhar Latex Exterior Paint', 'exterior', 3, 'Economy', 'Economy latex for dry climates',
             ['Latex-based paint', 'Smooth & matt finish', 'Better coverage', '500+ shades'],
             ['Boundary walls', 'Dry climates', 'Budget exteriors'], c=cov(70, 80, unit='kg'), packs=BP('1.5 KG', '5 KG', '12 KG', '25 KG'), shades='500+', src='nikhar-latex-exterior-paint'),
        item('acri-silk-allrounder', 'Acri Silk All Rounder', 'exterior', 3, 'Economy', 'Economy acrylic for inside and outside',
             ['Interior & exterior', 'Smooth & matt finish', 'Better coverage', '500+ shades'],
             ['Boundary walls', 'Godowns & sheds', 'Dry climates'], c=cov(70, 80, unit='kg'), packs=BP('20 KG'), shades='500+'),
        item('xtracem-76', 'XtraCem 76 Cement Paint', 'exterior', 4, 'Economy', 'Waterproof cement coating for exterior walls',
             ['Matt, water-repellent finish', 'Best for exterior walls', 'Excellent durability', 'Economical'],
             ['Boundary walls', 'Compounds', 'New plaster'], packs=BP('5 KG', '25 KG'), src='xtracem-76-superior-cement-paint'),
        # waterproofing
        item('terrace-master-pro', 'Terrace Master Pro', 'waterproofing', 0, 'Waterproofing', 'Elastomeric roof coating that keeps rooms up to 10°C cooler',
             ['Waterproofing with crack bridging', 'Cool roof advantage – rooms up to 10°C cooler', 'Foot trafficable', 'UV & abrasion resistant', 'Elastomeric'],
             ['Terraces & roofs', 'Porches', 'Vertical walls'], c=cov(30, 35, coats=1), packs=BP('1 LTR', '4 LTR', '20 LTR'), badge='Best Seller'),
        item('terrace-master', 'Terrace Master', 'waterproofing', 1, 'Waterproofing', 'Highly durable acrylic roof waterproofing',
             ['Highly durable acrylic waterproofing', 'Cool roof certified', 'Foot trafficable', 'Anti-algae', 'Abrasion resistance'],
             ['Terraces & roofs', 'Porches', 'Vertical walls'], packs=BP('1 LTR', '4 LTR', '20 LTR'), src='terrace-master-highly-durable-acrylic-water-proofing'),
        item('damp-control', 'Damp Control', 'waterproofing', 1, 'Waterproofing', 'Single-coat cure for damp interior walls',
             ['Single-coat interior waterproofing', 'Anti-efflorescence', 'Blocks minute pores', 'Moisture & water resistant', 'Excellent adhesion'],
             ['Damp inner walls', 'Salt patches', 'Before repainting'], packs=BP('1 LTR', '4 LTR')),
        item('all-rounder-wp-base-coat', 'All Rounder Waterproofing Base Coat', 'waterproofing', 1, 'Waterproofing', 'Alkali-resistant base that raises top-coat coverage by 20%',
             ['Water resistant and resists dampness', 'Alkali resistant', 'Good resistance to efflorescence', 'Good sealing property', 'Increases top-coat coverage by about 20%'],
             ['New plaster', 'Salt-prone walls', 'Under any emulsion'], c=cov(80, 85), packs=BP4, src='all-rounder-waterproofing-base-coat'),
        item('crax-fix-paste', 'Crax-Fix Paste', 'waterproofing', 2, 'Waterproofing', 'Elastomeric paste that fills cracks up to 5 mm',
             ['Fills cracks up to 5 mm', 'Elastomeric', 'Highly durable', 'Easy application', 'Excellent drying time'],
             ['Wall cracks', 'Plaster joints', 'Before painting'], packs=BP('0.5 KG', '1 KG', '5 KG'), src='waterproofing-crax-fix-paste'),
        item('britproof-advanced', 'Britproof Advanced', 'waterproofing', 2, 'Waterproofing', 'Liquid waterproofing for concrete and mortar',
             ['Integral waterproofing for concrete & mortar', 'Reduces shrinkage cracks', 'Easy application', 'Durable & long-lasting', 'Economical'],
             ['Roof slabs', 'Water tanks', 'Plaster & mortar'], packs=BP('1 LTR', '5 LTR', '20 LTR')),
        item('shieldcrete-advanced', 'Shieldcrete Advanced', 'waterproofing', 2, 'Waterproofing', 'Acrylic-cement coating for new and repair work',
             ['Excellent strength', 'Strong bonding to most building materials', 'UV resistance', 'Corrosion resistant', 'Excellent durability'],
             ['Bathrooms & sunken areas', 'Repair of old concrete', 'Water tanks'], packs=BP('1 KG', '5 KG', '20 KG')),
        item('bind-master', 'Bind Master', 'waterproofing', 3, 'Waterproofing', 'Single-coat flexible waterproofing and binder',
             ['Single-coat flexible waterproofing', 'Excellent weather resistance', 'Seals wall-crack seepage', 'Also a binder for ply and tile adhesive', 'Breathable film fights dampness'],
             ['Wall-crack seepage', 'Ply & woodwork', 'Small repairs']),
        # primers & putty
        item('2-in-1-primer', '2 in 1 Smart Primer', 'primers', 0, 'Primer', 'One primer for interior and exterior walls',
             ['For interior & exterior walls', 'Smooth & matt finish'], ['New plaster', 'Repaints', 'Inside & outside'], c=cov(70, 80)),
        item('all-rounder-primer', 'All Rounder Primer', 'primers', 0, 'Primer', 'Water-thinnable primer for inside and outside',
             ['Dual purpose – interior & exterior', 'Uniform, free-flowing liquid', 'Excellent drying time', 'Smooth & matt finish', 'Good performance'],
             ['Masonry walls', 'Ceilings', 'Cement plaster'], c=cov(120, 140, coats=1), packs=BP4),
        item('acrylic-exterior-wall-primer', 'Acrylic Exterior Wall Primer', 'primers', 1, 'Primer', 'The right undercoat for exterior emulsions',
             ['Good opacity & whiteness', 'Doesn’t chalk', 'No water curing needed', 'Excellent drying time', 'Good performance'],
             ['Outer walls', 'Exterior ceilings', 'Concrete & asbestos'], packs=BP4),
        item('cement-primer-smart-wt', 'Cement Primer Smart WT', 'primers', 1, 'Primer', 'Water-based primer for interior walls',
             ['Good coverage & flow', 'Good levelling', 'Good whiteness', 'Non-flammable', 'Matt finish'],
             ['Interior plaster', 'Concrete', 'Asbestos & cement'], packs=BP4),
        item('all-purpose-white-primer', 'All Purpose White Primer', 'primers', 2, 'Primer', 'One primer for walls, wood, metal and plastic',
             ['Dual purpose – interior & exterior', 'Solvent based', 'Excellent drying time', 'Easy application', 'Good performance'],
             ['Wood', 'Metal', 'Walls & plastic'], packs=BP('200 ML', '500 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR'), src='all-purpose-white-primer-st'),
        item('acrylic-wall-putty-cum-primer', 'Acrylic Wall Putty cum Primer', 'primers', 2, 'Putty', 'Fills dents and doubles as a primer',
             ['Excellent coverage – 11–32 sq ft/kg', 'Quick drying – touch dry 15 min, hard dry 4 h', 'Cures surface imperfections', 'Smooth finish', 'Better alternative to POP'],
             ['Interior walls', 'Before emulsion', 'Smoothing dents'], packs=BP('1 KG', '5 KG', '10 KG', '20 KG', '40 KG'), src='acrylic-wall-putty-cum-primer-poly-bucket'),
        item('exterior-acrylic-wall-putty', 'Exterior Acrylic Wall Putty', 'primers', 2, 'Putty', 'Waterproofing putty – no separate primer needed',
             ['No need to apply a coat of primer', 'Water proofing', 'Used for interior & exterior', 'Excellent adhesion & superior top-coat finish', 'Smooth finish'],
             ['Outer walls', 'Damp-prone walls', 'Before exterior emulsion'], c=cov(20, 25, unit='kg')),
        item('exterior-waterproofing-putty', 'Exterior Waterproofing Putty', 'primers', 3, 'Putty', 'A waterproof base for outside walls',
             ['Waterproofing putty for exteriors', 'Smooth base for top coats'], ['Outer walls', 'Rain-facing walls', 'Before exterior emulsion']),
        item('shield-putty', 'Shield Putty', 'primers', 3, 'Putty', 'White-cement putty for inside and outside',
             ['Dual purpose – interior & exterior', 'Tough and flexible surface', 'Smooth, bright white coat', 'Takes water- and solvent-based paints'],
             ['Concrete & mortar walls', 'Ceilings', 'Inside & outside']),
        item('white-cement-putty', 'White Cement Based Putty', 'primers', 3, 'Putty', 'Smoothness and a strong base in one step',
             ['White-cement based', 'Smooth, strong foundation for paint'], ['Walls & ceilings', 'New plaster', 'Before paint'], src='british-white-cement-based-putty'),
        # enamel & metal
        item('glo-advanced-enamel', 'Glo Advanced Enamel', 'enamel', 0, 'Enamel', 'Mirror-like gloss, made tough for outdoors',
             ['High, mirror-like gloss', 'Non-yellowing', 'Stain resistance', 'For interiors and exteriors', 'Good on any surface'],
             ['Doors & windows', 'Grills & gates', 'Furniture & signboards'], packs=BP('50 ML', '100 ML', '200 ML', '500 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR'), badge='Best Seller'),
        item('satin-advanced-enamel', 'Satin Advanced Enamel', 'enamel', 0, 'Enamel', 'A soft-sheen matt enamel with a 3-year warranty',
             ['3-year warranty', 'Matt, soft-sheen finish', 'Superior washability', 'Good on any surface', 'White, base white and 32 colours'],
             ['Wood', 'Metal', 'Cement plaster'], 3, packs=BP('500 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR')),
        item('all-rounder-enamel', 'All Rounder Enamel', 'enamel', 1, 'Enamel', 'Long-lasting gloss for wood, metal and concrete',
             ['High gloss', 'Tough, durable, long-lasting finish', 'Vibrant colours', 'Interior & exterior'],
             ['Doors & windows', 'Grills & railings', 'Concrete'], c=cov(75, 95, coats=2, label='75–95 sq ft per litre (2 coats)'), packs=BP('1.5 KG', '5 KG', '12 KG', '25 KG')),
        item('red-oxide-primer', 'Red Oxide Primer', 'enamel', 2, 'Metal primer', 'Rust-fighting base coat for iron and steel',
             ['Good corrosion resistance', 'Good-quality metal primer', 'Excellent adhesion', 'Easy application', 'Economical'],
             ['Iron gates & grills', 'Steel structures', 'Before enamel'], packs=BP('200 ML', '500 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR')),
        item('supra-epoxy', 'Supra 1K Epoxy Primer', 'enamel', 2, 'Metal primer', 'Epoxy primer for steel in harsh weather',
             ['Good corrosion resistance', 'Good for exteriors', 'Easy application', 'Good performance', 'Economical'],
             ['Tanks & equipment', 'Towers & cranes', 'Structural steel'], packs=BP('500 ML', '1 LTR', '4 LTR', '20 LTR')),
        item('supra-aluminium-paint', 'Supra Aluminium Paint', 'enamel', 3, 'Special', 'Heat-resistant aluminium lustre for hot surfaces',
             ['Brilliant aluminium lustre', 'Lustre retained on hot surfaces', 'Two-pack system'],
             ['Chimneys & boilers', 'Hot pipelines', 'Furnaces & tanks'], packs=BP4),
        # wood
        item('elegante-2k-pu-gloss', 'Elegante 2K PU Gloss', 'wood', 0, 'Wood finish', 'Glossy clear PU for fine furniture',
             ['Two-pack PU glossy clear (1:1)', 'Excellent gloss and levelling', 'Slip resistance', 'Fast drying, good inter-coat adhesion'],
             ['Furniture', 'Doors', 'Wall panelling'], c=cov(9, 12, coats=1, area='sq m')),
        item('elegante-2k-pu-matt', 'Elegante 2K PU Matt', 'wood', 0, 'Wood finish', 'Matt clear PU – the natural, modern look',
             ['Two-pack PU matt clear (2:1)', 'Excellent slip resistance', 'Fast drying', 'Good inter-coat adhesion'],
             ['Furniture', 'Doors', 'Wardrobes'], c=cov(11.3, 13.6, coats=1, area='sq m')),
        item('wood-grain-melamine-2k', 'Wood Grain Melamine (2K)', 'wood', 1, 'Wood finish', 'Clarity and gloss with protection from wear',
             ['Smooth finish with clarity & gloss', 'Greater gloss retention', 'Water resistant', 'Protection from wear & tear', 'Easy to apply'],
             ['Furniture', 'Doors & frames', 'Cabinets'], packs=BP('1 LTR', '4 LTR', '20 LTR'), src='wood-grain-melamine-2k-system'),
        item('wood-grain-pu-1k', 'Wood Grain PU (1K)', 'wood', 1, 'Wood finish', 'Single-pack PU that guards against scratches and stains',
             ['Protects from scratches and oil stains', 'Greater gloss retention', 'Water resistant', 'Smooth finish with clarity & gloss', 'Easy to apply'],
             ['Furniture', 'Exterior wood', 'Doors & windows'], packs=BP('200 ML', '500 ML', '1 LTR', '4 LTR', '10 LTR', '20 LTR'), src='wood-grain-polyurethane-1k-system'),
        item('elegante-pu-sealer', 'Elegante PU Sealer', 'wood', 2, 'Wood finish', 'Fast-drying PU sanding sealer',
             ['Two-pack PU sanding sealer (2:1)', 'Excellent sandability', 'Good inter-coat adhesion', 'Fast drying'],
             ['Under PU top coats', 'Furniture', 'Doors'], c=cov(9.37, 12.5, coats=1, area='sq m'), src='elegante-wood-coating-pu-sealer'),
        item('elegante-woodfiller', 'Elegante Wood Filler', 'wood', 2, 'Wood finish', 'Water-based dent and grain filler',
             ['Fills dents and grain', 'Interior & exterior', 'Smooth finish on later coats', 'Good hardness'], ['Furniture', 'Doors', 'Before polish']),
        item('termite-shield', 'Termite Shield', 'wood', 3, 'Wood care', 'Ready-to-use protection from termites and borers',
             ['Effective against termites and borers', 'Ready to use', 'Very mild smell', 'Helps preserve wood for years'],
             ['Furniture', 'Door frames', 'New woodwork'], packs=BP('500 ML', '1 LTR')),
    ])


def accent(im):
    px = [p for p in list(im.convert('RGBA').resize((60, 60)).getdata()) if p[3] > 200]
    best = []
    for r, g, b, a in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > .35 and .25 < v < .97:
            best.append((h, s, v))
    if not best:
        return '#c9a45c'
    c = Counter(int(h * 24) for h, s, v in best).most_common(1)[0][0]
    sel = [x for x in best if int(x[0] * 24) == c]
    h = sum(x[0] for x in sel) / len(sel); s = min(.85, sum(x[1] for x in sel) / len(sel))
    r, g, b = colorsys.hsv_to_rgb(h, s, .62)
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))


def build(B, srcdir):
    out_dir = P('img/paints', B['key'])
    os.makedirs(out_dir, exist_ok=True)
    items = []
    for x in B['items']:
        src = os.path.join(srcdir, x.pop('src') + '.png')
        dst = os.path.join(out_dir, x['id'] + '.webp')
        if os.path.exists(src):
            im = Image.open(src).convert('RGBA')
            bb = im.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox()
            if bb:
                im = im.crop(bb)
            if max(im.size) < 400:   # small official photos: 2x Lanczos + light sharpening
                im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
            else:
                im.thumbnail((820, 820), Image.LANCZOS)
            im.save(dst, 'WEBP', quality=88, method=6)
        im = Image.open(dst)
        x['accent'] = accent(im)
        x['image'] = f'/img/paints/{B["key"]}/{x["id"]}.webp'
        x['w'], x['h'] = im.size
        items.append(x)
    data = {k: v for k, v in B.items() if k != 'items'}
    data['items'] = items
    blob = json.dumps(data, ensure_ascii=False)
    bad = re.findall(r'₹|\bMRP\b|\bDPL\b|\bprices?\b|\brates?\b|discount|token|coupon|\bpoints\b', blob, re.I)
    assert not bad, bad
    return data


def main():
    for B, src, out in [(ASIAN, 'asian', 'paints_asian.json'), (BRITISH, 'british', 'paints_british.json')]:
        d = build(B, P('data/sources/brand_img', src))
        json.dump(d, open(P('data', out), 'w'), ensure_ascii=False, separators=(',', ':'))
        print(B['brand'], len(d['items']), 'products')


if __name__ == '__main__':
    main()
