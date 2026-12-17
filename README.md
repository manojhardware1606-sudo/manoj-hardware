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

## Curated showcase (black & gold, Dec 2026)

The live site now shows a **small curated selection** (one flagship per category) instead of the full catalogue.

- `tools/curate.py` – picks the products shown on the site from the full catalogue and writes `data/products.json`
  (paint picks, shade palettes, marketing copy and display names are at the top of the file).
  When the owner sends the list of selected products, edit `PAINT_PICKS` / `SAN_KEEP` / `HW_KEEP` (or replace them with that list).
- `tools/build_pages.py` – generates the home page, collections, product pages, `404.html`, sitemap and robots from `data/products.json`.
- Full catalogue (2,909 products) is kept, not deployed: `data/sources/full_catalogue.json`, `data/sources/full_catalog_compact.json`,
  and unused photos in `data/sources/img_archive/` (`tools/build_showcase.py` now writes there).
- Design: `assets/lux.css` (black & gold, Cinzel / Cormorant Garamond / Jost). The 3D viewer was removed.
- Shade palettes on paint products are indicative (generic colour names), not brand shade codes.
- Google Sheet: only the "Show" column is used now (Show = No hides a product); new rows are not added automatically.

Update: `python3 tools/curate.py && python3 tools/build_pages.py`

## The Shalimar Collection (`/shalimar/`)

An interactive page built from Shalimar Paints' Deco Handbook 2026 (keep a copy at `data/sources/Shalimar_Deco_Handbook_2026.pdf`; PDFs there are not committed or deployed).

- `python3 tools/shalimar.py` reads the handbook data typed into the script (51 products: features, warranty, coverage, packs, shade counts),
  cuts each pack photo out of the PDF into `img/shalimar/<id>.webp` and writes `data/shalimar.json`.
- `python3 tools/build_pages.py` then builds `shalimar/index.html` (plus the Shalimar banner on the home and Paints pages).
- Page script: `assets/shalimar.js` (paint finder, warranty chart, paint calculator, compare up to 3, product pop-up with `#p=<id>` links). Styles: `assets/shalimar.css`.
- Left out on purpose: prices, painter loyalty points/tokens/coupons, the painter programme and phone numbers from the handbook.
- To change a product, edit its entry in `tools/shalimar.py` and run both scripts again.
