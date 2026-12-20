// Visitor tracking: Vercel Web Analytics (page visits) and, once a Google Analytics ID is set,
// GA4 events for the taps that matter to the shop: WhatsApp, call, directions, review, enquiry list, search.
// The GA4 ID comes in on the script URL (?ga=G-XXXX), set once as GA4 in tools/build_pages.py.
const ga = new URL(import.meta.url).searchParams.get('ga') || '';
window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
const add = (src, attrs = {}) => { const s = document.createElement('script'); s.defer = true; s.src = src; Object.assign(s.dataset, attrs); document.head.appendChild(s); };
add('/_vercel/insights/script.js');
if (ga) {
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date()); gtag('config', ga);
  add(`https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(ga)}`);
}
const send = (name, data) => {
  try { window.va('event', { name, data }); } catch (e) {}
  if (ga && window.gtag) gtag('event', name, data);
};
const product = () => (location.hash.match(/#p=([\w-]+)/) || [])[1] || '';

document.addEventListener('click', ev => {
  const a = ev.target.closest('a[href]'); if (!a) return;
  const h = a.getAttribute('href'), page = location.pathname;
  if (h.startsWith('https://wa.me/')) send(a.classList.contains('ml-send') ? 'enquiry_list_whatsapp' : 'whatsapp_click', { page, product: product() });
  else if (h.startsWith('tel:')) send('call_click', { page });
  else if (a.dataset.review !== undefined) send('review_click', { page, kind: a.dataset.review });
  else if (/share\.google|google\.com\/maps|maps\.app/.test(h)) send('directions_click', { page });
}, { capture: true });
document.addEventListener('submit', ev => {
  const q = ev.target.closest('[data-searchform]')?.querySelector('input[name=q]')?.value.trim();
  if (q) send('search', { search_term: q.slice(0, 80) });
}, { capture: true });
window.mhTrack = send;
