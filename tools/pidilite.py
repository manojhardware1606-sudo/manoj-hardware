#!/usr/bin/env python3
"""Pidilite section: Fevicol, Fevikwik, M-Seal, Dr. Fixit, Roff, Araldite and craft products.

Names and one-line descriptions come from Pidilite's own website (pidilite.com brand and category pages);
pack photos are Pidilite's official packshots from assets.pidilite.com (downloaded once into
data/sources/pidilite/, which is not committed). "Uses" are plain-language guidance written for our counter.
No price, MRP or offer is ever used – two craft-kit photos that carry a printed price sticker are left out.
Run: python3 tools/pidilite.py   -> img/pidilite/*.webp + data/pidilite.json
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit.studio import studio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SRC = P('data/sources/pidilite')
CDN = 'https://assets.pidilite.com/is/image/pidilite/{}?wid=1600&fmt=png-alpha'

SHELVES = [
    ['pid-wood', 'Wood & Laminate Adhesives', 'Fevicol – the carpenter’s first choice for furniture, plywood, laminate, PVC and WPC.'],
    ['pid-instant', 'Instant Fixes & Epoxy', 'Fevikwik and Araldite – for the quick fix at home and the strong, clear bond on site.'],
    ['pid-plumb', 'Plumbing, Leak Repair & Sealants', 'M-Seal – epoxy putty, PTFE tape, solvent cements and sealants plumbers trust.'],
    ['pid-water', 'Waterproofing', 'Dr. Fixit – stop leakage and dampness on roofs, walls, bathrooms and water tanks.'],
    ['pid-tile', 'Tile & Stone Fixing', 'Roff – tile adhesives, epoxy grout, marble filler and tile cleaner.'],
    ['pid-craft', 'Home, School & Craft', 'Fevicol MR, Fevistik and Fevicryl – for school projects, crafts and hobbies.'],
]

# (id, brand, name, shelf, image key, tagline – Pidilite's own words, features – Pidilite's own claims, uses – our guidance)
ITEMS = [
    # ---- Fevicol
    ('fevicol-hi-per-star', 'Fevicol', 'Fevicol Hi-per Star', 'pid-wood', 'Fevicol-Hi-per-Star',
     'Fevicol’s best and most advanced white adhesive – unmatched coverage and speed.',
     ['Strong, fast bond with high coverage', 'Waterproof adhesive', 'GreenPro certified'],
     ['Pasting laminate and veneer on plywood', 'Modular kitchens and wardrobes', 'Premium furniture where a strong, waterproof bond matters']),
    ('fevicol-hi-per', 'Fevicol', 'Fevicol Hi-Per', 'pid-wood', 'Fevicol-Hi-Per-Packshot',
     'For peak performance – an anti-bubble, waterproof adhesive.',
     ['Anti-bubble formula for smooth vertical and large-sheet lamination', 'Waterproof'],
     ['Large laminate sheets on doors and wall panels', 'Vertical laminations without bubbles', 'Kitchen and bathroom furniture']),
    ('fevicol-sh', 'Fevicol', 'Fevicol SH', 'pid-wood', 'fevicol-FEVICOL-SH',
     'The classic synthetic resin adhesive – trusted by carpenters for over 50 years.',
     ['India’s most trusted woodworking adhesive'],
     ['Everyday furniture making and joinery', 'Wood-to-wood joints, plywood and MDF', 'Paper, cardboard and general home repairs']),
    ('fevicol-marine', 'Fevicol', 'Fevicol Marine', 'pid-wood', 'Fevicol-Marine-1',
     'A waterproof adhesive for wet areas.',
     ['Protects furniture joints from water exposure'],
     ['Kitchen cabinets and the area under the sink', 'Bathroom vanities and doors', 'Furniture in damp or humid places']),
    ('fevicol-speedx', 'Fevicol', 'Fevicol SpeedX', 'pid-wood', 'Fevicol-Speedx1',
     'The adhesive with quick setting time.',
     ['Quick setting – faster job turnaround'],
     ['Carpentry jobs that must finish fast', 'Laminate and veneer pasting on site']),
    ('fevicol-heat-x', 'Fevicol', 'Fevicol Heat X', 'pid-wood', 'fevicol-Heat-X',
     'Heatproof adhesive that bonds in just 10 minutes.',
     ['Heatproof', 'Bonds in 10 minutes (as stated by Pidilite)'],
     ['Kitchen tops and areas near the stove', 'Laminates exposed to heat and sunlight', 'Fast furniture repair']),
    ('fevicol-sr-998', 'Fevicol', 'Fevicol SR 998', 'pid-wood', 'SR-998',
     'Synthetic rubber adhesive – resistant to water and ageing.',
     ['Multipurpose rubber-based contact adhesive', 'Resistant to water and ageing'],
     ['Sunmica / laminate on wood', 'Rubber, leather, foam and rexine', 'Edge strips and upholstery work']),
    ('fevicol-probond', 'Fevicol', 'Fevicol Probond', 'pid-wood', 'fevicol-FV-Probond-Packshot',
     'Specially crafted for PVC and acrylic sheets.',
     ['Made for PVC and acrylic laminates', 'GreenPro certified'],
     ['PVC and acrylic sheets on plywood or MDF', 'High-gloss kitchen shutters', 'Modern furniture with acrylic finishes']),
    ('fevicol-probond-edgelok', 'Fevicol', 'Fevicol Probond Edgelok', 'pid-wood', 'probond-edgelok',
     'Fast-setting adhesive for PVC edge banding tapes.',
     ['Fast setting'],
     ['Fixing PVC edge band tape on furniture edges', 'Repairing loose edge bands on shutters and tables']),
    ('fevicol-plastiklok', 'Fevicol', 'Fevicol Plastiklok', 'pid-wood', 'fevicol-PlastiLok',
     'Perfectly pastes laminate on WPC boards.',
     ['Made for WPC (wood-plastic composite) boards', 'GreenPro certified'],
     ['Laminate on WPC boards', 'Bathroom and kitchen furniture made of WPC']),
    ('fevicol-relam', 'Fevicol', 'Fevicol Relam', 'pid-wood', 'Fevicol-Relam1',
     'The smarter way to renovate furniture – pastes new laminate on old laminate.',
     ['No need to remove the old laminate', 'Zero mess, no hassle', 'GreenPro certified'],
     ['Giving old wardrobes and kitchens a new look', 'Laminate-on-laminate renovation']),
    ('fevicol-ezeespray', 'Fevicol', 'Fevicol Ezeespray', 'pid-wood', 'fevicol-Ezee-Hi-Res-CMYK',
     'India’s first spray white adhesive – even, instant coverage.',
     ['Spray application', 'Works on vertical surfaces, ceilings and corners'],
     ['Laminate pasting on walls and ceilings', 'Complex carpentry and corners', 'Large areas where brushing is slow']),
    # ---- Fevikwik & Araldite
    ('fevikwik-gel', 'Fevikwik', 'Fevikwik Gel', 'pid-instant', 'Fevikwik-TP-3',
     'India’s best non-drip adhesive for spill-free repairs.',
     ['Thick, non-drip gel', 'Time to correct mistakes before it sets'],
     ['Repairs on vertical surfaces', 'Wood, leather, cardboard and porous items', 'Precise fixes without drips']),
    ('fevikwik-advanced', 'Fevikwik', 'Fevikwik Advanced', 'pid-instant', 'Fevikwik-TP-1',
     'Fevikwik does more than fix – it builds. The country’s largest selling instant adhesive.',
     ['Instant bonding in one drop', 'Long-lasting bond'],
     ['Art, craft and DIY projects', 'Jewellery making', 'Quick home fixes – plastic, metal, wood and rubber']),
    ('fevikwik-precision-pro', 'Fevikwik', 'Fevikwik Precision Pro', 'pid-instant', 'fevikwik-website-precision',
     'India’s most precise adhesive for delicate jobs.',
     ['Precision tip for controlled application', 'Quick wicking into fine joints'],
     ['Small, delicate repairs – spectacles, toys, ornaments', 'Fine cracks and tight joints']),
    ('araldite-standard', 'Araldite', 'Araldite Standard', 'pid-instant', 'Araldite-products-4',
     'High bond strength adhesive for a wide range of surfaces.',
     ['Two-part epoxy', 'GreenPro certified'],
     ['Metal, glass, ceramic, stone and wood repairs', 'Strong bonds that must last', 'Fixing handles, fittings and broken parts']),
    ('araldite-klear-5', 'Araldite', 'Araldite Klear 5', 'pid-instant', 'Araldite-products-1-1',
     'Fast and clear epoxy for a wide variety of surfaces.',
     ['Clear, fast-setting epoxy', 'GreenPro certified'],
     ['Glass, acrylic and transparent items', 'Showpieces and décor repairs', 'Jobs where the joint should not show']),
    ('araldite-klear-20', 'Araldite', 'Araldite Klear 20', 'pid-instant', 'Araldite-products-2',
     'Quick and clear epoxy for larger surface areas.',
     ['Clear epoxy with more working time'],
     ['Larger surfaces and bigger repairs', 'Stone and marble jobs that need a clear joint']),
    ('araldite-klear-120', 'Araldite', 'Araldite Klear 120', 'pid-instant', 'Araldite-products-3',
     'Best-in-class clarity epoxy for large surfaces.',
     ['Best-in-class clarity (as stated by Araldite)'],
     ['Large stone, marble and granite work', 'Clear joints on big surfaces']),
    ('araldite-klad-x', 'Araldite', 'Araldite Klad X', 'pid-instant', 'Araldite-products-8',
     'Sets swiftly for heavy-duty stone cladding through spot bonding.',
     ['Heavy-duty epoxy for cladding', 'Spot bonding'],
     ['Stone cladding on walls', 'Fixing heavy stone and tiles on vertical surfaces']),
    # ---- M-Seal
    ('mseal-phataphat', 'M-Seal', 'M-Seal Phataphat', 'pid-plumb', 'Mseal-top-variant-6',
     'A quick-curing epoxy compound putty – seals, joins, fixes, builds.',
     ['Quick curing epoxy putty'],
     ['Stopping leaks in pipes and tanks fast', 'Filling holes and cracks', 'Emergency plumbing repairs']),
    ('mseal-super', 'M-Seal', 'M-Seal Super', 'pid-plumb', 'Mseal-top-variant-12',
     'Epoxy putty in the easy co-axial pack – stronger, whiter, wet & dry application.',
     ['Co-axial pack – easy to use', 'Works on wet and dry surfaces'],
     ['Pipe and tank leak repairs', 'Filling gaps in wet areas', 'General home repairs']),
    ('mseal-sanitary', 'M-Seal', 'M-Seal Sanitary', 'pid-plumb', 'Mseal-top-variant-11',
     'A clean, white epoxy putty for gap filling in wet areas.',
     ['White colour – blends with sanitaryware'],
     ['Gaps around wash basins, closets and sinks', 'Bathroom and kitchen gap filling']),
    ('mseal-plumber', 'M-Seal', 'M-Seal Plumber Liquid Sealant', 'pid-plumb', 'Mseal-top-variant-7',
     'Join, fix, seal and build with this liquid pipe sealant.',
     ['Liquid sealant for pipe threads'],
     ['Sealing threaded pipe joints', 'Tap and fitting connections', 'GI and plastic plumbing joints']),
    ('mseal-ptfe-tape', 'M-Seal', 'M-Seal PTFE Tape', 'pid-plumb', 'Mseal-top-variant-2',
     'Reinforce your pipes with this high-performance thread seal tape.',
     ['PTFE thread seal tape'],
     ['Wrapping threads of taps, nipples and fittings', 'Stopping drips at threaded joints']),
    ('mseal-pvseal-cpvc', 'M-Seal', 'M-Seal PV Seal CPVC Solvent Cement', 'pid-plumb', 'Mseal-top-variant-8',
     'High performance solvent cement for CPVC pipes.',
     ['For CPVC pipes and fittings'],
     ['Hot and cold water CPVC lines', 'Joining CPVC pipes to fittings']),
    ('mseal-pvseal-upvc', 'M-Seal', 'M-Seal PV Seal UPVC Solvent Cement', 'pid-plumb', 'Mseal-top-variant-13',
     'High performance solvent cement for UPVC pipes.',
     ['For UPVC pipes and fittings'],
     ['UPVC water supply lines', 'Joining UPVC pipes to fittings']),
    ('mseal-pvseal-pvc', 'M-Seal', 'M-Seal PV Seal PVC Solvent Cement', 'pid-plumb', 'Mseal-top-variant-9',
     'High performance solvent cement for PVC pipes.',
     ['For PVC pipes and fittings'],
     ['PVC drainage and water lines', 'Agriculture and garden PVC pipes']),
    ('mseal-ezyseal', 'M-Seal', 'M-Seal Ezyseal', 'pid-plumb', 'Mseal-top-variant-4',
     'A multi-purpose elastomeric sealant that is easy and effective.',
     ['Flexible elastomeric sealant'],
     ['Sealing gaps and joints that move a little', 'Windows, doors and fixtures']),
    ('mseal-bathroom-kitchen', 'M-Seal', 'M-Seal Bathroom & Kitchen Sealant', 'pid-plumb', 'Mseal-top-variant-1',
     'An acrylic sealant with superior gap filling for bathroom and kitchen.',
     ['Acrylic gap-filling sealant'],
     ['Gaps between platform and wall tiles', 'Around sinks, basins and bath tubs']),
    # ---- Dr. Fixit
    ('drfixit-lw-plus', 'Dr. Fixit', 'Dr. Fixit LW+ (Pidiproof LW+)', 'pid-water', 'Dr-fixit-LW-New-BA',
     'Cement made stronger with Dr. Fixit’s tonic – integral liquid waterproofing.',
     ['Mixed into cement plaster and concrete'],
     ['New construction – roof slabs, walls, plaster', 'Water tanks and bathrooms', 'Making concrete and plaster water-resistant']),
    ('drfixit-urp', 'Dr. Fixit', 'Dr. Fixit Pidicrete URP', 'pid-water', 'Dr-fixit-packshot',
     'SBR latex for waterproofing and repairs.',
     ['Polymer latex for cement mixes'],
     ['Bathroom and terrace waterproofing coats', 'Repairing cracked or broken plaster', 'Bonding new plaster to old surfaces']),
    ('drfixit-raincoat', 'Dr. Fixit', 'Dr. Fixit Raincoat', 'pid-water', 'Dr-fixit-Raincoat',
     'India’s first external wall waterproof coating brand – in 1000+ shades.',
     ['Flexible exterior waterproof coating', 'Available in 1000+ shades'],
     ['Outside walls that get damp in the rains', 'Protecting and colouring exterior walls together']),
    ('drfixit-raincoat-star', 'Dr. Fixit', 'Dr. Fixit Raincoat Star', 'pid-water', 'dr-fixit-raincoat-star',
     'A waterproof coating with high elasticity and sheen.',
     ['High elasticity and sheen'],
     ['Premium exterior walls', 'Walls with hairline cracks']),
    ('drfixit-roofseal-classic', 'Dr. Fixit', 'Dr. Fixit Roofseal Classic', 'pid-water', 'dr-fixit-roofseal-classic',
     'Heat-reducing acrylic coating that keeps your roof cool and leak-free.',
     ['Heat-reducing', 'Acrylic roof coating'],
     ['Terraces of top-floor homes', 'Roofs that leak and heat up in summer']),
    ('drfixit-pidifin-2k', 'Dr. Fixit', 'Dr. Fixit Pidifin 2K', 'pid-water', 'dr-fixit-pidifin',
     'Acrylic cementitious two-component waterproof coating.',
     ['Two-component coating'],
     ['Bathrooms and toilets before tiling', 'Water tanks and sunken areas', 'Balconies and wet areas']),
    ('drfixit-fastflex', 'Dr. Fixit', 'Dr. Fixit Fastflex', 'pid-water', 'dr-fixit-fastflex',
     'High performance polymer-modified cementitious coating.',
     ['Flexible cementitious coating'],
     ['Bathrooms, balconies and terraces', 'Areas with slight movement or cracks']),
    ('drfixit-all-seal', 'Dr. Fixit', 'Dr. Fixit All Seal', 'pid-water', 'dr-fixit-all-seal-1-kg',
     'Advanced Si-polymer latex – superior waterproofing performance.',
     ['Si-bond polymer latex'],
     ['Waterproof plaster and repairs', 'Bathrooms and terraces']),
    # ---- Roff
    ('roff-nca', 'Roff', 'Roff New Construction Adhesive (NCA)', 'pid-tile', 'roff-non-construction-adhesive-nca',
     'Ceramic and new floor tiles – fixed!',
     ['Replaces cement for fixing tiles'],
     ['Ceramic floor and wall tiles in new homes']),
    ('roff-nsa', 'Roff', 'Roff Non-Skid Adhesive (NSA)', 'pid-tile', 'roff-non-skid-adhesive-nsa',
     'India’s most trusted tile-on-tile adhesive.',
     ['Non-skid – tiles stay where you place them', 'High bond strength'],
     ['New tiles over old tiles without breaking', 'Natural stone, clay, terracotta and vitrified tiles']),
    ('roff-vitrofix', 'Roff', 'Roff Vitrofix Adhesive', 'pid-tile', 'roff-vitrofix-adhesive',
     'For all sizes of ceramic, vitrified and natural stone tiles.',
     ['Made for vitrified tiles'],
     ['Vitrified floor tiles', 'Ceramic and stone tiles indoors']),
    ('roff-vitrofix-ultra', 'Roff', 'Roff Vitrofix Ultra Adhesive', 'pid-tile', 'roff-vitrofix-ultra-adhesive',
     'For internal use with ceramic, vitrified and natural stone tiles of all sizes.',
     ['For large-format tiles indoors'],
     ['Large vitrified slabs indoors', 'Wall cladding inside the home']),
    ('roff-extrofix', 'Roff', 'Roff Extrofix Adhesive', 'pid-tile', 'roff-extrofix-adhesive',
     'Suits all types of tiles, ceramics, marble and natural stone.',
     ['For outside areas'],
     ['Exterior walls and elevations', 'Balconies and outdoor floors']),
    ('roff-extrofix-ultra', 'Roff', 'Roff Extrofix Ultra Adhesive', 'pid-tile', 'roff-extrofix-ultra-adhesive',
     'Perfect for exterior areas prone to vibration.',
     ['For exteriors with vibration'],
     ['Facades near roads and machinery', 'Large stone on exterior walls']),
    ('roff-masterfix', 'Roff', 'Roff Masterfix Adhesive', 'pid-tile', 'roff-masterfix-adhesive',
     'For metal, plywood, cement boards, engineered stone and drywall.',
     ['Bonds tiles to difficult surfaces'],
     ['Tiles on plywood, metal or cement board', 'Kitchen platforms and drywall']),
    ('roff-starlike', 'Roff', 'Roff Starlike Epoxy Grout', 'pid-tile', 'roff-starlike',
     'India’s most advanced epoxy grout – with patented quartz technology.',
     ['UV, chemical and water resistant', 'Low VOC, non-toxic formula'],
     ['Stain-free tile joints in kitchens and bathrooms', 'Swimming pools and wet areas', 'Decorative coloured joints']),
    ('roff-tenax-mastic', 'Roff', 'Tenax Mastic (Solido & Liquido)', 'pid-tile', 'tenax-4',
     'India’s first marble joint filler – in solid and liquid forms.',
     ['Solid and liquid forms'],
     ['Filling joints and cracks in marble and granite', 'Seamless stone finishes']),
    ('roff-cera-clean', 'Roff', 'Roff Cera Clean', 'pid-tile', 'roff-cera-clean',
     'Tile cleaner liquid for stain removal and shine.',
     ['For tiles and ceramics'],
     ['Cleaning cement and grout stains after tiling', 'Bringing back the shine to old tiles']),
    # ---- Craft
    ('fevicol-mr', 'Fevicol', 'Fevicol MR', 'pid-craft', 'top-variants-packshots-fevicol-mr-1',
     'India’s first ergonomic adhesive bottle – better grip, cleaner application.',
     ['Easy-grip bottle with flow control'],
     ['School projects and paper craft', 'Home and office use']),
    ('fevistik-power', 'Fevistik', 'Fevistik Power', 'pid-craft', 'top-variants-packshots-fevistik',
     'India’s first multi-material glue stick – mess-free.',
     ['Works on paper, fabric and more'],
     ['School and office', 'Craft with paper, fabric and foam']),
    ('fevicryl-mouldit', 'Fevicryl', 'Fevicryl Mould It', 'pid-craft', 'Fevicyl-Top-Variants-2',
     'Easy and pliable epoxy compound to mould 3D shapes.',
     ['Mouldable epoxy compound'],
     ['Murals and 3D art on walls', 'Décor and craft projects']),
    ('fevicryl-glass-colours', 'Fevicryl', 'Fevicryl Glass Colours', 'pid-craft', 'Fevicyl-Top-Variants-3',
     'Non-toxic, water-based colours for glass, OHP sheets, wood or MDF.',
     ['Water-based, non-toxic'],
     ['Glass painting and décor', 'Art on OHP sheets, wood and MDF']),
    ('fevicryl-fabric-glue', 'Fevicryl', 'Fevicryl Fabric Glue', 'pid-craft', 'Fevicyl-Top-Variants-4',
     'Stick beads, sequins, lace and more.',
     ['Made for fabric'],
     ['Decorating clothes and dupattas', 'Sticking lace, beads and sequins']),
]

ACCENT = {'Fevicol': '#2a5db0', 'Fevikwik': '#d7262e', 'Araldite': '#1f74c8', 'M-Seal': '#d22630', 'Dr. Fixit': '#f08a1c',
          'Roff': '#7ab929', 'Fevistik': '#e8b400', 'Fevicryl': '#c43b8a'}


def fetch(key):
    os.makedirs(SRC, exist_ok=True)
    f = os.path.join(SRC, key + '.png')
    if not os.path.exists(f):
        subprocess.run(['curl', '-sSfL', '-A', 'Mozilla/5.0', '-o', f, CDN.format(key)], check=True)
    return f


def main():
    os.makedirs(P('img/pidilite'), exist_ok=True)
    items = []
    for id, brand, name, shelf, key, tag, feats, uses in ITEMS:
        out = P('img/pidilite', id + '.webp')
        r = studio(fetch(key), out, 1000, 1000, fill=0.78)
        items.append(dict(id='pid-' + id, name=name, brand=brand, brandShort=brand, range=shelf, tagline=tag, features=feats, best=uses,
                          image=f'/img/pidilite/{id}.webp', w=r['w'], h=r['h'], gallery=[], stage='studio', accent=ACCENT.get(brand, '#c9a45c')))
        print(id)
    data = dict(key='pidilite', brand='Pidilite', ranges=SHELVES, items=items)
    blob = json.dumps(data, ensure_ascii=False)
    assert not re.findall(r'₹|\bMRP\b|\bprices?\b|\brates?\b|discount|\boffer', blob, re.I)
    json.dump(data, open(P('data/pidilite.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('pidilite items:', len(items))


if __name__ == '__main__':
    main()
