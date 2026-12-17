"""Build the price-free product showcase data.

Inputs (all price-free):
  data/sources/legacy_products.json     existing catalogue (2,319 items, MRPs removed)
  data/sources/new_catalogue_items.json ACS + Aexolla + Arygold Oct-2026 additions
Outputs:
  data/products.json   full master list (one record per product, all fields)
  data/catalog.json    compact file the website loads (types + tabs + items)
  data/report.json     counts per category / tab and the needs-review list

Run:  python3 tools/build_showcase.py
"""
import json, re, sys, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from kb import T, RULES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

CATS = {
 'hardware': dict(name='Hardware', title='Hardware, Tools, Adhesives & Waterproofing',
   tabs=[('tools', 'Hand Tools'), ('power', 'Power-tool Accessories & Abrasives'), ('adhesives', 'Adhesives & Sealants'),
         ('chemicals', 'Waterproofing & Chemicals'), ('tiling', 'Tile Adhesive, Grout & White Cement'),
         ('doorgate', 'Gate, Door & Iron Hardware'), ('fasteners', 'Fasteners, Tapes & Welding'),
         ('plastic', 'Plastic Hardware, Ropes & Hoses'), ('safety', 'Safety, Cleaning & Site')]),
 'sanitary': dict(name='Sanitary & Plumbing', title='Sanitary, Bath Fittings, Pipes & Plumbing',
   tabs=[('cp', 'CP Fittings & Taps'), ('showers', 'Showers & Health Faucets'), ('sanitaryware', 'Sanitaryware'),
         ('accessories', 'Bath Accessories'), ('pipes', 'Pipes & Tanks'), ('fittings', 'Pipe Fittings'), ('drainage', 'Drainage & Allied')]),
 'paints': dict(name='Paints', title='Paints, Primers, Putty & Waterproofing',
   tabs=[('interior', 'Interior Paints'), ('exterior', 'Exterior Paints'), ('dampproof', 'Damp-proof / Waterproofing'),
         ('primers', 'Primers & Putty'), ('enamels', 'Enamels / Wood & Metal'), ('specialty', 'Textures, Tools & Specialty')]),
}
FAM = {
 'cp': {'push_cock','bib_cock','long_body_bib','nozzle_bib','washing_machine_bib','two_in_one_bib','pillar_cock','high_neck_pillar','basin_mixer','angle_cock',
        'two_way_angle','sink_cock','swan_neck','flexible_spout','extended_spout','sink_mixer','centre_hole_mixer','wall_mixer_3in1','wall_mixer_crutch',
        'wall_mixer_2in1','wall_mixer_nt','wall_mixer','bath_spout_button','bath_spout','concealed_kit','concealed_body','diverter','flush_valve','ptmt_tap','tap'},
 'showers': {'overhead_shower','shower_arm','hand_shower','health_faucet','shower_tube','shower_hook'},
 'sanitaryware': {'one_piece','wall_hung','floor_mount','ewc','indian_pan','anglo_wc','urinal','basin_pedestal','basin_half','table_top','one_piece_basin',
                  'wash_basin','seat_cover','cistern','seat_hinge'},
 'accessories': {'towel_rod','towel_rack','towel_ring','soap_dish','tumbler','robe_hook','dispenser','paper_holder','shelf','grab_bar','accessory'},
 'drainage': {'cockroach_trap','grating','bottle_trap','internal','nipple','ball_valve','teflon','flange','allied','connection_pipe'},
 'pipes': {'cpvc','upvc','swr','agri','garden_pipe','pipe','tank'},
 'fittings': {'brass_fitting','solvent','pipe_fitting','nrv'},
}
GENERIC = {'general', 'paint', 'tap', 'accessory', 'allied', 'pipe', 'adhesive', 'primer', 'wall_mixer'}
BRAND_FIX = {'Jilani Enterprises': 'Assorted', 'Generic': 'Assorted'}
NAME_BRANDS = [(r'^dr\.? ?fixit', 'Pidilite (Dr. Fixit)'), (r'^astral', 'Astral'), (r'^ultratech', 'UltraTech')]
CODEY = re.compile(r'\b(Aprvfm|Hrdnr|Emp Ora|Em Ora|Emp Orano|Dmprf|Spplstzr|Schydxtr|Smrtcr|Plt Mtl|Epfdpr|Premsup|Wb Lustre|Appwrgrpmt|Nlfinishpaper|Crksl|Aphydronaa|Apnovaa)\b|\b[A-Z]{1,4}\d{2,}[A-Z0-9]*\b(?! ?(mm|ml|kg|l|g|cm|m)\b)|^Clear$|^Polyester$|^Catalyst$|^Accelerator$|^Masking$|^Tools$|^Rp [A-Z]', re.I)

