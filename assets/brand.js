window.__rv = 1;
// Brand showcase engine – used by every product page: paint brands (Asian Paints, Shalimar, British Paints),
// the Paints landing page, Bath & Plumbing (Arygold, Aexolla, Florex) and Hardware (Builder + hardware store).
// Finder, warranty chart, paint calculator, compare, product pop-up with photo gallery, Google Sheet "Show = No" switch.
// Data comes from the JSON embedded in the page (built by tools/build_pages.py). No commercial figures anywhere.
const DATA = JSON.parse(document.getElementById('shdata').textContent);
const ITEMS = DATA.items, BY = new Map(ITEMS.map(x => [x.id, x]));
const WA = '919229435381';
const SHEET = 'https://docs.google.com/spreadsheets/d/1rkWFp4ikKTyiQsuX33I8uQ6RSwXLRtBBj8FxivRDfF8/gviz/tq?tqx=out:csv&sheet=Website&tq=' + encodeURIComponent('select A,B');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TR = { sl: 0, l: 1, sp: 2, b: 3, v: 4 };
const rank = x => x.rank ?? TR[x.tier] ?? 5;
const RANGE = Object.fromEntries(DATA.ranges.map(r => [r[0], r[1]]));
const MAXW = Math.max(10, ...ITEMS.map(x => x.warranty || 0));
const label = x => x.brand === 'Hardware' ? x.name : `${x.name} (${x.brand})`;
// every enquiry carries a link to the product's photo card, so WhatsApp shows the shop the exact product
const photo = x => `\n\nProduct photo: https://manoj-hardware.vercel.app/p/${x.id}/`;
const waLink = x => `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm interested in ${label(x)}. Please share details.` + photo(x))}`;
const note = x => (DATA.notes || {})[x.brand] || '';
const cmp = new Set();
const unitWord = (u, n) => u === 'kg' ? 'kg' : (n === 1 ? 'litre' : 'litres');

// ------------------------------------------------------------------ counters
{ const counters = $$('[data-count]');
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
  } }

// ------------------------------------------------------------------ quantity maths (coverage as published by each brand)
function qty(x, sqft) {
  const c = x.cov; if (!c || !sqft) return null;
  const f = c.area === 'sq m' ? 10.764 : 1;
  return { lo: sqft / (c.hi * f), hi: sqft / (c.lo * f), unit: c.unit, coats: c.coats };
}
function packNum(p) { const m = String(p).match(/([\d.]+)\s*(ml|l|kg|g)\b/i); if (!m) return 0; let v = +m[1]; if (/^(ml|g)$/i.test(m[2])) v /= 1000; return v; }
function packsFor(x, need) {
  const sizes = [...new Set((x.packs || []).map(p => { const m = String(p).match(/(\d+)\/(\d+)\s*(L|kg)/i); return m ? +m[2] : packNum(p); }).filter(Boolean))].sort((a, b) => b - a);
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
  const r = 28, C = 2 * Math.PI * r, k = Math.min(1, years / MAXW);
  return `<svg class="ring" viewBox="0 0 66 66" aria-hidden="true"><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9A7230"/><stop offset=".5" stop-color="#D1A55A"/><stop offset="1" stop-color="#a87a2e"/></linearGradient></defs><circle class="bg" cx="33" cy="33" r="${r}"/><circle class="fg" cx="33" cy="33" r="${r}" stroke-dasharray="${C}" stroke-dashoffset="${C}" data-off="${C * (1 - k)}"/><text x="33" y="39" text-anchor="middle">${years}</text></svg>`;
}
function detailHTML(x) {
  const paint = !!(x.cov || x.warranty || x.tierName);
  const tierName = x.tierName && !(RANGE[x.range] || '').toLowerCase().includes(x.tierName.toLowerCase()) ? x.tierName : '';
  const tiles = [];
  if (x.warranty) tiles.push(`<div class="tile">${ring(x.warranty)}<span>Year ${esc(x.note || 'warranty')}</span></div>`);
  if (x.shades) tiles.push(`<div class="tile"><b>${esc(x.shades)}</b><span>Shades</span></div>`);
  if (x.cov) tiles.push(`<div class="tile"><b>${x.cov.lo === x.cov.hi ? x.cov.lo : x.cov.lo + '–' + x.cov.hi}</b><span>${esc(x.cov.area)} per ${x.cov.unit === 'kg' ? 'kg' : 'litre'}</span></div>`);
  if (tierName && tiles.length < 3) tiles.push(`<div class="tile"><b style="font-size:16px">${esc(tierName)}</b><span>Range</span></div>`);
  const gal = x.gallery && x.gallery.length > 1 ? x.gallery : null;
  const brandShort = x.brandShort || x.brand;
  return `<div class="sd" style="--a:${x.accent || '#c9a45c'}">
  <div class="left"><div class="stg ${x.stage || ''}">${x.badge ? `<span class="ribbon${x.badge === 'New' ? ' new' : ''}">${esc(x.badge)}</span>` : ''}<img id="dimg" src="${x.image}" alt="${esc(brandShort)} ${esc(x.name)}" width="${x.w}" height="${x.h}"></div>
  ${gal ? `<p class="cap" id="dcap" aria-live="polite">${esc(gal[0].label || x.name)}</p><div class="thumbs-row" role="list" aria-label="Designs in this range">${gal.map((g, i) => `<button type="button" role="listitem" class="th${i ? '' : ' on'}" data-g="${i}" aria-label="${esc(g.label || x.name + ' – view ' + (i + 1))}"><img src="${g.src}" alt="" loading="lazy" width="${g.w}" height="${g.h}"></button>`).join('')}</div>` : ''}
  ${tiles.length ? `<div class="tiles">${tiles.join('')}</div>` : ''}</div>
  <div>
    <span class="eyebrow">${esc(brandShort)} · ${esc(RANGE[x.range] || '')}${tierName ? ' · ' + esc(tierName) : ''}</span>
    <h2 class="ttl" id="dlgtitle">${esc(x.name)}</h2>
    <p class="tagline">${esc(x.tagline)}</p>
    ${x.types > 1 ? `<p class="types">${x.types} ${/tap|faucet|shower|basin|closet|urinal/i.test(x.name) ? 'designs' : 'types'} in this range${gal ? ' – tap a picture below the photo to see each one' : ''}.</p>` : ''}
    ${x.features && x.features.length ? `<h3>${paint ? 'Why you’ll love it' : 'Highlights'}</h3><ul class="feat">${x.features.map((f, i) => `<li style="animation-delay:${120 + i * 70}ms">${esc(f)}</li>`).join('')}</ul>` : ''}
    ${x.best && x.best.length ? `<h3>${paint ? 'Perfect for' : 'Where it is used'}</h3><div class="uses">${x.best.map(b => `<span>${esc(b)}</span>`).join('')}</div>` : ''}
    ${x.cov ? `<h3>Coverage</h3><p style="margin:0">${esc(x.cov.label)}</p>
      <div class="mini" style="margin-top:14px"><div class="row"><label>Area to paint (sq ft)<input type="number" min="1" inputmode="decimal" id="mArea" placeholder="e.g. 400"></label><output id="mOut" aria-live="polite">Enter an area to see how much you need</output></div></div>` : ''}
    ${x.how && x.how.length ? `<h3>${paint ? 'How to apply' : 'Fitting & use'}</h3><ol class="how">${x.how.map(h => `<li>${esc(h)}</li>`).join('')}</ol>` : ''}
    ${x.packs && x.packs.length ? `<h3>${paint ? 'Pack sizes' : 'Available in'}</h3><div class="sizes">${x.packs.map(p => `<span>${esc(p)}</span>`).join('')}</div>` : ''}
    <div class="ctas" style="display:flex;flex-wrap:wrap;gap:14px;margin-top:34px;padding-top:28px;border-top:1px solid var(--line)">
      <a class="btn solid" id="dwa" href="${waLink(x)}" target="_blank" rel="noopener">Enquire on WhatsApp</a>
      <button class="btn" type="button" data-addlist="${x.id}" data-name="${esc(label(x))}" data-img="${esc(x.image)}" data-url="${esc((x.page || location.pathname) + '#p=' + x.id)}">+ Add to my list</button>
      <button class="btn" type="button" data-share="${x.id}">Share</button>
      <a class="btn" href="tel:+919229435381">Call the shop</a>
      ${(paint || DATA.cmpAll) && $('#tray') ? `<button class="btn" type="button" data-cmp="${x.id}" aria-pressed="${cmp.has(x.id)}">${cmp.has(x.id) ? 'Added to compare' : 'Add to compare'}</button>` : ''}
      ${x.page && x.page !== location.pathname ? `<a class="btn" href="${x.page}">More from ${esc(brandShort)}</a>` : ''}
    </div>
    ${note(x) ? `<p class="fine">${esc(note(x))}</p>` : ''}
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
  $$('.th', body).forEach(b => b.addEventListener('click', () => {
    const g = x.gallery[+b.dataset.g], im = $('#dimg', body);
    im.src = g.src; im.width = g.w; im.height = g.h;
    $('#dcap', body).textContent = g.label || x.name;
    $$('.th', body).forEach(t => t.classList.toggle('on', t === b));
    $('#dwa', body).href = `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm interested in ${g.label && g.label !== x.name ? g.label + ' – ' : ''}${label(x)}. Please share details.` + photo(x))}`;
  }));
  if (push) { const u = location.pathname + '#p=' + id; if (openId === null) history.pushState({ sp: id }, '', u); else history.replaceState({ sp: id }, '', u); }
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
  if (openId === null) { const c = e.target.closest?.('[data-open]'); if (c && c.tagName === 'ARTICLE' && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openProduct(c.dataset.open); } return; }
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

