// The Shalimar Collection – finder, warranty chart, paint calculator, compare and product pop-up.
// Data comes from the JSON embedded in the page (built by tools/shalimar.py from Shalimar's Deco Handbook 2026).
const DATA = JSON.parse(document.getElementById('shdata').textContent);
const ITEMS = DATA.items, BY = new Map(ITEMS.map(x => [x.id, x]));
const WA = '919229435381';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TR = { sl: 0, l: 1, sp: 2, b: 3, v: 4, '': 5 };
const RANGE = Object.fromEntries(DATA.ranges.map(r => [r[0], r[1]]));
const waLink = x => `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm interested in ${x.name} (Shalimar Paints). Please share details.`)}`;
const cmp = new Set();
const unitWord = (u, n) => u === 'kg' ? 'kg' : (n === 1 ? 'litre' : 'litres');

// ------------------------------------------------------------------ counters
const counters = $$('[data-count]');
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    const el = e.target, end = +el.dataset.count, suf = el.dataset.suffix || '', start = +(el.dataset.from || 0);
    if (RM) { el.textContent = end + suf; return; }
    const t0 = performance.now(), D = 1600;
    const step = t => { const k = Math.min(1, (t - t0) / D), v = Math.round(start + (end - start) * (1 - Math.pow(1 - k, 3))); el.textContent = v + suf; if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }), { threshold: .5 });
  counters.forEach(c => io.observe(c));
}

// ------------------------------------------------------------------ quantity maths (coverage as published by Shalimar)
function qty(x, sqft) {
  const c = x.cov; if (!c || !sqft) return null;
  const f = c.area === 'sq m' ? 10.764 : 1;
  const lo = sqft / (c.hi * f), hi = sqft / (c.lo * f);
  return { lo, hi, unit: c.unit, coats: c.coats };
}
function packNum(p) { const m = String(p).match(/([\d.]+)\s*(ml|l|kg|g)\b/i) || String(p).match(/\/([\d.]+)\s*(l)/i); if (!m) return 0; let v = +m[1]; if (/ml|^g$/i.test(m[2])) v /= 1000; return v; }
function packsFor(x, need) {
  const sizes = [...new Set(x.packs.map(p => { const m = String(p).match(/(\d+)\/(\d+)\s*(L|kg)/i); return m ? +m[2] : packNum(p); }).filter(Boolean))].sort((a, b) => b - a);
  if (!sizes.length || !need) return '';
  let best = null;
  const rec = (i, left, combo) => {
    if (left <= 1e-9) { const tot = combo.reduce((s, v) => s + v, 0), k = combo.length; if (!best || tot < best.tot - 1e-9 || (Math.abs(tot - best.tot) < 1e-9 && k < best.k)) best = { tot, k, combo: [...combo] }; return; }
    if (i >= sizes.length || combo.length > 6) return;
    const s = sizes[i];
    for (let n = Math.ceil(left / s); n >= 0; n--) { for (let j = 0; j < n; j++) combo.push(s); rec(i + 1, left - n * s, combo); combo.length -= n; }
  };
  rec(0, need, []);
  if (!best) return '';
  const cnt = {}; best.combo.forEach(v => cnt[v] = (cnt[v] || 0) + 1);
  const u = x.cov.unit === 'kg' ? 'kg' : 'L';
  return Object.entries(cnt).sort((a, b) => b[0] - a[0]).map(([v, n]) => `${n} × ${v >= 1 ? v : v * 1000} ${v >= 1 ? u : (u === 'kg' ? 'g' : 'ml')}`).join(' + ');
}
const fmt = v => v >= 10 ? Math.ceil(v) : Math.ceil(v * 2) / 2 || 0.5;
const span = q => fmt(q.lo) === fmt(q.hi) ? `${fmt(q.hi)}` : `${fmt(q.lo)}–${fmt(q.hi)}`;
const twoCoat = (x, q) => q.coats === 1 && /interior|exterior|enamel|wood/.test(x.range) ? ' For a second coat, double it.' : '';

// ------------------------------------------------------------------ product pop-up
const dlg = $('#dlg'), body = $('#dlgbody');
let openId = null, lastFocus = null;
function ring(years) {
  const r = 28, C = 2 * Math.PI * r, k = Math.min(1, years / 16);
  return `<svg class="ring" viewBox="0 0 66 66" aria-hidden="true"><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b8893a"/><stop offset=".5" stop-color="#f3d58a"/><stop offset="1" stop-color="#a87a2e"/></linearGradient></defs><circle class="bg" cx="33" cy="33" r="${r}"/><circle class="fg" cx="33" cy="33" r="${r}" stroke-dasharray="${C}" stroke-dashoffset="${C}" data-off="${C * (1 - k)}"/><text x="33" y="39" text-anchor="middle">${years}</text></svg>`;
}
function detailHTML(x) {
  const tiles = [];
  if (x.warranty) tiles.push(`<div class="tile">${ring(x.warranty)}<span>Year ${esc(x.note || 'warranty')}</span></div>`);
  if (x.shades) tiles.push(`<div class="tile"><b>${esc(x.shades)}</b><span>Shades</span></div>`);
  if (x.cov) tiles.push(`<div class="tile"><b>${x.cov.lo === x.cov.hi ? x.cov.lo : x.cov.lo + '–' + x.cov.hi}</b><span>${esc(x.cov.area)} per ${x.cov.unit === 'kg' ? 'kg' : 'litre'}</span></div>`);
  if (x.tierName && tiles.length < 3) tiles.push(`<div class="tile"><b style="font-size:16px">${esc(x.tierName)}</b><span>Range</span></div>`);
  return `<div class="sd" style="--a:${x.accent}">
  <div class="left"><div class="stg">${x.badge ? `<span class="ribbon${x.badge === 'New' ? ' new' : ''}">${esc(x.badge)}</span>` : ''}<img src="${x.image}" alt="Shalimar ${esc(x.name)}" width="${x.w}" height="${x.h}"></div>
  ${tiles.length ? `<div class="tiles">${tiles.join('')}</div>` : ''}</div>
  <div>
    <span class="eyebrow">Shalimar · ${esc(RANGE[x.range])}${x.tierName ? ' · ' + esc(x.tierName) : ''}</span>
    <h2 class="ttl" id="dlgtitle">${esc(x.name)}</h2>
    <p class="tagline">${esc(x.tagline)}</p>
    <h3>Why you’ll love it</h3>
    <ul class="feat">${x.features.map((f, i) => `<li style="animation-delay:${120 + i * 70}ms">${esc(f)}</li>`).join('')}</ul>
    ${x.best.length ? `<h3>Perfect for</h3><div class="uses">${x.best.map(b => `<span>${esc(b)}</span>`).join('')}</div>` : ''}
    ${x.cov ? `<h3>Coverage</h3><p style="margin:0">${esc(x.cov.label)}</p>
      <div class="mini" style="margin-top:14px"><div class="row"><label>Area to paint (sq ft)<input type="number" min="1" inputmode="decimal" id="mArea" placeholder="e.g. 400"></label><output id="mOut" aria-live="polite">Enter an area to see how much you need</output></div></div>` : ''}
    ${x.packs.length ? `<h3>Pack sizes</h3><div class="sizes">${x.packs.map(p => `<span>${esc(p)}</span>`).join('')}</div>` : ''}
    <div class="ctas" style="display:flex;flex-wrap:wrap;gap:14px;margin-top:34px;padding-top:28px;border-top:1px solid var(--line)">
      <a class="btn solid" href="${waLink(x)}" target="_blank" rel="noopener">Enquire on WhatsApp</a>
      <a class="btn" href="tel:+919229435381">Call the shop</a>
      <button class="btn" type="button" data-cmp="${x.id}" aria-pressed="${cmp.has(x.id)}">${cmp.has(x.id) ? 'Added to compare' : 'Add to compare'}</button>
    </div>
    <p class="fine">Warranty, coverage and features as published by Shalimar Paints (Deco Handbook 2026); warranty terms apply. Actual coverage depends on the surface. Shades are tinted at our shop.</p>
  </div></div>`;
}
function openProduct(id, push = true) {
  const x = BY.get(id); if (!x) return;
  if (openId === null) lastFocus = document.activeElement;
  body.innerHTML = detailHTML(x);
  dlg.classList.add('on'); dlg.setAttribute('aria-hidden', 'false'); document.body.classList.add('lock');
  dlg.querySelector('.panel').scrollTop = 0;
  requestAnimationFrame(() => requestAnimationFrame(() => { dlg.classList.add('show'); $$('.ring .fg', body).forEach(c => c.style.strokeDashoffset = c.dataset.off); }));
  const a = $('#mArea', body);
  a?.addEventListener('input', () => {
    const q = qty(x, +a.value);
    $('#mOut', body).textContent = q ? `≈ ${span(q)} ${unitWord(q.unit, 2)} (${q.coats} coat${q.coats > 1 ? 's' : ''})${packsFor(x, q.hi) ? ' · e.g. ' + packsFor(x, q.hi) : ''}.${twoCoat(x, q)}` : 'Enter an area to see how much you need';
  });
  if (push) { if (openId === null) history.pushState({ sp: id }, '', '#p=' + id); else history.replaceState({ sp: id }, '', '#p=' + id); }
  openId = id;
  $('.x', dlg).focus({ preventScroll: true });
}
function closeUI() {
  if (openId === null) return;
  dlg.classList.remove('show'); document.body.classList.remove('lock');
  setTimeout(() => { dlg.classList.remove('on'); dlg.setAttribute('aria-hidden', 'true'); body.innerHTML = ''; }, RM ? 0 : 380);
  openId = null; lastFocus?.focus?.({ preventScroll: true });
}
function closeProduct() { if (history.state && history.state.sp) history.back(); else { closeUI(); history.replaceState(null, '', location.pathname); } }
dlg.addEventListener('click', e => { if (e.target.closest('[data-close]')) closeProduct(); });
addEventListener('popstate', e => { if (e.state && e.state.sp && BY.has(e.state.sp)) openProduct(e.state.sp, false); else closeUI(); });
addEventListener('keydown', e => {
  if (openId === null) return;
  if (e.key === 'Escape') closeProduct();
  if (e.key === 'Tab') {
    const f = $$('a[href],button,input,select', dlg.querySelector('.panel')).filter(n => n.offsetParent !== null);
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f.at(-1).focus(); }
    else if (!e.shiftKey && document.activeElement === f.at(-1)) { e.preventDefault(); f[0].focus(); }
  }
});
{ const panel = dlg.querySelector('.panel'); let y0 = null;
  panel.addEventListener('touchstart', e => { y0 = panel.scrollTop <= 0 ? e.touches[0].clientY : null; }, { passive: true });
  panel.addEventListener('touchend', e => { if (y0 !== null && e.changedTouches[0].clientY - y0 > 110) closeProduct(); y0 = null; }); }
