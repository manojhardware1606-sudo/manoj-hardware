// Spin view: turns a shelf of product cards into a rotating 3D carousel, like a character-select wheel in a game.
// The card in front is the one you are looking at; the others wait around it. Arrows, swipe, mouse drag, trackpad,
// keyboard and the dots all turn the wheel. Tapping a side card brings it to the front; tapping the front card opens it.
// "See all as a grid" switches back to the plain shelf. Works on any element with data-ring (value: paint | bath).
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const phone = () => innerWidth < 700;
const sign = v => (v > 0) - (v < 0);
const ICON_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const ICON_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function ring(g) {
  const cards = [...g.children].filter(c => c.classList.contains('sc'));
  const n = cards.length;
  if (n < 3 || g.dataset.ringOn) return;
  g.dataset.ringOn = '1';
  // phones: the old "Show all" clip is not needed any more
  g.classList.remove('clip');
  if (g.nextElementSibling?.classList.contains('more-btn')) g.nextElementSibling.remove();

  const kind = g.dataset.ring || 'paint';
  const box = document.createElement('div');
  box.className = 'ring-box ' + kind;
  g.before(box);
  const glow = document.createElement('div'); glow.className = 'ring-glow'; glow.setAttribute('aria-hidden', 'true');
  box.append(glow, g);
  const ctl = document.createElement('div');
  ctl.className = 'ring-ctl';
  const dots = n <= 16 ? `<div class="ring-dots" role="group" aria-label="Choose a product">${cards.map((c, i) =>
    `<button type="button" aria-label="${(c.querySelector('h3')?.textContent || 'Product ' + (i + 1)).replace(/"/g, '&quot;')}"></button>`).join('')}</div>` : '';
  ctl.innerHTML = `<button class="ring-arrow" type="button" data-step="-1" aria-label="Previous">${ICON_L}</button>
<div class="ring-mid"><p class="ring-now" aria-live="polite"><b></b><span></span></p>${dots}</div>
<button class="ring-arrow" type="button" data-step="1" aria-label="Next">${ICON_R}</button>
<button class="ring-view" type="button" aria-pressed="false">See all as a grid</button>`;
  box.append(ctl);
  const now = ctl.querySelector('.ring-now b'), cnt = ctl.querySelector('.ring-now span');
  const dotBtns = [...ctl.querySelectorAll('.ring-dots button')];

  let a = 0, on = true, shown = new Array(n), started = false;
  g.classList.add('is-ring', 'pre');
  g.setAttribute('tabindex', '0');
  g.setAttribute('aria-roledescription', 'carousel');

  const size = () => {
    if (!on) return;
    let h = 0;
    cards.forEach(c => { h = Math.max(h, c.offsetHeight); });
    g.style.setProperty('--rh', h + 'px');
  };

  const place = (c, d, instant) => {
    const ad = Math.abs(d), vis = phone() ? 1 : 2, hidden = ad > vis;
    const X = phone() ? 64 : 60;
    c.style.transition = instant ? 'none' : '';
    c.style.transform = `translateX(${d * X}%) translateZ(${-ad * 190}px) rotateY(${-d * 34}deg) scale(${1 - Math.min(ad, 3) * .06})`;
    c.style.opacity = hidden ? 0 : 1;
    c.style.zIndex = 20 - ad;
    c.style.filter = ad ? `brightness(${1 - Math.min(ad, 3) * .1}) saturate(${1 - Math.min(ad, 3) * .15})` : '';
    c.style.pointerEvents = hidden ? 'none' : '';
    c.toggleAttribute('inert', hidden);
    if (instant) void c.offsetWidth;
  };

  const go = (to, burst = true) => {
    const vis = phone() ? 1 : 2;
    a = ((to % n) + n) % n;
    cards.forEach((c, i) => {
      let d = ((i - a + n + Math.floor(n / 2)) % n) - Math.floor(n / 2);
      const prev = shown[i];
      if (Math.abs(d) <= vis) {
        if (prev !== undefined && Math.abs(prev) > vis && sign(prev) !== sign(d) && d) place(c, sign(d) * (vis + 1), true);
      } else {
        const keep = prev !== undefined && Math.abs(prev) <= vis && prev !== 0;
        d = (keep ? sign(prev) : sign(d) || 1) * (vis + 1);
        if (prev !== undefined && Math.abs(prev) > vis) { place(c, d, true); shown[i] = d; return; }
      }
      place(c, d, prev === undefined);
      shown[i] = d;
      c.classList.toggle('front', d === 0);
    });
    const c = cards[a];
    now.textContent = c.querySelector('h3')?.textContent || '';
    cnt.textContent = `${a + 1} / ${n}`;
    dotBtns.forEach((b, i) => b.setAttribute('aria-current', i === a));
    const ac = getComputedStyle(c).getPropertyValue('--a').trim();
    if (ac) box.style.setProperty('--ac', ac);
    if (burst && started && !calm) splash(ac);
  };

  // a drop of colour (paints) or a ripple of water (bath) behind the card that has just come to the front
  const splash = ac => {
    const s = document.createElement('i');
    s.className = 'ring-splash';
    if (ac) s.style.setProperty('--sc', ac);
    glow.append(s);
    setTimeout(() => s.remove(), 1400);
  };

  const step = d => go(a + d);
  ctl.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.step) step(+b.dataset.step);
    else if (b.classList.contains('ring-view')) setView(!on);
    else if (dotBtns.includes(b)) go(dotBtns.indexOf(b));
  });

  // a side card comes to the front instead of opening
  let dragged = false;
  g.addEventListener('click', e => {
    if (!on) return;
    if (dragged) { e.preventDefault(); e.stopPropagation(); dragged = false; return; }
    const c = e.target.closest('.sc'); if (!c) return;
    const i = cards.indexOf(c);
    if (i !== a) { e.preventDefault(); e.stopPropagation(); go(i); }
  }, true);

  // swipe / drag
  let x0 = null, y0 = 0, moved = 0;
  g.addEventListener('pointerdown', e => { if (!on || e.button) return; x0 = e.clientX; y0 = e.clientY; moved = 0; });
  g.addEventListener('pointermove', e => {
    if (x0 === null) return;
    const dx = e.clientX - x0;
    if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(e.clientY - y0)) { step(-sign(dx)); moved++; dragged = true; x0 = e.clientX; }
  });
  const end = () => { x0 = null; if (!moved) dragged = false; };
  g.addEventListener('pointerup', end); g.addEventListener('pointercancel', end); g.addEventListener('pointerleave', end);
  // trackpad sideways scroll
  let acc = 0, lock = 0;
  g.addEventListener('wheel', e => {
    if (!on || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
    e.preventDefault();
    acc += e.deltaX;
    if (Date.now() > lock && Math.abs(acc) > 50) { step(sign(acc)); acc = 0; lock = Date.now() + 380; }
  }, { passive: false });
  g.addEventListener('keydown', e => {
    if (!on) return;
    if (e.key === 'ArrowRight') { step(1); e.preventDefault(); }
    if (e.key === 'ArrowLeft') { step(-1); e.preventDefault(); }
  });

  const setView = ring => {
    on = ring;
    g.classList.toggle('is-ring', ring);
    box.classList.toggle('flat', !ring);
    ctl.querySelector('.ring-view').setAttribute('aria-pressed', !ring);
    ctl.querySelector('.ring-view').textContent = ring ? 'See all as a grid' : 'Back to spin view';
    if (ring) { shown = new Array(n); size(); go(a, false); }
    else cards.forEach(c => { c.removeAttribute('style'); c.removeAttribute('inert'); c.classList.remove('front'); });
  };

  size();
  go(0, false);
  // the shelf fans out when it first comes into view
  const io = new IntersectionObserver(es => {
    if (!es.some(x => x.isIntersecting)) return;
    io.disconnect();
    cards.forEach((c, i) => { c.style.transitionDelay = (Math.abs(shown[i]) * 0.09) + 's'; });
    g.classList.remove('pre');
    setTimeout(() => { cards.forEach(c => { c.style.transitionDelay = ''; }); started = true; }, 1300);
  }, { threshold: .25 });
  io.observe(g);
  addEventListener('resize', () => { size(); if (on) go(a, false); });
  document.addEventListener('click', e => { if (e.target.closest('[data-lang]')) setTimeout(size, 50); });
  if (document.fonts) document.fonts.ready.then(size);
  g._ring = { go, size, setView };
}

const init = root => (root || document).querySelectorAll('[data-ring]').forEach(ring);
init();
window.mhRing = init;

// paint landing: tabs that swap which shelf is spinning
document.querySelectorAll('[data-spin-tabs]').forEach(t => {
  const btns = [...t.querySelectorAll('[data-spin]')];
  t.addEventListener('click', e => {
    const b = e.target.closest('[data-spin]'); if (!b) return;
    btns.forEach(x => x.setAttribute('aria-selected', x === b));
    document.querySelectorAll('[data-spin-panel]').forEach(p => {
      const show = p.dataset.spinPanel === b.dataset.spin;
      p.hidden = !show;
      if (show) {
        const g = p.querySelector('[data-ring]');
        if (g?._ring) {
          g.classList.add('pre');
          g._ring.size(); g._ring.go(0, false);
          requestAnimationFrame(() => requestAnimationFrame(() => g.classList.remove('pre')));
        }
      }
    });
  });
});