// ------------------------------------------------------------------ compare (paint pages)
const tray = $('#tray');
function toggleCmp(id) {
  if (!tray) return;
  if (cmp.has(id)) cmp.delete(id);
  else { if (cmp.size >= 3) { const first = cmp.values().next().value; cmp.delete(first); } cmp.add(id); }
  $$('[data-cmp]').forEach(b => { const on = cmp.has(b.dataset.cmp); b.setAttribute('aria-pressed', on); if (b.classList.contains('btn')) b.textContent = on ? 'Added to compare' : 'Add to compare'; });
  $('.thumbs', tray).innerHTML = [...cmp].map(i => `<img src="${BY.get(i).image}" alt="${esc(BY.get(i).name)}">`).join('');
  $('.lbl', tray).textContent = `${cmp.size} of 3 selected`;
  $('#cmpgo', tray).disabled = cmp.size < 2;
  tray.classList.toggle('on', cmp.size > 0); document.body.classList.toggle('traying', cmp.size > 0);
}
if (tray) {
  $('.clr', tray).addEventListener('click', () => [...cmp].forEach(toggleCmp));
  $('#cmpgo', tray).addEventListener('click', () => {
    const xs = [...cmp].map(i => BY.get(i)).sort((a, b) => (b.brand === "Shalimar Paints") - (a.brand === "Shalimar Paints"));   // Shalimar always first in a comparison
    const row = (h, f) => `<tr><th scope="row">${h}</th>${xs.map(x => `<td>${f(x) || '—'}</td>`).join('')}</tr>`;
    if (openId === null) lastFocus = document.activeElement;
    body.innerHTML = `<span class="eyebrow">Side by side</span><h2 class="ttl" id="dlgtitle" style="font:600 clamp(26px,3.4vw,40px)/1.1 var(--serif);margin:14px 0 26px">${esc(DATA.cmpTitle || 'Compare finishes')}</h2>
    <div class="ctwrap"><table class="ctab"><thead><tr><th></th>${xs.map(x => `<th scope="col"><img src="${x.image}" alt=""><b>${esc(x.name)}</b><span class="muted">${esc(x.brandShort || x.brand)}</span></th>`).join('')}</tr></thead><tbody>
    ${row('Range', x => esc(RANGE[x.range]) + (x.tierName ? `<br><span class="muted">${esc(x.tierName)}</span>` : ''))}
    ${row('Warranty', x => x.warranty ? `<span class="hl">${x.warranty} years</span>` : '')}
    ${row('Coverage', x => x.cov ? esc(x.cov.label) : '')}
    ${row('Shades', x => esc(x.shades))}
    ${row('Highlights', x => `<ul>${x.features.map(f => `<li>${esc(f)}</li>`).join('')}</ul>`)}
    ${row('Perfect for', x => esc((x.best || []).join(', ')))}
    ${row('Pack sizes', x => esc((x.packs || []).join(' · ')))}
    ${row('', x => `<button class="btn" type="button" data-open="${x.id}" style="--h:44px;padding:0 16px;font-size:11.5px">Details</button>`)}
    </tbody></table></div><p class="fine">As published by each brand; warranty terms apply.</p>`;
    dlg.classList.add('on'); dlg.setAttribute('aria-hidden', 'false'); document.body.classList.add('lock');
    requestAnimationFrame(() => requestAnimationFrame(() => dlg.classList.add('show')));
    if (openId === null) history.pushState({ sp: '__cmp' }, '', '#compare');
    openId = '__cmp'; $('.x', dlg).focus({ preventScroll: true });
  });
}