STRONG_SUB = {'Health Faucets (ABS / Brass)', 'Telephonic Showers (ABS / Brass)', 'Cockroach Traps (SS 304)', 'Toilet Seat Cover Hinges',
              'Taps Internal Fittings, Discs & Cartridges', 'Economical ABS Overhead Showers (with S.S. Arm)', 'Eeco ABS Overhead Showers (with S.S. Arm)',
              'S.S. Overhead & Bend Showers', 'Lock Jali & Drain Covers (SS 304)', 'Floor Drainers & Tile Drain Covers (SS 304)', 'S.S. Flanges', 'Water Tanks'}

def paint_type_from_sub(sub, name):
    n = name.lower()
    if re.search(r'geotextile|membrane', n): return 'membrane'
    if sub in ('Interior Emulsions',):
        if re.search(r'texture|stencil|play', n): return 'texture'
        return 'luxury_interior' if re.search(r'royale|luxury|velvet|silk|sheen|signature|aspira|glitz|health shield', n) else 'interior_emulsion'
    if sub == 'Exterior Emulsions':
        return 'texture' if re.search(r'texture|stencil|\btex\b|duracast|gracera', n) else 'exterior_emulsion'
    if sub == 'Primers':
        if re.search(r'red oxide|r\.\s?oz|\bro\b|metal|zinc|rust|auto oil', n): return 'primer_metal'
        if re.search(r'wood', n): return 'primer_wood'
        if re.search(r'epoxy|floor|apcoflor', n): return 'primer'
        if re.search(r'exterior', n): return 'primer_exterior'
        return 'primer_interior'
    if sub == 'Waterproofing':
        return 'membrane' if re.search(r'membrane|tape|hdpe|epdm|geotextile|fabric|mesh', n) else 'damp_proof'
    return SUB_TYPE.get(sub)

ALIAS = {}   # sheet Product ID -> website id (ids cleaned of price-list wording)
STOP = {'and', 'the', 'for', 'with', 'of', 'other', 'in', 'to', 'as', 'per'}

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def detect(name, group, scope):
    n = (name + ' ').lower().replace('’', "'")
    order = [r for r in RULES if r[0] == scope] + [r for r in RULES if r[0] == '*'] if scope == 's' else \
            [r for r in RULES if r[0] == '*'] + [r for r in RULES if r[0] == scope]
    for sc, key, rx in order:
        if re.search(rx, n): return key
    g = (group or '').lower()
    for sc, key, rx in order:
        if g and re.search(rx, g): return key
    return None

