// Voice quotation: the customer taps the mic and says what they need ("20 CPVC elbow half inch, 2 Shalimar
// Hero 5 in 1 ten litre, one health faucet"). The words become an editable list; the customer checks it and sends
// it to the shop on WhatsApp. Works in English, Hindi and Hinglish (browser speech recognition, no server).
// Typing works everywhere, also where the browser has no speech recognition.
// Later: set window.MH_QUOTE_API to an endpoint that returns {items:[{qty,unit,name,size}]} from the spoken text,
// and the shop's own matching (and the WhatsApp chatbot) can take over. Nothing here shows commercial figures.
const WA = '919229435381';
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
const KEY = 'mh-quote';
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const hi = () => document.documentElement.lang === 'hi';
const T = (en, h) => (hi() ? h : en);

// ------------------------------------------------------------------ numbers and units (English, Hinglish, Hindi)
const NUM = {
  zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12,
  thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, twentyfive: 25,
  thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90, hundred: 100, a: 1, an: 1, single: 1, pair: 2, dozen: 12,
  ek: 1, do: 2, teen: 3, tin: 3, char: 4, chaar: 4, panch: 5, paanch: 5, chhe: 6, che: 6, chah: 6, saat: 7, sat: 7, aath: 8, ath: 8, nau: 9, das: 10, dus: 10,
  gyarah: 11, barah: 12, baara: 12, pandrah: 15, bees: 20, bis: 20, pachis: 25, pachees: 25, tees: 30, chalis: 40, pachas: 50, pachaas: 50, sau: 100,
  aadha: .5, adha: .5, half: .5, dedh: 1.5, dhai: 2.5, sava: 1.25, paune: .75,
  'एक': 1, 'दो': 2, 'तीन': 3, 'चार': 4, 'पांच': 5, 'पाँच': 5, 'छह': 6, 'छः': 6, 'सात': 7, 'आठ': 8, 'नौ': 9, 'दस': 10, 'ग्यारह': 11, 'बारह': 12,
  'पंद्रह': 15, 'बीस': 20, 'पच्चीस': 25, 'तीस': 30, 'चालीस': 40, 'पचास': 50, 'सौ': 100, 'आधा': .5, 'डेढ़': 1.5, 'ढाई': 2.5,
};
const UNIT = [
  [/^(l|ltr|ltrs|litre|litres|liter|liters|लीटर)$/i, 'L'], [/^(kg|kgs|kilo|kilos|kilogram|किलो)$/i, 'kg'], [/^(g|gm|gram|grams|ग्राम)$/i, 'g'],
  [/^(ml|मिली)$/i, 'ml'], [/^(pc|pcs|piece|pieces|nag|नग|पीस)$/i, 'pcs'], [/^(ft|feet|foot|फुट|फीट)$/i, 'ft'],
  [/^(m|meter|meters|metre|metres|मीटर)$/i, 'm'], [/^(box|boxes|dabba|dibba|डब्बा|डिब्बा)$/i, 'box'], [/^(bucket|buckets|balti|बाल्टी)$/i, 'bucket'],
  [/^(packet|packets|pkt|पैकेट)$/i, 'packet'], [/^(bag|bags|bori|बोरी|बैग)$/i, 'bag'], [/^(set|sets|सेट)$/i, 'set'],
  [/^(roll|rolls|रोल)$/i, 'roll'], [/^(coil|coils|कॉइल)$/i, 'coil'], [/^(length|lengths|लेंथ)$/i, 'length'], [/^(dozen|दर्जन)$/i, 'dozen'],
];
const SIZE = /^(inch|inches|"|इंच|mm|एमएम|sut|सूत)$/i;
const FRAC = { 'half': '1/2', 'aadha': '1/2', 'adha': '1/2', 'आधा': '1/2', 'paune': '3/4', 'pauna': '3/4', 'three-quarter': '3/4', 'quarter': '1/4', 'pav': '1/4', 'sava': '1 1/4', 'dedh': '1 1/2', 'डेढ़': '1 1/2' };
const DEV = { 'शालीमार': 'shalimar', 'एशियन': 'asian', 'ब्रिटिश': 'british', 'पेंट': 'paint', 'पेंट्स': 'paints', 'प्राइमर': 'primer', 'पुट्टी': 'putty',
  'एल्बो': 'elbow', 'टी': 'tee', 'पाइप': 'pipe', 'सीपीवीसी': 'cpvc', 'यूपीवीसी': 'upvc', 'एसडब्ल्यूआर': 'swr', 'नल': 'tap', 'टोंटी': 'tap', 'टोटी': 'tap',
  'हीरो': 'hero', 'इमल्शन': 'emulsion', 'इनेमल': 'enamel', 'वॉटरप्रूफ': 'waterproof', 'फेविकोल': 'fevicol', 'एमसील': 'm-seal', 'शावर': 'shower', 'हेल्थ': 'health',
  'फॉसेट': 'faucet', 'कपलर': 'coupler', 'सॉकेट': 'socket', 'वाल्व': 'valve', 'बॉल': 'ball', 'रिड्यूसर': 'reducer', 'सोल्वेंट': 'solvent', 'ब्रश': 'brush', 'रोलर': 'roller' };

const words = s => s.replace(/[,.;!?]/g, ' ').split(/\s+/).filter(Boolean);
const numOf = w => { const k = w.toLowerCase(); if (/^\d+(\.\d+)?$/.test(k)) return +k; if (/^\d+\/\d+$/.test(k)) return k; return NUM[k] ?? NUM[w]; };
const unitOf = w => (UNIT.find(([r]) => r.test(w)) || [])[1];

export function parse(text) {
  // split one spoken sentence into separate items
  const parts = text.replace(/\b(and then|and|then|aur|phir|also|comma|next)\b|और|फिर|तथा|,|;|\n/gi, '|').split('|').map(s => s.trim()).filter(Boolean);
  const out = [];
  for (const p of parts) {
    const w = words(p);
    let qty = null, unit = '', size = '';
    const rest = [];
    for (let i = 0; i < w.length; i++) {
      const a = w[i], n = numOf(a), next = w[i + 1] || '';
      // sizes: "half inch", "1 inch", "3/4 inch", "20 mm"
      if ((n !== undefined || FRAC[a.toLowerCase()]) && SIZE.test(next)) { size = (FRAC[a.toLowerCase()] || n) + (/mm|एमएम/i.test(next) ? ' mm' : '"'); i++; continue; }
      if (/^\d+(mm)$/i.test(a)) { size = a.replace(/mm/i, ' mm'); continue; }
      if (n !== undefined && qty === null && typeof n === 'number' && !(a.toLowerCase() === 'a' && !unitOf(next) && rest.length)) {
        if (/^(in|1)$/i.test(a) && rest.length && /\d|five|seven|5|7/i.test(rest[rest.length - 1])) { rest.push(a); continue; }   // "5 in 1"
        qty = n; const u = unitOf(next); if (u) { unit = u; i++; } continue;
      }
      if (n !== undefined && qty !== null && unitOf(next)) { rest.push(a + ' ' + unitOf(next)); i++; continue; }   // pack size: "10 litre"
      const u = unitOf(a); if (u && !unit) { unit = u; continue; }
      rest.push(DEV[a] || a);
    }
    const name = rest.join(' ').replace(/\s+/g, ' ').trim();
    if (!name && !size) continue;
    out.push({ qty: qty ?? 1, unit: unit || 'pcs', size, name: name || 'item' });
  }
  return out;
}

// ------------------------------------------------------------------ product matching (site index)
let IDX = null;
const loadIdx = () => IDX ||= fetch('/data/index.json').then(r => r.json()).catch(() => []);
const norm = s => s.toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const STOP = new Set(['the', 'of', 'for', 'with', 'wala', 'wali', 'chahiye', 'dena', 'de', 'do', 'mujhe', 'please', 'need', 'want', 'i', 'and', 'ka', 'ki', 'ke', 'paint', 'item']);
async function match(name) {
  const list = await loadIdx(); const q = norm(name).split(' ').filter(t => t.length > 1 && !STOP.has(t));
  if (!q.length) return null;
  let best = null, bs = 0;
  for (const x of list) {
    const n = norm(x.name + ' ' + x.brand), toks = n.split(' ');
    let s = 0; for (const t of q) if (toks.includes(t)) s += 2; else if (t.length > 3 && n.includes(t)) s += 1;
    s = s / (q.length + 1) + (x.brand === 'Shalimar Paints' ? .01 : 0);
    if (s > bs) { bs = s; best = x; }
  }
  return bs >= .9 ? best : null;
}

// ------------------------------------------------------------------ UI
const MIC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 15a3.5 3.5 0 0 0 3.5-3.5v-6a3.5 3.5 0 1 0-7 0v6A3.5 3.5 0 0 0 12 15z"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/></svg>';
let items = []; try { items = JSON.parse(sessionStorage.getItem(KEY) || '[]'); } catch (e) { items = []; }
const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify(items)); } catch (e) { } };

