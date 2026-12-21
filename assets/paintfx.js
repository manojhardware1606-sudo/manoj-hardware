// Paint motion for the paint pages: soft ribbons of colour that flow across the hero like silk, as if a wide
// brush were sweeping fresh paint behind the text. They lean a little towards the pointer.
// Draws on a <canvas class="paintfx"> inside the hero. Pauses when off screen or in a background tab;
// one still frame for "reduce motion".
const RIB = [
  ['#F2C14E', '#E0782A', '#B8322F'],
  ['#C2456B', '#7B5CD6', '#2E86C1'],
  ['#0F8A78', '#43B07A', '#E9C74F'],
  ['#1F4FA0', '#2E9CCA', '#7FD6C8'],
  ['#9C2F6E', '#D9632B', '#F0C75A'],
];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

document.querySelectorAll('canvas.paintfx').forEach(cv => {
  const cx = cv.getContext('2d');
  const host = cv.parentElement;
  let W = 0, H = 0, dpr = 1, t = 0, run = false, raf = 0, mx = .5, my = .5, tx = .5, ty = .5;
  const ribs = RIB.map((c, i) => ({
    c, y: .14 + i * .18, amp: .07 + (i % 3) * .025, len: 1.2 + (i % 2) * .6, sp: .18 + i * .045,
    th: .05 + (i % 3) * .02, ph: i * 1.9, a: i % 2 ? .62 : .72,
  }));
  const dust = Array.from({ length: 34 }, () => ({ x: Math.random(), y: Math.random(), r: .6 + Math.random() * 1.8, v: .0004 + Math.random() * .0009, c: Math.random() < .6 ? '#F3D58A' : RIB[(Math.random() * RIB.length) | 0][1] }));

  const resize = () => {
    const r = cv.getBoundingClientRect();
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = r.width; H = r.height;
    cv.width = W * dpr; cv.height = H * dpr;
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  const yAt = (R, x, edge) => {
    const u = x / W;
    return H * (R.y + (my - .5) * .05) +
      Math.sin(u * Math.PI * R.len * 2 + t * R.sp * 2 + R.ph + (mx - .5)) * H * R.amp +
      Math.sin(u * Math.PI * 5 - t * R.sp * 3 + R.ph * 2) * H * .012 +
      edge * H * R.th * (.65 + .35 * Math.sin(u * 6 + t * .7 + R.ph));
  };

  const frame = () => {
    t += 1 / 60;
    mx += (tx - mx) * .04; my += (ty - my) * .04;
    cx.clearRect(0, 0, W, H);
    const step = Math.max(8, W / 90), big = W > 700;
    const band = (R, e1, e2) => {
      cx.beginPath(); cx.moveTo(-step, yAt(R, -step, e1));
      for (let x = 0; x <= W + step; x += step) cx.lineTo(x, yAt(R, x, e1));
      for (let x = W + step; x >= -step; x -= step) cx.lineTo(x, yAt(R, x, e2));
      cx.closePath();
    };
    for (const R of ribs) {
      const g = cx.createLinearGradient(0, 0, W, 0);
      const s = Math.sin(t * R.sp * .5 + R.ph) * .5 + .5;
      g.addColorStop(0, R.c[0]); g.addColorStop(.15 + s * .5, R.c[1]); g.addColorStop(1, R.c[2]);
      // body of the ribbon, lifted off the wall with a soft shadow
      cx.globalAlpha = R.a; cx.fillStyle = g;
      if (big) { cx.shadowColor = 'rgba(4,10,24,.55)'; cx.shadowBlur = 26; cx.shadowOffsetY = 12; }
      band(R, -1, 1); cx.fill();
      cx.shadowColor = 'transparent'; cx.shadowBlur = 0; cx.shadowOffsetY = 0;
      // satin: a shine that travels along the upper fold, a deeper shade along the lower fold
      const p = ((t * .06 + R.ph * .13) % 1.6) - .3, cl = v => Math.min(1, Math.max(0, v));
      const sh = cx.createLinearGradient(0, 0, W, 0);
      sh.addColorStop(cl(p - .25), 'rgba(255,255,255,0)'); sh.addColorStop(cl(p), 'rgba(255,255,255,.55)'); sh.addColorStop(cl(p + .25), 'rgba(255,255,255,0)');
      cx.globalAlpha = 1; cx.fillStyle = 'rgba(255,255,255,.10)'; band(R, -1, -.25); cx.fill();
      cx.fillStyle = sh; band(R, -.9, -.4); cx.fill();
      cx.fillStyle = 'rgba(6,12,28,.30)'; band(R, .35, 1); cx.fill();
      // fine gold edge
      cx.globalAlpha = .9; cx.strokeStyle = 'rgba(246,222,160,.85)'; cx.lineWidth = 1.1;
      cx.beginPath(); cx.moveTo(-step, yAt(R, -step, -1));
      for (let x = 0; x <= W + step; x += step) cx.lineTo(x, yAt(R, x, -1));
      cx.stroke();
    }
    // keep the middle calmer so the heading stays easy to read
    cx.globalCompositeOperation = 'destination-out';
    const v = cx.createRadialGradient(W / 2, H * .52, 0, W / 2, H * .52, Math.max(W, H) * .42);
    v.addColorStop(0, 'rgba(0,0,0,.5)'); v.addColorStop(1, 'rgba(0,0,0,0)');
    cx.globalAlpha = 1; cx.fillStyle = v; cx.fillRect(0, 0, W, H);
    cx.globalCompositeOperation = 'source-over';
    // floating colour dust
    for (const d of dust) {
      d.y -= d.v; if (d.y < -.02) { d.y = 1.02; d.x = Math.random(); }
      const tw = .45 + .55 * Math.abs(Math.sin(t * 2 + d.x * 20));
      cx.globalAlpha = .85 * tw; cx.fillStyle = d.c;
      if (big) { cx.shadowColor = d.c; cx.shadowBlur = 8; }
      cx.beginPath(); cx.arc(d.x * W + Math.sin(t + d.y * 9) * 8, d.y * H, d.r, 0, 7); cx.fill();
      cx.shadowBlur = 0;
    }
    cx.globalAlpha = 1;
    if (run) raf = requestAnimationFrame(frame);
  };

  const start = () => { if (!run && !calm) { run = true; raf = requestAnimationFrame(frame); } };
  const stop = () => { run = false; cancelAnimationFrame(raf); };
  resize();
  if (calm) { t = 3; frame(); return; }
  (host || cv).addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); tx = (e.clientX - r.left) / r.width; ty = (e.clientY - r.top) / r.height; }, { passive: true });
  new IntersectionObserver(es => (es[0].isIntersecting ? start() : stop())).observe(cv);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(resize, 150); });
});
