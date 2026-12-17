// Product showcase: products hub, category / tab pages, product pop-up (modal on desktop, bottom sheet on mobile).
// Marketing only – no commercial figures are shown. Data: /data/catalog.json (built by tools/build_showcase.py),
// optionally overlaid with selected columns of the Google Sheet (hide "No" rows, add new rows).
import { suggest, search } from '/assets/matcher.js';
import * as S from '/assets/sound.js';

const WA = '919229435381';
const SHEET_ID = '1rkWFp4ikKTyiQsuX33I8uQ6RSwXLRtBBj8FxivRDfF8';
const SHEET_TAB = 'Website';
// Only these columns are ever requested: ID, Show, Name, Brand, Category, Sub-category, Best For, Problems, Pack Sizes, Image File, Image URL
const SHEET_COLS = 'select A,B,C,D,E,F,H,I,J,N,O';
const STEP = 24;
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const PAGE = document.body.dataset.page;

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const label = b => b === 'Assorted' ? 'Assorted / Local brands' : b;
const imgSrc = i => !i ? '' : i.startsWith('http') ? i : '/img/' + i;

let CAT = null, ITEMS = [], BYID = new Map(), TYPES = {};

// ------------------------------------------------------------------ data
async function loadCatalog() {
  const r = await fetch('/data/catalog.json');
  CAT = await r.json();
  TYPES = CAT.types;
  const F = CAT.fields;
  ITEMS = CAT.items.map(row => {
    const x = Object.fromEntries(F.map((f, i) => [f, row[i]]));
    return decorate(x);
  });
  ITEMS.forEach(x => BYID.set(x.id, x));
  return ITEMS;
}
function tabName(c, t) { const tb = CAT.cats[c]?.tabs.find(x => x.k === t); return tb ? tb.n : ''; }
function decorate(x) {
  // fields used by matcher.js (search + problem helper)
  x.name = x.n; x.brand = x.b; x.category = CAT.cats[x.c]?.n || '';
  x.sub = x.g && x.g !== 'Other Paints & Coatings' ? x.g : tabName(x.c, x.t);
  x.problems = x.tg || ''; x.uses = tabName(x.c, x.t); x.description = (TYPES[x.k] || {}).w || '';
  x.rank = x.i && !x.i.startsWith('http') && !(x.fl & 2) ? 0 : x.i ? 1 : 2;
  return x;
}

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
const guessCat = (cat, sub, name) => {
  const s = `${cat} ${sub} ${name}`.toLowerCase();
  if (/paint|emulsion|primer|putty|enamel|distemper|texture|stainer|wood finish/.test(s)) return 'paints';
  if (/sanitar|bath|tap|shower|pipe|fitting|plumb|basin|faucet|cistern|drain|tank|cpvc|upvc|swr/.test(s)) return 'sanitary';
  return 'hardware';
};
const guessTab = c => ({ paints: 'specialty', sanitary: 'drainage', hardware: 'safety' }[c]);

// Overlay from the Google Sheet (only the columns in SHEET_COLS). Never blocks the page; silently skipped if the sheet can't be read.
async function sheetOverlay() {
  try {
    const ctl = new AbortController(); setTimeout(() => ctl.abort(), 7000);
    const url = `https://docs.google.com/spreadsheets/d/${SHEET_ID}/gviz/tq?tqx=out:csv&sheet=${encodeURIComponent(SHEET_TAB)}&tq=${encodeURIComponent(SHEET_COLS)}`;
    const r = await fetch(url, { cache: 'no-store', signal: ctl.signal });
    if (!r.ok) return false;
    const t = await r.text();
    if (t.trim().startsWith('<')) return false;
    const rows = parseCSV(t);
    const H = rows[0].map(h => h.trim().toLowerCase());
    const col = n => H.findIndex(h => h.startsWith(n));
    const C = { id: col('product id'), show: col('show'), name: col('product name'), brand: col('brand'), cat: col('category'), sub: col('sub'), uses: col('best for'), prob: col('problems'), packs: col('pack'), img: col('image file'), url: col('image url') };
    if (C.id < 0 || C.name < 0) return false;
    let changed = false;
    for (const r of rows.slice(1)) {
      const g = k => C[k] >= 0 ? (r[C[k]] || '').trim() : '';
      const id = g('id'); if (!id) continue;
      const hide = /^no$/i.test(g('show'));
      const have = BYID.get(id) || BYID.get(id.replace(/-rate-chart/, ''));   // a few Sheet IDs carry old list wording; the website ids drop it
      if (have) { if (hide && !have.hidden) { have.hidden = true; changed = true; } continue; }
      if (hide || !g('name')) continue;
      const c = guessCat(g('cat'), g('sub'), g('name'));
      const x = decorate({ id, n: g('name'), b: g('brand') || 'Assorted', c, t: guessTab(c), g: g('sub'), k: '', v: g('packs').split('|').map(s => s.trim()).filter(Boolean),
        i: g('img') || g('url'), tg: [g('uses'), g('prob')].join(' ').toLowerCase(), fl: 0, col: '#14213d', off: '', sh: 'box' });
      x.sheetOnly = true; x.uses = g('uses');
      ITEMS.push(x); BYID.set(id, x); changed = true;
    }
    return changed;
  } catch (e) { return false; }
}
const visible = () => ITEMS.filter(x => !x.hidden);

