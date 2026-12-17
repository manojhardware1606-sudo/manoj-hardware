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