SUB_TYPE = {  # fallback by legacy sub-category
 'Distempers': 'distemper', 'Interior Emulsions': 'interior_emulsion', 'Exterior Emulsions': 'exterior_emulsion', 'Primers': 'primer',
 'Wall Putty': 'putty', 'Enamels': 'enamel', 'Wood Finishes': 'wood_finish', 'Thinners': 'thinner', 'Textures': 'texture',
 'Tinting Bases': 'tinter', 'Stainers & Colorants': 'tinter', 'Epoxy & Industrial': 'epoxy_floor', 'Waterproofing': 'damp_proof',
 'Cockroach Traps (SS 304)': 'cockroach_trap', 'Health Faucets (ABS / Brass)': 'health_faucet', 'Telephonic Showers (ABS / Brass)': 'hand_shower',
 'Gratings, Jalis & Drainers (S.S.)': 'grating', 'Lock Jali & Drain Covers (SS 304)': 'grating', 'Floor Drainers & Tile Drain Covers (SS 304)': 'grating',
 'Taps Internal Fittings, Discs & Cartridges': 'internal', 'Toilet Seat Cover Hinges': 'seat_hinge', 'S.S. Flanges': 'flange',
 'Economical ABS Overhead Showers (with S.S. Arm)': 'overhead_shower', 'Eeco ABS Overhead Showers (with S.S. Arm)': 'overhead_shower',
 'S.S. Overhead & Bend Showers': 'overhead_shower', 'Shower Arms & Small Overhead Showers': 'shower_arm', 'Showers': 'overhead_shower',
 'Jet Spray Tubes, Shower Tubes & Connection Pipes': 'shower_tube', 'Bottle Traps, Waste & Sink Couplings': 'bottle_trap',
 'Unbreakable (Plastic) Bath Accessories': 'accessory', 'Corners & Shelves (S.S. / Glass / Brass Bracket)': 'shelf',
 'Soap Dishes, Tumbler Holders & Multipurpose Shelves': 'soap_dish', 'Towel Rods': 'towel_rod', 'Towel Racks & Towel Rings': 'towel_rack',
 'Imported Items (SS Nipples, Ball Valves, Teflon Tape)': 'nipple', 'Allied Items (Nipples, Brass Fittings, Grab Bars, Washers, Brackets, Hooks)': 'allied',
 'PTMT Taps': 'ptmt_tap', 'PTMT Taps – Royal Collection': 'ptmt_tap', 'PTMT Allied Items (Push Cock, Ball Cock)': 'ball_valve',
 'Liquid Soap Dispensers, Tall Boy Pillar Cocks & Spouts': 'dispenser', 'Flushing Cistern & Seat Cover': 'cistern',
 'Water Tanks': 'tank', 'Garden Pipe': 'garden_pipe', 'Agriculture Pipes & Fittings': 'agri', 'CPVC Pipes & Fittings': 'cpvc',
 'uPVC Pipes & Fittings': 'upvc', 'SWR Pipes & Fittings': 'swr', 'Brass Fittings': 'brass_fitting', 'Solvent Cement': 'solvent', 'FRP Covers': 'allied',
 'Gate Fitting Material': 'gate_fitting', 'Iron Hardware': 'iron_hw', 'Screws & Fasteners': 'fastener', 'Self Adhesive Tapes': 'tape', 'Tapes': 'tape',
 'Welding Accessories': 'welding', 'General Plastic Hardware': 'plastic_hw', 'Hand Tools': 'hand_tool', 'Tools': 'hand_tool',
 'Abrasive Papers': 'abrasive', 'Abrasive Papers & Rolls': 'abrasive', 'Angle Grinder Accessories': 'cutting_wheel', 'Construction Site Items': 'general',
 'Cutting, Grinding & Polishing Wheels': 'cutting_wheel', 'Drill Bits & Accessories': 'drill_bit', 'Gloves & Safety': 'gloves', 'Painting Tools': 'painting_tool',
 'Saw Blades': 'saw_blade', 'Wire Brushes': 'wire_brush', 'Tile Adhesives & Grouts': 'tile_adhesive', 'Tiling Tools': 'tiling_tool', 'Cleaners': 'cleaner',
 'Waterproofing & Construction Chemicals': 'waterproof_chem', 'White Cement': 'white_cement', 'Adhesives': 'adhesive', 'Silicone Sealants': 'sealant',
 'Solutions & Chemicals': 'epoxy', 'Bathroom Accessories': 'accessory', 'Faucets & Showers': 'tap', 'Creast Collection (Stainless Steel)': 'accessory',
 'Gold SS 304 Black Collection (6281 series)': 'accessory', 'Other Paints & Coatings': 'paint',
}
PAINT_SUB_TAB = {'Distempers': 'interior', 'Interior Emulsions': 'interior', 'Exterior Emulsions': 'exterior', 'Primers': 'primers', 'Wall Putty': 'primers',
                 'Enamels': 'enamels', 'Wood Finishes': 'enamels', 'Thinners': 'enamels', 'Textures': 'specialty', 'Tinting Bases': 'specialty',
                 'Stainers & Colorants': 'specialty', 'Epoxy & Industrial': 'specialty', 'Waterproofing': 'dampproof'}
