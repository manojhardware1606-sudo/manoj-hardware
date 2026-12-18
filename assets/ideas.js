// Ideas & Guides: guide filter, guide reader with a tick-off checklist (saved on this device),
// "find your finish" quiz, myth-or-fact flip cards and the Ujjain season planner.
const WA = '919229435381';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const KEY = 'mh-guides';
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
const save = d => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} };
const strip = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.trim(); };

// ------------------------------------------------------------------ filter
const cards = $$('.ixc');
$$('.ixf [data-f]').forEach(b => b.addEventListener('click', () => {
  $$('.ixf [data-f]').forEach(x => x.setAttribute('aria-pressed', x === b));
  const f = b.dataset.f;
  cards.forEach(c => { c.hidden = f !== 'all' && c.dataset.f !== f; });
  const first = cards.find(c => !c.hidden);
  cards.forEach(c => c.classList.toggle('big', c === first));
}));

// ------------------------------------------------------------------ guide reader
const dlg = $('#gdlg');
const arts = $$('.glib article');
const keys = arts.map(a => a.dataset.g);
let cur = -1, last = null;

function progress(k) {
  const a = arts[keys.indexOf(k)], n = $$('ol li', a).length, done = (load()[k] || []).length;
  return { n, done };
}
function badge() {
  cards.forEach(c => {
    const { n, done } = progress(c.dataset.g);
    let b = $('.ixdone', c);
    if (done && !b) { b = document.createElement('span'); b.className = 'ixdone'; $('.ixi', c).append(b); }
    if (b) { if (!done) b.remove(); else b.textContent = done === n ? 'Done ✓' : `${done} of ${n} done`; }
  });
}
function paintProgress(k) {
  const { n, done } = progress(k);
  $('.gd-bar i', dlg).style.width = (n ? done / n * 100 : 0) + '%';
  $('.gd-cnt', dlg).textContent = done === n ? 'All steps done – nice work!' : `${done} of ${n} steps done`;
  const a = arts[keys.indexOf(k)], ticked = load()[k] || [];
  const lines = $$('ol li', a).map((li, i) => `${i + 1}. ${strip(li.innerHTML)}${ticked.includes(i) ? ' (done)' : ''}`);
  $('.gd-wa', dlg).href = `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I'm following your guide "${$('h2', a).textContent}". Please help me with the products I need.\n\n${lines.join('\n')}`)}`;
  badge();
}
function openGuide(k, push = true) {
  const i = keys.indexOf(k); if (i < 0) return;
  cur = i; const a = arts[i];
  const img = a.dataset.img;
  $('.gd-img', dlg).innerHTML = `<img src="/img/life/${img}.sm.webp" srcset="/img/life/${img}.sm.webp 800w, /img/life/${img}.webp 1600w" sizes="(max-width:800px) 100vw, 420px" alt="">`;
  $('.gd-cat', dlg).innerHTML = a.dataset.cat;
  $('#gdlg-t').textContent = $('h2', a).textContent;
  $('.gd-lede', dlg).textContent = $('p', a).textContent;
  const ticked = load()[k] || [];
  $('.gd-steps', dlg).innerHTML = $$('ol li', a).map((li, n) =>
    `<li><label><input type="checkbox" data-i="${n}"${ticked.includes(n) ? ' checked' : ''}><span class="bx" aria-hidden="true"></span><span class="tx">${li.innerHTML}</span></label></li>`).join('');
  $('.gd-links', dlg).innerHTML = $$('p:last-child a', a).map((x, n) => `<a class="btn${n ? '' : ' solid'}" href="${x.getAttribute('href')}">${x.innerHTML}</a>`).join('');
  $('.gd-prev', dlg).hidden = i === 0; $('.gd-next', dlg).hidden = i === keys.length - 1;
  paintProgress(k);
  if (!dlg.open) { last = document.activeElement; dlg.showModal(); document.documentElement.classList.add('gd-lock'); }
  $('.gd-in', dlg).scrollTop = 0;
  if (push) history.replaceState(null, '', '#g-' + k);
}
function closeGuide() {
  if (dlg.open) dlg.close();
}
dlg.addEventListener('close', () => {
  document.documentElement.classList.remove('gd-lock');
  history.replaceState(null, '', location.pathname);
  last?.focus?.({ preventScroll: true });
});
dlg.addEventListener('change', ev => {
  const c = ev.target.closest('input[type=checkbox]'); if (!c) return;
  const k = keys[cur], d = load(), s = new Set(d[k] || []);
  c.checked ? s.add(+c.dataset.i) : s.delete(+c.dataset.i);
  d[k] = [...s].sort((a, b) => a - b); save(d); paintProgress(k);
});
dlg.addEventListener('click', ev => {
  if (ev.target === dlg || ev.target.closest('.gd-x')) return closeGuide();
  if (ev.target.closest('.gd-prev')) return openGuide(keys[cur - 1]);
  if (ev.target.closest('.gd-next')) return openGuide(keys[cur + 1]);
  const a = ev.target.closest('.gd-links a');
  if (a && a.getAttribute('href').startsWith('#g-')) { ev.preventDefault(); openGuide(a.getAttribute('href').slice(3)); }
  else if (a && a.getAttribute('href').startsWith('#')) closeGuide();
});
document.addEventListener('click', ev => {
  const a = ev.target.closest('a[href^="#g-"]'); if (!a || dlg.contains(a)) return;
  ev.preventDefault(); openGuide(a.getAttribute('href').slice(3));
});
const fromHash = () => { const m = location.hash.match(/^#g-([\w-]+)/); if (m) openGuide(m[1], false); };
fromHash(); addEventListener('hashchange', fromHash);
badge();

// ------------------------------------------------------------------ finish quiz
const qz = $('[data-quiz]');
if (qz) {
  const ans = {};
  const steps = $$('.qz-s', qz);
  const bar = $('.qz-bar i', qz);
  const show = n => { steps.forEach((s, i) => s.hidden = i !== n); $('.qz-r', qz).hidden = n < steps.length; bar.style.width = (n / steps.length * 100) + '%'; };
  const result = () => {
    const r = ans.room, w = ans.want || '';
    let t, d, extra = '';
    if (r === 'Outside wall') { t = 'Exterior emulsion'; d = 'Made to face sun, rain and dust – it resists fading and algae. For damp-prone outside walls, ask for a waterproofing exterior or a damp-proof base coat.'; }
    else if (r === 'Kitchen' || r === 'Bathroom' || r === 'Kids’ room' || /wipe/.test(w)) { t = 'Washable satin / soft-sheen emulsion'; d = 'Wipes clean without losing its look – ideal where hands, steam, splashes or crayons reach the wall.'; }
    else if (/marks/.test(w)) { t = 'Matt emulsion'; d = 'A matt finish hides small marks and uneven patches, and gives a calm, soft look.'; }
    else { t = 'Premium soft-sheen emulsion'; d = 'A gentle sheen gives colours a rich, elegant glow – lovely for living rooms and bedrooms.'; }
    if (ans.new === 'yes') extra += '<li>New plaster first needs wall putty and a primer – the paint grips evenly and the colour stays even.</li>';
    extra += '<li>For doors, grills and windows, use an enamel – it is the toughest finish.</li>';
    const msg = `Hi Manoj Hardware, I took the finish quiz on your website.\nSpace: ${r}\n${ans.want ? 'Wants: ' + ans.want + '\n' : ''}New wall: ${ans.new === 'yes' ? 'yes' : 'no'}\nSuggested: ${t}\nPlease suggest a paint and shade.`;
    $('.qz-r', qz).innerHTML = `<span class="eyebrow">Your finish</span><h3>${t}</h3><p>${d}</p><ul class="tips">${extra}</ul>
      <div class="row-btns"><a class="btn solid" href="/products/paints/#finder">See matching paints</a><a class="btn" href="/colour/">Try colours</a>
      <a class="btn wa" href="https://wa.me/${WA}?text=${encodeURIComponent(msg)}" target="_blank" rel="noopener">Ask on WhatsApp</a></div>
      <button class="qz-again" type="button">Start again</button>`;
    show(steps.length); bar.style.width = '100%';
    $('.qz-r h3', qz).setAttribute('tabindex', '-1'); $('.qz-r h3', qz).focus({ preventScroll: true });
  };
  qz.addEventListener('click', ev => {
    if (ev.target.closest('.qz-again')) { for (const k in ans) delete ans[k]; show(0); return; }
    const b = ev.target.closest('.qz-o .opt'); if (!b) return;
    const s = b.closest('.qz-s'), q = s.dataset.q;
    ans[q] = b.dataset.v;
    $$('.opt', s).forEach(x => x.setAttribute('aria-pressed', x === b));
    let n = steps.indexOf(s) + 1;
    if (q === 'room' && ans.room === 'Outside wall') { delete ans.want; n = 2; }
    setTimeout(() => n < steps.length ? show(n) : result(), 180);
  });
  show(0);
}

// ------------------------------------------------------------------ myth or fact
$$('.myth').forEach(b => b.addEventListener('click', () => b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true')));

// ------------------------------------------------------------------ season planner: highlight now, drag to scroll
const sz = $('.szs');
if (sz) {
  const m = new Date().getMonth();
  const now = $$('.sz', sz).find(x => x.dataset.m.split(',').includes(String(m)));
  if (now) { now.classList.add('now'); const tag = document.createElement('span'); tag.className = 'sznow'; tag.textContent = 'Now'; now.prepend(tag); requestAnimationFrame(() => { sz.scrollLeft = now.offsetLeft - sz.offsetLeft - 20; }); }
  let down = false, sx = 0, sl = 0, moved = false;
  sz.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = sz.scrollLeft; sz.classList.add('drag'); });
  addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; sz.scrollLeft = sl - dx; });
  addEventListener('pointerup', () => { down = false; sz.classList.remove('drag'); });
  sz.addEventListener('click', e => { if (moved) { e.preventDefault(); moved = false; } }, true);
}