// ------------------------------------------------------------------ cards
const ICON = x => (TYPES[x.k] || {}).i || { paints: 'bucket', sanitary: 'tap', hardware: 'tool' }[x.c];
const phHTML = x => `<div class="ph" data-c="${x.c}"><svg aria-hidden="true"><use href="/assets/icons.svg#i-${ICON(x)}"/></svg><b>${esc(x.n)}</b><i>${esc(label(x.b))}</i></div>`;
function cardHTML(x, i) {
  const src = imgSrc(x.i);
  const im = src ? `<img src="${esc(src)}" alt="${esc(x.n + ' – ' + label(x.b))}" width="400" height="400" loading="lazy" decoding="async" referrerpolicy="no-referrer">` : phHTML(x);
  return `<a class="pcard" href="${x.sheetOnly ? '/products/?p=' + encodeURIComponent(x.id) : '/products/' + x.id + '/'}" data-id="${esc(x.id)}" style="--i:${i};--bc:${x.col}">` +
    `<div class="pimg${x.fl & 2 ? ' page' : ''}" data-ic="${ICON(x)}" data-c="${x.c}">${im}</div><span class="bchip-s">${esc(label(x.b))}</span>` +
    `<div class="pbody"><h3>${esc(x.n)}</h3><p>${esc(x.sub)}</p><span class="more">View details →</span></div></a>`;
}

// paged grid with "show more" + auto-load when the button scrolls into view
function makeGrid(grid, moreBtn, countEl) {
  let list = [], shown = 0;
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => e.isIntersecting && more()), { rootMargin: '600px' }) : null;
  function more() {
    if (shown >= list.length) return;
    const part = list.slice(shown, shown + STEP);
    grid.insertAdjacentHTML('beforeend', part.map((x, i) => cardHTML(x, i)).join(''));
    shown += part.length; upd();
  }
  function upd() {
    moreBtn.hidden = shown >= list.length;
    if (countEl) countEl.textContent = list.length ? `${list.length.toLocaleString('en-IN')} product${list.length > 1 ? 's' : ''}` : '';
  }
  moreBtn.addEventListener('click', () => { S.click(); more(); });
  io && io.observe(moreBtn);
  return {
    set(l, keepFirst = 0) {
      list = l;
      if (keepFirst) { shown = keepFirst; upd(); return; }
      grid.innerHTML = ''; shown = 0;
      if (!l.length) { grid.innerHTML = `<div class="empty"><p>No products match. Try another word – or ask us, we probably have it.</p><a class="btn wa" target="_blank" rel="noopener" href="https://wa.me/${WA}?text=${encodeURIComponent('Hi Manoj Hardware, I am looking for a product. Please help.')}">💬 Ask on WhatsApp</a></div>`; upd(); return; }
      more();
    },
  };
}

// ------------------------------------------------------------------ product pop-up
const dlg = $('#dlg');
const cache = new Map();
let openId = null, pushed = false, baseTitle = document.title, baseURL = location.pathname + location.search, viewer = null, lastFocus = null;

