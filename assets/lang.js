// English / Hindi switch: swaps elements that carry data-hi, remembers the choice.
const KEY = 'mh-lang';
const apply = l => {
  document.documentElement.lang = l === 'hi' ? 'hi' : 'en';
  document.querySelectorAll('[data-hi]').forEach(e => {
    if (!('en' in e.dataset)) e.dataset.en = e.innerHTML;
    e.innerHTML = l === 'hi' ? e.dataset.hi : e.dataset.en;
  });
  document.querySelectorAll('[data-lang]').forEach(b => {
    b.setAttribute('aria-pressed', l === 'hi');
    b.textContent = l === 'hi' ? 'EN' : 'हिंदी';
    b.title = l === 'hi' ? 'Switch to English' : 'हिंदी में देखें';
    b.lang = l === 'hi' ? 'en' : 'hi';
  });
};
let lang = 'en';
try { lang = localStorage.getItem(KEY) || 'en'; } catch (e) {}
if (lang === 'hi') apply(lang);
document.addEventListener('click', e => {
  if (!e.target.closest('[data-lang]')) return;
  lang = lang === 'hi' ? 'en' : 'hi';
  try { localStorage.setItem(KEY, lang); } catch (err) {}
  apply(lang);
});
