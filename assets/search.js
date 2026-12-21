// Site-wide product search: instant results from /data/index.json.
import { detect } from '/assets/matcher.js';
// Understands English, Hindi words typed in English (nal, tonti, chhat, gond…) and small typos.
const $ = (s, r = document) => r.querySelector(s);
if (!document.querySelector('link[href="/assets/search.css"]')) { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/assets/search.css'; document.head.appendChild(l); }
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// customer words -> catalogue words
const SYN = {
  nal: 'tap', nall: 'tap', tonti: 'tap', tondi: 'tap', faucet: 'tap', mixer: 'tap mixer', tapakna: 'leak', tapak: 'leak', leakage: 'leak',
  fuvara: 'shower', fuhara: 'shower', fawara: 'shower', jet: 'health faucet', commode: 'closet', toilet: 'closet', wc: 'closet', latrine: 'closet',
  washbasin: 'basin', 'wash-basin': 'basin', sink: 'sink', jaali: 'jali', jali: 'jali', drain: 'jali drain', nali: 'drain pipe',
  pipe: 'pipe', paip: 'pipe', paani: 'water', pani: 'water', tanki: 'tank', tank: 'tank',
  rang: 'paint', colour: 'paint', color: 'paint', painting: 'paint', putti: 'putty', chuna: 'distemper',
  chhat: 'roof', chat: 'roof', terrace: 'roof', seelan: 'damp seepage', silan: 'damp seepage', nami: 'damp', seepage: 'damp seepage', waterproofing: 'waterproof',
  darar: 'crack', daraar: 'crack', jang: 'rust', zang: 'rust',
  gond: 'adhesive', glue: 'adhesive', jod: 'adhesive', chipkana: 'adhesive', fevikol: 'fevicol', fevicole: 'fevicol', fevikwick: 'fevikwik', feviquick: 'fevikwik', fevikvik: 'fevikwik',
  mseal: 'm-seal', emseal: 'm-seal', 'm seal': 'm-seal', drfixit: 'dr. fixit', fixit: 'dr. fixit', teflon: 'ptfe tape', tephlon: 'ptfe tape',
  tile: 'tile', tiles: 'tile', marble: 'stone marble', grout: 'grout', laminate: 'laminate', sunmica: 'laminate', plywood: 'plywood',
  kabja: 'hinge', kabza: 'hinge', tala: 'lock', kundi: 'tower bolt', chitkani: 'tower bolt', pechkas: 'screwdriver', peskas: 'screwdriver',
  hathoda: 'hammer', hathori: 'hammer', aari: 'saw', drill: 'drill', barma: 'drill bit', patti: 'tape', rassi: 'rope', ghisai: 'sanding abrasive',
  brush: 'brush', roller: 'roller', dastane: 'gloves', gloves: 'gloves', tester: 'tester', level: 'level', inch: 'measuring tape',
  cutting: 'cutting wheel', wheel: 'wheel', blade: 'blade', kaatna: 'cutting',
};
const STOP = new Set(['for', 'the', 'a', 'an', 'and', 'of', 'to', 'in', 'ka', 'ki', 'ke', 'ko', 'se', 'me', 'mein', 'wala', 'wali', 'hai', 'chahiye', 'kaun', 'sa', 'best', 'good', 'accha', 'achha']);

const norm = s => String(s || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[’'`]/g, '').replace(/[^a-z0-9.+\- ]+/g, ' ').replace(/\s+/g, ' ').trim();

function expand(q) {
  let s = ' ' + norm(q) + ' ';
  for (const k of Object.keys(SYN).filter(k => k.includes(' '))) s = s.replace(' ' + k + ' ', ' ' + SYN[k] + ' ');
  const toks = s.trim().split(' ').filter(t => t && !STOP.has(t));
  return toks.map(t => [t, ...(SYN[t] ? norm(SYN[t]).split(' ') : [])]);
}

function lev1(a, b) { // edit distance <= 1 ?
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0, j = 0, e = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++e > 1) return false;
    if (a.length > b.length) i++; else if (b.length > a.length) j++; else { i++; j++; }
  }
  return e + (a.length - i) + (b.length - j) <= 1;
}

let IDX = null, loading = null;
function load() {
  if (IDX) return Promise.resolve(IDX);
  return loading ||= fetch('/data/index.json').then(r => r.json()).then(list => {
    IDX = list.map(x => {
      const f = { n: norm(x.name), b: norm(x.brand), c: norm(x.category + ' ' + x.sub), d: norm(x.description) };
      f.words = new Set((f.n + ' ' + f.b + ' ' + f.c + ' ' + f.d).split(' '));
      return Object.assign(x, { _f: f });
    });
    return IDX;
  });
}

function scoreOne(x, alts) {
  const f = x._f; let best = 0;
  for (const t of alts) {
    let s = 0;
    const word = new RegExp('(^|[ .\\-])' + t.replace(/[.+\-]/g, '\\$&') + (t.length <= 4 ? 's?($|[ .,\\-])' : ''));
    if (word.test(f.n)) s = 10; else if (word.test(f.b)) s = 8; else if (word.test(f.c)) s = 6; else if (word.test(f.d)) s = 3;
    else if (t.length >= 4) { for (const w of f.words) if (w.length >= 4 && lev1(t, w)) { s = f.n.includes(w) ? 6 : 2; break; } }
    best = Math.max(best, s);
  }
  return best;
}

function search(q) {
  const groups = expand(q);
  if (!groups.length) return [];
  const out = [];
  for (const x of IDX) {
    let tot = 0, hit = 0;
    for (const alts of groups) { const s = scoreOne(x, alts); if (s) { hit++; tot += s; } }
    if (hit) out.push([x, tot + (hit === groups.length ? 100 : 0) + (norm(x.name).startsWith(groups[0][0]) ? 4 : 0) + (x.brand === 'Shalimar Paints' ? 3 : 0)]);   // Shalimar first among equal paint matches
  }
  out.sort((a, b) => b[1] - a[1]);
  const full = out.filter(o => o[1] >= 100);
  return (full.length ? full : out).slice(0, 40).map(o => o[0]);
}

function searchAny(terms) { // products that best match a problem's keywords (any of them)
  const groups = terms.map(t => [norm(t)]);
  return IDX.map(x => [x, groups.reduce((a, g) => a + scoreOne(x, g), 0)]).filter(o => o[1] >= 6).map(o => [o[0], o[1] + (o[0].brand === 'Shalimar Paints' ? 3 : 0)])
    .sort((a, b) => b[1] - a[1]).slice(0, 12).map(o => o[0]);
}

const SUGGEST = ['Fevicol', 'Health faucet', 'Roof leakage', 'Exterior paint', 'M-Seal', 'Wash basin', 'Tile adhesive', 'Cutting wheel', 'Nal (tap)', 'Overhead shower'];
const ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';

function ui() {
  const box = document.createElement('div');
  box.className = 'srch'; box.id = 'srch'; box.hidden = true;
  box.innerHTML = `<div class="srch-scrim" data-sclose></div>
<div class="srch-panel" role="dialog" aria-modal="true" aria-label="Search products">
  <div class="srch-bar">${ICON}<input id="sq" type="search" placeholder="Search paints, taps, Fevicol, tools…" autocomplete="off" enterkeyhint="search" aria-label="Search products" aria-controls="sres" aria-autocomplete="list"><button class="srch-x" data-sclose aria-label="Close search">Esc</button></div>
  <div class="srch-body"><p class="srch-hint" id="shint">Type a product, a brand or your problem – in English or Hindi words (e.g. <i>nal</i>, <i>chhat tapakna</i>, <i>gond</i>).</p>
  <div class="srch-sugg">${SUGGEST.map(s => `<button type="button" data-sq="${esc(s.replace(/ \(.*/, ''))}">${esc(s)}</button>`).join('')}</div>
  <ul class="srch-res" id="sres" role="listbox" aria-label="Results"></ul></div>
</div>`;
  document.body.appendChild(box);
  return box;
}

let box, input, list, sel = -1, last = null;
function render(q) {
  const hint = $('#shint', box), sugg = $('.srch-sugg', box);
  if (!q.trim()) { list.innerHTML = ''; hint.hidden = false; sugg.hidden = false; return; }
  hint.hidden = true; sugg.hidden = true;
  const prob = detect(q)[0];
  let res = search(q), isDirect = false; sel = -1;
  if (prob) {
    const toks = expand(q).map(g => g[0]), direct = res[0] && toks.some(t => t.length > 2 && (res[0]._f.n + ' ' + res[0]._f.b).split(/[ .\-]/).includes(t));
    const top = searchAny(prob.find);
    isDirect = !!direct;
    const a = direct ? res : top, b = direct ? top : res, ids = new Set(a.map(x => x.id));
    res = [...a, ...b.filter(x => !ids.has(x.id))].slice(0, 40);
  }
  const card = prob && !isDirect ? `<li class="srch-adv"><b>${esc(prob.title)}</b><span>${esc(prob.advice)}</span></li>` : '';
  if (!res.length && !card) {
    list.innerHTML = `<li class="srch-none">No match for “${esc(q)}”. <a href="https://wa.me/919229435381?text=${encodeURIComponent('Hi Manoj Hardware, do you have: ' + q)}" target="_blank" rel="noopener">Ask us on WhatsApp →</a></li>`;
    return;
  }
  list.innerHTML = card + res.map((x, i) => `<li role="option" id="so${i}" aria-selected="false"><a href="${esc(x.url)}">
<img src="${esc(x.image)}" alt="" width="56" height="56" loading="lazy"><span><b>${esc(x.name)}</b><small>${esc(x.brand && x.brand !== 'Hardware' ? x.brand + ' · ' : '')}${esc(x.sub || x.category)}</small></span><i aria-hidden="true">→</i></a></li>`).join('')
    + `<li class="srch-count">${res.length >= 40 ? 'Top 40 results' : res.length + ' result' + (res.length > 1 ? 's' : '')}</li>`;
}
function move(d) {
  const items = [...list.querySelectorAll('li[role=option]')];
  if (!items.length) return;
  sel = (sel + d + items.length) % items.length;
  items.forEach((li, i) => li.setAttribute('aria-selected', i === sel));
  input.setAttribute('aria-activedescendant', 'so' + sel);
  items[sel].scrollIntoView({ block: 'nearest' });
}
function open(q = '') {
  box ||= ui(); input = $('#sq', box); list = $('#sres', box);
  last = document.activeElement; box.hidden = false; document.documentElement.classList.add('srch-on');
  load().then(() => render(input.value));
  if (q) input.value = q;
  requestAnimationFrame(() => input.focus());
  if (!box._wired) {
    box._wired = 1;
    input.addEventListener('input', () => load().then(() => render(input.value)));
    input.addEventListener('keydown', ev => {
      if (ev.key === 'ArrowDown') { ev.preventDefault(); move(1); }
      else if (ev.key === 'ArrowUp') { ev.preventDefault(); move(-1); }
      else if (ev.key === 'Enter') { const a = list.querySelector(`li[aria-selected=true] a`) || list.querySelector('li a'); if (a) { ev.preventDefault(); go(a); } }
    });
    box.addEventListener('click', ev => {
      if (ev.target.closest('[data-sclose]')) return close();
      const b = ev.target.closest('[data-sq]'); if (b) { input.value = b.dataset.sq; render(input.value); input.focus(); return; }
      const a = ev.target.closest('.srch-res a'); if (a && a.host === location.host) { ev.preventDefault(); go(a); }
    });
  }
}
function go(a) {
  const u = new URL(a.href, location.href);
  try { sessionStorage.setItem('sq', input.value); } catch (e) {}
  if (u.pathname === location.pathname && u.hash) { close(); location.hash = u.hash; window.dispatchEvent(new HashChangeEvent('hashchange')); }
  else location.href = u.href;
}
function close() {
  if (!box || box.hidden) return;
  box.hidden = true; document.documentElement.classList.remove('srch-on');
  if (last && last.focus) last.focus();
}

document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-search]');
  if (b) { ev.preventDefault(); open(b.dataset.search || ''); }
});
document.addEventListener('submit', ev => {
  const f = ev.target.closest('form[data-searchform]');
  if (f) { ev.preventDefault(); open(f.querySelector('input').value); }
});
document.addEventListener('keydown', ev => {
  if (ev.key === 'Escape') close();
  if ((ev.key === '/' || (ev.key === 'k' && (ev.ctrlKey || ev.metaKey))) && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { ev.preventDefault(); open(); }
});
// warm the index when the user shows intent
document.addEventListener('pointerover', ev => { if (ev.target.closest && ev.target.closest('[data-search],form[data-searchform]')) load(); }, { passive: true });

// ------------------------------------------------------------------ phone menu closes itself
{ const nav = document.getElementById('nav'), burger = document.getElementById('burger');
  if (nav && burger) {
    let y0 = 0;
    const shut = () => { if (!nav.classList.contains('open')) return; nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); };
    burger.addEventListener('click', () => { y0 = scrollY; });
    addEventListener('scroll', () => { if (nav.classList.contains('open') && Math.abs(scrollY - y0) > 24) shut(); }, { passive: true });
    addEventListener('touchmove', e => { if (nav.classList.contains('open') && !nav.contains(e.target)) shut(); }, { passive: true });
    document.addEventListener('click', e => {
      if (!nav.classList.contains('open')) return;
      if (e.target.closest('[data-theme-toggle]') && nav.contains(e.target)) { setTimeout(shut, 350); return; }
      if (!nav.contains(e.target) && !burger.contains(e.target)) shut();
    });
    addEventListener('keydown', e => { if (e.key === 'Escape') shut(); });
  } }
