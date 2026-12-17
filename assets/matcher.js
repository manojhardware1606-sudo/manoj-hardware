// "Tell us your problem" helper: matches a customer's words (Hindi / Hinglish / English)
// to a problem, gives shop advice and ranks matching products. No AI service needed.
export const PROBLEMS = [
  { id: 'seepage', title: 'Seepage / dampness in walls (seelan)',
    words: ['seelan', 'silan', 'seepage', 'damp', 'neelan', 'nami', 'moist', 'geeli', 'gili', 'wet wall', 'deewar geeli', 'bubble', 'phool', 'paint phool', 'safed daag', 'efflorescence', 'namak', 'water coming', 'paani aa'],
    advice: 'First find where the water is coming from (roof, bathroom or a leaking pipe) and fix it. Scrape off loose paint, let the wall dry, apply a damp-proof / waterproof coat, then putty and paint. For new plaster, mix integral waterproofing (like British Paints Britproof Advanced) into the cement.',
    find: ['damp', 'seepage', 'waterproof', 'damp control', 'zero damp', 'britproof', 'damp proof', 'efflorescence', 'dr. fixit', 'raincoat', 'lw+'] },
  { id: 'roof', title: 'Roof / terrace leakage (chhat tapakna)',
    words: ['chhat', 'chat', 'roof', 'terrace', 'chhat tapak', 'tapak', 'barish', 'rain leak', 'ceiling leak', 'slab'],
    advice: 'Clean the terrace, open and fill cracks, then apply a terrace waterproof coating in 2 coats (with fibre mesh at joints and corners). Do it in dry weather before the monsoon.',
    find: ['roof', 'terrace', 'roofseal', 'waterproof', 'crack', 'damp proof', 'roofseal classic', 'dr. fixit', 'fastflex'] },
  { id: 'crack', title: 'Cracks in wall (darar)',
    words: ['crack', 'darar', 'daraar', 'daraaren', 'tooti deewar', 'hairline'],
    advice: 'Widen the crack slightly with a scraper, clean the dust, fill with crack filler (or putty for hairline cracks), let it dry, sand smooth and then prime and paint.',
    find: ['crack', 'putty', 'urp', 'bonding', 'crack-x', 'pidicrete'] },
  { id: 'rust', title: 'Rust on gate / grill (jang)',
    words: ['jang', 'zang', 'rust', 'gate', 'grill', 'grille', 'iron', 'loha', 'shutter', 'railing'],
    advice: 'Remove rust with a wire brush or sandpaper, apply one coat of red oxide / metal primer, then two coats of enamel paint.',
    find: ['red oxide', 'metal primer', 'rust', 'enamel', 'wire brush', 'sanding'] },
  { id: 'algae', title: 'Black spots / algae on outside walls',
    words: ['kai', 'algae', 'black spot', 'kale daag', 'kala', 'fungus', 'faphoond', 'colour fade', 'rang ud', 'fading', 'exterior', 'bahar ki deewar', 'outside wall'],
    advice: 'Wash the wall, treat fungus/algae, apply an exterior primer and then an anti-algal exterior emulsion. Premium exterior paints also resist dust and colour fading.',
    find: ['exterior', 'apex', 'ultima', 'ace', 'exterior primer', 'anti-algal', 'algae'] },
  { id: 'peel', title: 'Paint peeling / flaking',
    words: ['peel', 'peeling', 'utar', 'paint utar', 'chhil', 'flaking', 'patti', 'powder', 'chalking'],
    advice: 'Peeling usually means moisture or no primer. Scrape loose paint, fix any dampness, apply wall primer, putty where needed, then repaint.',
    find: ['primer', 'putty', 'damp', 'wall primer'] },
  { id: 'interior', title: 'Repaint rooms / interior walls',
    words: ['room', 'bedroom', 'hall', 'kitchen wall', 'interior', 'andar', 'repaint', 'naya rang', 'paint karwana', 'ghar ka paint', 'diwali', 'wall paint'],
    advice: 'Typical system: wall putty (if the wall is rough) → interior primer → 2 coats of emulsion. Choose distemper for budget, emulsion for washable walls, luxury emulsion for a premium finish. We can tint any shade on our machine.',
    find: ['interior', 'emulsion', 'distemper', 'putty', 'interior primer', 'tractor', 'apcolite', 'royale'] },
  { id: 'wood', title: 'Furniture polish / termite (deemak)',
    words: ['deemak', 'dimak', 'termite', 'furniture', 'polish', 'lakdi', 'wood', 'door polish', 'almari', 'varnish', 'sofa'],
    advice: 'For termites, treat the wood with a termite-protection solution first. For finishing, sand the surface, apply sealer and then PU / melamine polish.',
    find: ['termi', 'wood', 'woodtech', 'pu', 'melamyne', 'polish', 'varnish', 'sealer'] },
  { id: 'tap', title: 'Leaking or dripping tap (nal tapakna)',
    words: ['tap', 'nal', 'nall', 'tonti', 'drip', 'tap leak', 'nal tapak', 'faucet', 'spindle', 'cartridge'],
    advice: 'A dripping tap usually needs a new washer, disc or cartridge. If the tap body is damaged, replace it — PTMT taps are rust-free and low cost.',
    find: ['cartridge', 'disc', 'spindle', 'internal', 'ptmt', 'tap', 'teflon'] },
  { id: 'pipe', title: 'Pipe joint leaking / pipe fitting',
    words: ['pipe', 'joint leak', 'pipe leak', 'pipe phat', 'pipe toot', 'fitting', 'plumbing', 'line'],
    advice: 'For plastic pipe joints, cut and re-join with the correct solvent cement (CPVC for hot water, uPVC for cold). For threaded joints, use teflon tape; for a quick patch, use epoxy putty (M-Seal).',
    find: ['solvent', 'cpvc', 'upvc', 'teflon', 'm-seal', 'epoxy', 'fitting', 'ptfe', 'pv seal'] },
  { id: 'drain', title: 'Bad smell / cockroaches from drain',
    words: ['cockroach', 'cockroch', 'smell', 'badbu', 'drain', 'naali', 'nali', 'keede', 'kide', 'jam', 'block', 'choke', 'gutter'],
    advice: 'Fit a stainless steel cockroach trap in the floor drain and a bottle trap under basins — they block smell and insects. For blocked lines, check SWR pipes and traps.',
    find: ['cockroach', 'trap', 'drain', 'jali', 'bottle trap', 'swr'] },
  { id: 'tile', title: 'Tiles loose / tile fixing / tile gaps',
    words: ['tile', 'tiles', 'hollow', 'khokhla', 'tile gap', 'grout', 'marble', 'granite', 'stone', 'tile on tile'],
    advice: 'Use polymer tile adhesive instead of cement mortar — no hollow sound, tiles stay put, and you can fix tile-on-tile. Fill joints with grout or epoxy grout.',
    find: ['tile adhesive', 'tile', 'grout', 'roff', 'stone', 'nsa', 'starlike'] },
  { id: 'glue', title: 'Glue for wood / laminate / broken items',
    words: ['gond', 'gond lakdi', 'lakdi jod', 'jodna', 'chipkana', 'glue', 'gum', 'chipka', 'chipkana', 'jod', 'jodna', 'fevicol', 'laminate', 'plywood', 'sunmica', 'toota', 'broken'],
    advice: 'Wood & laminate: synthetic resin adhesive (Fevicol SH). Small broken items: instant adhesive. Metal / plastic repairs: epoxy adhesive.',
    find: ['fevicol', 'adhesive', 'fevikwik', 'araldite', 'epoxy'] },
  { id: 'shower', title: 'Shower / bathroom fittings',
    words: ['shower', 'bath', 'bathroom', 'health faucet', 'jet spray', 'towel', 'soap', 'washroom', 'toilet'],
    advice: 'We stock overhead and hand showers, health faucets, towel rods, soap dishes and complete bathroom sets. Tell us your budget and finish (chrome, black, SS).',
    find: ['shower', 'health faucet', 'jet spray', 'towel', 'soap', 'bath'] },
  { id: 'tank', title: 'Water tank / storage',
    words: ['tank', 'tanki', 'water storage', 'paani ki tanki', 'overhead'],
    advice: 'Choose 3-layer tanks for regular use and 4-layer for better insulation and hygiene. Tell us the capacity (500 L to 2000 L).',
    find: ['tank', 'pidifin', 'lw+'] },
  { id: 'floor', title: 'Floor / parking paint',
    words: ['floor paint', 'parking', 'farsh', 'floor', 'garage'],
    advice: 'For cement floors and parking, use a floor coating that resists foot and vehicle traffic. Industrial floors need epoxy systems.',
    find: ['floor guard', 'floor', 'epoxy', 'apcoflor'] },
  { id: 'gap', title: 'Gaps around windows, sinks or glass',
    words: ['gap', 'silicone', 'window gap', 'sink gap', 'glass', 'sealant', 'darz'],
    advice: 'Clean and dry the gap, then apply silicone sealant with a sealant gun. Use neutral-cure silicone on mirrors and stone.',
    find: ['sealant', 'silicone', 'gun', 'feviseal', 'm-seal', 'ezyseal'] },
  { id: 'hardware', title: 'Door / gate hardware',
    words: ['hinge', 'kabja', 'latch', 'tower bolt', 'chitkhni', 'aldrop', 'darwaza', 'handle', 'lock'],
    advice: 'We have hinges, tower bolts, aldrops and gate fittings. Bring a photo or the old piece to match the size.',
    find: ['hinge', 'bolt', 'aldrop', 'gate', 'chool'] },
];

