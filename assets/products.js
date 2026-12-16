import { Viewer } from '/assets/viewer3d.js';
import { suggest, search, PROBLEMS } from '/assets/matcher.js';
import * as S from '/assets/sound.js';

// The website reads the Google Sheet "Manoj Hardware Website Catalogue" (tab "Website").
// The sheet must be shared as "Anyone with the link: Viewer". If the sheet can't be read,
// the copy saved with the website (/data/products.json) is used instead.
const SHEET_ID = '1rkWFp4ikKTyiQsuX33I8uQ6RSwXLRtBBj8FxivRDfF8';
const SHEET_TAB = 'Website';
const WA = '919229435381';
const PAGE = 48;

const $ = s => document.querySelector(s);
const el = (t, a = {}, ...c) => { const e = document.createElement(t); for (const k in a) k === 'class' ? e.className = a[k] : k.startsWith('on') ? e.addEventListener(k.slice(2), a[k]) : e.setAttribute(k, a[k]); for (const x of c) e.append(x); return e; };
const money = v => v ? '₹' + Number(v).toLocaleString('en-IN', { maximumFractionDigits: 2 }) : '';

function parseCSV(text) {
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(f); f = ''; }
    else if (c === '\n') { row.push(f); rows.push(row); row = []; f = ''; }
    else if (c !== '\r') f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  return rows;
}

function fromSheet(rows) {
  const H = rows[0].map(h => h.trim());
  const col = n => H.findIndex(h => h.toLowerCase().startsWith(n.toLowerCase()));
  const C = { id: col('Product ID'), show: col('Show on'), name: col('Product Name'), brand: col('Brand'), cat: col('Category'), sub: col('Sub-category'), desc: col('Description'), uses: col('Best For'), prob: col('Problems'), packs: col('Pack Sizes'), mrp: col('MRP by Pack'), from: col('MRP From'), shades: col('Shade Groups'), img: col('Image File'), url: col('Image URL'), itype: col('Image Type'), shape: col('3D Shape'), color: col('Brand Colour'), off: col('Official Page') };
  if (C.name < 0 || C.brand < 0) throw new Error('bad sheet');
  const out = [];
  for (const r of rows.slice(1)) {
    const g = k => C[k] >= 0 ? (r[C[k]] || '').trim() : '';
    if (!g('name') || /^no$/i.test(g('show'))) continue;
    const mrps = {}; g('mrp').split('|').forEach(s => { const m = s.split(':'); if (m.length > 1) mrps[m[0].trim()] = parseFloat(m.slice(1).join(':').replace(/[^\d.]/g, '')); });
    const packs = g('packs').split('|').map(s => s.trim()).filter(Boolean).map(p => ({ pack: p, mrp: mrps[p] || null }));
    out.push({ id: g('id'), name: g('name'), brand: g('brand'), category: g('cat'), sub: g('sub'), description: g('desc'), uses: g('uses'), problems: g('prob'), packs, mrp_from: parseFloat(g('from')) || null, shades: parseInt(g('shades')) || 0, image: g('img'), image_url: g('url'), image_type: g('itype'), shape: g('shape') || 'box', color: g('color') || '#14213d', official: g('off') });
  }
  return out;
}

async function loadProducts() {
  try {
    const r = await fetch(`https://docs.google.com/spreadsheets/d/${SHEET_ID}/gviz/tq?tqx=out:csv&sheet=${encodeURIComponent(SHEET_TAB)}`, { cache: 'no-store' });
    if (!r.ok) throw 0;
    const t = await r.text();
    if (t.trim().startsWith('<')) throw 0;
    const p = fromSheet(parseCSV(t));
    if (p.length > 50) { $('#src').textContent = 'Live from our product sheet'; return p; }
  } catch (e) {}
  const r = await fetch('/data/products.json');
  $('#src').textContent = '';
  return r.json();
}

const imgOf = p => p.image ? '/img/' + p.image : (p.image_url || '');

let ALL = [], VIEW = [], shown = 0, viewer = null, cat = 'All';