// ------------------------------------------------------------------ finder
// Two taps: what you are painting (range + words that make a product a better fit) and what matters most.
// Results: the best match first with more choices; on the Paints landing, Shalimar comes first, then the other houses.
{ const fres = $('#fres');
  if (fres) {
    const F = { where: null, want: null };
    const SKIP = new Set(DATA.skip || []);
    const W = {};
    $$('.opt[data-q="where"]').forEach(b => { W[b.dataset.v] = { range: b.dataset.range, boost: b.dataset.boost || '' }; });
    const txt = x => `${x.name} ${x.tagline || ''} ${(x.features || []).join(' ')} ${x.tierName || ''}`;
    const WANTRX = { clean: /stain|wash|wipe|scrub|clean|teflon|lotus/i, health: /voc|odou?r|smell|anti-?viral|anti-?bacterial|fragrance|silver/i };
    const pick = xs0 => {
      const w = W[F.where]; if (!w) return [];
      const strict = w.boost.startsWith('!'), rx = w.boost ? new RegExp(w.boost.replace(/^!/, ''), 'i') : null;
      let xs = xs0.filter(x => !SKIP.has(x.id) && !/primer|putty|thinner|filler|sealer|stainer|brush|sand ?paper|spray/i.test(x.tierName + ' ' + x.name));
      xs = strict ? xs.filter(x => rx.test(txt(x))) : xs.filter(x => x.range === w.range);
      if (!xs.length) return [];
      const vmin = Math.max(...xs.map(rank)) >= 3 ? (DATA.valueRank ?? 2) : 1;
      const fit = x => (rx && !strict && rx.test(txt(x)) ? 0 : 1);
      const key = {
        finish: x => [fit(x), rank(x), -(x.warranty || 0)],
        protect: x => [fit(x), -(x.warranty || 0), rank(x)],
        value: x => [fit(x), rank(x) >= vmin ? 0 : 1, -(x.warranty || 0), rank(x)],
        clean: x => [WANTRX.clean.test(txt(x)) ? 0 : 1, fit(x), rank(x)],
        health: x => [WANTRX.health.test(txt(x)) ? 0 : 1, fit(x), rank(x)],
      }[F.want];
      return [...xs].sort((a, b) => { const A = key(a), B = key(b); for (let i = 0; i < A.length; i++) if (A[i] !== B[i]) return A[i] - B[i]; return 0; });
    };
    const why = x => {
      const w = [];
      if (x.warranty) w.push(`${x.warranty}-year ${x.note || 'warranty'}`);
      if (x.tierName) w.push(`${x.tierName} range`);
      x.features.filter(f => !/warranty/i.test(f)).slice(0, 3).forEach(f => w.push(f));
      return w;
    };
    const mini = (x, tag) => `<button type="button" class="fmini" data-open="${x.id}" style="--a:${x.accent}"><img src="${x.image}" alt="" loading="lazy"><span>${tag ? `<small>${esc(tag)}</small>` : ''}<b>${esc(x.name)}</b><em>${esc(x.tagline)}</em></span></button>`;
    const big = (x, label) => `<div class="match" style="--a:${x.accent}"><div class="pic"><img src="${x.image}" alt="${esc(x.brandShort || x.brand)} ${esc(x.name)}"></div>
          <div><span class="eyebrow">${label}</span><h4>${esc(x.name)}</h4><p class="tagline" style="font:italic 500 22px/1.3 var(--display);color:var(--gold-hi);margin:10px 0 0">${esc(x.tagline)}</p>
          <ul class="why">${why(x).map(w => `<li>${esc(w)}</li>`).join('')}</ul>
          <div class="row-btns"><button class="btn solid" type="button" data-open="${x.id}">See full details</button><a class="btn" href="${waLink(x)}" target="_blank" rel="noopener">Ask about it</a></div></div></div>`;
    const run = () => {
      if (!F.where || !F.want) return;
      let html = '';
      if (DATA.multi) {   // Paints landing: Shalimar first, then the other houses
        const [lead, ...rest] = DATA.brands;
        const L = pick(ITEMS.filter(x => x.brand === lead[0]));
        if (L[0]) html += big(L[0], `Our first recommendation · ${lead[1]}`);
        if (L.length > 1) html += `<p class="fsub">More ${esc(lead[1])} choices</p><div class="fminis">${L.slice(1, 4).map(x => mini(x)).join('')}</div>`;
        const others = rest.map(b => [b, pick(ITEMS.filter(x => x.brand === b[0]))[0]]).filter(p => p[1]);
        if (others.length) html += `<p class="fsub">Also from our other paint houses</p><div class="fminis">${others.map(([b, x]) => mini(x, b[1])).join('')}</div>`;
      } else {
        const xs = pick(ITEMS);
        if (xs[0]) html = big(xs[0], 'Our recommendation') + (xs.length > 1 ? `<p class="fsub">More choices</p><div class="fminis">${xs.slice(1, 5).map(x => mini(x)).join('')}</div>` : '');
      }
      fres.innerHTML = html || `<p style="text-align:center">Ask us at the counter or on <a href="https://wa.me/${WA}" target="_blank" rel="noopener">WhatsApp</a> – we will suggest the right product for this job.</p>`;
      fres.classList.add('on');
    };
    $$('.opt[data-q]').forEach(b => b.addEventListener('click', () => {
      const q = b.dataset.q;
      $$(`.opt[data-q="${q}"]`).forEach(o => o.setAttribute('aria-pressed', o === b));
      F[q] = b.dataset.v; run();
      if (F.where && F.want) fres.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'nearest' });
    }));
  } }

