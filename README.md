# Manoj Hardware — Website

Official website for **Manoj Hardware**, Ujjain — *Your trusted hardware partner*.

Paints, pipes & fittings, sanitary ware, adhesives & waterproofing, tools and electrical.

- **Address:** 01, Desai Nagar, Near Shreeji Hospital, Opp. Bima Hospital, Ujjain
- **Phone / WhatsApp:** +91 92294 35381
- **Instagram:** [@manojhardware1997](https://www.instagram.com/manojhardware1997/)

## Files

- `index.html` — the whole website (HTML, CSS and JavaScript in one file)
- `mark.jpg` — MHW monogram logo
- `shop.jpg` — hero image
- `g-*.jpg` — photo gallery images
- `products/` — product showcase (marketing only, no prices):
  - `products/index.html` — hub: 3 category cards, instant search, "Brands we deal in" strip, "Tell us your problem" helper
  - `products/hardware|sanitary|paints/` — category pages with sticky sub-category tabs (each tab also has its own page, e.g. `products/paints/interior/`)
  - `products/<id>/` — one page per product (shareable link; also shown as a pop-up / bottom sheet)
- `colour/` — Colour visualizer (sample rooms + your own photo)
- `assets/` — shared CSS and scripts (`showcase.js/.css`, 3D viewer, sounds, problem matcher, `icons.svg`)
- `vendor/` — three.js 3D library
- `data/products.json` — full product list (id, name, brand, category, subcategory, sizes/variants, image, descriptions, applications, how to use, features, tags)
- `data/catalog.json` — compact copy the website loads
- `data/report.json` — counts per category/tab and the "needs review" list
- `data/sources/` — inputs for the build (earlier product list without prices; items read from the brand catalogues)
- `img/` — product photos (WebP)
- `tools/` — build scripts (not deployed)

## Updating products

```
python3 tools/build_showcase.py   # rebuilds data/products.json, catalog.json, report.json
python3 tools/build_pages.py      # rebuilds products/ pages, sitemap.xml, robots.txt
```

Both scripts stop with an error if any page or data file would contain price wording.

The showcase also reads a few columns of the Google Sheet "Manoj Hardware Website Catalogue" (tab "Website": ID, Show on Website, name, brand, category, sub-category, best for, problems, pack sizes, image) when it is shared as "Anyone with the link: Viewer": rows marked "No" are hidden and new rows are added. Pricing columns are never requested.

Plain static site, no build step on the server. Deployed on Vercel from branch `main`.

## How the site is built (Oxford blue & gold, Dec 2026)

Every product page uses one engine: `assets/brand.js` + `assets/brand.css` (product pop-up with photo gallery, paint finder,
warranty chart, paint calculator, compare, `#p=<id>` links, Google Sheet "Show = No" switch). Design variables: `assets/lux.css`.

| Section | URL | Data script | Data file | Photos |
|---|---|---|---|---|
| Paints landing (finder across all three houses, calculator) | `/products/paints/` | – | – | – |
| Asian Paints (21 products, from the shop's Asian Paints guide) | `/products/paints/asian-paints/` | `tools/paints.py` | `data/paints_asian.json` | `img/paints/asian-paints/` |
| British Paints (53 products, from britishpaints.in) | `/products/paints/british-paints/` | `tools/paints.py` | `data/paints_british.json` | `img/paints/british-paints/` |
| Shalimar (51 products, Deco Handbook 2026) | `/products/paints/shalimar/` | `tools/shalimar.py` | `data/shalimar.json` | `img/shalimar/` |
| Bath & Plumbing: Arygold (selected pages only), Aexolla, Florex (pictures only) | `/products/sanitary/` | `tools/sanitary.py` | `data/sanitary.json` | `img/bath/` |
| Hardware: Builder 2026 + everyday hardware | `/products/hardware/` | `tools/hardware.py` | `data/hardware.json` | `img/hw/` |
| Pidilite: Fevicol, Fevikwik, Araldite, M-Seal, Dr. Fixit, Roff, craft (from pidilite.com) | `/products/pidilite/` | `tools/pidilite.py` | `data/pidilite.json` | `img/pidilite/` |

Rebuild everything: `python3 tools/paints.py && python3 tools/sanitary.py && python3 tools/hardware.py && python3 tools/pidilite.py && python3 tools/build_pages.py`
(the data scripts need the source PDFs / photos in `data/sources/`, which are not committed because the repo is public;
`tools/build_pages.py` alone only needs the committed JSON files).

- `tools/build_pages.py` writes the home page, collections hub, all product pages, `data/index.json` (used by the "tell us your problem" helper),
  redirects for old URLs (`/shalimar/`, the old `/products/<id>/` pages and old tab URLs), `404.html`, sitemap and robots.
- The build stops if a price word appears in any page; the data scripts check their JSON too.
- **Search** (`assets/search.js` + `assets/search.css`, on every page; press `/` or tap Search): instant results from `data/index.json`,
  understands Hindi words typed in English (nal, tonti, chhat, gond, kabja…) and small typos, and shows the shop's advice card
  when the words describe a problem (from `assets/matcher.js`).
- **My enquiry list** (`assets/list.js` + `assets/list.css`, on every page): "+ Add to my list" in each product pop-up;
  the floating list button sends all chosen items (plus a note) to the shop in one WhatsApp message. Saved in the browser only.
- **Studio photos** (`tools/imgkit/`): bath, everyday-hardware and Pidilite photos are AI-upscaled with Real-ESRGAN
  (run on onnxruntime, no GPU), cut out from the catalogue page and placed on one soft studio backdrop with a natural shadow.
  One-time setup: `pip install onnxruntime onnx scipy`, download `RealESRGAN_x4plus.pth` and `realesr-general-x4v3.pth`
  from the Real-ESRGAN GitHub releases, then `python3 tools/imgkit/sr.py <pth> data/sources/models/rrdb.onnx`
  (and `srvgg.onnx` for the general model). Upscaled copies are cached in `data/sources/upscaled/` (not committed).
- Type: Cinzel (titles), Cormorant Garamond (display lines), Manrope (body text, 18 px base).
- Left out on purpose: prices, MRP, rates, painter loyalty points/tokens/coupons, painter programmes, supplier contact details.
- Google Sheet: product IDs are now the `data-id` values on the new pages (for example `royale-glitz`, `aex-ellen-range`, `b-flap-disc`); Show = No hides that card.
- `data/products.json` (the round-2 list) is kept only to build redirects for its old URLs.

## Design system (Stage 1, Dec 2026)
- One light design for every page, built by `tools/build_pages.py` (Colour Studio included, from `tools/colour_app.html`).
- Colours are CSS variables in `assets/lux.css`: ivory page `#FAF7F2`, white cards, navy ink `#0B1F3A`, gold `#8A6420` for text and `#B8893B` for buttons. Heroes, feature bands and the footer use the dark navy scope (`.dk`, `.hero`, `.phero`, `.ftr`…). All pairs pass WCAG AA.
- Fonts: Cinzel and Cormorant Garamond for headings, Manrope for text, with Noto Serif Devanagari and Mukta for Hindi (use `lang="hi"` or class `hi`).
- Logo: the shop's MHW monogram, `img/logo.webp` (light backgrounds) and `img/logo-dk.webp` (dark).
- Scroll animations only hide content once JavaScript runs, and show everything after 2.5 s if scripts are slow.

## Stages 3–4 (Dec 2026)

- Menu by customer need: Paints · Bath & Sanitary · Pipes & Plumbing · Fix & Waterproof · Tools & Hardware · Colour Studio · Ideas & Guides · Visit Us.
- `tools/pipes.py` builds `data/pipes.json` and `img/pipes/` (Astral + Finolex). Page: `/products/pipes/` with the pipe guide and the WhatsApp enquiry helper (`assets/guide.js`).
- `/products/fix-waterproof/` replaces `/products/pidilite/` (redirect keeps `#p=` deep links): job finder (job + size), compare, coverage calculator.
- `/ideas/` (guides) and `/visit/` (hours 9 AM–9 PM daily, open-now badge, map, services).
- English/Hindi switch: `tools/hindi.py` holds the Hindi text; `write()` adds `data-hi` attributes and `assets/lang.js` swaps them (choice saved in localStorage `mh-lang`).
- On phones, long product shelves show 4 cards and a "Show all" button.
- Still to come from the shop: real shop photos (`img/shop/<key>.webp`, see SHOT-LIST.md), MR. SEALER and K2 product details.