function waLink(x) { return `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm interested in ${x.n} (${label(x.b)}). Please share details.`)}`; }
function sheetDetail(x) {
  const li = a => a.map(v => `<li>${esc(v)}</li>`).join('');
  const rel = visible().filter(y => y.c === x.c && y.t === x.t && y.id !== x.id).slice(0, 10);
  return `<article class="pd" id="pd" data-id="${esc(x.id)}" style="--bc:${x.col}"><div class="gal" data-ic="${ICON(x)}" data-c="${x.c}">${x.i ? `<img src="${esc(imgSrc(x.i))}" alt="${esc(x.n + ' – ' + label(x.b))}" referrerpolicy="no-referrer"><span class="note">Photo for reference</span>` : phHTML(x)}</div>
  <div class="info"><div class="badges"><a class="badge c-${x.c}" href="/products/${x.c}/">${esc(x.category)}</a><a class="badge" href="/products/${x.c}/${x.t}/">${esc(tabName(x.c, x.t))}</a></div>
  <div class="brand">${esc(label(x.b))}</div><h2 class="t">${esc(x.n)}</h2>
  <h2 class="s">What is it</h2><p>${esc(x.sub ? `A ${x.sub.toLowerCase()} product from ${label(x.b)}.` : `A product from ${label(x.b)}.`) } Ask us for the details of this item.</p>
  ${x.uses ? `<h2 class="s">Applications</h2><ul>${li(x.uses.split(/[,|]/).map(s => s.trim()).filter(Boolean))}</ul>` : ''}
  ${x.v.length ? `<h2 class="s">Sizes / variants</h2><div class="vars">${x.v.map(v => `<span>${esc(v)}</span>`).join('')}</div>` : ''}
  <div class="cta2"><a class="btn wa" href="${esc(waLink(x))}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="/assets/icons.svg#i-wa"/></svg>Enquire on WhatsApp</a><a class="btn navy" href="tel:+919229435381"><svg aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg>Call Shop</a></div>
  <p class="small">Ask us to confirm the exact model, size, colour/shade and availability before you buy.</p></div>
  ${rel.length ? `<section class="related"><h2>More in ${esc(tabName(x.c, x.t))}</h2><div class="rrow">${rel.map(cardHTML).join('')}</div></section>` : ''}</article>`;
}
async function detailFor(id) {
  if (cache.has(id)) return cache.get(id);
  const x = BYID.get(id);
  let h;
  if (x && x.sheetOnly) h = sheetDetail(x);
  else {
    const r = await fetch(`/products/${encodeURIComponent(id)}/`);
    if (!r.ok) throw new Error('not found');
    const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
    const pd = doc.querySelector('#pd');
    if (!pd) throw new Error('no detail');
    const h1 = pd.querySelector('h1.t'); if (h1) h1.outerHTML = `<h2 class="t" id="dtitle">${h1.innerHTML}</h2>`;
    h = pd.outerHTML;
  }
  cache.set(id, h); return h;
}
async function openProduct(id, push = true) {
  if (!dlg) { location.href = `/products/${id}/`; return; }
  const x = BYID.get(id);
  if (!openId) lastFocus = document.activeElement;
  openId = id; stop3D();
  S.whoosh();
  dlg.hidden = false; dlg.classList.add('on'); document.documentElement.style.overflow = 'hidden';
  const body = $('#dbody'); body.innerHTML = '<div class="loadbox">Loading…</div>';
  $('#dbox').scrollTop = 0; $('#dbox').style.transform = '';
  const url = x && x.sheetOnly ? `/products/?p=${encodeURIComponent(id)}` : `/products/${id}/`;
  if (push) { history.pushState({ pd: id }, '', url); pushed = true; } else history.replaceState({ pd: id }, '', url);
  if (x) document.title = `${x.n} (${label(x.b)}) in Ujjain – Manoj Hardware`;
  try {
    const h = await detailFor(id);
    if (openId !== id) return;
    body.innerHTML = h;
    const t = $('h2.t', body); if (t) { t.id = 'dtitle'; dlg.setAttribute('aria-labelledby', 'dtitle'); }
  } catch (e) {
    body.innerHTML = `<div class="loadbox"><p>Sorry, this product could not be loaded.</p><a class="btn wa" target="_blank" rel="noopener" href="https://wa.me/${WA}">💬 Ask on WhatsApp</a></div>`;
  }
  $('#dx').focus({ preventScroll: true });
}
function closeUI() {
  if (!openId) return;
  openId = null; stop3D();
  dlg.classList.remove('on'); dlg.hidden = true; document.documentElement.style.overflow = '';
  document.title = baseTitle; S.pop();
  lastFocus && lastFocus.focus && lastFocus.focus({ preventScroll: true });
}
function closeProduct() {
  if (pushed && history.state && history.state.pd) { history.back(); return; } // popstate closes the UI
  closeUI(); history.replaceState(history.state && history.state.tab ? history.state : null, '', baseURL);
}
if (dlg) {
  $('#dx').addEventListener('click', closeProduct);
  dlg.addEventListener('click', e => { if (e.target === dlg) closeProduct(); });
  document.addEventListener('keydown', e => {
    if (!openId) return;
    if (e.key === 'Escape') closeProduct();
    if (e.key === 'Tab') { // keep focus inside the dialog
      const f = $$('a[href],button:not([hidden]),[tabindex]:not([tabindex="-1"])', dlg).filter(n => n.offsetParent);
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  // swipe down to close the bottom sheet (mobile)
  const box = $('#dbox'); let y0 = null, dy = 0;
  box.addEventListener('touchstart', e => { if (box.scrollTop <= 0 || e.target.closest('#grab')) { y0 = e.touches[0].clientY; dy = 0; } }, { passive: true });
  box.addEventListener('touchmove', e => { if (y0 == null) return; dy = e.touches[0].clientY - y0; if (dy > 0 && box.scrollTop <= 0) box.style.transform = `translateY(${dy}px)`; else box.style.transform = ''; }, { passive: true });
  box.addEventListener('touchend', () => { if (y0 == null) return; if (dy > 110) closeProduct(); else box.style.transform = ''; y0 = null; });
}
addEventListener('popstate', e => {
  const st = e.state || {};
  if (st.pd) openProduct(st.pd, false);
  else { closeUI(); pushed = false; if (PAGE === 'cat') catFromState(st); }
});
// open product cards in the pop-up (plain links still work: new tab, no JS, crawlers)
document.addEventListener('click', e => {
  const a = e.target.closest('a.pcard[data-id]');
  if (!a || !dlg || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
  if (!BYID.size) return; // data not ready yet: follow the link
  e.preventDefault();
  openProduct(a.dataset.id, !openId);
});

// ------------------------------------------------------------------ 3D view (optional, loaded on demand)
document.addEventListener('click', async e => {
  const b = e.target.closest('.v3d'); if (!b) return;
  const st = b.parentNode.querySelector('.stage');
  const d = JSON.parse(b.dataset['3d']);
  st.classList.add('on'); S.whoosh();
  if (!st.querySelector('.back')) {
    st.insertAdjacentHTML('afterbegin', '<button class="btn gold back" type="button">✕ Back to photo</button>');
    st.querySelector('.back').addEventListener('click', ev => { ev.stopPropagation(); stop3D(); });
  }
  try {
    const { Viewer } = await import('/assets/viewer3d.js');
    if (viewer && viewer.host !== st) { viewer.stop(); viewer = null; }
    if (!viewer) viewer = new Viewer(st);
    viewer.show({ name: d.name, brand: d.brand, color: d.color, shape: d.shape, packs: d.packs.map(p => ({ pack: p })) }, d.img);
  } catch (err) { st.classList.remove('on'); }
});
function stop3D() { if (viewer) { viewer.stop(); viewer.host.classList.remove('on'); viewer.host.querySelector('canvas')?.remove(); viewer = null; } }

// ------------------------------------------------------------------ problem helper (kept from the old Products page)
function helper() {
  const box = $('#hq'); if (!box) return;
  const out = $('#hout');
  const run = () => {
    const q = box.value.trim(); if (!q || !ITEMS.length) return;
    S.chime();
    const r = suggest(q, visible(), 12);
    out.innerHTML = '';
    const p = r.problems[0];
    out.insertAdjacentHTML('beforeend', p
      ? `<div class="adv"><h3>🛠️ ${esc(p.title)}</h3><p>${esc(p.advice)}</p>${r.problems[1] ? `<p class="also">Also related: ${esc(r.problems.slice(1, 3).map(x => x.title).join(', '))}</p>` : ''}</div>`
      : `<div class="adv"><h3>Here is what matches your words</h3><p>Not sure? Send us a photo on WhatsApp and we will suggest the right product.</p></div>`);
    out.insertAdjacentHTML('beforeend', `<a class="btn wa" style="margin-top:12px" target="_blank" rel="noopener" href="https://wa.me/${WA}?text=${encodeURIComponent('Hi Manoj Hardware, my problem: ' + q)}">💬 Ask our expert on WhatsApp</a>`);
    $('#hres').innerHTML = `<h3 style="margin:18px 0 0;font-family:Oswald,sans-serif;color:var(--navy)">Suggested products</h3><div class="pgrid">${r.products.length ? r.products.map(cardHTML).join('') : '<p class="empty">No exact product found – please WhatsApp us your problem.</p>'}</div>`;
    $('#help').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
  };
  $('#hgo').addEventListener('click', run);
  box.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); run(); } });
  ['Deewar mein seelan', 'Chhat tapak rahi hai', 'Gate par jang', 'Nal tapak raha hai', 'Tiles nikal rahi hain', 'Naali se badbu', 'Deewar mein darar', 'Furniture polish']
    .forEach(c => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = c; b.onclick = () => { box.value = c; run(); }; $('#hchips').append(b); });
}

// ------------------------------------------------------------------ search input helper
function bindSearch(onChange) {
  const q = $('#q'), x = $('#qx'); let t;
  q.addEventListener('input', () => { x.hidden = !q.value; clearTimeout(t); t = setTimeout(onChange, 120); });
  x.addEventListener('click', () => { q.value = ''; x.hidden = true; onChange(); q.focus(); });
  q.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); q.blur(); } });
  return () => q.value.trim();
}

// ------------------------------------------------------------------ hub page
async function hub() {
  const res = $('#results'), G = makeGrid($('#grid'), $('#more'), $('#count'));
  let brand = '';
  const getQ = bindSearch(apply);
  function apply() {
    const q = getQ();
    $$('.bchip').forEach(b => { const on = b.dataset.brand === brand; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    if (!q && !brand) { res.hidden = true; history.replaceState(history.state, '', '/products/'); return; }
    res.hidden = false;
    let v = visible().filter(x => !brand || x.b === brand);
    v = q ? search(q, v) : [...v].sort((a, b) => a.rank - b.rank);
    G.set(v);
    if (!v.length && brand) $('#grid').innerHTML = `<div class="empty"><p>We deal in <b>${esc(label(brand))}</b> – the full range is not listed online yet.</p><a class="btn wa" target="_blank" rel="noopener" href="https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm interested in ${label(brand)} products. Please share details.`)}">💬 Ask about ${esc(label(brand))}</a></div>`;
    const u = new URLSearchParams(); if (q) u.set('q', q); if (brand) u.set('brand', brand);
    if (!openId) history.replaceState(history.state, '', '/products/?' + u);
  }
  $$('.bchip').forEach(b => b.addEventListener('click', () => {
    S.click(); brand = brand === b.dataset.brand ? '' : b.dataset.brand; apply();
    if (brand) res.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
  }));
  $('#reset').addEventListener('click', () => { brand = ''; $('#q').value = ''; $('#qx').hidden = true; apply(); });
  // category cards: gentle parallax on pointer move
  if (!RM) $$('[data-par]').forEach(c => {
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(); c.style.setProperty('--px', ((e.clientX - r.left) / r.width - .5) * -18 + 'px'); c.style.setProperty('--py', ((e.clientY - r.top) / r.height - .5) * -14 + 'px'); });
    c.addEventListener('pointerleave', () => { c.style.setProperty('--px', '0px'); c.style.setProperty('--py', '0px'); });
  });
  helper();
  await loadCatalog();
  const u = new URLSearchParams(location.search);
  if (u.get('q')) { $('#q').value = u.get('q'); $('#qx').hidden = false; }
  if (u.get('brand')) brand = u.get('brand');
  if (u.get('q') || brand) apply();
  // old links: /products/#p=<id>  and sheet-only products: /products/?p=<id>
  const h = location.hash.match(/#p=(.+)/), pid = h ? decodeURIComponent(h[1]) : u.get('p');
  if (pid && BYID.has(pid)) { baseURL = '/products/'; openProduct(pid, false); pushed = false; }
  if (await sheetOverlay()) apply();
  if (pid && !BYID.has(pid) && BYID.size) { /* id only known after the sheet loads */ const x = BYID.get(pid); x && openProduct(pid, false); }
}

// ------------------------------------------------------------------ category page
const MOOD = { all: 'Every colour, every wall', interior: 'Warm & soft – for cosy rooms', exterior: 'Sky & sunshine – built for weather', dampproof: 'Deep-blue water shield', primers: 'Clean neutral base coats', enamels: 'Glossy & bold – metal and wood', specialty: 'Playful textures & tools' };
const LEADS = { interior: 'Warm, soft finishes for bedrooms, halls and kitchens.', exterior: 'Made for sun and rain – keep the outside of your home bright.', dampproof: 'Stop seepage and dampness – roofs, terraces, bathrooms and walls.', primers: 'The right base coat and putty for a smooth, long-lasting finish.', enamels: 'Gloss for gates and grills, polish and PU for wood.', specialty: 'Textures, stainers, painting tools and special coatings.' };
let catFromState = () => {};
async function catPage() {
  const c = document.body.dataset.cat;
  const st = { tab: document.body.dataset.tab, brand: '', grp: '' };
  const first = { h1: $('#h1').innerHTML, lead: $('#lead').textContent, title: document.title };
  const G = makeGrid($('#grid'), $('#more'), $('#count'));
  const ssr = +$('#grid').dataset.ssr || 0;
  const getQ = bindSearch(() => apply());
  const hdr = $('#hdr'); const setH = () => document.documentElement.style.setProperty('--hdr', (hdr ? hdr.offsetHeight : 60) + 'px'); setH(); addEventListener('resize', setH);
  let catItems = [];

  function tabItems() { return catItems.filter(x => st.tab === 'all' || x.t === st.tab); }
  function chips() {
    const cnt = {}; tabItems().forEach(x => cnt[x.b] = (cnt[x.b] || 0) + 1);
    const bs = Object.keys(cnt).sort((a, b) => (a === 'Assorted') - (b === 'Assorted') || cnt[b] - cnt[a]);
    if (st.brand && !cnt[st.brand]) st.brand = '';
    $('#bchips').innerHTML = bs.length > 1 ? [`<button type="button" class="chip${st.brand ? '' : ' on'}" data-b="">All brands</button>`, ...bs.map(b => `<button type="button" class="chip${st.brand === b ? ' on' : ''}" data-b="${esc(b)}" aria-pressed="${st.brand === b}">${esc(label(b))}<small>${cnt[b]}</small></button>`)].join('') : '';
    const gc = {}; tabItems().filter(x => !st.brand || x.b === st.brand).forEach(x => gc[x.sub] = (gc[x.sub] || 0) + 1);
    const gs = Object.keys(gc).sort();
    if (st.grp && !gc[st.grp]) st.grp = '';
    const sel = $('#grp');
    sel.hidden = gs.length < 2;
    sel.innerHTML = `<option value="">All collections (${gs.length})</option>` + gs.map(g => `<option value="${esc(g)}"${g === st.grp ? ' selected' : ''}>${esc(g)} (${gc[g]})</option>`).join('');
  }
  function apply(keep = 0) {
    chips();
    const q = getQ();
    let v = tabItems().filter(x => (!st.brand || x.b === st.brand) && (!st.grp || x.sub === st.grp));
    v = q ? search(q, v) : [...v].sort((a, b) => a.rank - b.rank);
    G.set(v, keep);
  }
  function heading() {
    const t = st.tab;
    const tabs = CAT.cats[c].tabs;
    $$('#tabs .tab').forEach(a => { const on = a.dataset.tab === t; a.classList.toggle('on', on); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
    if (t === 'all') { $('#h1').innerHTML = first.h1Cat || first.h1; $('#lead').textContent = first.leadCat || first.lead; document.title = first.titleCat || first.title; }
    else {
      const tn = tabs.find(x => x.k === t).n;
      const bc = {}; catItems.filter(x => x.t === t && x.b !== 'Assorted').forEach(x => bc[x.b] = (bc[x.b] || 0) + 1);
      const top = Object.keys(bc).sort((a, b) => bc[b] - bc[a]).slice(0, c === 'paints' ? 1 : c === 'sanitary' ? 2 : 0);
      $('#h1').textContent = tn; $('#lead').textContent = LEADS[t] || first.leadCat || first.lead;
      document.title = `${top.length ? top.join(' & ') + ' ' : ''}${tn} in Ujjain – Manoj Hardware`;
    }
    baseTitle = document.title;
    if (c === 'paints') { document.body.dataset.mood = t; const m = $('#moodname'); if (m) m.textContent = MOOD[t] || MOOD.all; }
    const act = $('#tabs .tab.on'); act && act.scrollIntoView({ block: 'nearest', inline: 'center', behavior: RM ? 'auto' : 'smooth' });
  }
  function setTab(t, push) {
    if (t === st.tab && !push) return;
    st.tab = t; st.grp = '';
    heading();
    const url = t === 'all' ? `/products/${c}/` : `/products/${c}/${t}/`;
    if (push) history.pushState({ tab: t }, '', url); baseURL = url;
    apply();
    const tabs = $('#tabs'); if (tabs.getBoundingClientRect().top < 0 || scrollY > tabs.offsetTop) scrollTo({ top: tabs.offsetTop - 8, behavior: RM ? 'auto' : 'smooth' });
  }
  catFromState = s => { if (s.tab && s.tab !== st.tab) { st.tab = s.tab; st.grp = ''; heading(); apply(); } else if (!s.tab && st.tab !== document.body.dataset.tab) { st.tab = document.body.dataset.tab; heading(); apply(); } };
  history.replaceState({ tab: st.tab }, '', location.pathname + location.search);

  $('#tabs').addEventListener('click', e => {
    const a = e.target.closest('a.tab'); if (!a || e.ctrlKey || e.metaKey || !catItems.length) return;
    e.preventDefault(); S.click(); setTab(a.dataset.tab, true);
  });
  $('#bchips').addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return; S.click(); st.brand = b.dataset.b; st.grp = ''; apply(); });
  $('#grp').addEventListener('change', e => { st.grp = e.target.value; apply(); });

  await loadCatalog();
  catItems = visible().filter(x => x.c === c);
  // texts for the "All" tab (when the page was opened on a sub-tab)
  const meta = { hardware: ['Hardware <em>&amp; tools</em>', 'Hardware, Tools, Adhesives & Dr. Fixit Waterproofing in Ujjain – Manoj Hardware'], sanitary: ['Sanitary <em>&amp; plumbing</em>', 'Bath Fittings, Taps, Showers, Sanitaryware & Pipes in Ujjain – Manoj Hardware'], paints: ['Paints <em>for every wall</em>', 'Asian Paints, Shalimar & British Paints – Interior, Exterior & Waterproofing Paints in Ujjain – Manoj Hardware'] }[c];
  first.h1Cat = meta[0]; first.titleCat = meta[1];
  first.leadCat = { hardware: 'Tools, power-tool accessories, adhesives, waterproofing chemicals (Dr. Fixit and more), tile adhesive, gate & door hardware and everyday site essentials.', sanitary: 'Taps and mixers, showers, sanitaryware, bath accessories, pipes, fittings and drainage – for a new bathroom or a quick repair.', paints: 'Interior and exterior paints, damp-proofing, primers and putty, enamels and wood finishes, textures and painting tools. Shades are tinted at the shop.' }[c];
  if (c === 'paints') { const m = $('#moodname'); if (m) m.textContent = MOOD[st.tab] || MOOD.all; }
  apply(ssr);   // keep the server-rendered first cards, continue from there
  if (await sheetOverlay()) { catItems = visible().filter(x => x.c === c); apply(); }
}

// ------------------------------------------------------------------ boot
S.bindToggle($('#snd'));
if (PAGE === 'hub') hub();
else if (PAGE === 'cat') catPage();
