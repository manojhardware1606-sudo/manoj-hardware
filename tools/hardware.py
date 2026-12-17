#!/usr/bin/env python3
"""Hardware segment: Builder 2026 tools and abrasives (poster photos from the Builder Catalogue 2026)
plus everyday hardware from the Jilani Enterprises catalogue. Uses are general trade knowledge – no specs invented.

Sources (not committed, the repo is public): the Builder Catalogue 2026 PDF and data/sources/img_archive (Jilani photos).
Run: python3 tools/hardware.py [path-to-builder-pdf]   -> img/hw/*.webp + data/hardware.json
"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit.studio import studio
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
ARCH = P('data/sources/img_archive')

SHELVES = [
    ['cutting', 'Cutting & Grinding', 'Wheels, blades and discs for metal, tile, marble, granite and wood.'],
    ['drilling', 'Drilling & Fixing', 'Bits, hole saws, chucks, plugs and fasteners for a firm fix.'],
    ['finishing', 'Sanding & Polishing', 'Abrasive papers, flap and fibre discs, polishing pads and stones.'],
    ['painting', 'Painting Tools', 'Brushes, rollers, putty knives and masking for a clean paint job.'],
    ['hand', 'Hand Tools', 'Hammers, pliers, spanners and the everyday tools of every site.'],
    ['measuring', 'Measuring & Levelling', 'Tapes, levels and level pipes for straight, true work.'],
    ['safety', 'Safety & Welding', 'Gloves, testers and welding accessories that keep hands and eyes safe.'],
    ['sealing', 'Tapes, Sealing & Chemicals', 'Thread-seal, waterproof and adhesive tapes, sealants and oils.'],
    ['gate', 'Gate, Door & Iron Fittings', 'Hinges, bolts, aldrops, nails, wire and clamps.'],
    ['site', 'Ropes, Pipes & Site Supplies', 'Garden and level pipes, ropes, brooms and site essentials.'],
]

# Builder 2026: (image key(s) from the catalogue, id, name, shelf, tagline, features, uses)
B = [
    (['p02_1'], 'metal-cutting-wheel', '4" Metal Cutting Wheel', 'cutting', 'Thin, fast and clean cuts through steel',
     ['Thin wheel for quick cuts with less burr', 'Reinforced for strength and safety', 'Fits standard 4" angle grinders'], ['Cutting steel bars and rods', 'Cutting pipes and sheets', 'Fabrication and gate work']),
    (['p03_1'], 'red-cut-off-wheel', 'Red Cut-Off Wheel', 'cutting', 'The everyday cut-off wheel for metal work',
     ['Made for steady, long-lasting cutting', 'Use on a 4" angle grinder'], ['Cutting MS angles and bars', 'Workshop and site work', 'Grill and shutter fabrication']),
    (['p05_1'], 'diamond-saw-blade-12-seg', '4" Diamond Saw Blade (12 Segment)', 'cutting', 'Best-in-class blade for stone and tile',
     ['Diamond segments for long life', 'Fits a 4" cutter / grinder'], ['Cutting granite and marble', 'Tiles and kota stone', 'Grooves in concrete for wiring']),
    (['p06_1'], 'diamond-blade-blue', 'Diamond Saw Blades', 'cutting', 'Smooth, chip-free cutting of tiles and stone',
     ['Diamond-edge blade', 'For dry cutting on a cutter / grinder'], ['Floor and wall tiles', 'Marble and granite', 'Tile fitting and flooring work']),
    (['p05_3'], 'turbo-diamond-blade', '5" Turbo Diamond Blade', 'cutting', 'Turbo rim for faster stone cutting',
     ['Turbo segment design for fast cutting', 'Larger 5" size for deeper cuts'], ['Granite and marble slabs', 'Kitchen platform cutting', 'Red brick and stone']),
    (['p09_1', 'p07_3'], 'supercut-diamond-blade', 'Supercut 4" Diamond Blade', 'cutting', 'Zero-chipping finish on tiles and marble',
     ['Thin rim for a clean edge', 'Diamond technology for long life'], ['Vitrified and ceramic tiles', 'Marble and granite edges', 'Tile and flooring contractors']),
    (['p07_2', 'p07_4'], 'tct-saw-blade', '4" TCT Wood Cutting Blade', 'cutting', 'Sharp carbide teeth for wood and ply',
     ['Tungsten carbide tipped teeth', 'Fits a 4" cutter / grinder'], ['Plywood and boards', 'Furniture and carpentry', 'Wooden frames and battens']),
    (['p18_4'], 'anchor-110-diamond-blade', 'Anchor 110 mm Diamond Wheel Blade', 'cutting', 'A trusted diamond blade for marble and granite',
     ['110 mm diamond wheel', 'Fits standard tile cutters'], ['Marble and granite', 'Tiles and stone', 'Flooring work']),
    (['p09_2'], 'grinding-wheel', '4" Grinding Wheel', 'cutting', 'Fast, aggressive grinding on metal',
     ['Thick wheel for grinding, not cutting', 'Use on a 4" angle grinder'], ['Smoothing weld joints', 'Removing burrs and rust', 'Shaping metal edges']),
    (['p19_2'], 'diamond-cup-wheel', 'Diamond Cup Wheels', 'cutting', 'Heavy-duty grinding of concrete and stone',
     ['Diamond segments on a cup body', 'For angle grinders (3" and 4")'], ['Levelling concrete and plaster', 'Removing old coatings', 'Stone and granite edges']),
    (['p20_1'], 'super-samrat-hacksaw-blade', 'Super Samrat Hacksaw Blade', 'cutting', 'The hacksaw blade for clean, straight cuts',
     ['Flexible blade that resists breaking', 'Fits standard hacksaw frames'], ['Cutting pipes and rods', 'Plumbing and electrical work', 'Household repairs']),
    (['p05_2'], 'flap-disc', 'Flap Discs', 'finishing', 'Grind and finish in one step',
     ['Overlapping abrasive flaps', 'Fits a 4" angle grinder'], ['Smoothing weld seams', 'Removing rust and paint', 'Blending and finishing metal']),
    (['p08_1'], 'buffing-wheel', '4" Buffing Wheel (16 mm)', 'finishing', 'A thick non-woven wheel for a smooth finish',
     ['16 mm thick non-woven pad', 'For angle grinders'], ['Polishing steel and SS', 'Cleaning rust and stains', 'Finishing furniture metal']),
    (['p16_1'], 'fiber-disc', 'Fiber Discs', 'finishing', 'Sanding discs in a range of grits',
     ['Several grits from coarse to fine', 'Used with a backing disc'], ['Sanding metal and wood', 'Removing paint and rust', 'Surface preparation']),
    (['p16_2'], 'pvc-backing-disc', 'PVC Backing Disc', 'finishing', 'Holds fibre discs firmly on the grinder',
     ['Flexible PVC backing pad', 'Fits standard angle grinders'], ['Fibre disc sanding', 'Furniture finishing', 'Metal surface preparation']),
    (['p22_3'], 'anchor-aluminium-oxide-roll', 'Anchor Aluminium Oxide Cloth Roll', 'finishing', 'Flexible abrasive cloth – cut to any length',
     ['Cloth-backed abrasive', 'Tear-resistant and flexible'], ['Sanding pipes and rods', 'Wood and metal finishing', 'Hand sanding curves']),
    (['p22_4'], 'abrasive-sheets', 'Premium Abrasive Sheets', 'finishing', 'Sanding sheets for a smooth surface before paint',
     ['Sheet size for hand sanding', 'Several grits'], ['Wall putty sanding', 'Wood and furniture', 'Metal before enamel']),
    (['p28_2'], 'silicon-carbide-paper', 'Silicon Carbide Waterproof Paper', 'finishing', 'Wet sanding for a glass-smooth finish',
     ['Can be used wet', 'Fine grits for finishing'], ['Car and enamel paint finishing', 'Furniture polish work', 'Metal and stone polishing']),
    (['p28_4'], 'electro-coated-waterproof-paper', 'Electro-Coated Waterproof Paper', 'finishing', 'Even-cutting waterproof abrasive paper',
     ['Evenly coated abrasive grains', 'For wet and dry sanding'], ['Putty and primer sanding', 'Wood finishing', 'Paint touch-ups']),
    (['p24_3'], 'diamond-polishing-pads', 'Diamond Polishing Pads (Surie Polex & Gribex)', 'finishing', 'Bring back the shine on granite and marble',
     ['Diamond polishing pads in grits', 'For angle grinders with a backing pad'], ['Granite and marble polishing', 'Kitchen platform edges', 'Stone restoration']),
    (['p26_3'], 'stone-polishing-wheel', 'Stone Polishing Wheel', 'finishing', 'Smooth grinding and polishing of stone',
     ['Abrasive wheel for stone', 'For angle grinders'], ['Granite and marble edges', 'Stone finishing', 'Kota stone work']),
    (['p15_3'], 'cumi-combination-stone', 'Cumi Combination Stone', 'finishing', 'Two-sided sharpening stone – coarse and fine',
     ['Coarse side to shape, fine side to sharpen'], ['Sharpening chisels and knives', 'Plane blades and tools', 'Kitchen knives']),
    (['p08_2'], 'twisted-cup-brush', '3" Twisted Cup Brush', 'finishing', 'Tightly twisted knots for tough rust',
     ['Twisted steel wire knots', 'Centred for low vibration'], ['Heavy rust removal', 'Weld cleaning', 'Paint stripping']),
    (['p08_3'], 'crimped-cup-brush', '3" Crimped Cup Brush', 'finishing', 'Crimped wire for lighter cleaning',
     ['Crimped brass-coated wire', 'Centred for low vibration'], ['Light rust and paint removal', 'Cleaning metal surfaces', 'Surface preparation']),
    (['p14_2'], 'wire-brush', 'Wire Brushes (PVC & Wooden)', 'finishing', 'Hand wire brushes for rust and dirt',
     ['Steel bristles', 'PVC or wooden handle'], ['Removing rust before paint', 'Cleaning welds', 'Scrubbing old paint']),
    (['p17_1'], 'trivs-masonry-bit', 'Trivs Masonry Drill Bits', 'drilling', 'Carbide-tipped bits for brick and concrete',
     ['Carbide tip', 'For drill machines with hammer mode'], ['Drilling walls for wall plugs', 'Fixing curtain rods and shelves', 'Brick and concrete']),
    (['p17_4'], 'trishul-bits', 'Trishul (Flat Wood) Bits', 'drilling', 'Fast, wide holes in wood',
     ['Flat spade-type wood bits', 'Range of sizes'], ['Holes in doors and furniture', 'Wiring holes in wood', 'Carpentry']),
    (['p18_1'], 'hss-drill-bits', 'HSS Drill Bits', 'drilling', 'High-speed steel bits for metal, wood and plastic',
     ['High-speed steel', 'Precise, clean holes'], ['Drilling MS sheets and angles', 'Wood and plastic', 'Fabrication work']),
    (['p19_4'], 's4-sds-bits', 'S4 SDS Hammer Drill Bits', 'drilling', 'Tough bits for rotary hammers',
     ['SDS shank for hammer drills', 'For concrete, brick and stone'], ['Concrete drilling', 'Anchor fastener holes', 'Electrical and plumbing work']),
    (['p15_4'], 'ceramic-tile-drill-bit', 'Ceramic & Tile Drill Bit', 'drilling', 'Drill tiles without cracking them',
     ['Carbide tip shaped for tiles'], ['Holes in bathroom tiles', 'Fixing accessories on tiles', 'Ceramic and porcelain']),
    (['p21_2'], 'core-drill-bit', 'Professional Core Drill Bit', 'drilling', 'Large, round holes through walls',
     ['Hollow core bit', 'For grinders / drills as marked'], ['AC and exhaust pipe holes', 'Plumbing pipe holes', 'Tiles and concrete']),
    (['p10_1'], 'hole-saw-6pc', '6 pc Hole Saw Set', 'drilling', 'Round holes in wood, ply and gypsum',
     ['Six common sizes in one set'], ['Door locks and knobs', 'Light and switch cut-outs', 'Plywood and false ceilings']),
    (['p10_2'], 'hole-saw-11pc', '11 pc Hole Saw Kit', 'drilling', 'A complete kit in a carry case',
     ['Eleven sizes with mandrel', 'Carry case included'], ['Electricians and carpenters', 'False ceiling light cut-outs', 'Wood, ply and PVC']),
    (['p27_3'], 'drill-chuck-13mm', '13 mm Drill Chuck & Key', 'drilling', 'Replacement chuck for your drill machine',
     ['13 mm capacity', 'Key included'], ['Replacing a worn chuck', 'Drill machines and drill stands', 'Workshops']),
    (['p20_3'], 'chuck-key', '13 mm Drill Chuck Key', 'drilling', 'The key that tightens your drill chuck',
     ['Steel chuck key'], ['Changing drill bits', 'Replacement for a lost key']),
    (['p21_3'], 'magnetic-nut-runner', 'Magnetic 8 mm Nut Runners', 'drilling', 'Drive roofing screws fast with your drill',
     ['Magnetic tip holds the screw'], ['Roofing sheet screws', 'Self-drilling screws', 'Fabrication work']),
    (['p23_4'], 'magnetic-nut-setter', 'Magnetic Nut Setter', 'drilling', 'Quick driving of hex-head screws',
     ['Magnetic hex socket for drills'], ['Roofing and cladding', 'Sheet metal work', 'Fabrication']),
    (['p26_1'], 'magnetic-screw-bit-holder', 'Magnetic Screw Bit Holder', 'drilling', 'Holds screwdriver bits firmly on your drill',
     ['Magnetic bit holder'], ['Driving screws with a drill', 'Furniture assembly', 'Electrical work']),
    (['p22_1'], 'wall-plug-35mm', 'Premium Wall Plug 35 mm', 'drilling', 'A firm grip for screws in walls',
     ['Strong plastic plug that expands in the hole'], ['Fixing shelves and frames', 'Curtain brackets', 'Bathroom accessories']),
    (['p18_3'], 'ab-washer-l-nut-pana', 'AB Washer, L Nut & CM4 Pana', 'drilling', 'Spare washers, nuts and spanner for grinders',
     ['Spares for angle grinders'], ['Tightening grinder wheels', 'Replacing lost nuts and washers']),
    (['p17_3'], 'angle-grinder-pana', 'Angle Grinder Pana', 'drilling', 'The flange spanner for your grinder',
     ['Fits grinder flange nuts'], ['Changing grinder wheels', 'Workshop tool box']),
    (['p20_2'], 'pvc-disc-nut', 'PVC Disc Nut', 'drilling', 'Secures backing pads on angle grinders',
     ['Zinc-plated finish', 'Secure fastening'], ['Backing disc and fibre disc work', 'Grinder spares']),
    (['p12_2'], 'paint-brush-111', '#111 Builder Paint Brush', 'painting', 'Premium bristles for a smooth coat',
     ['Synthetic bristles', 'Good paint pick-up and release', 'Easy to clean'], ['Wall emulsions and primers', 'Doors and windows', 'Touch-ups']),
    (['p12_4'], 'paint-brush-444', '#444 Paint Brush', 'painting', 'A painter’s brush for even strokes',
     ['Synthetic bristles', 'Easy to clean'], ['Enamel on doors and grills', 'Wood and metal', 'Wall edges and corners']),
    (['p12_3'], 'jyoti-brush', 'Jyoti Brush', 'painting', 'Brushes in 1" to 4" sizes',
     ['Several sizes', 'Durable bristles'], ['Wall painting', 'Primer and distemper', 'Enamel work']),
    (['p13_1'], 'paint-brush-half-inch', '½" Paint Brush', 'painting', 'Small brush for fine detail',
     ['Narrow brush for precise work', 'Comfortable grip'], ['Window frames and grills', 'Touch-ups', 'Art and detail work']),
    (['p11_5'], 'tiger-roller', 'Tiger Roller', 'painting', 'Textured roller for exterior walls',
     ['Roller for exterior painting'], ['Exterior emulsions', 'Textured finishes', 'Boundary walls']),
    (['p16_3'], 'yellow-line-roller', 'Yellow Line Paint Rollers', 'painting', 'Rollers for interior walls in 3 sizes',
     ['Roller covers in several sizes'], ['Interior emulsions', 'Ceilings', 'Large wall areas']),
    (['p28_3'], 'putty-knife', 'Builder Putty Knives', 'painting', 'Spread and scrape putty smoothly',
     ['Flexible steel blade'], ['Applying wall putty', 'Scraping old paint', 'Filling cracks and holes']),
    (['p15_1'], 'masking-tape', 'Masking Tapes', 'painting', 'Clean, sharp paint lines',
     ['Easy to tear and remove'], ['Masking edges while painting', 'Two-colour walls', 'Protecting switches and frames']),
    (['p11_2'], 'claw-hammer', 'Claw Hammer 1 lb', 'hand', 'Drive nails and pull them out',
     ['Heavy-duty head', 'Rubber grip'], ['Carpentry and furniture', 'Fixing nails in wood', 'Household repairs']),
    (['p13_3'], 'rubber-mallet', 'Rubber Mallet', 'hand', 'Tap tiles into place without damage',
     ['Rubber head', 'Strong handle'], ['Tile and stone levelling', 'Furniture assembly', 'Sheet metal shaping']),
    (['p13_2'], 'medium-pliers', 'Medium Range Pliers', 'hand', 'The pliers every tool box needs',
     ['Insulated handles', 'Cutting edge'], ['Electrical work', 'Gripping and bending wire', 'Household repairs']),
    (['p14_5'], 'crv-pliers', 'Heavy Duty CRV Pliers', 'hand', 'Chrome-vanadium steel for tough jobs',
     ['CR-V steel', 'Sharp cutting edge'], ['Electricians and fitters', 'Cutting wire', 'Site and workshop']),
    (['p24_1'], 'wire-stripper', 'Wire Stripper', 'hand', 'Strip, cut and crimp electrical wire',
     ['Strips, cuts and crimps'], ['House wiring', 'Appliance repair', 'Electricians']),
    (['p21_1'], 'caulking-gun', 'Heavy-Duty Caulking Gun', 'hand', 'Even beads of silicone and sealant',
     ['Strong steel frame', 'Smooth push rod'], ['Silicone around basins and sinks', 'Window and glass sealing', 'Sealants and adhesives']),
    (['p09_3'], 'magnetic-spirit-level', 'Magnetic Spirit Levels (4" & 12")', 'measuring', 'Straight and level, every time',
     ['Magnetic base sticks to metal', 'Easy-read vials'], ['Tiles and shelves', 'Gates and frames', 'Fixing fittings straight']),
    (['p23_2'], 'clear-level-pipe', 'Clear Level Pipe', 'measuring', 'The mason’s water level',
     ['Clear PVC tube'], ['Marking level lines on walls', 'Flooring and tiling', 'Site levelling']),
    (['p27_2', 'p27_1'], 'measuring-tape', 'Measuring Tapes', 'measuring', 'Easy-read steel measuring tapes',
     ['Lockable steel blade', 'Belt clip'], ['Home measurements', 'Carpentry and tiling', 'Site work']),
    (['p24_2'], 'voltage-tester', 'Compact Voltage Tester', 'safety', 'Check live wires safely',
     ['Live-wire detection', 'Bright indicator light'], ['Switchboards and sockets', 'Electrical repairs', 'Every tool box']),
    (['p25_3', 'p25_1'], 'cut-resistant-gloves', 'Cut-Resistant Work Gloves', 'safety', 'Protect hands from cuts and scrapes',
     ['Cut protection', 'Good grip'], ['Glass and metal handling', 'Construction sites', 'Workshops']),
    (['p25_4'], 'rubber-gloves-laxmisafe', 'Laxmisafe Rubber Gloves', 'safety', 'Waterproof gloves for wet and chemical work',
     ['Rubber gloves in sizes'], ['Cleaning and washing', 'Cement and plaster work', 'Chemicals and paints']),
    (['p26_4'], 'mini-gloves', 'Mini Gloves', 'safety', 'Light, flexible protection for everyday work',
     ['Durable and flexible', 'Good grip'], ['Household cleaning', 'Gardening', 'Painting']),
    (['p19_3'], 'fingertip-gloves', 'Fingertip Gloves', 'safety', 'Protect fingertips, keep your feel',
     ['Finger caps', 'Flexible'], ['Masonry and tiling', 'Sanding and polishing', 'Sorting and packing']),
    (['p10_3'], 'welding-holders', 'Welding Holders', 'safety', 'Mini, Renault, Hi-Speed and Copper King holders',
     ['Several models for different currents'], ['Arc welding', 'Gate and grill fabrication', 'Workshops']),
    (['p14_4'], 'a2-ptfe-tape', 'A2 PTFE Thread Sealing Tape', 'sealing', 'Leak-proof threaded joints',
     ['100% PTFE tape'], ['Taps and pipe threads', 'Plumbing fittings', 'Gas and water connections']),
    (['p23_1'], 'waterproof-tape', 'Heavy-Duty Waterproof Tape', 'sealing', 'Stops leaks on roofs, pipes and joints',
     ['Strong adhesive', 'Weather resistant'], ['Roof sheet joints', 'Pipe leaks', 'Water tank cracks']),
    (['p11_3'], 'centring-tape', 'Centring Tape', 'sealing', 'Strong tape for shuttering and centring work',
     ['Strong adhesive', 'Tight grip'], ['Shuttering joints', 'Construction sites', 'Packing']),
    (['p27_4'], 'binding-twines', 'Construction Binding Twines', 'site', 'Strong twines for site work',
     ['Strong and durable'], ['Line marking for masons', 'Tying and binding', 'Packing']),
]

# Jilani Enterprises catalogue: (id, name, shelf, [JE photo numbers], tagline, uses)
J = [
    ('garden-pipes', 'Garden Pipes', 'site', [3, 4, 6, 25], 'Braided, zebra and coated garden pipes', ['Gardening and lawns', 'Car and floor washing', 'Water tank filling']),
    ('water-level-pipe', 'Water Level & Braided Pipe', 'site', [1, 2], 'Clear pipes for level marking and water lines', ['Mason’s level marking', 'Water connections', 'Site work']),
    ('suction-pipe', 'Suction Pipe', 'site', [5], 'Reinforced pipe for pumps', ['Water pumps and motors', 'Draining water', 'Agriculture']),
    ('ropes', 'Ropes – Nylon, Polyester & Coir', 'site', [7, 8, 14, 21], 'Strong ropes for every tying job', ['Tying and packing', 'Loading and shifting', 'Site and household use']),
    ('sutli-niwar', 'Sutli & Niwar Rolls', 'site', [9, 12, 13], 'Twine and niwar tapes', ['Packing and tying', 'Cots and charpai', 'Household use']),
    ('tagari', 'PVC Tagari', 'site', [10], 'The mason’s carrying pan', ['Carrying cement and sand', 'Mixing mortar', 'Site work']),
    ('jhadu', 'Phool & Seekh Jhadu', 'site', [23, 24], 'Brooms for indoor and outdoor cleaning', ['Floor sweeping', 'Courtyard and site cleaning']),
    ('phawda', 'Phawda, Fawda & Shovel', 'site', [99, 100, 114, 15], 'Digging and mixing tools', ['Mixing concrete and mortar', 'Digging and gardening', 'Shifting sand']),
    ('plaster-foam', 'Plaster Cleaning Foam', 'painting', [11], 'Smooth, clean plaster finish', ['Finishing fresh plaster', 'Cleaning plaster edges']),
    ('rezmal-paper', 'Rezmal Sand Paper', 'finishing', [18], 'Hand sanding paper', ['Putty sanding', 'Wood and metal preparation']),
    ('funner-karni', 'Putty Blade, Karni & Gurmala', 'painting', [19, 102, 108], 'Mason and painter blades', ['Applying putty', 'Plastering and pointing', 'Tile grouting']),
    ('paint-brush-std', 'Paint Brushes', 'painting', [88], 'Everyday brushes for paint jobs', ['Wall and enamel painting', 'Primers and touch-ups']),
    ('cover-block', 'Cover Blocks', 'site', [26], 'Keeps steel bars at the right cover', ['RCC slabs and beams', 'Columns and footings']),
    ('grease-turpentine', 'AP3 Grease & Turpentine Oil', 'sealing', [17, 27], 'Lubricate and thin', ['Greasing hinges and bearings', 'Thinning oil paints', 'Cleaning brushes']),
    ('tapes', 'Insulation, Cello, Brown & Double-Sided Tapes', 'sealing', [31, 35, 36, 37], 'Tapes for every home and shop', ['Electrical insulation', 'Packing and sealing', 'Mounting and fixing']),
    ('teflon-masking', 'Teflon & Masking Furniture Tape', 'sealing', [34, 33], 'Thread sealing and paint masking', ['Plumbing threads', 'Masking during polish and paint']),
    ('butyl-rubber-tape', 'Butyl & Rubber Tapes', 'sealing', [38, 39], 'Waterproof sealing tapes', ['Roof and gutter leaks', 'Pipe joints', 'Outdoor sealing']),
    ('silicone-sealant', 'Silicone Sealants', 'sealing', [], 'Clear, white and black silicone', ['Around sinks, basins and bath tubs', 'Windows and glass', 'Kitchen counters']),
    ('binding-wire', 'Binding Wire & Barbed Wire', 'gate', [40, 50, 58], 'Wire for bars, fencing and binding', ['Tying steel bars', 'Boundary fencing', 'Site work']),
    ('nails', 'Wire Nails & Roofing Nails', 'gate', [41, 42], 'Nails for wood and roofing', ['Carpentry', 'Roofing sheets', 'Shuttering']),
    ('hooks', 'Pipe Hooks, Ceiling Hooks & D/M Hooks', 'gate', [44, 45, 73, 74], 'Hooks for hanging and fixing', ['Pipe and cable fixing', 'Jhula and ceiling fans', 'Hanging items']),
    ('bolts-nuts', 'Bolts, Nuts & Washers', 'gate', [46, 54, 55, 78], 'Fasteners for steel and wood', ['Fabrication and gates', 'Furniture', 'Machinery']),
    ('clamps', 'Hose & Saddle Clamps', 'gate', [47, 48], 'Secure pipes and hoses', ['Pipe fixing on walls', 'Hose connections', 'Plumbing']),
    ('bhawarkadi', 'Iron Rings & Bhawarkadi', 'gate', [49, 51, 52, 53], 'Rings and swivels for chains and gates', ['Gate chains', 'Hanging and lifting', 'Decorative work']),
    ('gi-patti-fan-box', 'GI Patti, Fan Box & Ventilation Jali', 'gate', [56, 57, 43], 'Site and electrical fittings', ['Ceiling fan boxes in slabs', 'Ventilation openings', 'Strapping and fixing']),
    ('hinges', 'Hinges – Chool, Butt & Rivet', 'gate', [60, 65, 66], 'Hinges for gates, doors and windows', ['Iron gates', 'Wooden doors', 'Windows and shutters']),
    ('tower-bolts', 'Tower Bolts & Chitkhni', 'gate', [61, 71], 'Lock doors and windows from inside', ['Doors and windows', 'Cupboards', 'Gates']),
    ('aldrop', 'Aldrops, Kunda & Holpas', 'gate', [62, 63, 64, 59], 'Strong locking fittings for gates', ['Main gates', 'Shutters and godowns', 'Doors']),
    ('gate-patti', 'Gate Lock Patti, Katori & Tikdi', 'gate', [67, 68, 69, 70], 'Fittings for fabricated gates', ['Gate fabrication', 'Grill work']),
    ('d-handle', 'Chrome D-Handles', 'gate', [72, 111], 'Handles for doors and gates', ['Doors and cupboards', 'Gates and shutters']),
    ('screws', 'Self-Drilling & Drywall Screws', 'drilling', [75, 76], 'Screws for sheets and boards', ['Roofing sheets', 'Gypsum and drywall', 'Fabrication']),
    ('wall-plugs-anchors', 'PVC Wall Plugs & Anchor Fasteners', 'drilling', [77, 79], 'Fix anything to masonry', ['Shelves and frames', 'Heavy fixtures', 'Railings']),
    ('hacksaw', 'Hacksaw Frames & Blades', 'cutting', [85, 86, 83], 'Cut pipes and rods by hand', ['Plumbing', 'Electrical conduit', 'Metal rods']),
    ('cutting-blades-wheels', 'Marble, Wood & Cutting Wheels', 'cutting', [81, 82, 110, 90], 'Blades and wheels for cutters', ['Marble and tiles', 'Wood cutting', 'Metal cutting']),
    ('radda-gutki', '4" Radda Gutki', 'finishing', [80], 'Wall scraping and finishing tool', ['Scraping walls', 'Plaster finishing']),
    ('flap-cup', 'Flap Disc & Cup Brush', 'finishing', [89, 95], 'Grinder accessories for rust and finishing', ['Rust removal', 'Weld finishing']),
    ('pliers-cutters', 'Pliers & Wire Cutters', 'hand', [91, 96], 'Grip, bend and cut', ['Electrical work', 'Wire cutting', 'Repairs']),
    ('screwdriver-spanner', 'Screwdrivers, Spanners & Goti Set', 'hand', [92, 93, 113], 'Tighten and loosen anything', ['Furniture and appliances', 'Vehicles', 'Plumbing']),
    ('hammers', 'Claw & Sledge Hammers', 'hand', [98, 94], 'For nailing and breaking', ['Carpentry', 'Breaking concrete', 'Site work']),
    ('chisel-manjhola', 'Chisel, Manjhola & Sariya Pana', 'hand', [103, 104, 109, 105], 'Mason and bar-bending tools', ['Chiselling concrete', 'Bending steel bars', 'Wall chasing']),
    ('cutters-scissors', 'Paper Cutter & Scissors', 'hand', [115, 116], 'Clean cuts for paper, tape and sheets', ['Cutting tapes and sheets', 'Wallpaper and laminate', 'Household']),
    ('measure-level', 'Measuring Tape, Level Scale & Plumb Bob', 'measuring', [84, 112, 97, 106, 107], 'Measure, level and plumb', ['Brickwork and plaster', 'Tiling', 'Carpentry']),
    ('aluminium-rip', 'Aluminium Plaster Rip', 'measuring', [87], 'Straight-edge for plaster', ['Levelling plaster', 'Checking flat walls']),
    ('welding', 'Welding Electrodes & Glass', 'safety', [121, 123, 124, 119, 120], 'Electrodes and shade glass for arc welding', ['Gate and grill fabrication', 'Repair welding', 'Workshops']),
    ('welding-safety', 'Welding Helmet & Goggles', 'safety', [122, 118, 117], 'Protect eyes and face while welding', ['Arc welding', 'Grinding', 'Workshops']),
    ('rubber-gloves-std', 'Rubber Gloves & Finger Guards', 'safety', [16, 22], 'Hand protection for wet and rough work', ['Cement and chemical work', 'Cleaning', 'Masonry']),
    ('needle-misc', 'Bag Needle (Suaa) & Spring Wire', 'site', [20], 'Stitch sacks and bags', ['Stitching gunny bags', 'Packing']),
]

PDF = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/37fe90f3-6471-4f47-b587-f600ff6437b9/BUILDER CATALOUGE 2026 (4).pdf'


def builder_images():
    """Each poster in the Builder 2026 catalogue is one embedded image: pull them at full resolution."""
    import pymupdf as fitz
    d = fitz.open(PDF)
    out = {}
    for i, p in enumerate(d):
        seen = []
        for info in p.get_image_info(xrefs=True):
            x = info['xref']
            if not x or x in seen:
                continue
            seen.append(x)
            e = d.extract_image(x)
            out[f'p{i + 1:02d}_{len(seen)}'] = Image.open(io.BytesIO(e['image'])).convert('RGB')
    return out


def save(im, name, maxside=1200):
    os.makedirs(P('img/hw'), exist_ok=True)
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(P('img/hw', name + '.webp'), 'WEBP', quality=84, method=6)
    return dict(src=f'/img/hw/{name}.webp', w=im.width, h=im.height)


def small(path):
    """Small catalogue photos: flatten on white, 2x Lanczos and a light sharpen."""
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    im = bg.convert('RGB')
    k = 2 if max(im.size) > 260 else 3
    return im.resize((im.width * k, im.height * k), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))


def main():
    imgs = builder_images()
    # the Yellow Line poster lists a commercial claim in its top bullets: keep only the lower half with the rollers
    yl = imgs['p16_3']; imgs['p16_3'] = yl.crop((0, int(yl.height * .42), yl.width, yl.height))
    items = []
    for keys, id, name, shelf, tag, feats, uses in B:
        gal = [save(imgs[k].copy(), f'b-{id}' + (f'-{n}' if n else '')) for n, k in enumerate(keys)]
        items.append(dict(id='b-' + id, name=name, brand='Builder', range=shelf, tagline=tag, features=feats, best=uses,
                          image=gal[0]['src'], w=gal[0]['w'], h=gal[0]['h'], gallery=gal if len(gal) > 1 else [], stage='poster'))
    names = {os.path.basename(x['image'] or '')[:-5]: x['name'] for x in json.load(open(P('data/sources/full_catalogue.json'))) if x['brand'] == 'Assorted'}
    for id, name, shelf, nums, tag, uses in J:
        gal = []
        for n in nums:
            f = os.path.join(ARCH, f'JIL-JE{n:03d}.webp')
            if os.path.exists(f):
                out = P('img/hw', f'j-{id}-{n}.webp'); r = studio(f, out, 1000, 1000)
                gal.append(dict(src=f'/img/hw/j-{id}-{n}.webp', w=r['w'], h=r['h'], label=names.get(f'JIL-JE{n:03d}', '')))
        if not gal:
            continue
        items.append(dict(id='j-' + id, name=name, brand='Hardware', range=shelf, tagline=tag, features=[], best=uses,
                          image=gal[0]['src'], w=gal[0]['w'], h=gal[0]['h'], gallery=gal if len(gal) > 1 else [], stage='studio'))
    data = dict(key='hardware', brand='Hardware', ranges=[s for s in SHELVES if any(x['range'] == s[0] for x in items)], items=items)
    blob = json.dumps(data, ensure_ascii=False)
    assert not re.findall(r'₹|\bMRP\b|\bprices?\b|\brates?\b|discount', blob, re.I)
    json.dump(data, open(P('data/hardware.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('hardware items:', len(items), sum(1 for x in items if x['brand'] == 'Builder'), 'Builder')


if __name__ == '__main__':
    main()
