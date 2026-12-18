"""Pipes & Plumbing data: Astral + Finolex ranges (names and descriptions from astralpipes.com / finolexpipes.com),
pack photos turned into light studio shots. Writes data/pipes.json and img/pipes/*.webp. No prices anywhere."""
import json, os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'imgkit'))
from studio import studio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SRC = P('data/sources/pipes/img')
OUT = P('img/pipes'); os.makedirs(OUT, exist_ok=True)

RANGES = [
    ['pp-hot', 'Hot & cold water lines', 'CPVC and PPR – for geyser lines, bathrooms and kitchens where hot water runs.'],
    ['pp-cold', 'Cold water & tank lines', 'Lead-free uPVC – for overhead-tank lines, taps and drinking-water supply.'],
    ['pp-drain', 'Drainage & SWR', 'Soil, waste and rain-water pipes – for toilets, bathrooms, kitchens and roof drains.'],
    ['pp-bore', 'Borewell & submersible', 'Column pipes for submersible pumps and casing pipes for the bore.'],
    ['pp-agri', 'Farm & garden', 'Pressure pipes for agriculture and irrigation lines.'],
    ['pp-tank', 'Water tanks', 'Multi-layer roof tanks for clean, hygienic storage.'],
    ['pp-join', 'Valves & solvent cement', 'Ball valves and the right solvent cement for each pipe.'],
]

AS = 'Product names and descriptions are from Astral Pipes’ official website (astralpipes.com).'
FI = 'Product names and descriptions are from Finolex Pipes’ official website (finolexpipes.com).'

