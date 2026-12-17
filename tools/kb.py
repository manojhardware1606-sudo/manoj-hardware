"""Product-type knowledge base for the showcase.

Each type: (key, regex matched against the lower-cased product name [+ group]),
and TYPES[key] = dict(icon, what, apps, how, feats, tags).
Text is written in our own words, customer-friendly, and deliberately avoids
numeric specs (coverage, drying time, pressure ratings). Prices never appear here.
"""

T = {}
def t(key, icon, what, apps, how, feats, tags=''):
    T[key] = dict(icon=icon, what=what, apps=apps, how=how, feats=feats, tags=tags)

# ---------------------------------------------------------------- CP fittings / taps
FIT = ['Get it fitted by a plumber; wrap thread tape on the inlet thread for a leak-free joint.',
       'Tighten by hand first, then a gentle final turn with a spanner – do not over-tighten chrome parts.',
       'Run water for a few seconds and check the joint for drips.']
CARE = 'Wipe with a soft damp cloth; avoid acid and harsh scrubbers so the chrome shine lasts.'
t('bib_cock', 'tap', 'A wall-mounted tap with a single handle that gives a straight flow of water. It is the most common tap for bathrooms, utility areas and kitchens.',
  ['Bathroom bucket point', 'Utility and wash area', 'Balcony and garden wall points'], FIT,
  ['Quarter-turn / smooth single-handle operation', 'Bright chrome-plated finish', 'Wall flange for a neat look', CARE], 'tap nal tonti bib cock wall tap bathroom')
t('long_body_bib', 'tap', 'A bib cock with a longer body and spout, so it reaches further out from the wall – handy where a bucket or basin sits deeper.',
  ['Bathroom bucket point', 'Wash area and utility', 'Points behind a wash basin or tub'], FIT,
  ['Longer reach from the wall', 'Single-handle control', 'Chrome-plated finish', CARE], 'tap nal long body bib cock')
t('push_cock', 'tap', 'A push-type (self-closing) tap: press to run water and it shuts off on its own, which helps save water.', ['Wash basins in offices, shops and schools', 'Public and shared washrooms'], ['Get it fitted by a plumber with thread tape on the inlet.', 'Press the top to run water; it closes by itself.', 'Check the joint for leaks.'], ['Self-closing – saves water', 'Simple push operation'], 'push cock self closing tap')
t('nozzle_bib', 'tap', 'A bib cock with a ridged nozzle outlet so a hose pipe can be pushed on and held firmly.',
  ['Garden and car wash hose', 'Washing area', 'Terrace and parking points'], FIT,
  ['Nozzle outlet holds a hose pipe', 'Single-handle control', 'Chrome-plated finish'], 'tap nozzle hose garden pipe tap')
t('washing_machine_bib', 'tap', 'A bib cock with a threaded outlet made for connecting the inlet pipe of a washing machine.',
  ['Washing machine point', 'Utility area'], FIT + ['Connect the washing machine inlet hose to the outlet thread.'],
  ['Threaded outlet for machine hose', 'Wall flange for a neat finish', 'Chrome-plated finish'], 'washing machine tap')
t('two_in_one_bib', 'tap', 'A 2-in-1 bib cock: one body with a normal tap outlet plus an extra outlet to connect a health faucet or shower hose.',
  ['Toilets with a health faucet', 'Bathrooms with a hand shower', 'Saves fitting two separate taps'], FIT + ['Connect the health faucet / shower hose to the side outlet.'],
  ['Two outlets from one wall point', 'Saves space and plumbing', 'Chrome-plated finish'], '2 in 1 bib cock two way health faucet connection')
t('pillar_cock', 'tap', 'A basin tap that stands on the wash basin (deck-mounted) and gives cold water from a single handle.',
  ['Wash basins', 'Table-top basins', 'Cloakroom basins'], ['Fix it through the tap hole of the basin with the back-nut from below.', 'Connect the water inlet with a connection pipe.', 'Open the angle cock and check for leaks.'],
  ['Neat deck-mounted design', 'Single-handle control', 'Chrome-plated finish', CARE], 'basin tap pillar cock wash basin')
t('high_neck_pillar', 'tap', 'A tall pillar tap for table-top and vessel basins – the raised spout clears the high rim of the bowl.',
  ['Table-top / vessel basins', 'Designer wash basins'], ['Fix it through the counter or basin hole with the back-nut from below.', 'Connect the inlet with a braided connection pipe.', 'Open the supply and check for leaks.'],
  ['Tall spout for vessel basins', 'Modern look', 'Chrome-plated finish'], 'tall basin tap high neck table top basin')
t('basin_mixer', 'tap', 'A single-lever basin mixer that mixes hot and cold water – lift to open, turn left or right to set the temperature.',
  ['Wash basins with hot water supply', 'Modern bathrooms'], ['Fix it on the basin with the back-nut.', 'Connect hot and cold inlets with braided connection pipes.', 'Check both lines for leaks.'],
  ['Single-lever hot and cold mixing', 'Easy one-hand control', 'Chrome-plated finish'], 'basin mixer single lever hot cold')
t('angle_cock', 'tap', 'A small wall valve that controls water to a basin, toilet cistern, geyser or washing machine, so each point can be shut off separately.',
  ['Wash basin connection', 'Toilet cistern', 'Geyser and water purifier', 'Kitchen sink'], FIT + ['Connect the appliance with a connection pipe.'],
  ['Shuts off one point without closing the main line', 'Compact wall design', 'Chrome-plated finish'], 'angle valve angle cock stop cock geyser cistern')
t('two_way_angle', 'tap', 'A 2-way angle cock with two outlets from one wall point – for example a cistern plus a health faucet.',
  ['Toilet cistern + health faucet', 'Two appliances from one point'], FIT + ['Connect each outlet with its own connection pipe or hose.'],
  ['Two outlets from one point', 'Separate control', 'Chrome-plated finish'], '2 way angle cock health faucet cistern')
t('sink_cock', 'tap', 'A wall-mounted kitchen tap with a swivel spout that swings left and right over the sink.',
  ['Kitchen sinks', 'Utility sinks', 'Wash areas'], FIT, ['Swivel spout covers the whole sink', 'Wall mounted – keeps the sink area free', 'Chrome-plated finish'], 'kitchen tap sink cock swivel')
t('swan_neck', 'tap', 'A tall, curved "swan neck" tap that sits on the sink or counter; the high spout makes filling buckets and washing utensils easy.',
  ['Kitchen sinks', 'Counter-top basins'], ['Fix it through the sink/counter hole with the back-nut.', 'Connect the inlet with a connection pipe.', 'Check for leaks.'],
  ['High curved spout', 'Swivel action', 'Chrome-plated finish'], 'swan neck kitchen tap table mounted')
t('flexible_spout', 'tap', 'A kitchen tap with a flexible, bendable spout that can be pointed anywhere in the sink.',
  ['Kitchen sinks', 'Utensil washing'], FIT, ['Flexible spout points where you need water', 'Easy to clean large utensils', 'Chrome-plated body'], 'flexible spout kitchen tap')
t('extended_spout', 'tap', 'A kitchen tap with an extended swinging spout – longer reach for larger and double-bowl sinks.',
  ['Large kitchen sinks', 'Double-bowl sinks'], FIT, ['Extended reach', 'Swivel spout', 'Chrome-plated finish'], 'kitchen tap long spout')
t('sink_mixer', 'tap', 'A wall-mounted sink mixer with two handles for hot and cold water and one swivel spout.',
  ['Kitchens with hot water', 'Utility sinks'], ['Needs two wall points (hot and cold) at the right gap.', 'Fix the mixer with its unions and flanges.', 'Check both lines for leaks.'],
  ['Hot and cold mixing', 'Swivel spout', 'Chrome-plated finish'], 'sink mixer kitchen hot cold')
