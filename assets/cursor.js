// Cursor experience (mouse / trackpad only – phones and "reduce motion" users are untouched):
// a gold ring that glides after the pointer and grows over anything clickable, a label ("View", "Read",
// "Drag", "Flip") over cards, buttons that lean gently towards the pointer, and a soft light that
// follows the pointer across cards. The normal arrow stays, so pointing is never less precise.
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const SPOT = '.sc,.btile,.svc,.ixc,.sz,.gtile,.vcard';
const CLICK = 'a,button,[role=tab],label,select,summary,.opt,[data-cmp]';
const LABEL = [['[data-cur]', null], ['.sc', 'View'], ['.btile', 'Explore'], ['.ixc', 'Read'], ['.myth', 'Flip'], ['.szs', 'Drag'], ['.sgrid .stg', 'View']];
const MAG = '.btn,.hdr .lang,.sbtn,.burger,.mlpill,.wafab,.fab';
const HIDE = 'input:not([type=checkbox]):not([type=radio]):not([type=range]),textarea,iframe,[contenteditable]';

if (fine) {
  // soft light on cards – cheap enough to run even for "reduce motion" (no movement involved)
  document.addEventListener('pointermove', e => {
    const c = e.target.closest?.(SPOT); if (!c) return;
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }, { passive: true });
}

if (fine && !calm) {
  const ring = document.createElement('div');
  ring.className = 'cur'; ring.setAttribute('aria-hidden', 'true'); ring.innerHTML = '<span></span>';
  document.body.appendChild(ring);
  document.documentElement.classList.add('has-cur');
  const txt = ring.firstChild;
  let x = innerWidth / 2, y = innerHeight / 2, rx = x, ry = y, seen = false, mag = null;

  const labelFor = el => {
    for (const [sel, l] of LABEL) { const m = el.closest(sel); if (m) return l ?? m.dataset.cur; }
    return '';
  };
  const unmag = () => { if (mag) { mag.style.translate = ''; mag = null; } };

  addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    x = e.clientX; y = e.clientY;
    if (!seen) { rx = x; ry = y; seen = true; ring.classList.add('on'); }
    const t = e.target;
    // a modal <dialog> sits in the top layer above everything – carry the ring inside it
    const host = document.querySelector('dialog[open]') || document.body;
    if (ring.parentNode !== host) host.appendChild(ring);
    const hide = !!t.closest?.(HIDE);
    const lab = hide ? '' : labelFor(t);
    const click = !hide && !lab && !!t.closest?.(CLICK);
    ring.classList.toggle('hide', hide);
    ring.classList.toggle('lab', !!lab);
    ring.classList.toggle('hot', click);
    if (lab && txt.textContent !== lab) txt.textContent = lab;
    // magnetic buttons
    const m = t.closest?.(MAG);
    if (m !== mag) unmag();
    if (m) {
      mag = m; const r = m.getBoundingClientRect();
      const dx = (x - (r.left + r.width / 2)) / (r.width / 2), dy = (y - (r.top + r.height / 2)) / (r.height / 2);
      m.style.translate = `${(dx * 6).toFixed(1)}px ${(dy * 4).toFixed(1)}px`;
    }
  }, { passive: true });
  addEventListener('pointerdown', () => ring.classList.add('down'), { passive: true });
  addEventListener('pointerup', () => ring.classList.remove('down'), { passive: true });
  document.addEventListener('pointerleave', () => { ring.classList.remove('on'); seen = false; unmag(); });
  addEventListener('blur', () => { ring.classList.remove('on'); seen = false; });
  addEventListener('scroll', unmag, { passive: true });

  // paint pages: the cursor leaves a short trail of colour drops
  const paint = ['paints', 'brand'].includes(document.body.dataset.page);
  const PAL = ['#C8463F', '#E07A2E', '#E8B53A', '#6FA63A', '#1E8C7E', '#2F6DB0', '#5B4BA8', '#B0457E'];
  let lastDrop = 0, hue = 0;
  if (paint) {
    ring.classList.add('paint');
    addEventListener('pointermove', e => {
      if (e.pointerType !== 'mouse' || e.target.closest?.(HIDE)) return;
      const t = performance.now(); if (t - lastDrop < 45) return; lastDrop = t;
      const d = document.createElement('i');
      d.className = 'cur-drop'; d.setAttribute('aria-hidden', 'true');
      d.style.cssText = `left:${e.clientX}px;top:${e.clientY}px;background:${PAL[hue++ % PAL.length]}`;
      document.body.appendChild(d);
      setTimeout(() => d.remove(), 900);
    }, { passive: true });
  }

  const loop = () => {
    rx += (x - rx) * 0.2; ry += (y - ry) * 0.2;
    ring.style.transform = `translate3d(${rx.toFixed(1)}px,${ry.toFixed(1)}px,0)`;
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
