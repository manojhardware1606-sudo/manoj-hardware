// Paint motion for the paint pages: soft ribbons of colour that flow across the hero like silk, as if a wide
// brush were sweeping fresh paint behind the text. They lean a little towards the pointer.
// Draws on a <canvas class="paintfx"> inside the hero. Pauses when off screen or in a background tab;
// one still frame for "reduce motion".
const RIB = [
  ['#E8B53A', '#E07A2E', '#C8463F'],
  ['#D96A7E', '#8E7BD1', '#3BA6C9'],
  ['#1E8C7E', '#6FC08A', '#F2D16B'],
  ['#2F6DB0', '#3BA6C9', '#9EDBD0'],
  ['#B0457E', '#E07A2E', '#F2D16B'],
];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

document.querySelectorAll('canvas.paintfx').forEach(cv => {
  const cx = cv.getContext('2d');
  const host = cv.parentElement;
  let W = 0, H = 0, dpr = 1, t = 0, run = false, raf = 0, mx = .5, my = .5, tx = .5, ty = .5;
  const ribs = RIB.map((c, i) => ({
    c, y: .14 + i * .18, amp: .07 + (i % 3) * .025, len: 1.2 + (i % 2) * .6, sp: .18 + i * .045,
    th: .045 + (i % 3) * .02, ph: i * 1.9, a: i % 2 ? .3 : .4,
  }));
  const dust = Array.from({ length: 34 }, () => ({ x: Math.random(), y: Math.random(), r: .6 + Math.random() * 1.8, v: .0004 + Math.random() * .0009, c: RIB[(Math.random() * RIB.length) | 0][1] }));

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
    const step = Math.max(8, W / 90);
    for (const R of ribs) {
      const g = cx.createLinearGradient(0, 0, W, 0);
      const s = Math.sin(t * R.sp * .5 + R.ph) * .5 + .5;
      g.addColorStop(0, R.c[0]); g.addColorStop(.15 + s * .5, R.c[1]); g.addColorStop(1, R.c[2]);
      cx.fillStyle = g; cx.globalAlpha = R.a;
      cx.beginPath();
      cx.moveTo(-step, yAt(R, -step, -1));
      for (let x = 0; x <= W + step; x += step) cx.lineTo(x, yAt(R, x, -1));
      for (let x = W + step; x >= -step; x -= step) cx.lineTo(x, yAt(R, x, 1));
      cx.closePath(); cx.fill();
      // a silky sheen along the top edge of each ribbon
      cx.globalAlpha = R.a; cx.strokeStyle = 'rgba(255,255,255,.6)'; cx.lineWidth = 1.2;
      cx.beginPath(); cx.moveTo(-step, yAt(R, -step, -.6));
      for (let x = 0; x <= W + step; x += step) cx.lineTo(x, yAt(R, x, -.6));
      cx.stroke();
    }
    // floating colour dust
    for (const d of dust) {
      d.y -= d.v; if (d.y < -.02) { d.y = 1.02; d.x = Math.random(); }
      cx.globalAlpha = .5; cx.fillStyle = d.c;
      cx.beginPath(); cx.arc(d.x * W + Math.sin(t + d.y * 9) * 8, d.y * H, d.r, 0, 7); cx.fill();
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