ITEMS = [
    # id, brand, range, name, img, crop_top, tagline, features, best
    ('ast-cpvc-pro', 'Astral', 'pp-hot', 'Astral CPVC Pro', 'a-cpvc.png', 0,
     'CPVC hot & cold water plumbing system – Astral’s pipes and fittings for reliable, long-lasting plumbing.',
     ['Made for hot and cold water', 'Pipes with matching fittings and brass-threaded adaptors'],
     ['Geyser and solar-heater lines', 'Bathroom and kitchen concealed plumbing', 'Whole-house water supply in new homes']),
    ('ast-hytherm-ppr', 'Astral', 'pp-hot', 'Astral Hytherm PPR', 'a-hytherm.png', 0,
     'Hytherm PPR – a hot & cold water plumbing system with heat-fused joints.',
     ['PPR pipes and fittings for hot and cold water'],
     ['Hot and cold water lines in homes', 'Projects that prefer fusion-welded joints']),
    ('fin-cpvc', 'Finolex', 'pp-hot', 'Finolex CPVC Pipes & Fittings', 'f-cpvc.jpg', 0,
     'Finolex’s premium CPVC range – perfect for hot and cold water, and made to withstand higher temperatures than other plastic piping.',
     ['Manufactured using lead-free compounds', 'UV stabilised', 'Leak-proof joints, free from corrosion', 'Certified by BIS, CIPET and CFTRI'],
     ['Homes, high-rise buildings and hotels', 'Hospitals, schools and institutes', 'Hot water from geysers and solar heaters']),
    ('ast-aquarius', 'Astral', 'pp-cold', 'Astral Aquarius uPVC', 'a-aquarius.webp', 0,
     'Lead-free uPVC piping for potable (drinking) water.',
     ['Lead-free', 'Fire resistant and chemical resistant', 'Easy to install'],
     ['Overhead tank to taps', 'Cold water lines in homes and shops', 'Drinking-water supply lines']),
    ('fin-astm', 'Finolex', 'pp-cold', 'Finolex ASTM Pipes & Fittings', 'f-astm.png', 0,
     'Finolex ASTM pipes – made with high-grade raw material for carrying and distributing water in homes.',
     ['Pipes with a full set of fittings'],
     ['Cold water supply in homes', 'Tank lines and taps']),
    ('ast-drainmaster', 'Astral', 'pp-drain', 'Astral Drainmaster SWR', 'a-drainmaster.png', 0,
     'Superior PVC SWR drainage system – for efficient waste disposal without blockage or leaks.',
     ['Soil, waste and rain-water (SWR) pipes and fittings'],
     ['Toilet and bathroom drainage', 'Kitchen waste lines', 'Rain-water down pipes']),
    ('ast-drain-pro', 'Astral', 'pp-drain', 'Astral Drain Pro SWR', 'a-swr.jpeg', 0.3,
     'Advanced PP SWR system with 3-layer technology – designed for efficient waste management in homes and buildings.',
     ['3-layer technology', 'Designed to be durable and leak-proof'],
     ['Residential and commercial drainage', 'Multi-storey building stacks']),
    ('ast-silencio', 'Astral', 'pp-drain', 'Astral Silencio Low-Noise', 'a-silencio.jpeg', 0.3,
     'High-density, low-noise PP drainage – enjoy a quieter home.',
     ['Noise-reducing drainage pipes', 'Easy installation'],
     ['Bedrooms and living areas near drain stacks', 'Apartments and hotels']),
    ('fin-swr', 'Finolex', 'pp-drain', 'Finolex SWR Pipes & Fittings', 'f-swr.png', 0,
     'Finolex SWR pipes and fittings – made for efficient removal of waste in the drainage system.',
     ['High-grade raw material'],
     ['Toilet, bathroom and kitchen drainage', 'Rain-water pipes']),
    ('ast-borewell', 'Astral', 'pp-bore', 'Astral Bore-well Column Pipes', 'a-borewell.jpg', 0,
     'Lead-free uPVC column pipes for submersible pumps.',
     ['Lead-free and free from heavy metals – for pure, safe water'],
     ['Lowering a submersible pump into the bore', 'Homes, farms and buildings with a borewell']),
    ('ast-casewell', 'Astral', 'pp-bore', 'Astral Case-Well Casing Pipes', 'a-casewell.png', 0,
     'uPVC casing pipes for borewells, in plain and screen (slotted) types.',
     ['Plain and screen/slotted types', 'Used for casing in ground-water percolation'],
     ['Lining a new borewell', 'Keeping soil and stones out of the bore']),
    ('fin-column', 'Finolex', 'pp-bore', 'Finolex Column Pipes', 'f-column.png', 0,
     'PVC-U column pipes for drawing water from bore wells.',
     ['Lead-free compound', 'Made on advanced CNC machines'],
     ['Submersible pump installations', 'Home and farm borewells']),
    ('fin-casing', 'Finolex', 'pp-bore', 'Finolex Casing Pipes', 'f-casing.png', 0,
     'Casing and ribbed screen pipes from a special lead-free PVC-U compound.',
     ['Ideal for hard, salty, sandy or chemically aggressive water'],
     ['Lining a new borewell']),
    ('ast-aquasafe', 'Astral', 'pp-agri', 'Astral Aquasafe', 'a-aquasafe.png', 0,
     'Lead-free uPVC pressure piping system for agriculture.',
     ['Leak-proof performance, high strength and long-lasting'],
     ['Irrigation main lines', 'Farm water supply from pump to field']),
    ('fin-agri', 'Finolex', 'pp-agri', 'Finolex Agriculture Pipes', 'f-agri.webp', 0,
     'An extensive range of PVC-U pressure pipes and fittings designed for agriculture.',
     ['Pipes with matching fittings'],
     ['Irrigation and farm water lines']),
    ('ast-cleo', 'Astral', 'pp-tank', 'Astral Cleo 4-Layer Tank', 'a-cleo.png', 0,
     '4-layer water tank with Anti-Viral Copper Shield – UV protection and a food-grade inner layer.',
     ['4 layers', 'Anti-Viral Copper Shield', 'UV protection and food-grade inner layer', 'Available in multiple sizes'],
     ['Roof-top tanks for homes', 'Hygienic drinking-water storage']),
    ('ast-vito', 'Astral', 'pp-tank', 'Astral Vito 3-Layer Tank', 'a-vito.png', 0,
     '3-layer water tank with Anti-Viral Copper Shield for hygienic, safe storage.',
     ['3 layers', 'Anti-Viral Copper Shield'],
     ['Roof-top tanks for homes']),
    ('ast-sylo', 'Astral', 'pp-tank', 'Astral Sylo 2-Layer Tank', 'a-sylo.png', 0,
     '2-layer roto-moulded water tank – strong construction for long-lasting use.',
     ['2 layers, roto-moulded'],
     ['Everyday home water storage']),
    ('ast-ball-valve', 'Astral', 'pp-join', 'Astral Ball Valves', 'a-valve.jpeg', 0,
     'Thermoplastic true-union ball valves for reliable shut-off.',
     ['Corrosion-resistant', 'Easy to install'],
     ['Main shut-off on tank and pump lines', 'Isolating a section of plumbing for repair']),
    ('fin-cpvc-cement', 'Finolex', 'pp-join', 'Finolex CPVC Solvent Cement', 'f-cpvc-orange.png', 0,
     'Orange heavy-bodied solvent cement for CPVC hot & cold water pipes.',
     ['Made under licence from Invogue Labs Inc., USA'],
     ['Joining CPVC pipes and fittings']),
    ('fin-pvcu-cement', 'Finolex', 'pp-join', 'Finolex PVC-U Solvent Cement', 'f-primer.png', 0,
     'Clear, medium-bodied solvent cement for PVC-U plumbing up to 50 mm.',
     ['Clear, medium bodied', 'Heavy-duty version for pipes above 50 mm'],
     ['Joining uPVC water-line pipes and fittings']),
]


def main():
    items = []
    for i, b, r, name, img, crop, tag, feat, best in ITEMS:
        src = os.path.join(SRC, img)
        if crop:
            im = Image.open(src).convert('RGB'); w, h = im.size
            src2 = os.path.join(SRC, f'crop{int(crop*100)}-' + os.path.splitext(img)[0] + '.png')
            im.crop((0, int(h * crop), w, h)).save(src2); src = src2
        out = os.path.join(OUT, i + '.webp')
        if not os.path.exists(out):
            studio(src, out, 1000, 1000, fill=0.78)
        items.append(dict(id=i, name=name, brand=b, brandShort=b, range=r, tagline=tag, features=feat, best=best,
                          image=f'/img/pipes/{i}.webp', w=1000, h=1000, gallery=[], stage='studio',
                          accent='#0b5aa6' if b == 'Astral' else '#c8102e'))
        print(i)
    json.dump(dict(key='pipes', brand='Pipes', ranges=RANGES, items=items, notes={'Astral': AS, 'Finolex': FI}),
              open(P('data/pipes.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