PAINT_TYPE_TAB = {'interior_emulsion': 'interior', 'luxury_interior': 'interior', 'distemper': 'interior', 'exterior_emulsion': 'exterior',
                  'damp_proof': 'dampproof', 'waterproof_paint': 'dampproof', 'membrane': 'dampproof', 'primer_interior': 'primers', 'primer_exterior': 'primers',
                  'primer_metal': 'primers', 'primer_wood': 'primers', 'primer': 'primers', 'putty': 'primers', 'enamel': 'enamels', 'wood_finish': 'enamels',
                  'thinner': 'enamels', 'texture': 'specialty', 'tinter': 'specialty', 'epoxy_floor': 'specialty', 'spray': 'specialty', 'painting_tool': 'specialty', 'paint': 'specialty'}
HW_TYPE_TAB = {'hand_tool': 'tools', 'tiling_tool': 'tiling', 'cutting_wheel': 'power', 'drill_bit': 'power', 'saw_blade': 'power', 'abrasive': 'power', 'wire_brush': 'power',
               'adhesive_wood': 'adhesives', 'epoxy': 'adhesives', 'instant': 'adhesives', 'sealant': 'adhesives', 'adhesive': 'adhesives',
               'waterproof_chem': 'chemicals', 'crack_filler': 'chemicals', 'repair_chem': 'chemicals', 'tile_adhesive': 'tiling', 'white_cement': 'tiling',
               'gate_fitting': 'doorgate', 'iron_hw': 'doorgate', 'fastener': 'fasteners', 'tape': 'fasteners', 'welding': 'fasteners', 'teflon': 'fasteners',
               'plastic_hw': 'plastic', 'rope': 'plastic', 'garden_pipe': 'plastic', 'gloves': 'safety', 'cleaner': 'safety', 'general': 'safety', 'painting_tool': 'tools'}
HW_SUB_TAB = {'Gate Fitting Material': 'doorgate', 'Iron Hardware': 'doorgate', 'General Plastic Hardware': 'plastic', 'Screws & Fasteners': 'fasteners',
              'Self Adhesive Tapes': 'fasteners', 'Tapes': 'fasteners', 'Welding Accessories': 'fasteners', 'Hand Tools': 'tools', 'Tools': 'tools',
              'Gloves & Safety': 'safety', 'Construction Site Items': 'safety', 'Tile Adhesives & Grouts': 'tiling', 'Tiling Tools': 'tiling', 'White Cement': 'tiling',
              'Adhesives': 'adhesives', 'Silicone Sealants': 'adhesives', 'Solutions & Chemicals': 'adhesives', 'Cleaners': 'safety',
              'Abrasive Papers': 'power', 'Abrasive Papers & Rolls': 'power', 'Angle Grinder Accessories': 'power', 'Cutting, Grinding & Polishing Wheels': 'power',
              'Drill Bits & Accessories': 'power', 'Saw Blades': 'power', 'Wire Brushes': 'power'}

STD_L = {0.05, 0.1, 0.2, 0.25, 0.5, 0.9, 1, 2, 3.6, 4, 5, 9, 10, 15, 18, 20, 25, 50}
def clean_variants(packs, shades):
    out = []
    for v in packs:
        v = v.strip()
        if not v or v in ('—', '-') or re.search(r'₹|mrp|price|rs\.?\s*\d', v, re.I): continue
        m = re.fullmatch(r'([\d.]+)\s*(ml|L|Ltr|lt)', v, re.I)
        if m:  # drop odd tinted-fill volumes like 445 ml / 3.66 L
            val = float(m.group(1)) / (1000 if m.group(2).lower() == 'ml' else 1)
            if round(val, 3) not in STD_L: continue
        if v not in out: out.append(v)
    return out

