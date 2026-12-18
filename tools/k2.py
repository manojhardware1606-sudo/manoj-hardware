"""K2 (Konkem Industries) range for the Fix & Waterproof page: product names, uses taken from the K2 product list the shop received;
pack photos from K2's official website (konkem.com). Only names, uses and photos are used – no prices,
pack rates or tax figures. Writes data/k2.json and img/k2/*.webp."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'imgkit'))
from studio import from_rgba, big

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SRC = P('data/sources/k2')
OUT = P('img/k2'); os.makedirs(OUT, exist_ok=True)

NOTE = 'K2 product names and uses are from the K2 (Konkem Industries) product list; pack photos are from K2’s official website, konkem.com. Uses are general guidance – ask us for the right product for your job.'

# id, range (Fix & Waterproof shelf), name, source image, tagline, features, best-for
ITEMS = [
    # roof & terrace
    ('k2-smartcoat', 'fw-roof', 'K2 Smartcoat', 'p2_620', 'Fibre-reinforced, highly flexible acrylic waterproof coating for terraces.',
     ['Ready to use', 'Bridges cracks up to 2 mm', 'Fungus and algae resistant', 'Decorative, strong membrane coat'], ['Terrace and roof waterproofing', 'Old roofs with fine cracks']),
    ('k2-sealcoat', 'fw-roof', 'K2 Sealcoat', 'p1_357', 'Transparent, UV-resistant coating for terrace waterproofing.',
     ['Single component, ready to use', 'Transparent finish', 'Sticks well to china-mosaic chips'], ['Terraces finished with china mosaic or tiles', 'Waterproofing without changing the look']),
    ('k2-heat-guard', 'fw-roof', 'K2 Heat Guard', 'p2_616', 'Heat-insulating elastomeric coating for roofs and outside walls.',
     ['Reflects heat to help keep rooms cooler', 'Elastomeric, waterproof film'], ['Top-floor rooms that get hot in summer', 'Roofs, terraces and exterior walls']),
    ('k2-polycrete', 'fw-roof', 'K2 Polycrete', 'p1_353', 'Acrylic polymer coating for cementitious waterproofing – effective and economical.',
     ['Single component', 'Mixed with cement for a flexible waterproof coat'], ['Terrace and chajja', 'Masonry walls and bathroom sunken areas']),
    ('k2-wm-proof', 'fw-roof', 'K2 WM Proof', 'p1_365', 'Ready-to-use, polymer-modified bitumen liquid waterproofing membrane.',
     ['High-performance bitumen emulsion', 'Ready to use'], ['Foundations and below-ground walls', 'Masonry, concrete, cement block and wood']),
    ('k2-bituseal', 'fw-roof', 'K2 Bituseal Tape', 'p5_1417', 'Self-adhesive, UV-resistant bitumen tape for sealing joints and cracks.',
     ['Peel and stick', 'Comes in 50 mm and 100 mm widths'], ['Roof sheet joints and overlaps', 'Gutters, parapet joints and cracks']),
    # wall damp
    ('k2-dampcoat', 'fw-damp', 'K2 Dampcoat', 'p2_632', 'Microfibre-reinforced elastomeric waterproof coating for walls.',
     ['Flexible, elastomeric film', 'Microfibre reinforced'], ['Outside walls that let rain in', 'Walls with hairline cracks']),
    ('k2-elastomeric', 'fw-damp', 'K2 Elastomeric', 'p2_618', 'Decorative, flexible waterproof coating for exterior walls.',
     ['Single component, ready to use', 'Flexible and decorative'], ['Exterior walls facing heavy rain']),
    ('k2-hydroseal', 'fw-damp', 'K2 Hydroseal', 'p2_626', 'Waterproof coat applied before putty to cut down wall dampness.',
     ['Goes on before putty and paint'], ['Inside walls with damp patches', 'New plaster before painting']),
    ('k2-expel-swr', 'fw-damp', 'K2 Expel SWR', 'p2_614', 'Colourless silicone water repellent – keeps water out without changing the look.',
     ['Colourless', 'Silicone based'], ['Exposed RCC and cement surfaces', 'Natural stone and brick facades']),
    ('k2-krack-seal', 'fw-damp', 'K2 Krack Seal / Paste', 'p5_1413', 'Ready-to-use powder and paste for filling cracks in plaster.',
     ['Powder and ready paste options', 'Non-shrink', 'Low VOC'], ['Cracks in plaster before painting']),
    ('k2-uniprime', 'fw-damp', 'K2 Uniprime', 'p2_624', 'Efflorescence-resistant waterproof primer for cement surfaces.',
     ['Polymer-based surface stabiliser'], ['Walls with white salt marks', 'Primer under exterior paint']),
    # bathroom & tank
    ('k2-brushgard', 'fw-bath', 'K2 Brushgard', 'p1_72', 'Two-part polymer-modified waterproof coating for wet areas.',
     ['Non-toxic', 'Prevents carbonation and chloride attack', 'Water repellent for wet areas'], ['Water tanks and swimming pools', 'Terrace gardens and bathrooms']),
    ('k2-flexigard', 'fw-bath', 'K2 Flexigard', 'p2_630', 'High-performance, flexible cementitious waterproof coating.',
     ['Two-part polymer cement coating', 'Flexible and non-toxic'], ['Bathrooms and balconies before tiling', 'Water tanks and wet areas']),
    ('k2-bond-sbr', 'fw-bath', 'K2 Bond SBR', 'p1_355', 'SBR latex – waterproofing coat, bonding agent and polymer mortar in one.',
     ['Bonds old and new concrete', 'Makes polymer-modified repair mortar'], ['Bathrooms, ceilings and terraces', 'Repairs and plaster patching']),
    ('k2-lignoproof', 'fw-bath', 'K2 Lignoproof Plus', 'p1_367', 'Integral waterproofing liquid added to concrete and mortar.',
     ['Mixed into the cement while building', 'Conforms to IS 2645'], ['Slabs, sunken areas and water tanks', 'Exterior and interior plaster']),
    ('k2-conproof', 'fw-bath', 'K2 Conproof Plus', 'p1_351', 'Integral waterproofing liquid admixture for concrete and mortar.',
     ['Suitable for all types of concrete', 'Conforms to IS 2645'], ['New construction: slabs, plaster and tanks']),
    # leaks
    ('k2-insta-plug', 'fw-leak', 'K2 Insta Plug LD', 'p5_1371', 'Quick-setting plugging compound – stops running water instantly.',
     ['Mixed with cement', 'Strong adhesion, high early strength', 'For emergency repairs'], ['Leaking tanks, basements and pipe entry points']),
    ('k2-polyseal', 'fw-leak', 'K2 Polyseal 21G / 21P', 'p5_1267', 'Two-part polysulphide sealant for joints.',
     ['Dust, heat and water resistant', 'Fast curing', 'Sticks to most common surfaces'], ['Expansion joints in floors and walls', 'Joints around tanks and pipes']),
    # tile & stone
    ('k2-newfix', 'fw-tile', 'K2 Newfix', 'p3_972', 'Non-shrink polymer tile adhesive for floors and walls.',
     ['Polymer modified', 'Non-shrink'], ['Floor tiles on PCC', 'Ceramic and porcelain wall tiles']),
    ('k2-unifix', 'fw-tile', 'K2 Unifix', 'p3_974', 'Tile adhesive for ceramic and vitrified tiles – including tile on tile.',
     ['No curing needed', 'Walls and floors'], ['Tile-on-tile renovation', 'Ceramic and vitrified tiles']),
    ('k2-superfix', 'fw-tile', 'K2 Superfix', 'p3_915', 'Premium polymer-modified adhesive for vitrified tiles and natural stone.',
     ['For all types of tile and stone', 'Interior and exterior'], ['Large vitrified tiles', 'Stone on walls and floors']),
    ('k2-ultrafix', 'fw-tile', 'K2 Ultrafix', 'p3_919', 'Heavy-duty adhesive for tile, stone, marble and granite.',
     ['High-strength bond', 'Grey and white'], ['Granite and marble, inside and outside']),
    ('k2-white-gta', 'fw-tile', 'K2 White GTA', 'c-gta', 'White polymer adhesive for glass mosaic, glass tiles and marble.',
     ['White cement based – no grey shadow', 'Exterior and interior walls'], ['Glass mosaic in pools and bathrooms', 'White marble']),
    ('k2-tilefix', 'fw-tile', 'K2 Tilefix', 'p3_926', 'Ready-to-use polymer-modified tile adhesive.',
     ['No curing needed', 'Easy to mix and apply'], ['Everyday wall and floor tiling']),
    ('k2-whitefix', 'fw-tile', 'K2 Whitefix', 'p3_928', 'General-purpose white tile adhesive.',
     ['No curing needed', 'Non-shrink and crack resistant'], ['Light-coloured tiles and stone']),
    ('k2-jaylastic-t', 'fw-tile', 'K2 Jaylastic T', 'p4_1149', 'Two-part PU adhesive that fixes tile, stone or marble on any surface.',
     ['Highly flexible', 'Sticks to almost any surface'], ['Tiles on wood, metal or old tiles', 'Wall cladding']),
    ('k2-epoxyfil-tjf', 'fw-tile', 'K2 Epoxyfil TJF', 'p3_932', 'Three-part epoxy tile grout – stain-free, acid-proof and anti-bacterial.',
     ['Many colours to match your tiles', 'Stain-free, easy to clean joints'], ['Kitchens, bathrooms and floors']),
    ('k2-epoxyfil-2k', 'fw-tile', 'K2 Epoxyfil 2K Plus', 'p3_930', 'Two-part epoxy joint filler for 2–20 mm joints.',
     ['White, ivory, dark brown, dark grey and more'], ['Floor and wall tile joints']),
    ('k2-colorfil', 'fw-tile', 'K2 Colorfil TJF', 'p3_938', 'Coloured powder grout for filling tile joints.',
     ['20 colours', 'Waterproof and mild-acid resistant'], ['All types of tile joints']),
    ('k2-glitter', 'fw-tile', 'K2 Glitter', 'p3_936', 'Gold, silver and copper glitter to mix into epoxy grout.',
     ['Mixes into Epoxyfil grout'], ['Designer tile joints with a sparkle']),
    ('k2-jaymastic', 'fw-tile', 'K2 Jaymastic', 'p4_1145', 'Filler, sealer and glue for marble, granite and stone.',
     ['Solid and liquid types', 'Ivory, white and neutral'], ['Filling joints, cracks and pinholes in stone', 'Seamless-looking stone joints']),
    ('k2-tileoadd', 'fw-tile', 'K2 Tileoadd', 'p4_1151', 'Liquid additive for tile adhesive, cement slurry and grout.',
     ['Better durability and stronger bond'], ['Mixing with tile adhesive or cement slurry']),
    ('k2-tile-tools', 'fw-tile', 'K2 Tile Tools', 'p4_1081', 'Tile spacers, leveller and wedge, notched trowel, grout spreader, grout saw and silicone applicator kit.',
     ['Spacers and wedges keep joints even', 'Leveller keeps tiles flat', 'Notched trowel spreads adhesive evenly', 'Grout saw removes old grout'], ['Neat, level tiling at home or on site']),
    ('k2-chromeclean', 'fw-tile', 'K2 Chromeclean', 'p4_1173', 'Low-VOC spray cleaner for CP fittings and steel taps.',
     ['Ready to use'], ['Taps, faucets, basins and steel fittings']),
    ('k2-soft-clean', 'fw-tile', 'K2 Soft Clean', 'p4_1147', 'Acid-free cleaner for tiles, marble and granite.',
     ['Acid-free, quick acting'], ['Regular cleaning of marble and tiles']),
    ('k2-multi-clean', 'fw-tile', 'K2 Multi Clean', 'p4_1175', 'Acidic cleaner for tiles, concrete and toilets.',
     ['Removes cement stains'], ['Cleaning new tiles after fixing', 'Toilets and concrete surfaces']),
    # concrete, plaster & repair
    ('k2-wall-putty', 'fw-build', 'K2 Wall Putty', 'p4_1143', 'White-cement wall putty for inside and outside walls.',
     ['Straight on plaster, concrete and AAC blocks'], ['Smooth walls before painting']),
    ('k2-blockfix', 'fw-build', 'K2 Blockfix', 'p4_1198', 'Thin-layer adhesive for fixing AAC and concrete blocks.',
     ['No curing needed'], ['AAC block walls']),
    ('k2-confibre', 'fw-build', 'K2 Confibre', 'p2_628', 'Fibre reinforcement that prevents cracks in plaster and concrete.',
     ['Increases strength'], ['Plaster, screed and concrete']),
    ('k2-primecrete', 'fw-build', 'K2 Primecrete', 'p1_363', 'Styrene-acrylic waterproof coating, applied by brush or spray.',
     ['Brush or spray'], ['Concrete and plaster surfaces']),
    ('k2-bitucoat', 'fw-build', 'K2 Bitucoat', 'p1_361', 'Bituminous anti-corrosive waterproof coating.',
     ['Excellent adhesion'], ['Concrete, wood and metal']),
    ('k2-metaprime', 'fw-build', 'K2 Metaprime WT', 'p2_622', 'Water-based anti-corrosive primer for metal.',
     ['Water based'], ['Grills, gates and iron furniture', 'Steel used in construction']),
    ('k2-japoxy-ec', 'fw-build', 'K2 Japoxy EC', 'p2_634', 'Epoxy coating for steel and concrete.',
     ['Resists oil, grease, water and chemicals', 'Anti-bacterial and anti-fungal'], ['Industrial floors and tanks', 'Steel structures']),
    ('k2-resibond-er', 'fw-build', 'K2 Resibond ER', 'p5_1265', 'Epoxy bonding agent for joining new concrete to old.',
     ['High bond strength', 'Long overlay time'], ['Concrete repairs and extensions']),
    ('k2-resigrout', 'fw-build', 'K2 Resigrout', 'p5_1329', 'Polyester resin anchoring grout for bars and bolts.',
     ['Two-component'], ['Fixing rebars and anchor bolts in concrete']),
    ('k2-grout-nsff', 'fw-build', 'K2 Grout NSFF', 'c-grout', 'Free-flow, high-strength precision grout.',
     ['Non-shrink', 'Free flowing'], ['Machine bases, base plates and gaps under columns']),
]

PHOTO = {'k2-tile-tools'}  # in-use photo, not a pack: keep the scene, just square it


def main():
    items = []
    for i, r, name, img, tag, feat, best in ITEMS:
        src = os.path.join(SRC, 'web', i + '.png')  # official pack shot from konkem.com
        out = os.path.join(OUT, i + '.webp')
        if not os.path.exists(out):
            if i in PHOTO:
                im = big(src); s = min(im.size)
                im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((1000, 1000))
                im.save(out, quality=82)
            else:
                from_rgba(src, out, 1000, 1000, fill=0.78)
        items.append(dict(id=i, name=name, brand='K2', brandShort='K2', range=r, tagline=tag, features=feat, best=best,
                          image=f'/img/k2/{i}.webp', w=1000, h=1000, gallery=[], stage='studio', accent='#0d5c63'))
        print(i)
    json.dump(dict(key='k2', brand='K2', items=items, note=NOTE), open(P('data/k2.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