t('centre_hole_mixer', 'tap', 'A table-mounted sink mixer that fits in a single centre hole, with hot and cold handles and a swivel spout.',
  ['Kitchen sinks with one tap hole', 'Counter-top basins'], ['Fix through the centre hole with the back-nut.', 'Connect hot and cold inlets with braided pipes.', 'Check for leaks.'],
  ['Single-hole installation', 'Hot and cold mixing', 'Chrome-plated finish'], 'centre hole mixer table mounted sink mixer')
t('wall_mixer_3in1', 'tap', 'A 3-in-1 wall mixer for the bathroom: hot and cold mixing with outlets for the spout, an overhead shower and a hand shower.',
  ['Bathrooms with geyser', 'Shower + bucket area'], ['Needs two wall points (hot and cold) at the right gap.', 'Fix with unions and flanges; connect the shower pipe and hand-shower hose.', 'Check every joint for leaks.'],
  ['Spout, overhead shower and hand-shower in one', 'Hot and cold mixing', 'Chrome-plated finish'], 'wall mixer 3 in 1 telephonic shower bathroom')
t('wall_mixer_crutch', 'tap', 'A 2-in-1 wall mixer with a crutch (bend) pipe to connect an overhead shower, plus a spout for bucket filling.',
  ['Bathrooms with geyser', 'Shower and bucket area'], ['Needs hot and cold wall points.', 'Fix the mixer, then the crutch pipe and shower.', 'Check every joint for leaks.'],
  ['Shower and spout in one', 'Hot and cold mixing', 'Chrome-plated finish'], 'wall mixer crutch bend shower')
t('wall_mixer_2in1', 'tap', 'A 2-in-1 wall mixer: mix hot and cold water and send it either to the spout or to an overhead shower.',
  ['Bathrooms with geyser', 'Shower and bucket area'], ['Needs hot and cold wall points at the right gap.', 'Fix with unions and flanges and connect the shower pipe.', 'Check every joint for leaks.'],
  ['Spout + shower outlet', 'Hot and cold mixing', 'Chrome-plated finish'], 'wall mixer 2 in 1 shower bathroom')
t('wall_mixer_nt', 'tap', 'A non-telephonic wall mixer – hot and cold mixing into a single spout, without a hand-shower outlet.',
  ['Bathrooms with geyser', 'Bucket filling with warm water'], ['Needs hot and cold wall points.', 'Fix with unions and flanges.', 'Check for leaks.'],
  ['Simple hot and cold mixing', 'Wall mounted spout', 'Chrome-plated finish'], 'wall mixer non telephonic')
t('wall_mixer', 'tap', 'A wall mixer that blends hot and cold water for the bathroom.',
  ['Bathrooms with geyser'], ['Needs hot and cold wall points.', 'Fix with unions and flanges.', 'Check for leaks.'], ['Hot and cold mixing', 'Chrome-plated finish'], 'wall mixer')
t('bath_spout_button', 'tap', 'A bath-tub spout with a push/pull button diverter that sends water to a hand shower or overhead shower.',
  ['Bath tubs', 'Bathrooms with concealed diverter'], ['Fixed on a concealed wall outlet.', 'Connect the shower hose to the button attachment.', 'Check for leaks.'],
  ['Spout + diverter button in one', 'Wall mounted', 'Chrome-plated finish'], 'bath spout diverter button')
t('bath_spout', 'tap', 'A wall-mounted bath-tub spout that fills a tub or bucket from a concealed valve.',
  ['Bath tubs', 'Bathrooms with concealed mixer'], ['Fixed on a concealed wall outlet.', 'Tighten with the wall flange.', 'Check for leaks.'], ['Smooth, even flow', 'Chrome-plated finish'], 'bath tub spout')
t('concealed_kit', 'tap', 'The exposed (visible) part kit – handle, sleeve and wall flange – for a concealed stop cock or flush cock already fitted inside the wall.',
  ['Concealed stop cock', 'Concealed flush cock', 'Bathroom renovation (new look, same body)'], ['Check that it matches the concealed body brand/size.', 'Fit the sleeve and flange, then the handle.', 'Test the valve.'],
  ['Gives a neat finished look', 'Easy upgrade of old handles', 'Chrome-plated finish'], 'concealed stop cock upper parts flush cock handle')
t('concealed_body', 'tap', 'A concealed valve body fitted inside the wall during plumbing; only the handle and flange show after tiling.',
  ['New bathroom plumbing', 'Clean, tiled walls without exposed pipes'], ['Fix in the wall before tiling at the correct depth.', 'Pressure-test before plastering and tiling.', 'Fit the matching exposed parts after tiling.'],
  ['Hidden plumbing for a clean look', 'Fitted at the plumbing stage', 'Pairs with matching upper parts'], 'concealed body stop cock flush cock diverter')
t('diverter', 'tap', 'A concealed high-flow diverter with upper parts that sends water to the spout, overhead shower or hand shower.',
  ['Shower areas', 'Bathrooms with rain shower'], ['Fix the concealed body in the wall before tiling.', 'Pressure-test, tile, then fit the upper parts.', 'Check all outlets.'],
  ['Controls several outlets', 'Concealed for a clean wall', 'Chrome-plated finish'], 'diverter concealed shower mixer')
t('flush_valve', 'tap', 'An auto-closing flush valve for toilets and urinals – press once and it flushes and closes on its own.',
  ['Toilets without cistern', 'Public and office toilets'], ['Fit on the flush line as per the plumber’s layout.', 'Adjust the flow after fitting.', 'Test the auto-close.'],
  ['Auto closing – saves water', 'Push operation', 'Wall flange for neat look'], 'flush valve flush cock toilet')
t('ptmt_tap', 'tap', 'A tap made of PTMT/engineering plastic – rust-free, light and economical, in fresh colours.',
  ['Bathrooms and toilets', 'Kitchens and wash areas', 'Rental and budget projects'], FIT, ['Rust-free plastic body', 'Light weight', 'Economical and easy to replace'], 'ptmt plastic tap nal')
t('tap', 'tap', 'A tap / faucet for controlling water at a bathroom, kitchen or utility point.',
  ['Bathrooms', 'Kitchens', 'Utility areas'], FIT, ['Smooth operation', 'Easy to fit'], 'tap faucet nal')

# ---------------------------------------------------------------- showers
t('overhead_shower', 'shower', 'An overhead shower head that spreads water evenly for a comfortable bath.',
  ['Bathroom shower area', 'Replacing an old shower head'], ['Fix on the shower arm with thread tape.', 'Point the face and tighten by hand.', 'Clean the nozzles now and then to remove hard-water deposits.'],
  ['Even spray', 'Easy to clean nozzles', 'Fits standard shower arms'], 'shower overhead head fuhara')
t('shower_arm', 'shower', 'A shower arm (pipe with wall flange) that holds the overhead shower out from the wall at the right angle.',
  ['Overhead shower fitting'], ['Fix in the wall outlet with thread tape.', 'Screw the shower head on the other end.', 'Check for leaks.'], ['Wall flange included', 'Holds the shower firmly'], 'shower arm pipe')
t('hand_shower', 'shower', 'A telephonic hand shower with tube – move the water where you need it.',
  ['Bathing', 'Cleaning the bathroom', 'Children and elderly'], ['Connect the tube to the wall outlet or mixer.', 'Fix the hook on the wall.', 'Check the tube joints.'], ['Hand-held spray', 'Flexible tube', 'Wall hook'], 'hand shower telephonic shower')