document.addEventListener('click', e => {
  const c = e.target.closest('[data-cmp]'); if (c) { e.preventDefault(); toggleCmp(c.dataset.cmp); return; }
  const o = e.target.closest('[data-open]'); if (o) { e.preventDefault(); openProduct(o.dataset.open); }
});

// ------------------------------------------------------------------ compare
const tray = $('#tray');
function toggleCmp(id) {
  if (cmp.has(id)) cmp.delete(id);
  else { if (cmp.size >= 3) { const first = cmp.values().next().value; cmp.delete(first); } cmp.add(id); }
  $$('[data-cmp]').forEach(b => { const on = cmp.has(b.dataset.cmp); b.setAttribute('aria-pressed', on); if (b.classList.contains('btn')) b.textContent = on ? 'Added to compare' : 'Add to compare'; });
  $('.thumbs', tray).innerHTML = [...cmp].map(i => `<img src="${BY.get(i).image}" alt="${esc(BY.get(i).name)}">`).join('');
  $('.lbl', tray).textContent = `${cmp.size} of 3 selected`;
  $('#cmpgo', tray).disabled = cmp.size < 2;
  tray.classList.toggle('on', cmp.size > 0); document.body.classList.toggle('traying', cmp.size > 0);
}
$('.clr', tray).addEventListener('click', () => [...cmp].forEach(toggleCmp));
$('#cmpgo', tray).addEventListener('click', () => {
  const xs = [...cmp].map(i => BY.get(i));
  const row = (h, f) => `<tr><th scope="row">${h}</th>${xs.map(x => `<td>${f(x) || '—'}</td>`).join('')}</tr>`;
  if (openId === null) lastFocus = document.activeElement;
  body.innerHTML = `<span class="eyebrow">Side by side</span><h2 class="ttl" id="dlgtitle" style="font:600 clamp(26px,3.4vw,40px)/1.1 var(--serif);margin:14px 0 26px">Compare finishes</h2>
  <div class="ctwrap"><table class="ctab"><thead><tr><th></th>${xs.map(x => `<th scope="col"><img src="${x.image}" alt=""><b>${esc(x.name)}</b></th>`).join('')}</tr></thead><tbody>
  ${row('Range', x => esc(RANGE[x.range]) + (x.tierName ? `<br><span class="muted">${esc(x.tierName)}</span>` : ''))}
  ${row('Warranty', x => x.warranty ? `<span class="hl">${x.warranty} years</span>` : '')}
  ${row('Coverage', x => x.cov ? esc(x.cov.label) : '')}
  ${row('Shades', x => esc(x.shades))}
  ${row('Highlights', x => `<ul>${x.features.map(f => `<li>${esc(f)}</li>`).join('')}</ul>`)}
  ${row('Perfect for', x => esc(x.best.join(', ')))}
  ${row('Pack sizes', x => esc(x.packs.join(' · ')))}
  ${row('', x => `<button class="btn" type="button" data-open="${x.id}" style="--h:44px;padding:0 16px;font-size:11.5px">Details</button>`)}
  </tbody></table></div><p class="fine">As published by Shalimar Paints (Deco Handbook 2026); warranty terms apply.</p>`;
  dlg.classList.add('on'); dlg.setAttribute('aria-hidden', 'false'); document.body.classList.add('lock');
  requestAnimationFrame(() => requestAnimationFrame(() => dlg.classList.add('show')));
  if (openId === null) history.pushState({ sp: '__cmp' }, '', '#compare');
  openId = '__cmp'; $('.x', dlg).focus({ preventScroll: true });
});

