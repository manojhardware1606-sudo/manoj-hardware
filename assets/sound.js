// Small synthesized sound effects (no audio files needed)
let ctx = null;
let on = true;
try { on = localStorage.getItem('mh_sound') !== 'off'; } catch (e) {}

function ac() {
  if (!ctx) {
    const C = window.AudioContext || window.webkitAudioContext;
    if (!C) return null;
    ctx = new C();
  }
  if (ctx.state === 'suspended') ctx.resume();
  return ctx;
}

export function soundOn() { return on; }
export function setSound(v) {
  on = v;
  try { localStorage.setItem('mh_sound', v ? 'on' : 'off'); } catch (e) {}
}

function tone(freq, dur, type = 'sine', vol = 0.08, slide = 0) {
  if (!on) return;
  const a = ac(); if (!a) return;
  const t = a.currentTime;
  const o = a.createOscillator(), g = a.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(40, freq + slide), t + dur);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(vol, t + 0.01);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g).connect(a.destination);
  o.start(t); o.stop(t + dur + 0.02);
}

export function click() { tone(880, 0.06, 'triangle', 0.05); }
export function pop() { tone(520, 0.12, 'sine', 0.08, 380); }
export function chime() { tone(660, 0.18, 'sine', 0.06); setTimeout(() => tone(990, 0.25, 'sine', 0.05), 90); }

export function whoosh() {
  if (!on) return;
  const a = ac(); if (!a) return;
  const t = a.currentTime, dur = 0.55;
  const buf = a.createBuffer(1, a.sampleRate * dur, a.sampleRate);
  const d = buf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
  const src = a.createBufferSource(); src.buffer = buf;
  const f = a.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.2;
  f.frequency.setValueAtTime(300, t); f.frequency.exponentialRampToValueAtTime(2400, t + dur * 0.6);
  const g = a.createGain(); g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(0.12, t + 0.12); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  src.connect(f).connect(g).connect(a.destination); src.start(t);
}

export function bindToggle(btn) {
  const paint = () => { btn.textContent = on ? '🔊 Sound' : '🔇 Muted'; btn.setAttribute('aria-pressed', on); };
  paint();
  btn.addEventListener('click', () => { setSound(!on); paint(); if (on) chime(); });
}