t('health_faucet', 'shower', 'A health faucet (jet spray) for toilet hygiene, supplied with a tube and wall stand/hook.',
  ['Toilets', 'Bathrooms'], ['Connect the tube to an angle cock or 2-in-1 bib cock.', 'Fix the stand/hook on the wall.', 'Check the tube joints.'], ['Easy thumb control', 'Comes with tube and stand/hook', 'Hygienic water cleaning'], 'health faucet jet spray toilet')
t('shower_tube', 'shower', 'A flexible tube for a health faucet or hand shower.',
  ['Replacing an old leaking tube', 'New health faucet / hand shower'], ['Unscrew the old tube.', 'Fit the new tube with its washers.', 'Check for leaks.'], ['Flexible', 'Standard fittings'], 'shower tube jet spray tube')
t('connection_pipe', 'pipe', 'A flexible connection pipe that joins a tap, geyser or cistern to the wall angle cock.',
  ['Wash basins', 'Toilet cisterns', 'Geysers and purifiers'], ['Pick the length you need.', 'Fit with the washers on both ends.', 'Tighten by hand plus a gentle turn and check for leaks.'], ['Flexible – easy to route', 'Leak-proof washers'], 'connection pipe braided')
t('shower_hook', 'shower', 'A wall hook / holder for a health faucet or hand shower.',
  ['Toilets', 'Bathrooms'], ['Mark and drill the wall.', 'Fix with the screws and plugs provided.'], ['Holds the faucet neatly'], 'hook holder')

# ---------------------------------------------------------------- sanitaryware
SAN_HOW = ['Fixing should be done by an experienced plumber on a level floor/wall.', 'Use the right outlet (S-trap / P-trap) and wall/floor distance for your bathroom.', 'Seal joints with white cement or silicone and let them set before use.']
SAN_CARE = 'Glazed ceramic surface – clean with a mild cleaner and soft brush.'
t('one_piece', 'toilet', 'A one-piece western toilet: bowl and cistern made as one single unit, so it looks sleek and is easy to clean.',
  ['Modern bathrooms', 'New homes and renovations'], SAN_HOW, ['Sleek one-piece design', 'Fewer joints – easier to clean', SAN_CARE], 'one piece toilet commode western closet')
t('wall_hung', 'toilet', 'A wall-hung western toilet that is fixed on the wall with the floor below left free – looks modern and makes floor cleaning easy.',
  ['Modern bathrooms', 'Small bathrooms'], ['Needs a concealed cistern/frame planned in the wall.', 'Fix by an experienced plumber at the right height.', 'Seal and let it set before use.'], ['Floor stays free – easy cleaning', 'Modern look', SAN_CARE], 'wall hung toilet commode')
t('floor_mount', 'toilet', 'A floor-mounted western toilet (closet) for use with a concealed or separate cistern.',
  ['Bathrooms and toilets'], SAN_HOW, ['Sturdy floor fixing', SAN_CARE], 'floor mounted toilet commode')
t('ewc', 'toilet', 'A western water closet (EWC) – choose S-trap for floor outlet or P-trap for wall outlet.',
  ['Bathrooms and toilets', 'Replacing an old commode'], SAN_HOW, ['Choose the trap to match your drain', SAN_CARE], 'ewc western closet commode s trap p trap')
t('indian_pan', 'toilet', 'An Indian-style squatting pan (WC) for toilets.',
  ['Indian-style toilets', 'Common and public toilets'], ['Set in the floor at the right level with the trap.', 'Fix by an experienced plumber/mason.', 'Let the bedding set before use.'], ['Traditional squatting design', SAN_CARE], 'indian toilet pan seat orissa')
t('anglo_wc', 'toilet', 'An Anglo-Indian closet that can be used both sitting and squatting.',
  ['Homes with elders', 'Common toilets'], SAN_HOW, ['Use sitting or squatting', SAN_CARE], 'anglo indian toilet')
t('urinal', 'toilet', 'A wall urinal for gents toilets.',
  ['Homes, offices, shops and public toilets'], ['Fix on the wall at the right height.', 'Connect the inlet (flush valve) and the waste outlet.', 'Check for leaks.'], [SAN_CARE], 'urinal')
t('basin_pedestal', 'basin', 'A wash basin with a full pedestal that supports it and hides the pipes below.',
  ['Bathrooms', 'Dining area wash points'], ['Fix the basin on wall brackets/fasteners at the right height.', 'Place the pedestal below to hide the waste pipe.', 'Fit the tap, waste coupling and bottle trap.'], ['Pedestal hides pipes', SAN_CARE], 'wash basin pedestal')
t('basin_half', 'basin', 'A wash basin with a half pedestal that covers the waste pipe while keeping the floor free.',
  ['Bathrooms', 'Compact wash areas'], ['Fix on the wall with fasteners at the right height.', 'Fit the tap, waste coupling and bottle trap.'], ['Neat look, free floor', SAN_CARE], 'half pedestal basin')
t('table_top', 'basin', 'A table-top (counter-top) wash basin that sits on a vanity or counter.',
  ['Vanity counters', 'Dining wash area', 'Modern bathrooms'], ['Place on a level counter with a hole for waste.', 'Fit a high-neck pillar cock or wall tap.', 'Seal the base with silicone.'], ['Stylish counter-top look', SAN_CARE], 'table top basin counter top basin vessel')
t('one_piece_basin', 'basin', 'A one-piece basin where the bowl and pedestal are a single piece.',
  ['Bathrooms', 'Dining wash areas'], ['Fix on a level floor near the wall.', 'Fit the tap, waste coupling and trap.', 'Seal the base.'], ['Single-piece designer look', SAN_CARE], 'one piece basin pedestal')
t('wash_basin', 'basin', 'A wall-hung wash basin for bathrooms and wash areas.',
  ['Bathrooms', 'Wash areas', 'Compact spaces'], ['Fix on the wall with basin fasteners/brackets at the right height.', 'Fit the tap, waste coupling and bottle trap.', 'Seal the wall joint with silicone.'], ['Space-saving wall mounting', SAN_CARE], 'wash basin wall hung')
t('seat_cover', 'toilet', 'A toilet seat cover for western or Anglo-Indian closets.',
  ['Replacing an old or broken seat'], ['Check the seat shape and hole distance of your toilet.', 'Fix with the hinges and nuts provided.'], ['Easy to fit and clean'], 'seat cover toilet seat')
t('cistern', 'toilet', 'A flushing cistern (or seat cover) for toilets.', ['Toilets'], ['Fix on the wall at the right height.', 'Connect the inlet with an angle cock and connection pipe.', 'Adjust the float for proper level.'], ['Reliable flushing'], 'cistern flush tank')
t('seat_hinge', 'toilet', 'Hinges/fittings for fixing a toilet seat cover.', ['Repairing a loose or broken seat'], ['Remove the old hinges.', 'Fit the new hinges and tighten the nuts.'], ['Easy replacement part'], 'seat cover hinge')

