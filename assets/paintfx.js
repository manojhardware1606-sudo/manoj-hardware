// Paint motion for the paint pages: fresh paint drips from the top of the hero in many colours, drops fall and
// splash into a gently moving pool of colour at the bottom. Draws on a <canvas class="paintfx"> inside the hero.
// Pauses when off screen or in a background tab; one still frame for "reduce motion".
const PAL = ['#C8463F', '#E07A2E', '#E8B53A', '#6FA63A', '#1E8C7E', '#2F6DB0', '#5B4BA8', '#B0457E', '#D97A8C', '#3BA6C9', '#F2D16B', '#9E5B3A'];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

document.querySelectorAll('canvas.paintfx').forEach(cv => {
  const cx = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1, t = 0, run = false, raf = 0;
  const drips = [], drops = [], bits = [], rings = [];
  const resize = () => {
    const r = cv.getBoundingClientRect();
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = r.width; H = r.height;
    cv.width = W * dpr; cv.height = H * dpr;
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drips.length = 0;
    const n = Math.max(7, Math.round(W / 70));
    for (let i = 0; i < n; i++) {
      drips.push({ x: (i + .2 + Math.random() * .6) * W / n, w: 7 + Math.random() * 9, len: Math.random() * 40, max: 40 + Math.random() * (H * .32),
        v: .12 + Math.random() * .3, c: PAL[(i * 5) % PAL.length] });
    }
  };
  const top = 10; // thickness of the paint band along the top edge
  const pool = () => H - 26;
  const wave = (x, k) => Math.sin(x / 90 + t * .9 + k) * 4 + Math.sin(x / 37 - t * 1.3 + k * 2) * 2;

  const frame = () => {
    t += 1 / 60;
    cx.clearRect(0, 0, W, H);
    // top band: colour bands that flow along the edge
    const gTop = cx.createLinearGradient(0, 0, W, 0);
    PAL.forEach((c, i) => gTop.addColorStop(((i / PAL.length) + (t * .02)) % 1, c));
    cx.fillStyle = gTop;
    cx.beginPath(); cx.moveTo(0, 0); cx.lineTo(W, 0);
    for (let x = W; x >= 0; x -= 12) cx.lineTo(x, top + Math.sin(x / 50 + t) * 2);
    cx.closePath(); cx.fill();
    // drips grow, let go of a drop, and pull back
    for (const d of drips) {
      d.len += d.v;
      if (d.len > d.max) {
        drops.push({ x: d.x, y: top + d.len, vy: 1.2, r: d.w * .55, c: d.c });
        d.len = 6; d.max = 40 + Math.random() * (H * .32); d.c = PAL[(Math.random() * PAL.length) | 0];
      }
      const y2 = top + d.len, w = d.w;
      cx.fillStyle = d.c;
      cx.beginPath();
      cx.moveTo(d.x - w * 1.1, top - 1);
      cx.bezierCurveTo(d.x - w * .55, top + 4, d.x - w * .5, y2 - w, d.x - w * .5, y2 - w * .4);
      cx.arc(d.x, y2 - w * .4, w * .5, Math.PI, 0, true);
      cx.bezierCurveTo(d.x + w * .5, y2 - w, d.x + w * .55, top + 4, d.x + w * 1.1, top - 1);
      cx.closePath(); cx.fill();
      // a soft highlight so the paint looks wet
      cx.fillStyle = 'rgba(255,255,255,.28)';
      cx.beginPath(); cx.ellipse(d.x - w * .18, y2 - w * .55, w * .12, w * .22, 0, 0, 7); cx.fill();
    }
    // falling drops
    for (let i = drops.length - 1; i >= 0; i--) {
      const p = drops[i];
      p.vy += .22; p.y += p.vy;
      const py = pool() + wave(p.x, 0);
      if (p.y > py) {
        rings.push({ x: p.x, y: py, r: 2, c: p.c, a: .9 });
        for (let k = 0; k < 6; k++) bits.push({ x: p.x, y: py, vx: (Math.random() - .5) * 4, vy: -2 - Math.random() * 3.5, r: 1.2 + Math.random() * 2.2, c: p.c, life: 1 });
        drops.splice(i, 1); continue;
      }
      cx.fillStyle = p.c;
      cx.beginPath();
      cx.moveTo(p.x, p.y - p.r * 2.6);
      cx.quadraticCurveTo(p.x + p.r, p.y - p.r * .2, p.x, p.y + p.r);
      cx.quadraticCurveTo(p.x - p.r, p.y - p.r * .2, p.x, p.y - p.r * 2.6);
      cx.fill();
    }
    // splash droplets
    for (let i = bits.length - 1; i >= 0; i--) {
      const b = bits[i];
      b.vy += .2; b.x += b.vx; b.y += b.vy; b.life -= .025;
      if (b.life <= 0) { bits.splice(i, 1); continue; }
      cx.globalAlpha = b.life; cx.fillStyle = b.c;
      cx.beginPath(); cx.arc(b.x, b.y, b.r, 0, 7); cx.fill();
    }
    cx.globalAlpha = 1;
    // the pool: layered waves of colour
    for (let k = 0; k < 3; k++) {
      const g = cx.createLinearGradient(0, 0, W, 0);
      PAL.forEach((c, i) => g.addColorStop(((i / PAL.length) + t * (.015 + k * .01) + k * .3) % 1, c));
      cx.fillStyle = g; cx.globalAlpha = k === 2 ? 1 : .55;
      cx.beginPath(); cx.moveTo(0, H);
      for (let x = 0; x <= W; x += 10) cx.lineTo(x, pool() + k * 6 + wave(x, k * 1.7));
      cx.lineTo(W, H); cx.closePath(); cx.fill();
    }
    cx.globalAlpha = 1;
    // ripples where drops land
    for (let i = rings.length - 1; i >= 0; i--) {
      const r = rings[i];
      r.r += 1.3; r.a -= .02;
      if (r.a <= 0) { rings.splice(i, 1); continue; }
      cx.strokeStyle = r.c; cx.globalAlpha = r.a; cx.lineWidth = 2;
      cx.beginPath(); cx.ellipse(r.x, r.y, r.r * 1.8, r.r * .45, 0, 0, 7); cx.stroke();
    }
    cx.globalAlpha = 1;
    if (run) raf = requestAnimationFrame(frame);
  };

  const start = () => { if (!run && !calm) { run = true; raf = requestAnimationFrame(frame); } };
  const stop = () => { run = false; cancelAnimationFrame(raf); };
  resize();
  if (calm) { for (let i = 0; i < 400; i++) { t += 1 / 60; drips.forEach(d => { d.len = Math.min(d.len + d.v, d.max); }); } frame(); return; }
  new IntersectionObserver(es => (es[0].isIntersecting ? start() : stop())).observe(cv);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(resize, 150); });
});
