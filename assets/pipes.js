// Pipes page: highlight a line in the house drawing, and the "which one do I need?" job picker.
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NAME = { cpvc: 'CPVC', upvc: 'UPVC', swr: 'SWR' };
const WHY = {
  cpvc: 'Use CPVC – it is made for hot water as well as cold, so it is the safe choice wherever a geyser or solar heater feeds the line.',
  upvc: 'Use UPVC – the usual choice for cold water from the overhead tank. Lines on the roof or outside should be UV-protected.',
  swr: 'Use SWR – rigid drainage pipes and fittings with bends, Y fittings and traps. Never use drainage pipe for pressure water.',
};

// house drawing: tap a legend key (or a line) to highlight that system
const hs = document.querySelector('.hs-wrap');
if (hs) {
  const keys = $$('.hs-k', hs);
  let cur = null;
  const hl = k => {
    cur = cur === k ? null : k;
    hs.dataset.hl = cur || '';
    keys.forEach(b => b.setAttribute('aria-pressed', b.dataset.hl === cur));
  };
  keys.forEach(b => b.addEventListener('click', () => hl(b.dataset.hl)));
  hs.addEventListener('click', e => {
    const p = e.target.closest('.hs-p, .hs-f'); if (!p) return;
    hl([...p.classList].find(c => ['cpvc', 'upvc', 'swr', 'rain'].includes(c)));
  });
  // the pipes draw themselves when the drawing scrolls into view
  new IntersectionObserver((es, io) => { if (es[0].isIntersecting) { hs.classList.add('go'); io.disconnect(); } }, { threshold: .3 }).observe(hs);
}

// job picker
document.querySelectorAll('[data-pjob]').forEach(w => {
  const out = w.querySelector('.pjob-a');
  w.addEventListener('click', e => {
    const b = e.target.closest('[data-job]'); if (!b) return;
    $$('[data-job]', w).forEach(x => x.setAttribute('aria-pressed', x === b));
    const k = b.dataset.job;
    out.innerHTML = `<b>${NAME[k]}</b> ${WHY[k]} <a href="#${k}">See ${NAME[k]} fittings →</a>`;
    out.dataset.sys = k;
    out.classList.remove('pop'); void out.offsetWidth; out.classList.add('pop');
    $$('.fit').forEach(f => f.classList.toggle('pick', f.dataset.sys === k));
  });
  out.addEventListener('click', e => {
    const a = e.target.closest('a'); if (!a) return;
    e.preventDefault();
    const f = document.querySelector(a.getAttribute('href'));
    f?.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
    f?.classList.remove('flash'); void f?.offsetWidth; f?.classList.add('flash');
  });
});
