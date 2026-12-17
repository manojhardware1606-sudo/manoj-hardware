// Manoj Hardware – site behaviour: menu, reveal-on-scroll, product pop-up (card first, details on click),
// paint-house filter, section highlighting, "tell us your problem" helper, and the Google Sheet "Show = No" switch.
// Marketing only – no commercial figures are shown anywhere.
import { suggest } from '/assets/matcher.js';

const WA = '919229435381';
const SHEET_ID = '1rkWFp4ikKTyiQsuX33I8uQ6RSwXLRtBBj8FxivRDfF8';
const SHEET_TAB = 'Website';
const SHEET_COLS = 'select A,B';            // only Product ID and Show are ever read
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const PAGE = document.body.dataset.page;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ------------------------------------------------------------------ menu
const burger = $('#burger'), nav = $('#nav');
burger?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  burger.setAttribute('aria-expanded', open);
});
nav?.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); burger?.setAttribute('aria-expanded', false); } });

// ------------------------------------------------------------------ reveal on scroll
function reveal(root = document) {
  const els = $$('.rv:not(.in)', root);
  if (RM || !('IntersectionObserver' in window)) { els.forEach(el => el.classList.add('in')); return; }
  const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' });
  els.forEach((el, i) => { el.style.transitionDelay = `${(i % 4) * 70}ms`; io.observe(el); });
}
reveal();

// ------------------------------------------------------------------ product pop-up
const dlg = $('#dlg'), body = $('#dlgbody');
let lastFocus = null, openId = null, homeURL = location.pathname + location.search + location.hash;
const cache = new Map();

async function fetchDetail(id) {
  if (cache.has(id)) return cache.get(id);
  const r = await fetch(`/products/${encodeURIComponent(id)}/`);
  if (!r.ok) throw new Error('not found');
  const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
  const pd = doc.getElementById('pd');
  if (!pd) throw new Error('no detail');
  pd.querySelector('h1')?.setAttribute('id', 'dlgtitle');
  cache.set(id, pd.outerHTML);
  return pd.outerHTML;
}

async function openProduct(id, push = true) {
  if (!dlg) { location.href = `/products/${id}/`; return; }
  let h;
  try { h = await fetchDetail(id); } catch (e) { location.href = `/products/${id}/`; return; }
  lastFocus = document.activeElement;
  body.innerHTML = h.replace('<h1', '<h2 class="dh1"').replace('</h1>', '</h2>');
  dlg.querySelector('.panel').setAttribute('aria-labelledby', 'dlgtitle');
  dlg.querySelector('.panel').scrollTop = 0;
  dlg.classList.add('on'); dlg.setAttribute('aria-hidden', 'false');
  document.body.classList.add('lock');
  requestAnimationFrame(() => requestAnimationFrame(() => dlg.classList.add('show')));
  if (push && openId === null) { homeURL = location.pathname + location.search + location.hash; history.pushState({ pid: id }, '', `/products/${id}/`); }
  else if (push) history.replaceState({ pid: id }, '', `/products/${id}/`);
  openId = id;
  $('.x', dlg).focus({ preventScroll: true });
}

function closeUI() {
  if (!dlg || openId === null) return;
  dlg.classList.remove('show');
  setTimeout(() => { dlg.classList.remove('on'); dlg.setAttribute('aria-hidden', 'true'); body.innerHTML = ''; }, RM ? 0 : 380);
  document.body.classList.remove('lock');
  openId = null;
  lastFocus?.focus?.({ preventScroll: true });
}
function closeProduct() {
  if (openId === null) return;
  if (history.state && history.state.pid) history.back(); else { closeUI(); history.replaceState(null, '', homeURL); }
}

document.addEventListener('click', e => {
  const a = e.target.closest('a.card[data-id]');
  if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
  if (!dlg) return;
  e.preventDefault();
  openProduct(a.dataset.id);
});
dlg?.addEventListener('click', e => { if (e.target.closest('[data-close]')) closeProduct(); });
addEventListener('keydown', e => {
  if (openId === null) return;
  if (e.key === 'Escape') closeProduct();
  if (e.key === 'Tab') {   // keep focus inside the pop-up
    const f = $$('a[href],button:not([disabled]),[tabindex]:not([tabindex="-1"])', dlg.querySelector('.panel')).filter(x => x.offsetParent !== null);
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f.at(-1).focus(); }
    else if (!e.shiftKey && document.activeElement === f.at(-1)) { e.preventDefault(); f[0].focus(); }
  }
});
addEventListener('popstate', e => {
  if (e.state && e.state.pid) openProduct(e.state.pid, false);
  else closeUI();
});
// swipe down to close on phones
{
  const panel = dlg?.querySelector('.panel'); let y0 = null;
  panel?.addEventListener('touchstart', e => { y0 = panel.scrollTop <= 0 ? e.touches[0].clientY : null; }, { passive: true });
  panel?.addEventListener('touchend', e => { if (y0 !== null && e.changedTouches[0].clientY - y0 > 110) closeProduct(); y0 = null; });
}

