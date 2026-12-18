// "My enquiry list": customers collect products from any page and send them all in one WhatsApp message.
const KEY = 'mh-list', WA = '919229435381';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } };
const save = l => { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} };
let list = load();
if (!document.querySelector('link[href="/assets/list.css"]')) { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/assets/list.css'; document.head.appendChild(l); }

const pill = document.createElement('button');
pill.type = 'button'; pill.className = 'mlpill'; pill.setAttribute('aria-haspopup', 'dialog');
const box = document.createElement('div');
box.className = 'mlbox'; box.hidden = true;
box.innerHTML = `<div class="ml-scrim" data-mlclose></div><div class="ml-panel" role="dialog" aria-modal="true" aria-label="My enquiry list">
<div class="ml-h"><div><b>My enquiry list</b><small>Send everything to the shop in one WhatsApp message – we reply with sizes and availability.</small></div><button type="button" class="ml-x" data-mlclose aria-label="Close">×</button></div>
<ul class="ml-items"></ul>
<label class="ml-note">Anything to add? (quantity, size, colour)<textarea id="mlnote" rows="2" placeholder="e.g. 2 pieces of each, 15 mm"></textarea></label>
<div class="ml-f"><a class="ml-send" target="_blank" rel="noopener">Send list on WhatsApp</a><button type="button" class="ml-clear">Clear list</button></div></div>`;
document.body.append(pill, box);

function msg() {
  const note = box.querySelector('#mlnote').value.trim();
  return 'Hi Manoj Hardware, please share details for these items:\n' + list.map((x, i) => `${i + 1}. ${x.name}\n   Photo: https://manoj-hardware.vercel.app/p/${x.id}/`).join('\n') + (note ? `\nNote: ${note}` : '');
}
function paint() {
  pill.hidden = !list.length;
  pill.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6h15l-1.5 9h-12zM6 6 5 3H2M9 20a1 1 0 1 0 0-.01M18 20a1 1 0 1 0 0-.01" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span>My list</span><b>${list.length}</b>`;
  pill.setAttribute('aria-label', `My enquiry list, ${list.length} item${list.length === 1 ? '' : 's'}`);
  box.querySelector('.ml-items').innerHTML = list.length ? list.map(x => `<li><img src="${esc(x.img)}" alt="" width="52" height="52"><a href="${esc(x.url)}">${esc(x.name)}</a><button type="button" data-mlrm="${esc(x.id)}" aria-label="Remove ${esc(x.name)}">Remove</button></li>`).join('') : '<li class="ml-empty">Your list is empty. Tap “Add to my list” on any product.</li>';
  box.querySelector('.ml-send').href = `https://wa.me/${WA}?text=${encodeURIComponent(msg())}`;
  document.querySelectorAll('[data-addlist]').forEach(b => { const on = list.some(x => x.id === b.dataset.addlist); b.setAttribute('aria-pressed', on); b.textContent = on ? '✓ In my list' : '+ Add to my list'; });
}
let last = null;
function open() { last = document.activeElement; box.hidden = false; paint(); box.querySelector('.ml-x').focus(); }
function close() { if (box.hidden) return; box.hidden = true; last?.focus?.(); }

pill.addEventListener('click', open);
box.addEventListener('input', paint);
box.addEventListener('click', ev => {
  if (ev.target.closest('[data-mlclose]')) return close();
  const rm = ev.target.closest('[data-mlrm]'); if (rm) { list = list.filter(x => x.id !== rm.dataset.mlrm); save(list); paint(); return; }
  if (ev.target.closest('.ml-clear')) { list = []; save(list); paint(); return; }
  if (ev.target.closest('.ml-items a')) close();
});
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') close(); });
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-addlist]'); if (!b) return;
  const id = b.dataset.addlist;
  if (list.some(x => x.id === id)) list = list.filter(x => x.id !== id);
  else { list.push({ id, name: b.dataset.name, img: b.dataset.img, url: b.dataset.url }); pill.classList.remove('bump'); void pill.offsetWidth; pill.classList.add('bump'); }
  save(list); paint();
});
// buttons inside pop-ups are created later: refresh their state when they appear
new MutationObserver(() => { if (document.querySelector('[data-addlist]:not([data-mlseen])')) { document.querySelectorAll('[data-addlist]').forEach(b => b.dataset.mlseen = 1); paint(); } })
  .observe(document.body, { childList: true, subtree: true });
window.addEventListener('storage', e => { if (e.key === KEY) { list = load(); paint(); } });
paint();