const fab = document.createElement('button');
fab.type = 'button'; fab.className = 'qfab'; fab.setAttribute('data-quote', '');
fab.setAttribute('aria-label', 'Speak your list for a quotation');
fab.innerHTML = MIC + '<span>Speak your list</span>';
document.body.append(fab);

const dlg = document.createElement('div');
dlg.className = 'qdlg'; dlg.setAttribute('aria-hidden', 'true');
dlg.innerHTML = `<div class="qscrim" data-qclose></div><div class="qpanel" role="dialog" aria-modal="true" aria-labelledby="qh">
<button class="qx" type="button" data-qclose aria-label="Close">×</button>
<span class="eyebrow">Voice quotation</span><h2 id="qh">Say what you need</h2>
<p class="qlede">Tap the mic and speak – in Hindi, English or both. For example: <em>“20 CPVC elbow half inch, 2 bucket Shalimar Hero 5 in 1, one health faucet.”</em> Check the list, then send it to us on WhatsApp for a quotation.</p>
<div class="qmicrow"><button class="qmic" type="button" aria-pressed="false">${MIC}<i></i><i></i></button>
<div class="qlang" role="group" aria-label="Language"><button type="button" data-slang="en-IN" aria-pressed="true">English / Hinglish</button><button type="button" data-slang="hi-IN" aria-pressed="false">हिंदी</button></div></div>
<p class="qlive" aria-live="polite"></p>
<form class="qadd"><input name="t" placeholder="Or type an item, e.g. 10 kg Dr Fixit LW+" autocomplete="off"><button class="btn" type="submit">Add</button></form>
<ol class="qlist" aria-live="polite"></ol>
<div class="qwho"><input name="nm" placeholder="Your name" autocomplete="name"><input name="ar" placeholder="Area / site (optional)"></div>
<div class="qacts"><a class="btn solid qsend" target="_blank" rel="noopener">Send for quotation on WhatsApp</a><button class="btn qclr" type="button">Clear list</button></div>
<p class="qnote">We reply on WhatsApp with availability and our best quotation. Nothing is ordered until you confirm.</p></div>`;
document.body.append(dlg);

