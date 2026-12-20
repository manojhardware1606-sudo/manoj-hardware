// Hero motion for Bath & Sanitary (water: a shower stream, drops, ripples and soft rising bubbles) and
// Tools & Hardware (a spinning cutting disc throwing sparks over a faint blueprint grid).
// Draws on <canvas class="waterfx"> / <canvas class="sparkfx">. Pauses off screen; one still frame for reduce motion.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

function loop(cv, draw) {
  const cx = cv.getContext('2d');
  const S = { W: 0, H: 0, t: 0, mx: .5, my: .5 };
  let run = false, raf = 0;
  const resize = () => {
    const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
    S.W = r.width; S.H = r.height; cv.width = S.W * d; cv.height = S.H * d; cx.setTransform(d, 0, 0, d, 0, 0);
  };
  const frame = () => { S.t += 1 / 60; cx.clearRect(0, 0, S.W, S.H); draw(cx, S); if (run) raf = requestAnimationFrame(frame); };
  resize();
  if (calm) { for (let i = 0; i < 120; i++) { S.t += 1 / 60; draw(cx, S, true); } cx.clearRect(0, 0, S.W, S.H); draw(cx, S); return; }
  cv.parentElement.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); S.mx = (e.clientX - r.left) / r.width; S.my = (e.clientY - r.top) / r.height; }, { passive: true });
  new IntersectionObserver(es => { if (es[0].isIntersecting) { if (!run) { run = true; raf = requestAnimationFrame(frame); } } else { run = false; cancelAnimationFrame(raf); } }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { run = false; cancelAnimationFrame(raf); } });
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(resize, 150); });
}

// ------------------------------------------------------------------ water
document.querySelectorAll('canvas.waterfx').forEach(cv => {
  const drops = [], rings = [], bubbles = [];
  loop(cv, (cx, S, quiet) => {
    const { W, H, t } = S;
    const heads = W > 700 ? [W * .14, W * .86] : [W * .5];
    const floor = H - 18;
    // shower heads and streams
    heads.forEach((hx, k) => {
      hx += (S.mx - .5) * 30;
      cx.fillStyle = 'rgba(240,211,141,.85)';
      cx.beginPath(); cx.ellipse(hx, 26, 34, 8, 0, 0, 7); cx.fill();
      cx.fillRect(hx - 3, 0, 6, 22);
      for (let i = 0; i < 3; i++) drops.push({ x: hx + (Math.random() - .5) * 52, y: 34, vx: (Math.random() - .5) * .9, vy: 2 + Math.random() * 2, l: 8 + Math.random() * 10 });
    });
    if (drops.length > 600) drops.splice(0, drops.length - 600);
    cx.strokeStyle = 'rgba(160,215,240,.55)'; cx.lineWidth = 1.4; cx.lineCap = 'round';
    cx.beginPath();
    for (let i = drops.length - 1; i >= 0; i--) {
      const d = drops[i]; d.vy += .14; d.x += d.vx; d.y += d.vy;
      if (d.y > floor) { if (Math.random() < .08) rings.push({ x: d.x, r: 2, a: .7 }); drops.splice(i, 1); continue; }
      cx.moveTo(d.x, d.y); cx.lineTo(d.x - d.vx * 2, d.y - d.l);
    }
    if (!quiet) cx.stroke();
    // water line and ripples
    const g = cx.createLinearGradient(0, floor - 10, 0, H);
    g.addColorStop(0, 'rgba(120,190,220,.0)'); g.addColorStop(1, 'rgba(120,190,220,.28)');
    cx.fillStyle = g; cx.beginPath(); cx.moveTo(0, H);
    for (let x = 0; x <= W; x += 12) cx.lineTo(x, floor + Math.sin(x / 40 + t * 2) * 2);
    cx.lineTo(W, H); cx.fill();
    for (let i = rings.length - 1; i >= 0; i--) {
      const r = rings[i]; r.r += .9; r.a -= .015; if (r.a <= 0) { rings.splice(i, 1); continue; }
      cx.strokeStyle = `rgba(170,220,240,${r.a})`; cx.lineWidth = 1.2;
      cx.beginPath(); cx.ellipse(r.x, floor, r.r * 2, r.r * .4, 0, 0, 7); cx.stroke();
    }
    // soft rising bubbles
    if (Math.random() < .25) bubbles.push({ x: Math.random() * W, y: H, r: 2 + Math.random() * 6, v: .3 + Math.random() * .6, ph: Math.random() * 6 });
    for (let i = bubbles.length - 1; i >= 0; i--) {
      const b = bubbles[i]; b.y -= b.v; if (b.y < -10) { bubbles.splice(i, 1); continue; }
      const x = b.x + Math.sin(t * 1.5 + b.ph) * 6;
      cx.strokeStyle = 'rgba(200,235,250,.35)'; cx.lineWidth = 1;
      cx.beginPath(); cx.arc(x, b.y, b.r, 0, 7); cx.stroke();
      cx.fillStyle = 'rgba(255,255,255,.35)'; cx.beginPath(); cx.arc(x - b.r * .35, b.y - b.r * .35, b.r * .25, 0, 7); cx.fill();
    }
  });
});