function card(p, i) {
  const src = imgOf(p);
  const c = el('button', { class: 'pc', style: `animation-delay:${(i % PAGE) * 18}ms`, 'aria-label': p.name, onclick: () => open(p) },
    el('div', { class: 'ph' }, src ? el('img', { src, alt: p.name, loading: 'lazy', onerror: e => { const ph = e.target.parentNode; e.target.remove(); ph.classList.add('noimg'); ph.style.setProperty('--c', p.color); ph.prepend(el('b', {}, p.brand)); } }) : '', el('span', { class: 'spin', title: 'View in 3D' }, '360°')),
    el('div', { class: 'pb' }, el('small', { style: `color:${p.color}` }, p.brand), el('h3', {}, p.name), el('p', {}, p.sub),
      el('div', { class: 'pr' }, p.mrp_from ? el('b', {}, 'MRP from ' + money(p.mrp_from)) : el('b', { class: 'ask' }, 'Ask for price'), el('span', {}, (p.packs || []).length > 1 ? p.packs.length + ' sizes' : (p.packs[0] || {}).pack || ''))));
  c.addEventListener('mouseenter', () => S.click(), { once: true });
  return c;
}

function render(reset = true) {
  const g = $('#grid');
  if (reset) { g.innerHTML = ''; shown = 0; }
  const part = VIEW.slice(shown, shown + PAGE);
  part.forEach((p, i) => g.append(card(p, i)));
  shown += part.length;
  $('#more').style.display = shown < VIEW.length ? '' : 'none';
  $('#count').textContent = `${VIEW.length.toLocaleString('en-IN')} products`;
}

function apply() {
  const q = $('#q').value.trim(), b = $('#brand').value, sort = $('#sort').value;
  let v = ALL.filter(p => (cat === 'All' || p.category === cat) && (!b || p.brand === b));
  if (q) v = search(q, v);
  if (sort === 'low') v = [...v].sort((a, c) => (a.mrp_from || 9e9) - (c.mrp_from || 9e9));
  if (sort === 'high') v = [...v].sort((a, c) => (c.mrp_from || 0) - (a.mrp_from || 0));
  if (sort === 'az') v = [...v].sort((a, c) => a.name.localeCompare(c.name));
  const rank = p => String(p.image_type).includes('placeholder') ? 2 : (p.image ? 0 : 1);
  if (sort === 'photo' && !q) v = [...v].sort((a, c) => rank(a) - rank(c));
  VIEW = v; render();
}

function open(p) {
  S.whoosh();
  const m = $('#modal'); m.classList.add('on'); document.body.style.overflow = 'hidden';
  $('#m-brand').textContent = p.brand; $('#m-brand').style.color = p.color;
  $('#m-name').textContent = p.name;
  $('#m-sub').textContent = `${p.category} · ${p.sub}`;
  $('#m-desc').textContent = p.description;
  $('#m-uses').textContent = p.uses || '';
  const tb = $('#m-packs'); tb.innerHTML = '';
  (p.packs || []).forEach(x => tb.append(el('tr', {}, el('td', {}, x.pack), el('td', {}, x.mrp ? money(x.mrp) : 'Ask us'))));
  $('#m-note').textContent = p.shades > 1 ? `MRP shown is for the base/white shade. Deeper shades cost a little more — ask us for your shade.` : '';
  const ph = $('#m-photo'); const src = imgOf(p);
  ph.innerHTML = ''; if (src && !String(p.image_type).includes('placeholder')) ph.append(el('img', { src, alt: p.name }));
  $('#m-photo-wrap').style.display = ph.childElementCount ? '' : 'none';
  $('#m-off').style.display = p.official ? '' : 'none'; $('#m-off').href = p.official || '#';
  const msg = `Hello Manoj Hardware, I want the price/availability of: ${p.brand} ${p.name}${p.packs && p.packs.length ? ' (' + p.packs.map(x => x.pack).join(', ') + ')' : ''}.`;
  $('#m-wa').href = `https://wa.me/${WA}?text=${encodeURIComponent(msg)}`;
  if (!viewer) viewer = new Viewer($('#stage'));
  viewer.start();
  // only same-site photos can be printed on the 3D label
  viewer.show(p, p.image && !String(p.image_type).includes('placeholder') ? '/img/' + p.image : '');
  history.replaceState(null, '', '#p=' + encodeURIComponent(p.id));
}
function close() { $('#modal').classList.remove('on'); document.body.style.overflow = ''; viewer && viewer.stop(); S.pop(); history.replaceState(null, '', location.pathname); }

