// Job guides ("Which pipe do I need?", "What's the job?") and WhatsApp enquiry helpers.
// Works without JS too: every panel is plain HTML and visible until this script takes over.
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const WA = '919229435381';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ------------------------------------------------------------------ job guide (1 or 2 questions)
$$('[data-jg]').forEach(g => {
  const tabs = $$('.jg-t', g), panels = $$('.jg-p', g), sc = $$('.jg-s', g);
  const st = { j: null, s: null };
  g.classList.add('live');
  const show = () => {
    tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.j === st.j));
    panels.forEach(p => { p.hidden = p.dataset.j !== st.j; });
    sc.forEach(b => b.setAttribute('aria-pressed', b.dataset.s === st.s));
    const p = panels.find(p => p.dataset.j === st.j);
    if (p) $$('[data-s]', p).forEach(x => { if (!x.classList.contains('jg-s')) x.hidden = !!st.s && !x.dataset.s.split(' ').includes(st.s); });
  };
  tabs.forEach(t => t.addEventListener('click', () => {
    st.j = t.dataset.j; show();
    const p = panels.find(p => p.dataset.j === st.j);
    if (p && innerWidth < 760) p.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
  }));
  sc.forEach(b => b.addEventListener('click', () => { st.s = st.s === b.dataset.s ? null : b.dataset.s; show(); }));
  st.j = (tabs[0] || {}).dataset?.j; show();
});

// "Ask for this" buttons: pre-fill the enquiry form and scroll to it
$$('[data-ask]').forEach(b => b.addEventListener('click', () => {
  const f = $('form[data-enq]'); if (!f) return;
  const sel = $('select[data-l]', f); if (sel) { sel.value = b.dataset.ask; sel.dispatchEvent(new Event('change')); }
  f.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
}));

// ------------------------------------------------------------------ enquiry → WhatsApp
$$('form[data-enq]').forEach(f => {
  const out = $('.enq-pv', f);
  const msg = () => {
    const lines = [];
    $$('[data-l]', f).forEach(el => {
      let v = '';
      if (el.matches('select, input, textarea')) v = el.value.trim();
      else v = $$('.opt[aria-pressed="true"]', el).map(o => o.textContent.trim()).join(', ');
      if (v) lines.push(`${el.dataset.l}: ${v}`);
    });
    return `Hi Manoj Hardware, ${f.dataset.title || 'enquiry'}:\n` + (lines.length ? lines.join('\n') : '(please call me)');
  };
  const upd = () => { if (out) out.textContent = msg(); };
  $$('.chips', f).forEach(c => $$('.opt', c).forEach(o => o.addEventListener('click', () => {
    const on = o.getAttribute('aria-pressed') !== 'true';
    if (!('multi' in c.dataset)) $$('.opt', c).forEach(x => x.setAttribute('aria-pressed', 'false'));
    o.setAttribute('aria-pressed', on); upd();
  })));
  f.addEventListener('input', upd); f.addEventListener('change', upd);
  f.addEventListener('submit', ev => {
    ev.preventDefault();
    open(`https://wa.me/${WA}?text=${encodeURIComponent(msg())}`, '_blank', 'noopener');
  });
  upd();
});
