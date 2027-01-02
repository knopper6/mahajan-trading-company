# Mahajan Traders (Est. 1981) - Website

Static HTML/CSS/JS website for **Mahajan Traders** (*Mahajan Sandpaper*), founded by **Late Shri Sharad Mahajan** in **1981** and currently operated by his daughter and proprietor, **Bhavika Mahajan**.

Supplying all types of sandpaper-daily-use sheets, emery cloth, waterproof wet/dry silicon carbide paper, Velcro DA discs, belts, flap wheels, sponges, non-woven pads, and steel wool-for licensed firearm care, automotive car paint, woodworking, and industrial use across India, with priority focus on **Jammu & Kashmir** and **Punjab**.

## Public Business Details

- **Trade Name:** Mahajan Traders (Proprietorship)
- **Founded:** 1981 by Late Shri Sharad Mahajan
- **Proprietor:** Bhavika Mahajan
- **GSTIN:** `09BFTPM6803E1Z4` (Regular; current registration effective 08/06/2019)
- **Udyam Registration (MSME):** `UDYAM-UP-29-0098347` (Micro - NIC 47522, Hardware, Paints & DIY Materials)
- **Address:** FF-1, A-169, Charms Apartment, Block A, Pannu Chowk, Shalimar Garden Extension II, Sahibabad, Ghaziabad, Uttar Pradesh 201005, India
- **Phone / WhatsApp:** [+91 97110 07729](https://wa.me/919711007729)
- **Email:** [bhavika1tb@gmail.com](mailto:bhavika1tb@gmail.com)

*(Note: Sensitive financial/personal document fields such as bank account details, IFSC, standalone PAN, turnover, and ID photos are intentionally excluded from this public repository.)*

- **Logo & favicon assets:** `assets/logo-mahajan-traders.webp` / `.png` (light header), `assets/logo-mahajan-traders-footer.webp` (dark footer knockout), `favicon.png`, and `assets/favicon-192.png`

## Site and build

Cloudflare Pages can continue serving the committed root without a build command. The Python generator runs at authoring time. Pages are plain HTML, CSS and native JS modules. Do not edit generated HTML directly.

- Edit business.json for contact information and products.json for the 14 groups and 30 format/application records. The original 24 application rows remain. Five additional records express ranges already published in group descriptions. P36 sandpaper sheets use a seller-confirmed exact grade. Sheet dimensions, backing, grain and wet or dry compatibility require confirmation. Limits are inclusive. Use grades for an explicit list when verified. Neither field represents stock.
- Edit content/*.inc for specialist guides, region pages and technical charts. Edit build.py for templates, navigation, structured data and metadata, catalogue.py for the PDF and app.mjs, search.mjs and styles.css for browser behaviour.
- The root keeps clean URLs, old catalogue fragments and all redirects from _redirects. The custom 404 relies on Cloudflare Pages' 404.html handling. In a fresh checkout use Python 3.12 and Node 24.

```sh
python -m pip install -r requirements.txt
python build.py --sync-root
node search.test.mjs
python serve.py dist
```

Open http://127.0.0.1:8091/. For a deployment with environment-specific settings, use only `python build.py` and publish dist after installing requirements. This avoids committing environment-specific IDs. Use a clean workspace to avoid stale routes. The generated PDF is reproducible with identical libraries.

For QA in a second terminal with Chromium at /usr/bin/chromium, run

```sh
python -m pip install playwright lxml ruff
npm install --no-save --no-package-lock axe-core@4.14.1 typescript@5
python qa.py
ruff check --select E4,E7,E9,F,I *.py
npx tsc --allowJs --checkJs --noEmit --target es2022 --module nodenext app.mjs search.mjs analytics.d.ts
```

## Deployment and rollback

1. Check the draft PR and its preview. Verify product information, local coverage, contact links, GST and Udyam details. Existing images illustrate families. Confirm ranges, sizes and stock with the supplier. Never treat a search hit as a promise of supply.
2. Keep production on main. Record the current deployment ID. After approval merge the reviewed PR into main using normal GitHub controls. Cloudflare Pages can deploy the root as before. For build-time configuration test the dist workflow in preview before switching production. Preserve _headers and _redirects in either workflow.
3. In Cloudflare verify the custom domain, TLS and Always Use HTTPS. Configure a permanent host redirect for www and the production pages.dev host to https://mahajansandpaper.com with the original path and query. Exclude preview hosts. Check /products, /catalog#spec-sheet, direct product refresh, the PDF, contact drafts, sitemap and a nonexistent route with HTTP 404. Purge stale HTML and script caches.
4. For rollback select the recorded successful production deployment in Cloudflare Pages and roll back. Restore previous build settings if changed. Revert the merge through a new reviewed PR and verify the same URLs. Do not rewrite history.

## Search Console and analytics

1. In Google Search Console add the Domain property mahajansandpaper.com. Copy Google's TXT value to the root DNS record, verify it and retain the record. Alternatively use the HTTPS URL-prefix property and set GSC_TOKEN to the HTML verification content value before the dist build. Verify after release.
2. Submit https://mahajansandpaper.com/sitemap.xml. Inspect the home, catalogue, regional and product pages. Check selected canonical, indexing and rich results. Compare clicks and impressions by query and page. No offers, ratings or review markup is supplied. Product enhancements may be ineligible. FAQ content is visible without restricted FAQ rich-result markup.
3. GA4 is off by default. Review consent requirements and implement consent controls where required before activation. Disable automatic enhanced form, site-search, outbound and download tracking to avoid URL data and duplicate counts. Set GA4_ID to a public G- measurement ID in the dist build environment. Keep credentials out of the repository. Verify events in DebugView using synthetic enquiries.
4. whatsapp_click, phone_click, email_click, quote_request, product_view, catalogue_download, product_search, zero_search_results and filter_usage measure intent. Drafts are handed to external apps. The site does not store enquiries or confirm sending. Never enter personal details in shareable catalogue searches. For confirmed leads, plan an authenticated CRM integration with a server-side endpoint, validation, abuse controls, consent, retention limits and access controls.