function helper() {
  const box = $('#hq'), out = $('#hout');
  const run = () => {
    const q = box.value.trim(); if (!q) return;
    S.chime();
    const r = suggest(q, ALL, 12);
    out.innerHTML = '';
    if (r.problems.length) {
      const p = r.problems[0];
      out.append(el('div', { class: 'adv' }, el('h3', {}, '🛠️ ' + p.title), el('p', {}, p.advice),
        r.problems[1] ? el('p', { class: 'also' }, 'Also related: ' + r.problems.slice(1, 3).map(x => x.title).join(', ')) : ''));
    } else {
      out.append(el('div', { class: 'adv' }, el('h3', {}, 'Here is what matches your words'), el('p', {}, 'Not sure? Send us a photo on WhatsApp and we will suggest the right product.')));
    }
    const res = $('#hres'); res.innerHTML = '';
    const g = el('div', { class: 'grid small' });
    r.products.forEach((p, i) => g.append(card(p, i)));
    if (!r.products.length) g.append(el('p', {}, 'No exact product found — please WhatsApp us your problem.'));
    res.append(el('h3', { style: 'margin:18px 0 0' }, 'Suggested products'), g);
    out.append(el('a', { class: 'btn wa', target: '_blank', rel: 'noopener', href: `https://wa.me/${WA}?text=${encodeURIComponent('Hello Manoj Hardware, my problem: ' + q)}` }, '💬 Ask our expert on WhatsApp'));
    $('#help').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  $('#hgo').addEventListener('click', run);
  box.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); run(); } });
  const chips = ['Deewar mein seelan', 'Chhat tapak rahi hai', 'Gate par jang', 'Nal tapak raha hai', 'Tiles nikal rahi hain', 'Naali se badbu', 'Deewar mein darar', 'Furniture polish'];
  chips.forEach(c => $('#hchips').append(el('button', { class: 'chip', onclick: () => { box.value = c; run(); } }, c)));
}

async function main() {
  S.bindToggle($('#snd'));
  helper();
  ALL = await loadProducts();
  const cats = ['All', ...new Set(ALL.map(p => p.category))];
  const cw = $('#cats');
  cats.forEach(c => cw.append(el('button', { class: 'chip' + (c === 'All' ? ' on' : ''), onclick: e => { cat = c; cw.querySelectorAll('.chip').forEach(x => x.classList.remove('on')); e.currentTarget.classList.add('on'); S.click(); apply(); } }, c)));
  const bs = [...new Set(ALL.map(p => p.brand))].sort();
  bs.forEach(b => $('#brand').append(el('option', { value: b }, b)));
  let t; $('#q').addEventListener('input', () => { clearTimeout(t); t = setTimeout(apply, 180); });
  $('#brand').addEventListener('change', apply); $('#sort').addEventListener('change', apply);
  $('#more').addEventListener('click', () => { S.click(); render(false); });
  $('#mclose').addEventListener('click', close);
  $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  $('#m-spin').addEventListener('click', () => { S.whoosh(); viewer && viewer.spinOnce(); });
  const u = new URLSearchParams(location.search);
  if (u.get('q')) $('#q').value = u.get('q');
  if (u.get('brand')) $('#brand').value = u.get('brand');
  apply();
  const h = location.hash.match(/#p=(.+)/);
  if (h) { const p = ALL.find(x => x.id === decodeURIComponent(h[1])); if (p) open(p); }
}
main();