# ---------------------------------------------------------------- bath accessories
ACC_HOW = ['Mark the position on the wall.', 'Drill holes and fit the wall plugs and screws provided.', 'Fix the item and tighten the grub screws.']
t('towel_rod', 'acc', 'A wall-mounted towel rod for hanging towels neatly.', ['Bathrooms', 'Near wash basins'], ACC_HOW, ['Neat wall mounting', 'Easy to clean'], 'towel rod towel bar')
t('towel_rack', 'acc', 'A towel rack with shelf and bars – store folded towels on top and hang towels below.', ['Bathrooms'], ACC_HOW, ['Storage + hanging in one', 'Neat wall mounting'], 'towel rack shelf')
t('towel_ring', 'acc', 'A towel / napkin ring for hand towels near the basin.', ['Near wash basins', 'Kitchens'], ACC_HOW, ['Compact', 'Easy to reach'], 'towel ring napkin ring')
t('soap_dish', 'acc', 'A soap dish to keep soap dry and the bathroom tidy.', ['Bathrooms', 'Wash basins', 'Kitchens'], ACC_HOW, ['Keeps soap dry', 'Easy to clean'], 'soap dish')
t('tumbler', 'acc', 'A tumbler holder for toothbrushes and paste.', ['Bathrooms', 'Wash basins'], ACC_HOW, ['Keeps brushes organised', 'Easy to clean'], 'tumbler holder toothbrush holder')
t('robe_hook', 'acc', 'A robe / coat hook for clothes and towels.', ['Bathrooms', 'Bedrooms', 'Behind doors'], ACC_HOW, ['Compact', 'Strong wall fixing'], 'robe hook coat hook')
t('dispenser', 'acc', 'A liquid soap dispenser – press for the right amount of liquid soap.', ['Wash basins', 'Kitchens'], ACC_HOW + ['Fill with liquid soap or hand wash.'], ['Neat and hygienic'], 'liquid soap dispenser lsd')
t('paper_holder', 'acc', 'A toilet paper holder with flap.', ['Toilets'], ACC_HOW, ['Keeps the roll dry'], 'paper holder toilet roll')
t('shelf', 'acc', 'A bathroom shelf / corner for keeping toiletries organised.', ['Bathrooms', 'Shower corners'], ACC_HOW, ['Extra storage', 'Easy to clean'], 'corner shelf multipurpose shelf glass shelf')
t('grab_bar', 'acc', 'A grab bar that gives a firm handhold – helpful for elders and children.', ['Toilets', 'Bathrooms', 'Near bath tubs'], ACC_HOW, ['Safety support'], 'grab bar safety rail')
t('accessory', 'acc', 'A bathroom accessory to keep your bathroom neat and organised.', ['Bathrooms'], ACC_HOW, ['Easy to fit', 'Easy to clean'], 'bath accessory')

# ---------------------------------------------------------------- drainage & allied
t('cockroach_trap', 'drain', 'A cockroach trap (floor trap jali) for bathroom floor drains – lets water pass but stops cockroaches and bad smell coming up.',
  ['Bathroom floor drains', 'Balcony and kitchen drains'], ['Measure the drain opening.', 'Fix during tiling, level with the floor.', 'Clean the trap regularly.'], ['Stops cockroaches and smell', 'Easy to clean'], 'cockroach trap jali naali badbu')
t('grating', 'drain', 'A stainless steel floor grating / jali / drainer that covers the floor drain neatly.',
  ['Bathroom floors', 'Balconies', 'Kitchen and wash areas'], ['Choose the right size for the drain.', 'Fix level with the tiles during tiling.'], ['Neat drain cover', 'Easy to remove and clean'], 'grating jali drainer floor drain')
t('bottle_trap', 'drain', 'A bottle trap / waste coupling for wash basins and sinks – drains water and keeps sewer smell out.',
  ['Wash basins', 'Kitchen sinks'], ['Fix the waste coupling in the basin/sink outlet.', 'Connect the trap and the outlet pipe.', 'Check for leaks.'], ['Blocks bad smell', 'Easy to open and clean'], 'bottle trap waste coupling')
t('internal', 'tool', 'A replacement internal part (spindle, cartridge, disc or washer) for taps – the usual fix for a dripping tap.',
  ['Repairing a dripping tap', 'Servicing old taps'], ['Close the water supply.', 'Remove the tap handle and old part.', 'Fit the new part and test.'], ['Fixes drips without changing the tap'], 'cartridge spindle disc washer tap repair')
t('nipple', 'fitting', 'A threaded nipple / extension / fitting used to join or extend plumbing connections.', ['Tap and shower points', 'Plumbing repairs'], ['Wrap thread tape.', 'Tighten into the fitting.', 'Check for leaks.'], ['Standard threads'], 'nipple extension brass fitting')
t('ball_valve', 'fitting', 'A ball valve that opens or shuts the water line with a quarter turn.', ['Main lines', 'Tank outlets', 'Geyser lines'], ['Fit on the pipe line with thread tape or solvent joint.', 'Check for leaks.'], ['Quarter-turn open/close'], 'ball valve stop valve')
t('teflon', 'tool', 'Thread seal (Teflon) tape for leak-proof threaded joints.', ['All threaded plumbing joints'], ['Wrap clockwise on the male thread before fitting.'], ['Leak-proof threads'], 'teflon tape thread tape')
t('flange', 'fitting', 'A wall/pipe flange that covers the hole around a tap or pipe for a neat finish.', ['Tap and shower points'], ['Slide over the pipe/tap before fitting.'], ['Neat finish'], 'flange cover')
t('allied', 'fitting', 'A plumbing accessory / spare part for bathroom and kitchen fittings.', ['Plumbing installations and repairs'], ['Fit as per the plumber’s requirement.'], ['Useful spare part'], 'plumbing spare part')

# ---------------------------------------------------------------- pipes & fittings
PIPE_HOW = ['Cut the pipe square with a pipe cutter and remove burrs.', 'Use the correct solvent cement for this pipe type on both pipe and fitting.', 'Push in, hold for a few seconds, and let the joint cure before pressure testing.']
t('nrv', 'fitting', 'A non-return (check) valve that lets water flow one way only and stops it flowing back.', ['Pump and motor lines', 'Tank inlets', 'Pressure lines'], ['Fit it with the arrow pointing in the flow direction.', 'Use the matching pipe joint (thread or solvent).', 'Check for leaks after fitting.'], ['One-way flow', 'Stops back-flow'], 'nrv non return valve check valve')
t('cpvc', 'pipe', 'CPVC pipe / fitting for hot and cold water supply lines in homes.', ['Bathroom and kitchen water lines', 'Geyser (hot water) lines', 'Concealed plumbing'], PIPE_HOW, ['Suitable for hot and cold water', 'Does not rust', 'Solvent-cement joints'], 'cpvc hot water pipe fitting')
t('upvc', 'pipe', 'uPVC pipe / fitting for cold water supply lines.', ['Cold water lines', 'Overhead tank lines', 'Outdoor plumbing'], PIPE_HOW, ['Rust-free', 'Light and easy to join'], 'upvc pipe fitting cold water')
t('swr', 'pipe', 'SWR (soil, waste and rain-water) pipe / fitting for drainage – toilets, bathrooms and roof rain water.', ['Toilet and bathroom drainage', 'Rain-water down pipes', 'Building drainage'], ['Cut and clean the pipe.', 'Join with rubber-ring or solvent joint as per the fitting.', 'Support with clamps along the wall.'], ['For drainage lines', 'Smooth inner surface'], 'swr drainage pipe sewer rain water')
t('agri', 'pipe', 'Agriculture pipe / fitting for irrigation, borewell and farm water lines.', ['Farm irrigation', 'Borewell lines', 'Garden water lines'], PIPE_HOW, ['For farm water lines'], 'agriculture pipe irrigation borewell')
t('garden_pipe', 'pipe', 'Flexible garden / water hose pipe.', ['Gardening', 'Car and floor washing', 'Water level work at site'], ['Push onto a nozzle bib cock.', 'Use a clip for a firm grip.'], ['Flexible', 'Easy to carry'], 'garden pipe hose')
t('brass_fitting', 'fitting', 'A brass plumbing fitting for strong threaded joints.', ['Tap points', 'Plumbing joints'], ['Use thread tape.', 'Tighten firmly and check for leaks.'], ['Strong brass threads'], 'brass fitting')
t('solvent', 'adhesive', 'Solvent cement for joining PVC / CPVC / uPVC pipes and fittings.', ['Pipe joints'], ['Use the solvent made for your pipe type.', 'Apply on both surfaces, join and hold.', 'Let it cure before testing.'], ['Strong, leak-proof joints'], 'solvent cement pipe joint')
t('tank', 'tank', 'A plastic water storage tank for rooftop or ground storage.', ['Rooftop water storage', 'Ground storage'], ['Place on a flat, strong base.', 'Connect inlet, outlet and overflow.', 'Clean the tank from time to time.'], ['Multi-layer body (as per model)', 'Lid included'], 'water tank tanki')
t('pipe_fitting', 'fitting', 'A pipe fitting (elbow, tee, coupler, socket, reducer, etc.) for joining and turning pipe lines.', ['Water supply lines', 'Plumbing repairs'], PIPE_HOW, ['Standard sizes', 'Leak-proof joints'], 'pipe fitting elbow tee socket coupler')
t('pipe', 'pipe', 'A pipe for water supply or drainage lines.', ['Plumbing lines'], PIPE_HOW, ['Standard sizes'], 'pipe')