// ------------------------------------------------------------------ sparks
document.querySelectorAll('canvas.sparkfx').forEach(cv => {
  const sparks = [];
  loop(cv, (cx, S, quiet) => {
    const { W, H, t } = S;
    // blueprint grid
    cx.strokeStyle = 'rgba(212,174,99,.08)'; cx.lineWidth = 1;
    cx.beginPath();
    for (let x = (t * 6) % 40; x < W; x += 40) { cx.moveTo(x, 0); cx.lineTo(x, H); }
    for (let y = 0; y < H; y += 40) { cx.moveTo(0, y); cx.lineTo(W, y); }
    cx.stroke();
    // the disc
    const R = Math.min(W, H) * (W > 700 ? .15 : .12), dx = W > 700 ? W * .92 : W * .86, dy = H * .2 + (S.my - .5) * 20;
    const a = t * 9;
    cx.save(); cx.translate(dx, dy); cx.rotate(a);
    cx.fillStyle = '#3a4352'; cx.beginPath(); cx.arc(0, 0, R, 0, 7); cx.fill();
    cx.strokeStyle = 'rgba(240,211,141,.6)'; cx.lineWidth = 2; cx.beginPath(); cx.arc(0, 0, R - 3, 0, 7); cx.stroke();
    for (let i = 0; i < 16; i++) { cx.rotate(Math.PI / 8); cx.fillStyle = i % 2 ? '#5b6577' : '#4a5363'; cx.fillRect(R * .45, -2, R * .5, 4); }
    cx.fillStyle = '#c9a45c'; cx.beginPath(); cx.arc(0, 0, R * .3, 0, 7); cx.fill();
    cx.fillStyle = '#0B1F3A'; cx.beginPath(); cx.arc(0, 0, R * .12, 0, 7); cx.fill();
    cx.restore();
    // sparks fly from the cutting edge (bottom-left of the disc)
    const ex = dx - R * .6, ey = dy + R * .8;
    for (let i = 0; i < 6; i++) sparks.push({ x: ex, y: ey, vx: -2 - Math.random() * 7, vy: -1 + Math.random() * 5, life: 1, h: 30 + Math.random() * 25 });
    if (sparks.length > 500) sparks.splice(0, sparks.length - 500);
    cx.lineCap = 'round';
    for (let i = sparks.length - 1; i >= 0; i--) {
      const p = sparks[i]; p.vy += .12; p.x += p.vx; p.y += p.vy; p.life -= .02;
      if (p.life <= 0 || p.y > H) { sparks.splice(i, 1); continue; }
      if (quiet) continue;
      cx.strokeStyle = `hsla(${p.h},100%,${60 + p.life * 30}%,${p.life})`; cx.lineWidth = 1.6;
      cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(p.x - p.vx * 2.2, p.y - p.vy * 2.2); cx.stroke();
    }
    // glow at the contact point
    const gl = cx.createRadialGradient(ex, ey, 0, ex, ey, 40);
    gl.addColorStop(0, 'rgba(255,200,90,.55)'); gl.addColorStop(1, 'rgba(255,200,90,0)');
    cx.fillStyle = gl; cx.beginPath(); cx.arc(ex, ey, 40, 0, 7); cx.fill();
  });
});
