// Small site-wide motion helpers for pages without the brand engine: count-up numbers, the "years since 1997"
// figure kept current, and soft parallax for elements marked data-par. Respects "reduce motion".
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

// years since the shop opened, always current
document.querySelectorAll('[data-since]').forEach(el => { el.textContent = new Date().getFullYear() - +el.dataset.since; });
document.querySelectorAll('[data-count-since]').forEach(el => { el.dataset.count = new Date().getFullYear() - +el.dataset.countSince; });

// count-up numbers (pages with the brand engine count their own)
if (!document.getElementById('shdata') && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    const el = e.target, end = +el.dataset.count, suf = el.dataset.suffix || '';
    if (RM) { el.textContent = end + suf; return; }
    const t0 = performance.now(), D = 1600;
    const step = t => { const k = Math.min(1, (t - t0) / D); el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }), { threshold: .5 });
  document.querySelectorAll('[data-count]').forEach(c => io.observe(c));
}

// parallax: data-par="0.15" moves an element a little slower than the page
const par = [...document.querySelectorAll('[data-par]')];
if (par.length && !RM) {
  let tick = false;
  const run = () => {
    tick = false;
    for (const el of par) {
      const r = el.parentElement.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) continue;
      const k = (r.top + r.height / 2 - innerHeight / 2) * (+el.dataset.par || .15);
      el.style.transform = `translate3d(0,${k.toFixed(1)}px,0)`;
    }
  };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(run); } }, { passive: true });
  run();
}