# ---------------------------------------------------------------- hardware
TOOL_HOW = ['Choose the right size/type for the job.', 'Use with proper grip and safety gloves/goggles where needed.', 'Clean and store dry after use.']
t('cutting_wheel', 'tool', 'A cutting / grinding / polishing wheel for an angle grinder.', ['Cutting metal, tiles or stone (as per wheel type)', 'Grinding welds', 'Polishing'], ['Match the wheel size and type to your grinder and material.', 'Always use the grinder guard, goggles and gloves.', 'Do not use a cracked or damaged wheel.'], ['Fits standard angle grinders'], 'cutting wheel grinding disc angle grinder')
t('drill_bit', 'tool', 'A drill bit / drilling accessory for holes in wall, wood or metal (as per bit type).', ['Fixing screws and plugs', 'Carpentry and metal work'], ['Choose a masonry, wood or metal bit as needed.', 'Mark the point and drill straight.', 'Wear goggles.'], ['Standard shank'], 'drill bit masonry bit')
t('saw_blade', 'tool', 'A saw blade for cutting wood, metal or other materials (as per blade type).', ['Carpentry', 'Metal cutting'], TOOL_HOW, ['Sharp cutting edge'], 'saw blade hacksaw tct')
t('abrasive', 'tool', 'Abrasive / sanding paper for smoothing walls, wood or metal before painting.', ['Wall putty sanding', 'Wood and metal preparation'], ['Pick a coarse grade for rough work and fine grade for finishing.', 'Sand evenly and wipe off the dust.'], ['Smooth finish before painting'], 'sand paper regmal emery')
t('wire_brush', 'tool', 'A wire brush for removing rust, old paint and dirt.', ['Gates, grills and metal before painting'], TOOL_HOW, ['Quick surface cleaning'], 'wire brush rust removal')
t('painting_tool', 'brush', 'A painting tool (brush, roller, tray, scraper or similar) for neat and faster painting.', ['Wall painting', 'Enamel and wood painting'], ['Use the right tool for the paint and surface.', 'Clean with water (water-based paint) or thinner (oil-based paint) after use.'], ['Neat, even application'], 'brush roller painting tool')
t('tiling_tool', 'tool', 'A tiling tool for laying tiles neatly and level.', ['Floor and wall tiling'], TOOL_HOW, ['Neat, level tile work'], 'tile tool trowel spacer')
t('hand_tool', 'tool', 'A hand tool for everyday repair, plumbing, carpentry and site work.', ['Home repairs', 'Plumbing and carpentry', 'Site work'], TOOL_HOW, ['Useful everyday tool'], 'hand tool')
t('gloves', 'safety', 'Safety gloves / protective gear for site and workshop jobs.', ['Construction sites', 'Workshops', 'Chemical and painting work'], ['Pick the right size and type for the job.'], ['Protects hands'], 'gloves safety')
t('tape', 'tape', 'A tape for sealing, masking, insulation or packing (as per type).', ['Masking while painting', 'Sealing and packing', 'Electrical and general repairs'], ['Apply on a clean, dry surface and press firmly.'], ['Easy to use'], 'tape masking tape')
t('rope', 'tool', 'Rope / twine for tying, lifting and site work.', ['Site work', 'Tying and packing', 'Household use'], ['Do not exceed safe working loads.'], ['Strong and flexible'], 'rope rassi sutli')
t('plastic_hw', 'tool', 'A plastic hardware item for household and site use.', ['Household', 'Construction sites'], ['Use as required.'], ['Light and rust-free'], 'plastic hardware tagari bucket')
t('gate_fitting', 'bolt', 'A gate / door fitting (hinge, bolt, aldrop, handle or similar).', ['Gates', 'Doors and windows', 'Shutters'], ['Mark the position.', 'Weld or screw it on as per the fitting type.', 'Paint/oil steel parts to prevent rust.'], ['Strong fixing'], 'gate hinge aldrop tower bolt handle')
t('iron_hw', 'bolt', 'An iron hardware item for doors, gates, furniture and site work.', ['Doors and gates', 'Fabrication', 'Site work'], ['Fix with proper screws/welding.', 'Paint to prevent rust.'], ['Strong steel'], 'iron hardware')
t('fastener', 'bolt', 'Screws / fasteners for wood, metal or wall fixing (as per type).', ['Carpentry', 'Fixing fittings on walls', 'Fabrication'], ['Pick the right size and type.', 'Use wall plugs in masonry.'], ['Firm fixing'], 'screw bolt nut fastener')
t('welding', 'tool', 'A welding accessory for fabrication work.', ['Fabrication workshops', 'Gate and grill work'], ['Use with proper welding safety gear.'], ['Workshop essential'], 'welding electrode holder')
t('adhesive_wood', 'adhesive', 'Synthetic resin adhesive for strong joints in wood, plywood, laminate and furniture work.', ['Furniture and carpentry', 'Laminate and veneer pasting', 'Home repairs'], ['Apply evenly on clean, dry surfaces.', 'Press/clamp the joint as per the pack instructions.', 'Allow full setting time before use.'], ['Strong wood bond'], 'fevicol wood glue adhesive')
t('epoxy', 'adhesive', 'Two-part epoxy adhesive / compound for bonding and sealing metal, wood, plastic, ceramic and more.', ['Household repairs', 'Sealing small leaks', 'Bonding different materials'], ['Mix equal parts (or as per pack) just before use.', 'Apply on clean, dry surfaces.', 'Let it set fully before use.'], ['Bonds many materials'], 'epoxy araldite m-seal')
t('instant', 'adhesive', 'Instant adhesive for quick bonding of small items.', ['Small household repairs'], ['Apply a small drop on clean surfaces.', 'Press together for a few seconds.'], ['Bonds in seconds'], 'instant glue fevikwik')
t('sealant', 'adhesive', 'Silicone / PU sealant for sealing gaps and joints – waterproof and flexible.', ['Around sinks, basins and bath tubs', 'Windows and glass', 'Kitchen and bathroom joints'], ['Clean and dry the joint.', 'Apply with a sealant gun.', 'Smooth with a wet finger/tool and let it cure.'], ['Waterproof', 'Flexible'], 'silicone sealant gap filler')
t('adhesive', 'adhesive', 'Adhesive for bonding and repair work (as per type).', ['Carpentry and repairs', 'Household use'], ['Apply on clean, dry surfaces as per the pack instructions.'], ['Strong bond'], 'adhesive glue')
t('tile_adhesive', 'tile', 'Tile adhesive / grout for fixing tiles firmly and filling tile joints neatly.', ['Floor and wall tiles', 'Tile-on-tile', 'Stone and large tiles (as per grade)'], ['Prepare a clean, level surface.', 'Mix with water as per the pack.', 'Apply with a notch trowel and fix the tiles; grout joints after setting.'], ['Firm tile grip', 'Neat joints'], 'tile adhesive grout tiles nikal rahi')
t('white_cement', 'tile', 'White cement for tile joints, white finishes, repairs and putty work.', ['Tile joint filling', 'White finishes', 'Repairs'], ['Mix with water to a smooth paste.', 'Fill the joints and wipe off extra.'], ['Bright white finish'], 'white cement')
t('waterproof_chem', 'drop', 'A waterproofing / construction chemical that protects concrete and walls from water and dampness.', ['Roofs and terraces', 'Bathrooms and water tanks', 'Walls with seepage'], ['Clean the surface and repair cracks.', 'Apply as per the pack instructions (brush/roller/admix).', 'Allow proper curing before the next coat or use.'], ['Helps stop leakage and dampness'], 'waterproofing seepage leakage seelan chhat tapak dr fixit')
t('crack_filler', 'drop', 'A crack filler for sealing cracks in walls and plaster before painting.', ['Wall cracks', 'Repairs before painting'], ['Open up and clean the crack.', 'Fill and smooth.', 'Let it dry, then prime and paint.'], ['Fills cracks neatly'], 'crack filler darar')
t('repair_chem', 'drop', 'A professional concrete repair / floor / construction chemical system.', ['Concrete repair', 'Industrial and parking floors', 'Structural protection'], ['Surface preparation is very important.', 'Mix and apply as per the technical data sheet – ask us for guidance.'], ['Professional-grade system'], 'concrete repair construction chemical')
t('cleaner', 'safety', 'A cleaning / hygiene product.', ['Homes, shops and offices'], ['Use as per the pack instructions.'], ['Easy to use'], 'cleaner sanitizer')
t('general', 'tool', 'A general hardware item available at Manoj Hardware.', ['Home, site and workshop'], ['Ask us how to use it for your job.'], ['Genuine product'], 'hardware')