// ------------------------------------------------------------------ finder
const F = { where: null, want: null };
const WHERE = { inside: 'interior', outside: 'exterior', roof: 'waterproofing', wood: 'wood', metal: 'enamel' };
const SKIP = new Set(['carewood-thinner', 'zero-damp-crack-fix', 'zero-damp-2k', 'mela-red-oxide']);
function finder() {
  if (!F.where || !F.want) return;
  let xs = ITEMS.filter(x => x.range === WHERE[F.where] && !SKIP.has(x.id));
  const key = {
    finish: x => [TR[x.tier], -x.warranty],
    protect: x => [-x.warranty, TR[x.tier]],
    value: x => [/[bv]/.test(x.tier) ? 0 : 1, -x.warranty, -TR[x.tier]],
  }[F.want];
  xs.sort((a, b) => { const A = key(a), B = key(b); for (let i = 0; i < A.length; i++) if (A[i] !== B[i]) return A[i] - B[i]; return 0; });
  const x = xs[0], alts = xs.slice(1, 3);
  const why = [];
  if (x.warranty) why.push(`${x.warranty}-year ${x.note || 'warranty'}`);
  if (x.tierName) why.push(`${x.tierName} range`);
  x.features.filter(f => !/warranty/i.test(f)).slice(0, 3).forEach(f => why.push(f));
  const r = $('#fres');
  r.innerHTML = `<div class="match" style="--a:${x.accent}"><div class="pic"><img src="${x.image}" alt="Shalimar ${esc(x.name)}"></div>
    <div><span class="eyebrow">Our recommendation</span><h4>${esc(x.name)}</h4><p class="tagline" style="font:italic 500 22px/1.3 var(--display);color:var(--gold-hi);margin:10px 0 0">${esc(x.tagline)}</p>
    <ul class="why">${why.map(w => `<li>${esc(w)}</li>`).join('')}</ul>
    <div class="row-btns"><button class="btn solid" type="button" data-open="${x.id}">See full details</button><a class="btn" href="${waLink(x)}" target="_blank" rel="noopener">Ask about it</a></div>
    ${alts.length ? `<div class="alts">Also consider: ${alts.map(a => `<button type="button" data-open="${a.id}">${esc(a.name)}</button>`).join('')}</div>` : ''}</div></div>`;
  r.classList.add('on');
}
$$('.opt[data-q]').forEach(b => b.addEventListener('click', () => {
  const q = b.dataset.q;
  $$(`.opt[data-q="${q}"]`).forEach(o => o.setAttribute('aria-pressed', o === b));
  F[q] = b.dataset.v; finder();
  if (F.where && F.want) $('#fres').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'nearest' });
}));

