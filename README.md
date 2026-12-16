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
- `products/` — Products page: search 2,300+ products, 3D spinning view, MRP by pack, "Tell us your problem" helper
- `colour/` — Colour visualizer (sample rooms + your own photo)
- `assets/` — shared CSS and scripts (3D viewer, sounds, problem matcher)
- `vendor/` — three.js 3D library
- `data/products.json` — backup copy of the product list
- `img/` — product photos

The Products page reads the Google Sheet "Manoj Hardware Website Catalogue" (tab "Website") when it is shared as "Anyone with the link: Viewer"; otherwise it uses `data/products.json`.

Plain static site, no build step. Published with GitHub Pages (Settings → Pages → Deploy from branch `main`, folder `/ (root)`).