const list = $('.qlist', dlg), live = $('.qlive', dlg), mic = $('.qmic', dlg), send = $('.qsend', dlg);
let lang = 'en-IN', rec = null, listening = false, lastFocus = null;

const msg = () => {
  const nm = $('[name=nm]', dlg).value.trim(), ar = $('[name=ar]', dlg).value.trim();
  const lines = items.map((x, i) => `${i + 1}. ${x.name}${x.size ? ' – ' + x.size : ''} – ${x.qty} ${x.unit}${x.match ? ` [suggested: ${x.match.name}, ${x.match.brand}]` : ''}`);
  return `Hi Manoj Hardware, please send me a quotation for:\n${lines.join('\n')}` + (nm ? `\n\nName: ${nm}` : '') + (ar ? `\nArea/site: ${ar}` : '');
};
const draw = () => {
  list.innerHTML = items.length ? items.map((x, i) => `<li style="--d:${i * 40}ms"><div class="qq"><button type="button" data-q="-" data-i="${i}" aria-label="Less">−</button><input inputmode="decimal" value="${esc(x.qty)}" data-qty="${i}" aria-label="Quantity"><button type="button" data-q="+" data-i="${i}" aria-label="More">+</button></div>
<select data-unit="${i}" aria-label="Unit">${['pcs', 'L', 'kg', 'g', 'ml', 'ft', 'm', 'box', 'bucket', 'packet', 'bag', 'set', 'roll', 'coil', 'length', 'dozen'].map(u => `<option${u === x.unit ? ' selected' : ''}>${u}</option>`).join('')}</select>
<div class="qn"><input value="${esc(x.name)}" data-name="${i}" aria-label="Item">${x.size ? `<small>Size ${esc(x.size)}</small>` : ''}${x.match ? `<small class="qm">${x.match.image ? `<img src="${esc(x.match.image)}" alt="">` : ''}Looks like: <b>${esc(x.match.name)}</b> · ${esc(x.match.brand)} <button type="button" data-unmatch="${i}" aria-label="Not this product">×</button></small>` : ''}</div>
<button type="button" class="qdel" data-del="${i}" aria-label="Remove">×</button></li>`).join('') : `<li class="qempty">${T('Your list is empty. Tap the mic and start speaking.', 'आपकी सूची खाली है। माइक दबाकर बोलिए।')}</li>`;
  send.href = `https://wa.me/${WA}?text=${encodeURIComponent(msg())}`;
  send.classList.toggle('off', !items.length);
  fab.dataset.n = items.length || '';
  save();
};
const addText = async t => {
  let got = null;
  if (window.MH_QUOTE_API) { try { got = (await (await fetch(window.MH_QUOTE_API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: t }) })).json()).items; } catch (e) { got = null; } }
  const xs = got || parse(t);
  for (const x of xs) { const m = await match(x.name); if (m) x.match = { name: m.name, brand: m.brand, image: m.image, id: m.id }; items.push(x); }
  draw();
};

