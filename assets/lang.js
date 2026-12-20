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

// Light / dark switch (the choice is applied before the page paints by the small script in <head>).
const setTheme = dark => {
  const d = document.documentElement;
  if (dark) d.dataset.theme = 'dark'; else delete d.dataset.theme;
  document.querySelectorAll('[data-theme-toggle]').forEach(b => {
    b.setAttribute('aria-pressed', dark);
    b.title = b.ariaLabel = dark ? 'Light mode' : 'Dark mode';
  });
  const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = dark ? '#081428' : '#FAF7F2';
};
setTheme(document.documentElement.dataset.theme === 'dark');
document.addEventListener('click', e => {
  if (!e.target.closest('[data-theme-toggle]')) return;
  const dark = document.documentElement.dataset.theme !== 'dark';
  document.documentElement.classList.add('theming');
  setTheme(dark);
  try { localStorage.setItem('mh-theme', dark ? 'dark' : 'light'); } catch (err) {}
  setTimeout(() => document.documentElement.classList.remove('theming'), 500);
});
