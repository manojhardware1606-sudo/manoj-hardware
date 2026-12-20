// Shalimar showcase: the story reel (Shalimar's campaign pages played like stories) and the Colours of India
// palette explorer (a city, its photo and its Shalimar shades, shown on a wall). Used on the paint pages and home.
const WA = '919229435381';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

// ------------------------------------------------------------------ story reel
$$('[data-reel]').forEach(reel => {
  const S = $$('[data-reel-s]', reel), T = $$('[data-reel-go]', reel);
  const DUR = 6500;
  let i = 0, t0 = 0, paused = false, seen = false, raf = 0, acc = 0;
  const show = n => {
    i = (n + S.length) % S.length;
    S.forEach((s, k) => { s.classList.toggle('on', k === i); s.setAttribute('aria-hidden', k === i ? 'false' : 'true'); });
    T.forEach((b, k) => { b.classList.toggle('on', k === i); b.classList.toggle('done', k < i); b.style.setProperty('--p', 0); });
    const th = T[i]; if (th) { const box = th.parentElement; box.scrollTo({ left: th.offsetLeft - box.clientWidth / 2 + th.clientWidth / 2, behavior: RM ? 'auto' : 'smooth' }); }
    acc = 0; t0 = performance.now();
  };
  const tick = now => {
    if (!paused && seen && !RM) {
      acc += now - t0;
      if (acc >= DUR) show(i + 1);
      else T[i]?.style.setProperty('--p', acc / DUR);
    }
    t0 = now; raf = requestAnimationFrame(tick);
  };
  T.forEach((b, k) => b.addEventListener('click', () => show(k)));
  $$('[data-reel-step]', reel).forEach(b => b.addEventListener('click', () => show(i + +b.dataset.reelStep)));
  reel.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(i + 1); if (e.key === 'ArrowLeft') show(i - 1); });
  reel.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') paused = true; });
  reel.addEventListener('pointerleave', () => { paused = false; });
  reel.addEventListener('focusin', () => { paused = true; });
  reel.addEventListener('focusout', () => { paused = false; });
  // swipe on phones
  let sx = null;
  const stage = reel.querySelector('.reel-stage');
  stage.addEventListener('pointerdown', e => { sx = e.clientX; });
  stage.addEventListener('pointerup', e => { if (sx === null) return; const d = e.clientX - sx; sx = null; if (Math.abs(d) > 50) show(i + (d < 0 ? 1 : -1)); });
  // a gentle 3D tilt of the campaign page towards the pointer
  stage.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || RM) return;
    const pic = S[i].querySelector('.reel-pic'); const r = pic.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
    pic.style.transform = `perspective(900px) rotateY(${x * 8}deg) rotateX(${-y * 6}deg)`;
  });
  stage.addEventListener('pointerleave', () => S.forEach(s => { s.querySelector('.reel-pic').style.transform = ''; }));
  new IntersectionObserver(es => { seen = es[0].isIntersecting; }, { threshold: .35 }).observe(reel);
  document.addEventListener('visibilitychange', () => { paused = document.hidden; });
  show(0); raf = requestAnimationFrame(tick);
});

// ------------------------------------------------------------------ Colours of India
const IN = document.getElementById('indiadata');
if (IN) {
  const CITIES = JSON.parse(IN.textContent);
  $$('[data-india]').forEach(box => {
    const photo = box.querySelector('.ci-photo'), img = photo.querySelector('img'), cap = photo.querySelector('.ci-cap');
    const sws = box.querySelector('.ci-sws'), wall = box.querySelector('.ci-wall'), now = box.querySelector('.ci-now');
    const wa = box.querySelector('[data-ci-wa]'), studio = box.querySelector('[data-ci-studio]');
    let city = CITIES[0];
    const pickShade = (code, name, hex) => {
      wall.setAttribute('fill', hex);
      now.innerHTML = `<b>${name}</b> <span>${code}</span>`;
      $$('.ci-sw', sws).forEach(b => b.setAttribute('aria-pressed', b.dataset.code === code));
      wa.href = `https://wa.me/${WA}?text=${encodeURIComponent(`Hi Manoj Hardware, I liked the Shalimar shade ${name} (${code}) from the Colours of India – ${city.name.replace('&amp;', '&')} palette on your website. Please tell me which paint and how much I need.`)}`;
      studio.href = `/colour/?hex=${encodeURIComponent(hex)}&name=${encodeURIComponent(name + ' ' + code)}`;
      photo.style.setProperty('--glow', hex);
    };
    const drawCity = c => {
      city = c;
      photo.classList.remove('in'); void photo.offsetWidth;
      img.src = c.img; img.alt = c.name.replace('&amp;', '&');
      cap.innerHTML = `<b>${c.name}</b><span>${c.title}</span><em>${c.line}</em>`;
      photo.classList.add('in');
      sws.innerHTML = c.shades.map(([code, name, hex], k) => `<button type="button" class="ci-sw" style="--c:${hex};--d:${k * 45}ms" data-hex="${hex}" data-name="${name}" data-code="${code}" aria-pressed="false"><i></i><b>${name}</b><small>${code}</small></button>`).join('');
      const mid = c.shades[Math.floor(c.shades.length / 2)];
      pickShade(mid[0], mid[1], mid[2]);
    };
    sws.addEventListener('click', e => { const b = e.target.closest('.ci-sw'); if (b) pickShade(b.dataset.code, b.dataset.name, b.dataset.hex); });
    $$('.ci-chip', box).forEach(ch => ch.addEventListener('click', () => {
      $$('.ci-chip', box).forEach(x => x.setAttribute('aria-pressed', x === ch));
      drawCity(CITIES.find(c => c.key === ch.dataset.city));
    }));
    drawCity(city);
  });
}