def tidy_name(n):
    n = re.sub(r'\s*Rate Chart\s*', ' ', n)
    n = n.replace('”', '"').replace('“', '"').replace('’', "'")
    n = re.sub(r'"\s*[xX]\s*', '" x ', n)
    n = re.sub(r'\s+', ' ', n).strip()
    return n

def build():
    legacy = json.load(open(P('data/sources/legacy_products.json')))
    new = json.load(open(P('data/sources/new_catalogue_items.json')))
    items, seen, review = [], set(), []

    def rv(it, why): review.append(dict(id=it['id'], name=it['name'], brand=it['brand'], category=CATS[it['category']]['name'], reason=why))

    # ---------- legacy
    for p in legacy:
        if p['id'] in seen: continue
        seen.add(p['id'])
        brand = BRAND_FIX.get(p['brand'], p['brand'])
        name = tidy_name(p['name'])
        for rx, b in NAME_BRANDS:
            if re.search(rx, name, re.I) and brand == 'Assorted': brand = b
        cat_old, sub = p['category'], p['sub']
        if cat_old in ('Paints & Coatings',) or (cat_old in ('Cement & Putty', 'Waterproofing & Construction Chemicals') and sub == 'Wall Putty'):
            scope = 'p'
        elif cat_old in ('Bath Fittings & Sanitary', 'Pipes & Fittings', 'Water Tanks') or sub == 'Solvent Cement':
            scope = 's'
        else:
            scope = 'h'
        if sub in STRONG_SUB:
            typ = SUB_TYPE[sub]
        elif scope == 'p' and sub in PAINT_SUB_TAB:
            typ = paint_type_from_sub(sub, name)
        else:
            typ = None
        typ = typ or detect(name, '', scope) or SUB_TYPE.get(sub) or ('paint' if scope == 'p' else 'general' if scope == 'h' else 'allied')
        if scope == 'p' and sub in PAINT_SUB_TAB and sub not in ('Waterproofing',) and typ in ('tile_adhesive', 'repair_chem', 'cleaner', 'sealant', 'epoxy', 'instant', 'adhesive_wood', 'tape'):
            typ = SUB_TYPE[sub]
        # category + tab
        if scope == 'p':
            if typ in ('tile_adhesive', 'repair_chem', 'cleaner', 'sealant', 'epoxy', 'instant', 'adhesive_wood', 'tape', 'adhesive'):
                if typ == 'tape': typ = 'membrane'
                cat, tab = 'hardware', HW_TYPE_TAB.get(typ, 'chemicals')
            else:
                cat = 'paints'
                tab = (PAINT_TYPE_TAB.get(typ) if sub == 'Other Paints & Coatings' else PAINT_SUB_TAB.get(sub) or PAINT_TYPE_TAB.get(typ)) or 'specialty'
                if sub == 'Wall Putty': tab = 'primers'
                if typ in ('membrane', 'damp_proof'): tab = 'dampproof'
        elif scope == 's':
            cat = 'sanitary'
            fam = next((f for f, s in FAM.items() if typ in s), 'drainage')
            if 'PTMT' in sub and fam == 'cp': typ_note = 'ptmt'
            if fam == 'pipes' and typ in ('cpvc', 'upvc', 'swr', 'agri', 'pipe') and (re.search(r'fitting|bend|elbow|tee|coupler|socket|union|reducer|adapter|plug|cap\b|valve', name, re.I) or not re.search(r'pipe', name, re.I)):
                fam = 'fittings'
            tab = fam
        else:
            cat = 'hardware'
            if sub == 'Painting Tools': cat, tab = 'paints', 'specialty'
            else: tab = HW_SUB_TAB.get(sub) or HW_TYPE_TAB.get(typ, 'safety')
            if cat_old == 'Waterproofing & Construction Chemicals' and sub not in ('Tile Adhesives & Grouts', 'Tiling Tools'): tab = 'chemicals'
            if cat_old == 'Adhesives & Sealants': tab = 'adhesives'
        group = sub
        if p['brand'] == 'Arygold' and re.match(r'ARY-74[0-2]\d', p.get('image') or ''): group = 'Prime PTMT Collection'
        if group == 'PTMT Taps – Royal Collection': group = 'Prime PTMT Collection'
        img = p.get('image') or ''
        if 'placeholder' in (p.get('image_type') or '') or img.startswith('CARD-'): img = ''
        if not img and p.get('image_url'): img = p['image_url']
        nid = re.sub(r'-rate-chart', '', p['id'])
        if nid != p['id']: ALIAS[p['id']] = nid
        it = dict(id=nid, name=name, brand=brand, category=cat, tab=tab, group=group, type=typ,
                  ptmt=('PTMT' in sub or 'PTMT' in group), variants=clean_variants(p.get('packs', []), p.get('shades', 0)),
                  shades=p.get('shades', 0) or 0, image=img, imageKind=('photo' if img and not img.startswith('http') else 'official' if img else 'none'),
                  pageImage=(p.get('image_type') == 'Catalogue page'), official=p.get('official') or '', problems=p.get('problems') or '', color=p.get('color') or '#14213d',
                  shape=p.get('shape') or 'box', source='Earlier product lists')
        items.append(it)

    # ---------- new catalogue items
    for x in new:
        name = tidy_name(x['name'])
        code = x['code']
        iid = slug(f"{x['brand']}-{name}-{code}") if code not in name else slug(f"{x['brand']}-{name}")
        while iid in seen: iid += '-2'
        seen.add(iid)
        typ = detect(name, x['group'], 's') or 'allied'
        ptmt = bool(re.search(r'PTMT|PP Taps', x['group']))
        fam = next((f for f, s in FAM.items() if typ in s), 'drainage')
        variants = list(x['variants'])
        variants.insert(0, f'Model {code}')
        it = dict(id=iid, name=name, brand=x['brand'], category='sanitary', tab=fam, group=x['group'], type=typ, ptmt=ptmt, variants=variants, shades=0,
                  image=x['image'], imageKind=('photo' if x['image'] else 'none'), pageImage=False, official='', problems='', color={'ACS': '#1f8fd6', 'Aexolla': '#1aa3c8', 'Arygold': '#b8862b'}[x['brand']],
                  shape='box', source=x['source'], code=code)
        items.append(it)
        if x['brand'] == 'Arygold' and code in ('4542', '4303', '4316', '4139', '4154', '4220', '9802', '9803', '9811', '4901'):
            rv(it, 'Name in the Oct-2026 list is short (e.g. "Square", "Plumber"); type was inferred from the catalogue page – please confirm.')
        if x['brand'] == 'Arygold' and not x['image']:
            rv(it, 'No clear photo in the PDF for this code – shown with a branded placeholder.')
        if x['brand'] == 'Aexolla' and x['variants'] and re.search(r'x', ' '.join(x['variants'])) and x['group'] not in ('Showers & Health Faucets',):
            pass

    # ---------- review: generic / code-like names
    for it in items:
        if it['type'] in GENERIC: rv(it, 'Could not identify the exact product type from the name – a safe general description is shown.')
        elif it['source'] == 'Earlier product lists' and CODEY.search(it['name']): rv(it, 'Name looks like a short catalogue code – please give us the full product name.')

    # ---------- tags
    for it in items:
        t = T[it['type']]
        tags = {it['brand'].lower(), it['group'].lower(), CATS[it['category']]['name'].lower(), dict(CATS[it['category']]['tabs'])[it['tab']].lower()}
        tags |= set(t['tags'].split())
        tags |= set(w.strip() for w in it['problems'].split(',') if w.strip())
        if it['ptmt']: tags |= {'ptmt', 'plastic tap'}
        words = set()
        for t_ in tags:
            words |= {w for w in re.findall(r"[a-z0-9+.]+", t_.lower()) if len(w) > 1 and w not in STOP}
        it['tags'] = ' '.join(sorted(words))
    return items, review