// ------------------------------------------------------------------ warranty chart
function chart(rng) {
  const xs = ITEMS.filter(x => x.range === rng && x.warranty).sort((a, b) => b.warranty - a.warranty);
  $('#bars').innerHTML = xs.map(x => `<button class="bar" type="button" data-open="${x.id}"><span class="n">${esc(x.name)}</span><span class="t"><i data-w="${x.warranty / 16 * 100}"></i></span><span class="y">${x.warranty} yrs</span></button>`).join('');
  requestAnimationFrame(() => requestAnimationFrame(() => $$('#bars i').forEach(i => i.style.width = i.dataset.w + '%')));
}
$$('.opt[data-chart]').forEach(b => b.addEventListener('click', () => { $$('.opt[data-chart]').forEach(o => o.setAttribute('aria-pressed', o === b)); chart(b.dataset.chart); }));
{ let done = false; const sec = $('#warranty');
  const go = () => { if (!done) { done = true; chart('exterior'); } };
  if ('IntersectionObserver' in window) new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { go(); o.disconnect(); } }), { threshold: .2 }).observe(sec); else go(); }

// ------------------------------------------------------------------ calculator
{
  const sel = $('#cProd'), L = $('#cL'), W = $('#cW'), H = $('#cH'), A = $('#cA'), ceil = $('#cCeil');
  const withCov = ITEMS.filter(x => x.cov);
  sel.innerHTML = DATA.ranges.filter(r => withCov.some(x => x.range === r[0])).map(r => `<optgroup label="${esc(r[1])}">${withCov.filter(x => x.range === r[0]).map(x => `<option value="${x.id}">${esc(x.name)}</option>`).join('')}</optgroup>`).join('');
  sel.value = 'hero-5-in-1';
  let mode = 'room';
  $$('.opt[data-mode]').forEach(b => b.addEventListener('click', () => { mode = b.dataset.mode; $$('.opt[data-mode]').forEach(o => o.setAttribute('aria-pressed', o === b)); $('#roomIn').hidden = mode !== 'room'; $('#areaIn').hidden = mode !== 'area'; calc(); }));
  function calc() {
    const x = BY.get(sel.value);
    let area = mode === 'room' ? 2 * ((+L.value || 0) + (+W.value || 0)) * (+H.value || 0) + (ceil.checked ? (+L.value || 0) * (+W.value || 0) : 0) : +A.value || 0;
    const q = qty(x, area);
    $('#cBig').textContent = q ? span(q) : '—';
    $('#cUnit').textContent = q ? `${unitWord(q.unit, 2)} · ${q.coats} coat${q.coats > 1 ? 's' : ''} · ${Math.round(area)} sq ft` : 'Enter your room size';
    const p = q ? packsFor(x, q.hi) : '';
    $('#cPacks').textContent = (p ? `Suggested packs: ${p}.` : '') + (q ? twoCoat(x, q) : '');
    $('#cWa').href = q ? `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I need ${x.name} (Shalimar Paints) for about ${Math.round(area)} sq ft – roughly ${fmt(q.hi)} ${unitWord(q.unit, 2)}. Please share details.`)}` : waLink(x);
  }
  [sel, L, W, H, A, ceil].forEach(i => i.addEventListener('input', calc));
  calc();
}

// ------------------------------------------------------------------ range tabs highlight
{ const links = $$('.tabs a[href^="#r-"]');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-40% 0px -55% 0px' });
    $$('section[id^="r-"]').forEach(s => io.observe(s));
  } }

// gentle pointer parallax on the hero trio (desktop only)
{ const t = $('.trio');
  if (t && !RM && matchMedia('(pointer:fine)').matches) {
    t.parentElement.addEventListener('pointermove', e => { const r = t.getBoundingClientRect(), dx = (e.clientX - r.left) / r.width - .5, dy = (e.clientY - r.top) / r.height - .5; $$('img', t).forEach((im, i) => im.style.translate = `${dx * (i === 1 ? -18 : -10)}px ${dy * (i === 1 ? -12 : -6)}px`); });
    t.parentElement.addEventListener('pointerleave', () => $$('img', t).forEach(im => im.style.translate = '0 0'));
  } }

// ------------------------------------------------------------------ menu, reveal, deep link
{ const burger = $('#burger'), nav = $('#nav');
  burger?.addEventListener('click', () => { const o = nav.classList.toggle('open'); burger.setAttribute('aria-expanded', o); });
  nav?.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); burger?.setAttribute('aria-expanded', false); } }); }
{ const els = $$('.rv');
  if (RM || !('IntersectionObserver' in window)) els.forEach(el => el.classList.add('in'));
  else { const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' }); els.forEach(el => io.observe(el)); } }
if (location.hash.startsWith('#p=')) { const id = decodeURIComponent(location.hash.slice(3)); if (BY.has(id)) { history.replaceState(null, '', location.pathname); openProduct(id); } }
