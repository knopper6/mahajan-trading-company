# Mahajan Trading Company — Website

Static HTML/CSS/JS website for **Mahajan Trading Company** (*Mahajan Sandpaper*), Ghaziabad, India — supplying daily-use sandpaper, specialized restoration abrasives for licensed firearms, automotive car-paint wet/dry sheets, and the **FlexiCut®** coated abrasives range across India, with priority focus on **Jammu & Kashmir** and **Punjab**.

## Contact & Business Details

- **Brand:** Mahajan Trading Company (Mahajan Sandpaper)
- **Address:** A169, Shalimar Garden Extension II, Ghaziabad, Uttar Pradesh 201005, India
- **Phone / WhatsApp:** [+91 97110 07729](https://wa.me/919711007729)
- **Email:** [bhavika1tb@gmail.com](mailto:bhavika1tb@gmail.com)

## Site Pages

- `index.html` — Homepage, catalog overview, specialty lines, regional dispatch & quick WhatsApp/email inquiry builder
- `catalog.html` — Complete FlexiCut® product forms, flap-wheel matrix & searchable 26-code / 33-row technical spec sheet
- `firearm-care-sandpaper.html` — Licensed firearm stock & metal bluing surface prep grit schedule
- `automotive-paint-sandpaper.html` — Car paint & body-shop refinishing grit guide
- `daily-use-sandpaper.html` — Everyday household, furniture, door & metal sanding guide
- `jammu-kashmir.html` — Regional supply page (Srinagar, Jammu, Anantnag, Baramulla & J&K districts)
- `punjab.html` — Regional supply page (Ludhiana, Amritsar, Jalandhar, Patiala, Bathinda & Punjab hubs)
- `contact.html` — Full contact details, Google Maps link, all-India coverage & quick inquiry builder
- `404.html` — Custom fallback page

## Brand Assets

- `assets/logo-mark.svg` — Octagonal abrasive-wheel monogram emblem
- `assets/logo-mahajan.svg` — Full horizontal SVG logo lockup
- `favicon.svg` — Vector favicon
- `assets/images/*.webp` — Optimized WebP studio photography

## Cloudflare Pages Deployment & Git Sync

1. Open the Cloudflare Dashboard → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**.
2. Authorize the GitHub App for `knopper6` and select repository `knopper6/mahajan-trading-company`.
3. Build settings (pure static site — no build step required):
   - **Production branch:** `main`
   - **Build command:** *(leave blank)*
   - **Build output directory:** *(leave blank / `/`)*
4. `_headers`, `_redirects`, `robots.txt`, `sitemap.xml`, and `site.webmanifest` are configured at the root.

*Reserved project subdomain on Cloudflare:* `mahajan-trading-company.pages.dev`

## Attribution

FlexiCut® product specifications and manufacturing timeline are referenced from the Flexible Abrasives Pvt Ltd. (Chh. Sambhajinagar / Aurangabad, Maharashtra) catalog.