def compose(it):
    """Full customer-facing text for one product (used for products.json and static pages)."""
    t = T[it['type']]
    what = t['what']
    feats = list(t['feats'])
    if it['ptmt']:
        what = what + ' This model is made of PTMT / engineering plastic – rust-free and light.'
        feats = [f for f in feats if 'chrome' not in f.lower() and 'chrome' not in f] + ['Rust-free plastic (PTMT) body', 'Light weight and economical']
    if re.search(r'SS ?304', it['group'] + it['name']): feats.append('Stainless steel (SS 304) collection')
    extra = []
    if it['group'] and it['group'] not in ('Other Paints & Coatings',) and not it['group'].endswith('s') or 'Collection' in it['group'] or 'Range' in it['group'] or 'Series' in it['group']:
        extra.append(f"Part of the {it['brand']} {it['group']}." if it['group'] and not it['group'].lower().startswith(it['brand'].lower()) else '')
    if it['shades'] and it['shades'] > 1: extra.append('Available in many shades – we tint your exact colour at the shop.')
    desc = ' '.join([what] + [e for e in extra if e])
    short = what.split('. ')[0].rstrip('.') + '.'
    return dict(shortDescription=short, description=desc, applications=t['apps'], howToUse=t['how'], features=feats)

def main():
    items, review = build()
    full = []
    for it in items:
        c = compose(it)
        rec = dict(id=it['id'], name=it['name'], brand=it['brand'], category=CATS[it['category']]['name'], categoryKey=it['category'],
                   subcategory=dict(CATS[it['category']]['tabs'])[it['tab']], subcategoryKey=it['tab'], group=it['group'], variants=it['variants'],
                   image=('/img/' + it['image'] if it['image'] and not it['image'].startswith('http') else it['image']), **c, tags=it['tags'].split(' '))
        full.append(rec)
    blob = json.dumps(full, ensure_ascii=False)
    bad = re.findall(r'₹|\bMRP\b|M\.R\.P|\bDPL\b|net rate', blob, re.I)
    assert not bad, bad[:5]
    json.dump(full, open(P('data/sources/full_catalogue.json'), 'w'), ensure_ascii=False, indent=1)
    # compact catalogue for the site
    types = {k: dict(i=v['icon'], w=v['what'], a=v['apps'], h=v['how'], f=v['feats']) for k, v in T.items()}
    tabs = {k: dict(n=v['name'], t=v['title'], tabs=[dict(k=a, n=b) for a, b in v['tabs']]) for k, v in CATS.items()}
    comp = []
    for it in items:
        r = [it['id'], it['name'], it['brand'], it['category'], it['tab'], it['group'], it['type'], it['variants'], it['image'], it['tags']]
        flags = (1 if it['ptmt'] else 0) | (2 if it['pageImage'] else 0) | (4 if it['shades'] > 1 else 0)
        r += [flags, it['color'], it['official'], it['shape']]
        comp.append(r)
    json.dump(dict(v=1, types=types, cats=tabs, fields=['id', 'n', 'b', 'c', 't', 'g', 'k', 'v', 'i', 'tg', 'fl', 'col', 'off', 'sh'], items=comp),
              open(P('data/sources/full_catalog_compact.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    # report
    cnt = collections.Counter((it['category'], it['tab']) for it in items)
    rep = dict(total=len(items), perCategory={CATS[c]['name']: sum(n for (cc, _), n in cnt.items() if cc == c) for c in CATS},
               perTab={f"{CATS[c]['name']} › {dict(CATS[c]['tabs'])[t]}": n for (c, t), n in sorted(cnt.items())},
               perBrand=dict(collections.Counter(it['brand'] for it in items).most_common()),
               withPhoto=sum(1 for it in items if it['image']), needsReview=review)
    json.dump(rep, open(P('data/sources/full_report.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'needsReview'}, indent=1, ensure_ascii=False))
    print('needs review:', len(review), collections.Counter(r['reason'][:40] for r in review))

if __name__ == '__main__':
    main()
