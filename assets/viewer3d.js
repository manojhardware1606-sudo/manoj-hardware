// 3D product viewer: the product label/photo is wrapped on a 3D container
// (tin, bucket, bag, pouch, tube, box, pipe, tank) that spins a full 360°.
import * as THREE from '/vendor/three.module.min.js';
import { OrbitControls } from '/vendor/OrbitControls.js';

function wrapText(g, text, x, y, maxW, lh, maxLines) {
  const words = String(text).split(/\s+/); let line = '', n = 0;
  for (let i = 0; i < words.length; i++) {
    const test = line ? line + ' ' + words[i] : words[i];
    if (g.measureText(test).width > maxW && line) {
      n++; if (n >= maxLines) { g.fillText(line.replace(/\s*\S*$/, '') + '…', x, y); return y + lh; }
      g.fillText(line, x, y); line = words[i]; y += lh;
    } else line = test;
  }
  if (line) g.fillText(line, x, y);
  return y + lh;
}

function shade(hex, f) {
  const c = new THREE.Color(hex); c.multiplyScalar(f); return '#' + c.getHexString();
}

// Builds the printed label: brand band, product name, pack, photo (if same-site image)
export async function makeLabel(p, img) {
  const W = 1024, H = 512;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  const col = p.color || '#14213d';
  const grd = g.createLinearGradient(0, 0, W, H);
  grd.addColorStop(0, col); grd.addColorStop(1, shade(col, 0.55));
  g.fillStyle = grd; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(255,255,255,.08)';
  for (let i = -H; i < W; i += 46) { g.beginPath(); g.moveTo(i, H); g.lineTo(i + H, 0); g.lineTo(i + H + 18, 0); g.lineTo(i + 18, H); g.fill(); }
  // white panel
  g.fillStyle = '#fff'; g.beginPath(); g.roundRect(310, 70, 520, 372, 26); g.fill();
  g.fillStyle = col; g.font = '700 44px Archivo, Arial'; g.textBaseline = 'top';
  wrapText(g, p.brand.toUpperCase(), 340, 96, 460, 48, 1);
  g.fillStyle = '#1c1c1c'; g.font = '700 40px Archivo, Arial';
  let y = wrapText(g, p.name, 340, 160, 460, 46, 4);
  g.fillStyle = '#5f6b7a'; g.font = '500 26px Archivo, Arial';
  const packs = (p.packs || []).map(x => x.pack).filter(x => x && x !== '—');
  if (packs.length) wrapText(g, packs.slice(0, 5).join(' · '), 340, Math.max(y + 6, 340), 460, 30, 2);
  // gold band
  g.fillStyle = '#d4a017'; g.fillRect(0, H - 34, W, 34);
  g.fillStyle = '#14213d'; g.font = '600 20px Archivo, Arial';
  g.fillText('MANOJ HARDWARE · UJJAIN', 30, H - 28);
  if (img) {
    try {
      const s = Math.min(250 / img.width, 330 / img.height);
      const w = img.width * s, h = img.height * s;
      g.fillStyle = '#fff'; g.beginPath(); g.roundRect(36, 90, 250, 332, 20); g.fill();
      g.drawImage(img, 36 + (250 - w) / 2, 90 + (332 - h) / 2, w, h);
    } catch (e) {}
  } else {
    g.fillStyle = 'rgba(255,255,255,.95)'; g.font = '800 120px Archivo, Arial';
    g.fillText((p.brand || 'M')[0], 110, 170);
  }
  // mirror half on the back (right side of texture)
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

function loadImg(src) {
  return new Promise(res => {
    if (!src) return res(null);
    const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src;
  });
}

const metal = () => new THREE.MeshStandardMaterial({ color: 0xc9ced6, metalness: 0.85, roughness: 0.28 });

function pillow(w, h, d, puff) {
  const geo = new THREE.BoxGeometry(w, h, d, 24, 24, 6);
  const pos = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const fx = 1 - Math.pow(Math.abs(v.x) / (w / 2), 2), fy = 1 - Math.pow(Math.abs(v.y) / (h / 2), 2);
    const k = Math.max(0, fx) * Math.max(0, fy);
    v.z = v.z * (0.25 + 0.75 * k) + Math.sign(v.z) * puff * k;
    pos.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals(); return geo;
}

function buildModel(shape, labelTex, color) {
  const grp = new THREE.Group();
  labelTex.wrapS = THREE.RepeatWrapping;
  if (shape === 'tin' || shape === 'bucket' || shape === 'tank') labelTex.repeat.set(2, 1);
  if (shape === 'pipe') { labelTex.center.set(0.5, 0.5); labelTex.rotation = Math.PI / 2; labelTex.repeat.set(1, 2); labelTex.wrapT = THREE.RepeatWrapping; }
  labelTex.needsUpdate = true;
  const label = new THREE.MeshStandardMaterial({ map: labelTex, roughness: 0.45, metalness: 0.05 });
  const body = new THREE.MeshStandardMaterial({ color: new THREE.Color(color), roughness: 0.5 });
  const plain = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 });
  if (shape === 'tin' || shape === 'bucket') {
    const isB = shape === 'bucket';
    const rT = isB ? 1.12 : 1, rB = isB ? 0.94 : 1, h = isB ? 1.45 : 1.35;
    const side = new THREE.Mesh(new THREE.CylinderGeometry(rT, rB, h, 64, 1, true), label);
    grp.add(side);
    const capM = isB ? new THREE.MeshStandardMaterial({ color: new THREE.Color(color), roughness: 0.35 }) : metal();
    const top = new THREE.Mesh(new THREE.CylinderGeometry(rT * 1.02, rT * 1.02, 0.08, 64), capM); top.position.y = h / 2 + 0.03; grp.add(top);
    const bot = new THREE.Mesh(new THREE.CylinderGeometry(rB, rB, 0.04, 64), capM); bot.position.y = -h / 2; grp.add(bot);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(rT * 1.0, 0.035, 12, 80), metal()); rim.rotation.x = Math.PI / 2; rim.position.y = h / 2 + 0.07; grp.add(rim);
    const handle = new THREE.Mesh(new THREE.TorusGeometry(rT * 0.95, 0.025, 10, 60, Math.PI), metal());
    handle.position.y = h / 2 + 0.08; handle.rotation.y = Math.PI / 2; grp.add(handle);
  } else if (shape === 'bag' || shape === 'pouch') {
    const s = shape === 'bag' ? 1 : 0.7;
    const geo = pillow(1.7 * s, 2.3 * s, 0.25, 0.28 * s);
    const mats = [body, body, body, body, label, label];
    grp.add(new THREE.Mesh(geo, mats));
    const seam = new THREE.Mesh(new THREE.BoxGeometry(1.72 * s, 0.08, 0.2), new THREE.MeshStandardMaterial({ color: shade(color, 0.7), roughness: 0.7 }));
    seam.position.y = 1.15 * s; grp.add(seam);
  } else if (shape === 'tube') {
    grp.add(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 2.1, 48, 1, true), label));
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 48), plain); cap.position.y = -1.05; grp.add(cap);
    const noz = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.9, 32), new THREE.MeshStandardMaterial({ color: 0xf0f0f0, roughness: 0.3, transparent: true, opacity: 0.9 }));
    noz.position.y = 1.5; grp.add(noz);
    const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.25, 0.12, 48), plain); sh.position.y = 1.1; grp.add(sh);
  } else if (shape === 'pipe') {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 3.6, 64, 1, true), label);
    m.rotation.z = Math.PI / 2; grp.add(m);
    const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 3.6, 64, 1, true), new THREE.MeshStandardMaterial({ color: 0x333333, side: THREE.BackSide }));
    inner.rotation.z = Math.PI / 2; grp.add(inner);
    for (const x of [-1.8, 1.8]) { const r = new THREE.Mesh(new THREE.RingGeometry(0.36, 0.42, 64), body); r.position.x = x; r.rotation.y = Math.PI / 2; grp.add(r); }
  } else if (shape === 'tank') {
    const side = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 1.9, 64, 1, true), label); grp.add(side);
    const dark = new THREE.MeshStandardMaterial({ color: 0x1d1f22, roughness: 0.55 });
    for (const y of [-0.75, 0.75]) { const rib = new THREE.Mesh(new THREE.TorusGeometry(1.16, 0.05, 12, 80), dark); rib.rotation.x = Math.PI / 2; rib.position.y = y; grp.add(rib); }
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1.15, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2), dark); dome.scale.y = 0.35; dome.position.y = 0.95; grp.add(dome);
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.18, 48), dark); lid.position.y = 1.35; grp.add(lid);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.06, 64), dark); base.position.y = -0.95; grp.add(base);
  } else {
    // box (fittings, taps, tools): label on all four sides
    const geo = new THREE.BoxGeometry(1.9, 1.5, 1.2);
    const top = new THREE.MeshStandardMaterial({ color: new THREE.Color(color), roughness: 0.5 });
    grp.add(new THREE.Mesh(geo, [label, label, top, top, label, label]));
  }
  return grp;
}