// ------------------------------------------------------------------ warranty chart
{ const sec = $('#warranty');
  if (sec) {
    const chart = rng => {
      const xs = ITEMS.filter(x => x.range === rng && x.warranty).sort((a, b) => b.warranty - a.warranty);
      $('#bars').innerHTML = xs.map(x => `<button class="bar" type="button" data-open="${x.id}"><span class="n">${esc(x.name)}</span><span class="t"><i data-w="${x.warranty / MAXW * 100}"></i></span><span class="y">${x.warranty} yrs</span></button>`).join('');
      requestAnimationFrame(() => requestAnimationFrame(() => $$('#bars i').forEach(i => i.style.width = i.dataset.w + '%')));
    };
    $$('.opt[data-chart]').forEach(b => b.addEventListener('click', () => { $$('.opt[data-chart]').forEach(o => o.setAttribute('aria-pressed', o === b)); chart(b.dataset.chart); }));
    let done = false; const first = $('.opt[data-chart][aria-pressed=true]')?.dataset.chart;
    const go = () => { if (!done && first) { done = true; chart(first); } };
    if ('IntersectionObserver' in window) new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { go(); o.disconnect(); } }), { threshold: .2 }).observe(sec); else go();
  } }

// ------------------------------------------------------------------ calculator
{ const sel = $('#cProd');
  if (sel) {
    const L = $('#cL'), W = $('#cW'), H = $('#cH'), A = $('#cA'), ceil = $('#cCeil');
    const withCov = ITEMS.filter(x => x.cov);
    const groups = DATA.multi ? DATA.brands.map(b => [b[1], x => x.brand === b[0]]) : DATA.ranges.map(r => [r[1], x => x.range === r[0]]);
    sel.innerHTML = groups.filter(([, f]) => withCov.some(f)).map(([n, f]) => `<optgroup label="${esc(n)}">${withCov.filter(f).map(x => `<option value="${x.id}">${esc(x.name)}</option>`).join('')}</optgroup>`).join('');
    if (DATA.calcDefault && BY.has(DATA.calcDefault)) sel.value = DATA.calcDefault;
    let mode = 'room';
    $$('.opt[data-mode]').forEach(b => b.addEventListener('click', () => { mode = b.dataset.mode; $$('.opt[data-mode]').forEach(o => o.setAttribute('aria-pressed', o === b)); $('#roomIn').hidden = mode !== 'room'; $('#areaIn').hidden = mode !== 'area'; calc(); }));
    function calc() {
      const x = BY.get(sel.value); if (!x) return;
      const area = mode === 'room' ? 2 * ((+L.value || 0) + (+W.value || 0)) * (+H.value || 0) + (ceil.checked ? (+L.value || 0) * (+W.value || 0) : 0) : +A.value || 0;
      const q = qty(x, area);
      $('#cBig').textContent = q ? span(q) : '—';
      $('#cUnit').textContent = q ? `${unitWord(q.unit, 2)} · ${q.coats} coat${q.coats > 1 ? 's' : ''} · ${Math.round(area)} sq ft` : 'Enter your room size';
      const p = q ? packsFor(x, q.hi) : '';
      $('#cPacks').textContent = (p ? `Suggested packs: ${p}.` : '') + (q ? twoCoat(x, q) : '');
      $('#cWa').href = q ? `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I need ${label(x)} for about ${Math.round(area)} sq ft – roughly ${fmt(q.hi)} ${unitWord(q.unit, 2)}. Please share details.` + photo(x))}` : waLink(x);
    }
    [sel, L, W, H, A, ceil].forEach(i => i.addEventListener('input', calc));
    calc();
  } }

// ------------------------------------------------------------------ section tabs highlight + filter chips
{ const links = $$('.tabs a[href^="#"]');
  if (links.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-40% 0px -55% 0px' });
    links.forEach(l => { const s = document.getElementById(l.getAttribute('href').slice(1)); if (s) io.observe(s); });
  } }

// gentle pointer parallax on the hero trio (desktop only)
{ const t = $('.trio');
  if (t && !RM && matchMedia('(pointer:fine)').matches) {
    t.parentElement.addEventListener('pointermove', e => { const r = t.getBoundingClientRect(), dx = (e.clientX - r.left) / r.width - .5, dy = (e.clientY - r.top) / r.height - .5; $$('img', t).forEach((im, i) => im.style.translate = `${dx * (i === 1 ? -18 : -10)}px ${dy * (i === 1 ? -12 : -6)}px`); });
    t.parentElement.addEventListener('pointerleave', () => $$('img', t).forEach(im => im.style.translate = '0 0'));
  } }

// ------------------------------------------------------------------ Google Sheet switch: product IDs with Show = "No" are hidden
(async () => {
  try {
    const ctl = new AbortController(); setTimeout(() => ctl.abort(), 7000);
    const r = await fetch(SHEET, { cache: 'no-store', signal: ctl.signal });
    if (!r.ok) return;
    const t = await r.text(); if (t.trim().startsWith('<')) return;
    for (const line of t.split('\n').slice(1)) {
      const [id, show] = line.split(',').map(s => s.replace(/^"|"$/g, '').trim());
      if (id && /^no$/i.test(show)) $$(`[data-id="${CSS.escape(id)}"]`).forEach(c => c.remove());
    }
  } catch (e) { /* the site works without the sheet */ }
})();

// ------------------------------------------------------------------ menu, reveal, deep link
{ const burger = $('#burger'), nav = $('#nav');
  burger?.addEventListener('click', () => { const o = nav.classList.toggle('open'); burger.setAttribute('aria-expanded', o); });
  nav?.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); burger?.setAttribute('aria-expanded', false); } }); }
{ const els = $$('.rv');
  if (RM || !('IntersectionObserver' in window)) els.forEach(el => el.classList.add('in'));
  else { const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' }); els.forEach(el => io.observe(el)); } }
if (location.hash.startsWith('#p=')) { const id = decodeURIComponent(location.hash.slice(3)); if (BY.has(id)) { history.replaceState(null, '', location.pathname); openProduct(id); } }
window.addEventListener('hashchange', () => {
  if (!location.hash.startsWith('#p=')) return;
  const id = decodeURIComponent(location.hash.slice(3));
  if (BY.has(id)) { history.replaceState(null, '', location.pathname); openProduct(id); }
});

document.addEventListener('click', async ev => {
  const b = ev.target.closest('[data-share]'); if (!b) return;
  const x = BY.get(b.dataset.share); if (!x) return;
  const url = location.origin + '/p/' + x.id + '/', title = label(x) + ' – Manoj Hardware, Ujjain';
  try {
    if (navigator.share) await navigator.share({ title, text: x.tagline || title, url });
    else { await navigator.clipboard.writeText(url); b.textContent = 'Link copied ✓'; setTimeout(() => b.textContent = 'Share', 2000); }
  } catch (e) {}
});

// ------------------------------------------------------------------ shorter pages on phones: long shelves show 4, then "Show all"
if (matchMedia('(max-width:700px)').matches) {
  $$('.sgrid.tight').forEach(g => {
    const n = g.children.length; if (n <= 6) return;
    g.classList.add('clip');
    const b = document.createElement('button'); b.type = 'button'; b.className = 'btn more-btn'; b.textContent = `Show all ${n}`;
    b.addEventListener('click', () => { g.classList.remove('clip'); b.remove(); });
    g.after(b);
  });
}