list.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.q) { const x = items[+b.dataset.i]; x.qty = Math.max(0, (+x.qty || 0) + (b.dataset.q === '+' ? 1 : -1)); if (!x.qty) items.splice(+b.dataset.i, 1); draw(); }
  if (b.dataset.del !== undefined) { items.splice(+b.dataset.del, 1); draw(); }
  if (b.dataset.unmatch !== undefined) { delete items[+b.dataset.unmatch].match; draw(); }
});
list.addEventListener('change', e => {
  const t = e.target;
  if (t.dataset.qty !== undefined) items[+t.dataset.qty].qty = +t.value || 1;
  if (t.dataset.unit !== undefined) items[+t.dataset.unit].unit = t.value;
  if (t.dataset.name !== undefined) { items[+t.dataset.name].name = t.value; delete items[+t.dataset.name].match; }
  draw();
});
dlg.addEventListener('input', e => { if (e.target.name === 'nm' || e.target.name === 'ar') send.href = `https://wa.me/${WA}?text=${encodeURIComponent(msg())}`; });
$('.qadd', dlg).addEventListener('submit', e => { e.preventDefault(); const i = e.target.t; if (i.value.trim()) { addText(i.value.trim()); i.value = ''; } });
$('.qclr', dlg).addEventListener('click', () => { items = []; draw(); });
send.addEventListener('click', e => { if (!items.length) { e.preventDefault(); live.textContent = T('Add at least one item first.', 'पहले कम से कम एक सामान जोड़िए।'); } else window.mhTrack?.('quote_whatsapp', { n: items.length }); });
dlg.querySelectorAll('[data-slang]').forEach(b => b.addEventListener('click', () => {
  lang = b.dataset.slang; dlg.querySelectorAll('[data-slang]').forEach(x => x.setAttribute('aria-pressed', x === b));
  if (listening) { rec.stop(); }
}));

const stopRec = () => { listening = false; mic.setAttribute('aria-pressed', 'false'); dlg.classList.remove('rec'); };
mic.addEventListener('click', () => {
  if (!SR) { live.textContent = T('Voice is not supported in this browser – please type your items below (Chrome on Android works best).', 'इस ब्राउज़र में आवाज़ नहीं चलती – नीचे टाइप कीजिए (Android पर Chrome सबसे अच्छा है)।'); $('.qadd input', dlg).focus(); return; }
  if (listening) { rec.stop(); return; }
  rec = new SR(); rec.lang = lang; rec.interimResults = true; rec.continuous = true; rec.maxAlternatives = 1;
  let finalText = '';
  rec.onresult = ev => {
    let interim = '';
    for (let i = ev.resultIndex; i < ev.results.length; i++) {
      const r = ev.results[i];
      if (r.isFinal) { finalText += ' ' + r[0].transcript; addText(r[0].transcript); } else interim += r[0].transcript;
    }
    live.innerHTML = `<b>${esc(T('Heard:', 'सुना:'))}</b> ${esc((finalText + ' ' + interim).trim())}`;
  };
  rec.onerror = ev => { live.textContent = ev.error === 'not-allowed' ? T('Please allow the microphone, then tap the mic again.', 'कृपया माइक की अनुमति दीजिए, फिर दोबारा दबाइए।') : T('Could not hear clearly – please try again or type below.', 'साफ़ सुनाई नहीं दिया – दोबारा बोलिए या नीचे टाइप कीजिए।'); };
  rec.onend = stopRec;
  rec.start(); listening = true; mic.setAttribute('aria-pressed', 'true'); dlg.classList.add('rec');
  live.textContent = T('Listening… speak your items one after another.', 'सुन रहे हैं… एक-एक करके सामान बोलिए।');
});

const open = () => { lastFocus = document.activeElement; dlg.setAttribute('aria-hidden', 'false'); document.documentElement.classList.add('qopen'); draw(); setTimeout(() => mic.focus(), 50); window.mhTrack?.('quote_open'); };
const close = () => { if (listening) rec.stop(); dlg.setAttribute('aria-hidden', 'true'); document.documentElement.classList.remove('qopen'); lastFocus?.focus?.(); };
document.addEventListener('click', e => { if (e.target.closest('[data-quote]')) { e.preventDefault(); open(); } if (e.target.closest('[data-qclose]')) close(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && dlg.getAttribute('aria-hidden') === 'false') close(); });
if (location.hash === '#quote') open();
draw();