export class Viewer {
  constructor(host) {
    this.host = host;
    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    this.renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    host.appendChild(this.renderer.domElement);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
    this.camera.position.set(0, 0.9, 6.2);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x8890a0, 1.1));
    const d = new THREE.DirectionalLight(0xffffff, 1.6); d.position.set(3, 5, 4); this.scene.add(d);
    const d2 = new THREE.DirectionalLight(0xffe7b0, 0.6); d2.position.set(-4, 2, -3); this.scene.add(d2);
    const sh = new THREE.Mesh(new THREE.CircleGeometry(1.25, 48), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.12 }));
    sh.rotation.x = -Math.PI / 2; sh.position.y = -1.3; this.scene.add(sh);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true; this.controls.enablePan = false;
    this.controls.minDistance = 3.5; this.controls.maxDistance = 9;
    this.controls.autoRotate = true; this.controls.autoRotateSpeed = 3.2;
    this.controls.addEventListener('start', () => { this.controls.autoRotate = false; clearTimeout(this.t); });
    this.controls.addEventListener('end', () => { this.t = setTimeout(() => this.controls.autoRotate = true, 2500); });
    this.model = null; this.drop = 0; this.running = false;
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(host);
    this.resize();
  }
  resize() {
    const w = this.host.clientWidth || 300, h = this.host.clientHeight || 300;
    this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
  }
  async show(p, imgSrc) {
    const img = await loadImg(imgSrc);
    const tex = await makeLabel(p, img);
    if (this.model) { this.scene.remove(this.model); this.model.traverse(o => { o.geometry && o.geometry.dispose(); }); }
    this.model = buildModel(p.shape, tex, p.color || '#14213d');
    if (p.shape === 'pipe') this.model.rotation.y = 0.5;
    this.scene.add(this.model);
    this.drop = 1; this.controls.reset(); this.controls.autoRotate = true;
    this.start();
  }
  spinOnce() { this.burst = 1; }
  start() {
    if (this.running) return; this.running = true;
    const loop = () => {
      if (!this.running) return;
      if (this.model) {
        if (this.drop > 0) { this.drop = Math.max(0, this.drop - 0.04); const e = this.drop * this.drop; this.model.position.y = e * 2.2; this.model.scale.setScalar(1 - e * 0.4); }
        if (this.burst > 0) { this.model.rotation.y += 0.25 * this.burst; this.burst = Math.max(0, this.burst - 0.02); }
        this.model.position.y += Math.sin(performance.now() / 700) * 0.0015;
      }
      this.controls.update(); this.renderer.render(this.scene, this.camera);
      this.raf = requestAnimationFrame(loop);
    };
    loop();
  }
  stop() { this.running = false; cancelAnimationFrame(this.raf); }
}