# ---------------------------------------------------------------- paints
PAINT_HOW_INT = ['Make the wall clean, dry and smooth (putty where needed).', 'Apply a coat of interior primer.', 'Apply two coats of paint, following the dilution and gap between coats on the pack.']
PAINT_HOW_EXT = ['Clean the wall well – remove dust, algae and loose paint.', 'Repair cracks and apply an exterior primer.', 'Apply two coats of exterior paint as per the pack instructions; avoid painting in rain.']
t('interior_emulsion', 'bucket', 'A water-based interior emulsion for the walls and ceilings inside your home.', ['Living rooms and bedrooms', 'Kitchens and dining areas', 'Ceilings'], PAINT_HOW_INT, ['Water-based, low smell', 'Smooth finish', 'Tinted in many shades on our machine'], 'interior wall paint andar ki deewar emulsion room paint')
t('luxury_interior', 'bucket', 'A premium / luxury interior emulsion for a rich, elegant finish on inside walls.', ['Living rooms and bedrooms', 'Feature walls', 'Premium homes'], PAINT_HOW_INT, ['Rich, smooth finish', 'Easy to keep clean (washable range)', 'Tinted in many shades on our machine'], 'luxury interior emulsion royale premium')
t('distemper', 'bucket', 'A distemper – an economical paint for inside walls.', ['Rental homes', 'Budget repainting', 'Inside walls and ceilings'], PAINT_HOW_INT, ['Budget-friendly', 'Easy to apply'], 'distemper sasta paint tractor')
t('exterior_emulsion', 'bucket', 'An exterior emulsion for the outside walls of your home – made to face sun, rain and dust.', ['Outside walls', 'Boundary walls', 'Parapets and balconies'], PAINT_HOW_EXT, ['Weather-resistant', 'Helps keep colour fresh outside', 'Tinted in many shades on our machine'], 'exterior paint bahar ki deewar outside wall apex ace')
t('texture', 'bucket', 'A texture / designer finish that adds pattern and depth to walls.', ['Feature walls', 'Elevations', 'Living and lobby areas'], ['Prepare and prime the wall.', 'Apply with the texture tools/technique shown by the applicator.', 'Ask us for a trained applicator if needed.'], ['Designer look', 'Adds depth to walls'], 'texture designer finish')
t('damp_proof', 'drop', 'A damp-proof / waterproof coating that helps stop water seepage through walls and terraces.', ['Terraces and roofs', 'Exterior walls with seepage', 'Wet walls and sunshades'], ['Clean the surface, fill cracks and let it dry.', 'Apply primer/first coat as per the pack.', 'Apply the remaining coats with fibre mesh at joints where recommended.'], ['Helps stop seepage and dampness', 'Protects walls and roof'], 'damp proof waterproof seepage seelan terrace chhat tapak')
t('waterproof_paint', 'drop', 'A waterproofing product from the paint range that protects surfaces from water.', ['Terraces, walls, bathrooms and tanks (as per product)'], ['Clean the surface and repair cracks.', 'Apply as per the pack instructions.', 'Allow proper curing.'], ['Helps stop leakage'], 'waterproofing smartcare leakage')
t('membrane', 'drop', 'A waterproofing membrane / tape for professional roof, basement and wet-area waterproofing.', ['Roofs and terraces', 'Basements', 'Water tanks and wet areas'], ['Needs trained applicators – ask us for help.', 'Lay on a prepared, clean surface as per the system.'], ['Professional waterproofing system'], 'membrane waterproofing tape')
t('primer_interior', 'bucket', 'An interior wall primer – the base coat that improves paint grip and gives an even finish.', ['Inside walls before painting', 'New plaster and putty'], ['Make the surface clean and dry.', 'Apply one coat as per the pack dilution.', 'Paint after the recommended drying gap.'], ['Better paint grip', 'Even finish'], 'primer interior primer base coat')
t('primer_exterior', 'bucket', 'An exterior wall primer that prepares outside walls for paint and improves grip.', ['Outside walls before painting'], ['Clean the wall well.', 'Apply one coat as per the pack.', 'Paint after the recommended gap.'], ['Better grip outside', 'Longer-lasting paint system'], 'exterior primer base coat')
t('primer_metal', 'bucket', 'A metal / red-oxide primer that protects iron and steel from rust before enamel painting.', ['Gates, grills and railings', 'Steel doors and windows'], ['Remove rust with a wire brush/sandpaper.', 'Apply one coat of metal primer.', 'Finish with two coats of enamel.'], ['Rust protection', 'Better enamel grip'], 'red oxide metal primer jang rust')
t('primer_wood', 'bucket', 'A wood primer that seals wood before enamel or finish coats.', ['Doors, windows and furniture'], ['Sand the wood smooth.', 'Apply one coat of wood primer.', 'Finish with enamel.'], ['Seals wood', 'Better finish'], 'wood primer')
t('primer', 'bucket', 'A primer – the base coat applied before paint.', ['Walls, metal or wood before painting (as per type)'], ['Apply on a clean, dry surface as per the pack.'], ['Better paint grip'], 'primer')
t('putty', 'bucket', 'Wall putty that fills small dents and pores and gives a smooth, even base for paint.', ['New plaster', 'Uneven walls', 'Before interior painting'], ['Mix with water as per the pack (for powder putty).', 'Apply thin coats with a putty blade.', 'Sand smooth, then prime and paint.'], ['Smooth base for paint', 'Better-looking finish'], 'putty wall putty')
t('enamel', 'bucket', 'A glossy enamel paint for metal and wood – doors, windows, grills, gates and furniture – giving a tough, washable coat.', ['Iron gates and grills', 'Doors and windows', 'Furniture'], ['Clean and sand the surface; prime metal with a metal primer.', 'Thin with the recommended thinner as per the pack.', 'Apply two coats with a brush or spray.'], ['Glossy, tough finish', 'Washable', 'Available in many shades'], 'enamel oil paint gate grill darwaza')
t('wood_finish', 'brush', 'A wood finish (PU, melamine, sealer, stain or polish) that protects and beautifies wooden furniture and doors.', ['Furniture', 'Doors and windows', 'Wooden panels'], ['Sand the wood smooth and remove dust.', 'Apply sealer/stain as needed.', 'Apply the top coat as per the pack – ask us about the right system.'], ['Protects and beautifies wood', 'Choice of matt / gloss finishes (as per product)'], 'wood finish polish pu melamine varnish lakdi')
t('thinner', 'bucket', 'A thinner for diluting enamel/wood finishes and cleaning brushes.', ['Mixing oil-based paints', 'Cleaning painting tools'], ['Use the thinner recommended for your paint.', 'Add in small amounts while mixing.'], ['For oil-based paint systems'], 'thinner turpentine')
t('tinter', 'bucket', 'A tinting base / stainer used to make your chosen paint shade.', ['Shade making on the tinting machine'], ['Ask us – we tint your exact shade on our machine.'], ['Accurate shades'], 'tinting base stainer colour')
t('epoxy_floor', 'bucket', 'An epoxy / industrial / floor coating for hard-wearing surfaces.', ['Factory and parking floors', 'Industrial surfaces'], ['Surface preparation is important.', 'Mix the parts and apply as per the technical data sheet – ask us for guidance.'], ['Hard-wearing coating'], 'epoxy floor coating industrial')
t('spray', 'bucket', 'A spray paint / DIY coating for quick touch-ups and craft work.', ['Touch-ups', 'DIY and craft', 'Small metal and wood items'], ['Shake well.', 'Spray in light coats from a distance in a ventilated area.'], ['Quick and easy'], 'spray paint aerosol')
t('paint', 'bucket', 'A paint / coating product.', ['Walls, wood or metal (as per product)'], ['Apply as per the pack instructions – ask us for the right system.'], ['Genuine brand product'], 'paint')