const norm = s => String(s || '').toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}+.\- ]/gu, ' ').replace(/\s+/g, ' ').trim();

export function detect(q) {
  const t = ' ' + norm(q) + ' ';
  const hits = [];
  for (const p of PROBLEMS) {
    let s = 0;
    for (const w of p.words) if (t.includes(norm(w))) s += w.length > 4 ? 2 : 1;
    if (s) hits.push({ p, s });
  }
  return hits.sort((a, b) => b.s - a.s).map(h => h.p);
}

export function hay(p) {
  return p._h || (p._h = norm([p.name, p.brand, p.sub, p.category, p.problems, p.uses, p.description].join(' ')));
}

export function score(p, terms) {
  const h = hay(p); let s = 0;
  const name = norm(p.name);
  for (const t of terms) {
    if (!t) continue;
    if (name.includes(t)) s += 6;
    else if (h.includes(t)) s += 2;
  }
  if (s && !String(p.image_type || '').includes('placeholder')) s += 1;
  return s;
}

export function suggest(q, products, limit = 12) {
  const probs = detect(q);
  const words = norm(q).split(' ').filter(w => w.length > 2);
  const terms = [...new Set([...probs.slice(0, 2).flatMap(p => p.find.map(norm)), ...words])];
  const ranked = products.map(p => [score(p, terms), p]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]);
  // keep variety: at most 3 per sub-category in the top list
  const out = [], per = {};
  for (const [, p] of ranked) {
    const k = p.sub; per[k] = (per[k] || 0) + 1;
    if (per[k] <= 3) out.push(p);
    if (out.length >= limit) break;
  }
  return { problems: probs, products: out };
}

export function search(q, products) {
  const terms = norm(q).split(' ').filter(Boolean);
  if (!terms.length) return products;
  return products.map(p => {
    const h = hay(p); let s = 0;
    for (const t of terms) { if (!h.includes(t)) return [0, p]; s += norm(p.name).includes(t) ? 3 : 1; }
    return [s, p];
  }).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]).map(x => x[1]);
}