// ------------------------------------------------------------------ category page: paint-house filter + section highlight
if (PAGE === 'cat') {
  const btns = $$('.tabs button[data-brand]');
  btns.forEach(b => b.addEventListener('click', () => {
    btns.forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
    const v = b.dataset.brand;
    $$('.card[data-brand]').forEach(c => { c.hidden = !!v && c.dataset.brand !== v; });
  }));
  const links = $$('.tabs a[href^="#"]');
  if ('IntersectionObserver' in window && links.length) {
    const io = new IntersectionObserver(es => es.forEach(x => {
      if (x.isIntersecting) links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + x.target.id));
    }), { rootMargin: '-40% 0px -55% 0px' });
    $$('section.group').forEach(s => io.observe(s));
  }
}

// ------------------------------------------------------------------ helper ("tell us your problem")
let ITEMS = null;
async function items() {
  if (!ITEMS) ITEMS = (await (await fetch('/data/products.json')).json()).map(o => ({ ...o, sub: o.kind || o.tab, description: [o.story, o.tagline, ...(o.applications || [])].join(' ') }));
  return ITEMS;
}
function cardJS(o) {
  let vis;
  if (o.categoryKey === 'paints') {
    const band = (o.shades.length ? o.shades : [{ hex: '#f4efe4' }]).slice(0, 5).map(s => `<span style="background:${s.hex}"></span>`).join('');
    vis = `<div class="stage"><div class="tin" role="img" aria-label="${esc(o.brand)} ${esc(o.name)}"><div class="can"><span class="shine"></span><div class="lab"><small>${esc(o.brand.replace(' Paints', ''))}</small><strong>${esc(o.name)}</strong><div class="band">${band}</div></div></div><div class="lid"></div></div></div>`;
  } else if (o.image) vis = `<div class="plate"><img src="/img/${esc(o.image)}" alt="${esc(o.brand)} ${esc(o.name)}" loading="lazy"></div>`;
  else vis = `<div class="mono"><svg aria-hidden="true"><use href="/assets/icons.svg#i-${esc(o.icon)}"/></svg><strong>${esc(o.name)}</strong><b>${esc(o.brand)}</b></div>`;
  return `<a class="card rv" href="/products/${esc(o.id)}/" data-id="${esc(o.id)}" data-brand="${esc(o.brand)}"><div class="vis">${vis}</div><div class="body"><span class="br">${esc(o.brand)}</span><h4 style="font:500 25px/1.15 var(--display);margin:0;color:#f3eee2">${esc(o.name)}</h4><span class="tg">${esc(o.tagline)}</span><span class="more">Discover <i aria-hidden="true">→</i></span></div></a>`;
}
function helper() {
  const box = $('#hq'); if (!box) return;
  const out = $('#hout'), res = $('#hres');
  const run = async () => {
    const q = box.value.trim(); if (!q) { box.focus(); return; }
    const r = suggest(q, (await items()).filter(o => !hidden.has(o.id)), 6);
    const p = r.problems[0];
    const title = p ? p.title.replace(/\s*\(.*\)\s*$/, '') : 'Here is what matches your words';
    out.innerHTML = `<div class="adv"><h3>${esc(title)}</h3><p>${esc(p ? p.advice : 'Not sure? Send us a photo on WhatsApp and we will suggest the right product.')}</p>
      <div class="row-btns" style="margin-top:20px"><a class="btn solid" target="_blank" rel="noopener" href="https://wa.me/${WA}?text=${encodeURIComponent('Hi Manoj Hardware, my problem: ' + q)}">Ask our expert on WhatsApp</a></div></div>`;
    res.innerHTML = r.products.length ? `<div class="grid">${r.products.map(cardJS).join('')}</div>` : '';
    reveal(res);
    out.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
  };
  $('#hgo').addEventListener('click', run);
  box.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); run(); } });
  ['Damp patches on a wall', 'Roof leaks in the rain', 'Rust on the gate', 'Dripping tap', 'Loose floor tiles', 'Smell from the drain', 'Cracks in the wall', 'Polish for furniture']
    .forEach(c => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = c; b.onclick = () => { box.value = c; run(); }; $('#hchips').append(b); });
}
helper();

// ------------------------------------------------------------------ Google Sheet switch: rows with Show = "No" are hidden on the site
const hidden = new Set();
function parseCSV(t) {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const ch = t[i];
    if (q) { if (ch === '"') { if (t[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += ch; }
    else if (ch === '"') q = true;
    else if (ch === ',') { row.push(cur); cur = ''; }
    else if (ch === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
    else if (ch !== '\r') cur += ch;
  }
  if (cur || row.length) { row.push(cur); rows.push(row); }
  return rows;
}
(async () => {
  if (!$('.card[data-id]') && !$('#hq')) return;
  try {
    const ctl = new AbortController(); setTimeout(() => ctl.abort(), 7000);
    const r = await fetch(`https://docs.google.com/spreadsheets/d/${SHEET_ID}/gviz/tq?tqx=out:csv&sheet=${encodeURIComponent(SHEET_TAB)}&tq=${encodeURIComponent(SHEET_COLS)}`, { cache: 'no-store', signal: ctl.signal });
    if (!r.ok) return;
    const t = await r.text(); if (t.trim().startsWith('<')) return;
    const rows = parseCSV(t);
    for (const x of rows.slice(1)) if (x[0] && /^no$/i.test((x[1] || '').trim())) hidden.add(x[0].trim().replace(/-r\x61te-chart$/, ''));
    $$('.card[data-id]').forEach(c => { if (hidden.has(c.dataset.id)) c.remove(); });
  } catch (e) { /* the site works without the sheet */ }
})();