# ----------------------------------------------------------------- matching rules (first match wins)
RULES = [
 # paints & coatings (name-based; category gate applied in build)
 ('p', 'thinner', r'thinner|turpentine'),
 ('p', 'tinter', r'tinting base|stainer|colorant|colourant|tinter|\bbase\b.*(tint|machine)'),
 ('p', 'putty', r'putty|knifing paste'),
 ('p', 'primer_metal', r'red oxide|metal primer|zinc|rust shield|rustcoat|anti.?rust'),
 ('p', 'primer_wood', r'wood primer'),
 ('p', 'primer_exterior', r'exterior.*primer|primer.*exterior'),
 ('p', 'primer_interior', r'interior.*primer|primer.*interior|wall primer|cement primer|primer'),
 ('p', 'membrane', r'geotextile|membrane|hdpe|epdm|water ?bar|waterstop|tape|dimple|flipper|injectohose|pond liner'),
 ('p', 'damp_proof', r'damp|dmprf|roof|terrace|hydroloc|xtremoseal|unyverseal|akrylmax|raincoat|seal ?master|leak|fabseal|bathroom water ?proof|waterproof|ultra block|bio block'),
 ('p', 'texture', r'(?<!geo)texture|royale play|\brp (?!double)|stencil|marmorino|metallic|wall fashion|nilaya arc|decor|special effect|duco|glamour|sheer class|insignia'),
 ('p', 'epoxy_floor', r'epoxy|apcoflor|floor|epx|industrial|polyurea|car deck|terraflor'),
 ('p', 'wood_finish', r'wood|pu\b|p\.u|melamyne|melamine|sealer|varnish|emporio|purafin|polish|stain|lacquer|nc |\bapr\b|aprvfm|orano|nilaya|resin|polyester|catalyst|accelerator|hardener|hrdnr|top coat|matt kit|gloss|french'),
 ('p', 'spray', r'spray|aerosol|ezycr8|ezy cr8|cr8'),
 ('p', 'enamel', r'enamel|enl|synthetic|shyne|protek|aquadur|black board|metal'),
 ('p', 'distemper', r'distemper'),
 ('p', 'luxury_interior', r'royale|luxury|velvet|silk|sheen|premium emulsion|aspira|glitz|health shield'),
 ('p', 'exterior_emulsion', r'exterior|apex|ace\b|weather|ultima|elastomeric|shield'),
 ('p', 'interior_emulsion', r'interior|emulsion|tractor|apcolite|plast|matt|lustre|easy clean|emul'),
 ('*', 'tile_adhesive', r'tile adhesive|tile ?grout|grout|tile bonder|stone fix|tile gap|tile cleaner|tile coat|stone tile'),
 ('*', 'repair_chem', r'apcorep|ultrawrap|injection grout|inject grout|polymer|repairmax|bonding agent|block joining|cemboost|vitalia|retarder|water reducer|spplstzr|plasticizer|crystalline|technocor|technoshin|hydrophilic|anti carbonation|curing|polysulphide|sacnode'),
 ('*', 'cleaner', r'sanitiser|sanitizer|handwash|viro|floor cleaner|wipe|efflorescence|rust remover|cleaner'),
 ('*', 'cutting_wheel', r'cup brush|wheel brush|wire brush'),
 ('*', 'abrasive', r'sand(ing)? paper|emery|regmal'),
 ('*', 'painting_tool', r'brush|roller|paint tray|scraper|putty blade|masking|painting tool|trucare|mechanised|graco|spares|kids tools|magneeto tools|tools$|\bppe\b'),
 ('*', 'tape', r'(?<!measuring )(?<!fiberglass measuring )\btape\b'),
 ('*', 'sealant', r'silicone|sealant|sealent|gap filler|caulk'),
 ('*', 'epoxy', r'epoxy|araldite|m-?seal|uniweld|resiquick'),
 ('*', 'instant', r'fevikwik|instant|quick fix|loctite'),
 ('*', 'adhesive_wood', r'fevicol|wood glue|trugrip|synthetic adhesive|nail free|gluestick'),
 # sanitary & plumbing
 ('s', 'push_cock', r'push cock'),
 ('s', 'bottle_trap', r'mini solo|with \d+" (?:ss|brass) pipe'),
 ('s', 'health_faucet', r'health faucet(?! tube)'),
 ('s', 'nipple', r'legs\b'),
 ('s', 'bottle_trap', r'bt pipe|collapsible'),
 ('s', 'garden_pipe', r'garden pipe'),
 ('s', 'one_piece', r'one piece closet|one-piece closet|one piece wc|one piece toilet'),
 ('s', 'wall_hung', r'wall hung'),
 ('s', 'floor_mount', r'floor mount'),
 ('s', 'anglo_wc', r'anglo indian (water )?closet|anglo indian wc'),
 ('s', 'ewc', r'water closet|e\.?w\.?c'),
 ('s', 'indian_pan', r'indian pan|\bpan\b|orissa'),
 ('s', 'urinal', r'urinal'),
 ('s', 'one_piece_basin', r'one piece basin'),
 ('s', 'basin_half', r'half (one piece|pedestal)'),
 ('s', 'basin_pedestal', r'pedestal'),
 ('s', 'table_top', r'table top|counter top'),
 ('s', 'wash_basin', r'wash basin'),
 ('s', 'seat_hinge', r'hinge(?!s? jali)'),
 ('s', 'seat_cover', r'seat cover'),
 ('s', 'cistern', r'cistern|flush tank'),
 ('s', 'flush_valve', r'flush valve'),
 ('s', 'diverter', r'diverter'),
 ('s', 'concealed_body', r'(body|diverter).*with upper parts'),
 ('s', 'concealed_kit', r'exposed parts|upper parts|upar parts|concealed stop cock & flush|concealed stop cock and flush'),
 ('s', 'concealed_body', r'concealed|flush cock'),
 ('s', 'cockroach_trap', r'cockroach'),
 ('s', 'grating', r'grating|jali|drainer|drain cover|floor drain|vertical'),
 ('s', 'bottle_trap', r'bottle trap|waste coupling|sink coupling|waste|trap'),
 ('s', 'wall_mixer_3in1', r'3 ?in ?1 wall mixer|wall mixer 3 ?in ?1'),
 ('s', 'wall_mixer_crutch', r'crutch|crunch'),
 ('s', 'wall_mixer_nt', r'non.?telephonic'),
 ('s', 'wall_mixer_2in1', r'2 ?in ?1 wall mixer'),
 ('s', 'wall_mixer', r'wall mixer'),
 
 ('s', 'two_in_one_bib', r'2 ?in ?1 bib|2 ?way bib'),
 ('s', 'two_way_angle', r'2 ?way angle|2 ?in ?1 angle'),
 ('s', 'centre_hole_mixer', r'cent(er|re) hole'),
 ('s', 'sink_mixer', r'sink mixer'),
 ('s', 'flexible_spout', r'flexible'),
 ('s', 'extended_spout', r'extended'),
 ('s', 'swan_neck', r'swan neck'),
 ('s', 'sink_cock', r'sink cock'),
 ('s', 'basin_mixer', r'basin mixer|single lever'),
 ('s', 'high_neck_pillar', r'high neck|tall boy|toll boy|pillar cock 12"'),
 ('s', 'pillar_cock', r'pillar'),
 ('s', 'angle_cock', r'angle cock|angle valve'),
 ('s', 'washing_machine_bib', r'washing machine'),
 ('s', 'nozzle_bib', r'nozzle|nozzel'),
 ('s', 'long_body_bib', r'long body'),
 ('s', 'bib_cock', r'bib ?cock|bib tap'),
 ('s', 'bath_spout_button', r'spout with button|button spout|button attachment'),
 ('s', 'bath_spout', r'bath|tub spout|plain spout|^spout'),
 ('s', 'internal', r'cartridge|spindle|disc|washer|internal|aerator|o-?ring|gland'),
 ('s', 'teflon', r'teflon|thread tape'),
 ('s', 'nrv', r'non.?return|\bnrv\b|check valve'),
 ('s', 'ball_valve', r'ball valve|ball cock|stop valve|gate valve|\bvalve\b'),
 ('s', 'connection_pipe', r'connection|braided|connector'),
 ('s', 'health_faucet', r'health faucet|jet spray(?! tube)'),
 ('s', 'hand_shower', r'telephonic shower|hand shower'),
 ('s', 'shower_tube', r'tube'),
 ('s', 'health_faucet', r'health faucet|jet spray'),
 ('s', 'hand_shower', r'telephonic|hand shower'),
 ('s', 'overhead_shower', r'(overhead|air|rain) shower with arm'),
 ('s', 'shower_arm', r'shower arm|ceiling arm|\barm\b'),
 ('s', 'shower_hook', r'hook.*(faucet|shower)|faucet hook|shower hook'),
 ('s', 'overhead_shower', r'shower|melon|overhead'),
 ('s', 'towel_rack', r'towel rack'),
 ('s', 'towel_rod', r'towel rod|towel bar'),
 ('s', 'towel_ring', r'towel ring|napkin ring'),
 ('s', 'tumbler', r'tumbler'),
 ('s', 'dispenser', r'dispenser|lsd'),
 ('s', 'soap_dish', r'soap dish|soap'),
 ('s', 'robe_hook', r'robe hook|coat hook|\bhook'),
 ('s', 'dispenser', r'dispenser|lsd'),
 ('s', 'paper_holder', r'paper holder'),
 ('s', 'grab_bar', r'grab bar'),
 ('s', 'shelf', r'shelf|corner|soap rack'),
 ('s', 'flange', r'flange'),
 ('s', 'nipple', r'nipple|extension|bend pipe|mixer leg|l bend|bracket|fastner|fastener|rack bolt'),
 ('s', 'tank', r'tank'),
 ('s', 'solvent', r'solvent'),
 ('s', 'cpvc', r'c-?pvc'),
 ('s', 'swr', r'\bswr\b'),
 ('s', 'upvc', r'u-?pvc'),
 ('s', 'agri', r'agri|column|borewell'),
 ('s', 'garden_pipe', r'garden|hose|suction|braided pipe|water level pipe'),
 ('s', 'brass_fitting', r'brass'),
 ('s', 'pipe_fitting', r'elbow|tee\b|coupler|socket|reducer|union|bend|end cap|plug|clip|clamp|adaptor|adapter|mta|fta|bush|cross|cowl|door|trap'),
 ('s', 'pipe', r'pipe'),
 # hardware
 ('h', 'fastener', r'self drilling screw|drywall screw|anchor bolt|wall plug|\bscrew'),
 ('h', 'hand_tool', r'measuring tape|level scale|plumb bob'),
 ('h', 'gate_fitting', r'hinge|aldrop|tower bolt|kunda|chool'),
 ('h', 'cutting_wheel', r'wheel|disc|grinding|flap'),
 ('h', 'drill_bit', r'drill|\bbit\b|bits|chuck|sds'),
 ('h', 'saw_blade', r'blade|hacksaw|saw'),
 ('h', 'abrasive', r'paper|abrasive|emery|regmal|sanding|roll'),
 ('h', 'wire_brush', r'wire brush|cup brush|wheel brush|brush'),
 ('h', 'gloves', r'glove|goggle|helmet|mask|safety|jacket|shoe'),
 ('h', 'tiling_tool', r'trowel|tile|spacer|leveling|levelling'),
 ('h', 'welding', r'weld|electrode|holder|earth clamp|cable lug'),
 ('h', 'rope', r'rope|sutli|twine|dori'),
 ('h', 'white_cement', r'white cement'),
 ('h', 'garden_pipe', r'garden pipe|hose pipe'),
 ('h', 'waterproof_chem', r'waterproof|lw\+|lw plus|dr\.? fixit|roofseal|raincoat|damp|seal|k2|jaylastic|bond|admix|coat'),
 ('h', 'crack_filler', r'crack'),
 ('h', 'gate_fitting', r'gate|hinge|aldrop|tower bolt|bolt|latch|handle|kunda|chool|wheel|roller|stopper|lock'),
 ('h', 'fastener', r'screw|nail|bolt|nut|washer|rivet|anchor|fastener|fastner|plug|rawl'),
 ('h', 'plastic_hw', r'tagari|bucket|mug|pipe|plastic|jali|sheet|tarpaulin|net|container|tub'),
 ('h', 'hand_tool', r'hammer|plier|spanner|wrench|screw ?driver|chisel|tape|measure|level|cutter|knife|scissor|file|rasp|clamp|vice|pliers|tool|trowel|float|line|sprayer|gun|pincer|punch|crowbar|axe|shovel|phawda|ghamela|kassi'),
]
