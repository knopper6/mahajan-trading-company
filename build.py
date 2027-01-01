import json
import os
import re
import shutil
import sys
from html import escape as e
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from catalogue import pdf

out = Path("dist")
out.mkdir(exist_ok=True)
data = json.loads(Path("products.json").read_text())
biz = json.loads(Path("business.json").read_text())
domain, phone, email = (biz[k] for k in ("domain", "phone", "email"))
address = ", ".join(biz[k] for k in ("street", "city", "state", "pin"))
shutil.copytree("assets", out / "assets", dirs_exist_ok=True)
for f in [
    "favicon.png",
    "site.webmanifest",
    "styles.css",
    "home.css",
    "app.mjs",
    "search.mjs",
    "products.json",
]:
    shutil.copy(f, out)
pdf(data, biz, out / "catalogue.pdf")
images = dict(
    h="hero-abrasives",
    a="cat-auto-paint",
    r="cat-industrial-rolls",
    c="cat-wheels-discs",
    d="cat-daily-wood",
)
alts = dict(
    h="Abrasive rolls, sanding belts, sheets and a radial flap wheel",
    a="Sanding belts and flap wheel on a workshop bench",
    r="Close view of coated abrasive rolls",
    c="Radial flap wheel and abrasive sheets",
    d="Hand sanding block and abrasive sheets beside wood samples",
)
with Image.open("assets/logo-mahajan-traders.webp") as logo_image:
    logo_image.resize((440, 116), Image.Resampling.LANCZOS).save(
        out / "assets/brand.webp", quality=86
    )
for name in images.values():
    with Image.open(f"assets/images/{name}.webp") as im:
        im.resize((768, 576), Image.Resampling.LANCZOS).save(
            out / f"assets/images/{name}-768.webp", quality=77
        )
        im.resize((512, 384), Image.Resampling.LANCZOS).save(
            out / f"assets/images/{name}-512.webp", quality=80
        )


def photo(key, hero=False):
    src = "/assets/images/" + images[key]
    loading = 'fetchpriority="high"' if hero else 'loading="lazy"'
    return f'<img src="{src}.webp" srcset="{src}-512.webp 512w, {src}-768.webp 768w, {src}.webp {Image.open("assets/images/" + images[key] + ".webp").width}w" sizes="(max-width:760px) 92vw, (max-width:1350px) 44vw, 595px" width="960" height="720" alt="{alts[key]}" {loading}>'


def link(url, label, cls=""):
    return f'<a class="{cls}" href="{e(url)}">{e(label)}</a>'


def path(p):
    return "/products/" + p["slug"]


def wa(product="abrasives", label="WhatsApp quote"):
    return link(
        "https://wa.me/"
        + phone
        + "?text="
        + quote(
            f"Hello Mahajan Traders,\n\nPlease quote for {product}. Please share your best price and availability.",
            safe="",
        ),
        label,
        "btn",
    )


def fragment(name):
    return Path("content/" + name + ".inc").read_text().replace("919711007729", phone)


call = link("tel:+" + phone, "+" + phone)
mail = link("mailto:" + email, email)
download = '<a href="/catalogue.pdf" download>Download Product Catalogue ↓</a>'
products = {p["name"]: path(p) for p in data}
industries = {
    "Automotive Refinishing": "/automotive-paint-sandpaper",
    "Woodworking & Furniture": "/catalog?app=wood",
    "Metal Fabrication": "/catalog?app=metal",
    "Industrial Engineering": "/catalog?app=metal",
    "Painting & Construction": "/catalog?q=wall",
    "Household & Daily Use": "/daily-use-sandpaper",
    "Licensed Firearm Care": "/firearm-care-sandpaper",
    "Glass & Stone": "/catalog?app=glass",
    "Leather & Tanneries": "/catalog?app=leather",
    "SS & Bathroom Fittings": "/catalog?app=bathroom",
}
locations = {
    "Sahibabad, Delhi NCR": "/contact",
    "Punjab": "/punjab",
    "Jammu & Kashmir": "/jammu-kashmir",
}


def links(mapping):
    return "".join(link(v, k) for k, v in mapping.items())


def menu(name, mapping):
    return f"<details><summary>{name}</summary><div>{links(mapping)}</div></details>"


logo = (
    '<img src="/assets/brand.webp" alt="Mahajan Traders home" width="880" height="231">'
)
header = f"""<a href="#main" class="skip">Skip to content</a><div class="bar" role="region" aria-label="Business information"><div class="wrap">Sahibabad, Ghaziabad · Pan-India supply <span>{call}　 {mail}</span></div></div>
<header><div class="wrap"><a href="/">{logo}</a><button id="toggle" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Main"><a href="/">Home</a>{menu("Products", {"All products & specifications": "/catalog", **products})}{menu("Industries", industries)}
<a href="/grit-guide">Grit Guide</a>{menu("Locations", locations)}<a href="/#about-mahajan-traders">About Us</a><a href="/contact">Contact</a></nav><a class="btn" href="/contact#quick-inquiry">Get Quote</a></div></header>"""
footer = f"""<footer><div class="wrap grid"><div><strong>Mahajan Traders</strong><p>{address}, India</p>{call}<br>{mail}</div><div>{links({"Product catalogue": "/catalog", "Knowledge Centre": "/grit-guide", "Technical charts": "/catalog#technical-diagrams", "Contact & quotations": "/contact"})}</div><div>{download}<p>GSTIN {biz["gst"]}<br>{biz["udyam"]}</p></div></div></footer>
<div class="mobile" role="navigation" aria-label="Quick contact">{link("tel:+" + phone, "Call")}{wa(label="WhatsApp")}</div>"""
urls = []


def page(route, title, desc, body, p=None):
    url = domain + route
    urls.append(url)
    img = domain + "/assets/images/" + images[p["image"] if p else "h"] + ".webp"
    crumbs = [("Home", "/")]
    if p:
        crumbs.append(("Catalogue", "/catalog"))
    if route != "/":
        crumbs.append((title.split(" |")[0], route))
    trail = (
        '<nav class="crumb" aria-label="Breadcrumb">'
        + " / ".join(link(u, t) for t, u in crumbs[:-1])
        + " / "
        + e(crumbs[-1][0])
        + "</nav>"
        if route != "/"
        else ""
    )
    graph = [
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                dict({"@type": "ListItem"}, position=i, name=t, item=domain + u)
                for i, (t, u) in enumerate(crumbs, 1)
            ],
        }
    ]
    if route == "/":
        graph = [
            {
                "@type": ["Store", "Organization"],
                "@id": domain + "/#store",
                "name": biz["name"],
                "url": domain,
                "telephone": "+" + phone,
                "email": email,
                "image": img,
                "logo": domain + "/assets/logo-mahajan-traders.webp",
                "foundingDate": "1981",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": biz["street"],
                    "addressLocality": biz["city"],
                    "addressRegion": biz["state"],
                    "postalCode": biz["pin"],
                    "addressCountry": "IN",
                },
            },
            {"@type": "WebSite", "name": biz["name"], "url": domain},
        ]
    if p:
        graph.append(
            {
                "@type": "Product",
                "name": p["name"],
                "description": p["description"],
                "url": url,
                "image": img,
            }
        )
    meta = '<meta name="robots" content="noindex">' if route == "/404" else ""
    if route == "/":
        meta += '<link rel="stylesheet" href="/home.css">'
    ga = os.getenv("GA4_ID", "")
    token = os.getenv("GSC_TOKEN", "")
    if token:
        meta += f'<meta name="google-site-verification" content="{e(token)}">'
    if re.fullmatch("G-[A-Z0-9]+", ga):
        meta += f'<meta name="ga4" content="{ga}">'
    title = e(title)
    desc = e(desc)
    html = f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">{meta}
<link rel="icon" href="/favicon.png"><link rel="manifest" href="/site.webmanifest"><link rel="stylesheet" href="/styles.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph})}</script><script type="module" src="/app.mjs"></script></head>
<body>{header}<main class="wrap" id="main">{trail}{body}</main>{footer}</body></html>'''
    target = out / ((route.strip("/") or "index") + ".html")
    target.parent.mkdir(exist_ok=True)
    target.write_text(html)


def options(mapping):
    return "".join(
        f'<option value="{e(v)}">{e(k)}</option>' for k, v in mapping.items()
    )


categories = {p["name"]: p["slug"] for p in data}
apps = dict(
    zip(
        [
            "Automotive",
            "Metal working & engineering",
            "Woodworking",
            "Daily use",
            "SS & bathroom fittings",
            "Leather",
            "Glass & stone",
            "Licensed firearm care",
        ],
        ["auto", "metal", "wood", "hand", "bathroom", "leather", "glass", "firearm"],
    )
)


def select(name, title, mapping, first):
    return f'<label>{title}<select name="{name}"><option value="">{first}</option>{options(mapping)}</select></label>'


def finder():
    return f"""<form action="/catalog" id="finder"><label class="wide">Search by product, application or grit<input name="q" type="search" placeholder="Try waterproof 1200 grit" maxlength="90" list="suggestions"></label><datalist id="suggestions">{options({k: k for k in categories})}</datalist>
{select("category", "Product group", categories, "All products")}{select("app", "Application", apps, "All applications")}
<label>Required grit<input name="grit" type="number" min="1" max="9999" placeholder="e.g. 800"></label>
{select("grain", "Abrasive grain", {x: x for x in ["Aluminium Oxide", "Silicon Carbide", "Zirconia", "Ceramic", "Non-Woven", "Steel Wool"]}, "All grains")}
{select("mode", "Sanding method", {x: x for x in ["Wet", "Dry", "Oil"]}, "All methods")}
<button>Find products</button><button type="reset">Clear filters</button></form><p role="status" id="count"></p><div id="empty" hidden>Try a different grit or remove a filter. {wa("an unlisted abrasive", "Ask on WhatsApp")}</div><p>Ranges indicate suitability. Please confirm individual grades, dimensions and stock before ordering.</p>"""


def quotation(buyer=False):
    purpose = (
        select(
            "Enquiry type",
            "Enquiry type",
            {x: x for x in ("Wholesale", "Retail", "Dealership")},
            "Select if known",
        )
        if buyer
        else ""
    )
    return f'''<section id="quick-inquiry"><small>Wholesale · Retail · Dealership</small><h2>Request a quotation</h2><p>Choose a product group or describe your requirement. Other fields are optional.</p>
<form method="dialog" id="quote" data-phone="{phone}" data-email="{email}">
{select("Category", "Product group", categories, "Help me choose")}
<label>Specific product<input name="Product" list="formats" maxlength="100"></label><datalist id="formats">{options({r["name"]: r["name"] for p in data for r in p["items"]})}</datalist>
<label>Required grit<input name="Grit" placeholder="P600" maxlength="50"></label>
<label>Dimensions<input name="Dimensions" placeholder="Width × length or diameter" maxlength="60"></label><label>Quantity<input name="Quantity" placeholder="Sheets, boxes or rolls" maxlength="50"></label>
<label>Delivery city and state<input name="Delivery location" maxlength="100"></label><label>Name or business<input autocomplete="name" name="Name" maxlength="100"></label>
<label>Indian mobile number<input name="Mobile" autocomplete="tel" type="tel" pattern="(?:[+]91 ?)?[6-9][0-9]{{9}}" title="Enter 10 digits starting with 6–9, optionally with +91"></label>
{purpose}<label class="wide">Additional requirements<textarea name="Requirements" maxlength="500" rows="3"></textarea></label>
<div class="wide">Review the draft in WhatsApp or your email app. You send it there. This site does not save your details.</div><button>Open WhatsApp draft</button><button value="email">Open email draft</button><div role="status"></div></form><noscript>{call} or {mail}</noscript></section>'''


def cards():
    return (
        '<div class="cards">'
        + "".join(
            f'''<article id="{p["anchor"]}" data-group="{p["slug"]}"><a href="{path(p)}"><span>{i:02} /</span>{e(p["name"])} ↗</a>{wa(p["name"])}</article>'''
            for i, p in enumerate(data, 1)
        )
        + "</div>"
    )


def table(groups):
    cols = {
        "name": "Format",
        "use": "Application",
        "grain": "Grain",
        "backing": "Backing",
        "mode": "Method",
        "grade": "Grade",
        "note": "Key use",
    }
    rows = ""
    for p in groups:
        for i, r in enumerate(p["items"]):
            cells = "".join(
                f'<td data-label="{label}">{link(path(p), r[k]) if k == "name" else e(r[k])}</td>'
                for k, label in cols.items()
            )
            rows += f'''<tr data-group="{p["slug"]}" data-index="{i}">{cells}<td data-label="Quote">{wa(r["name"] + " · " + r["grade"], "WhatsApp")}</td></tr>'''
    return (
        "<table><thead><tr>"
        + "".join("<th>" + x + "</th>" for x in [*cols.values(), "Quote"])
        + "</tr></thead><tbody>"
        + rows
        + "</tbody></table>"
    )


def faq(items):
    return "<h2>Frequently asked questions</h2>" + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items
    )


# A catalogue record can be referenced from several places on the homepage.
by_slug = {p["slug"]: p for p in data}


def showcase():
    labels = [
        ("abrasive-cloth-rolls", "Cloth rolls"),
        ("sanding-belts", "Belts"),
        ("flap-wheels", "Flap wheels"),
        ("waterproof-sandpaper", "Sheets"),
    ]
    pins = legend = ""
    for i, (slug, label) in enumerate(labels, 1):
        url = path(by_slug[slug])
        pins += f'<a href="{url}" aria-label="{i:02} {label}" class="pin pin-{i}">{i:02}</a>'
        legend += f'<a href="{url}"><span>{i:02}</span> {label}</a>'
    return f'<figure class="sample"><div>{photo("h", True)}{pins}</div><figcaption>{legend}</figcaption></figure>'


def directory():
    groups = [
        (
            "d",
            "Sheets & hand finishing",
            "For wood, wall putty, automotive paint and curved surfaces.",
            [
                "waterproof-sandpaper",
                "wood-wall-sandpaper",
                "sanding-sponges",
                "steel-wool",
            ],
        ),
        (
            "r",
            "Rolls, belts & sleeves",
            "For lathe work, panel calibration and internal grinding.",
            [
                "emery-cloth-rolls",
                "abrasive-cloth-rolls",
                "sanding-belts",
                "sanding-sleeves",
            ],
        ),
        (
            "c",
            "Discs, wheels & pads",
            "For orbital sanding, weld blending and satin finishes.",
            [
                "velcro-sanding-discs",
                "flap-wheels",
                "flap-discs",
                "resin-fibre-discs",
                "non-woven-abrasives",
            ],
        ),
    ]
    sections = []
    for key, heading, intro, slugs in groups:
        items = ""
        for slug in slugs:
            p = by_slug[slug]
            items += f'<li id="{p["anchor"]}">{link(path(p), p["name"])}{wa(p["name"], "WhatsApp")}</li>'
        sections.append(
            f"<article>{photo(key)}<h3>{e(heading)}</h3><p>{e(intro)}</p><ul>{items}</ul></article>"
        )
    return "".join(sections)


def workshop():
    jobs = [
        (
            "Automotive refinishing",
            "waterproof-sandpaper",
            "Ultra-Fine Wet Sheet",
            "For fine work on clearcoat and headlight lenses, specify the finish you are correcting. Primer preparation needs a different grade.",
            "/automotive-paint-sandpaper",
            "See the paint stage chart",
        ),
        (
            "Metal fabrication",
            "flap-discs",
            "Flap Disc (T27 / T29)",
            "For blending a weld or chamfering an edge, check the disc profile, grinder diameter and workpiece material.",
            "/catalog?app=metal",
            "Compare metalworking abrasives",
        ),
        (
            "Wood & furniture",
            "wood-wall-sandpaper",
            "Stearated Wood Paper",
            "For sealer and lacquer, an open paper backing helps limit clogging. Tell us whether you are sanding a bare panel or a coated surface.",
            "/catalog?app=wood",
            "Compare woodworking formats",
        ),
        (
            "Painting & wall preparation",
            "wood-wall-sandpaper",
            "Wall Putty Sheet",
            "For dry sanding putty or plaster before painting, specify the surface condition and whether you use a hand block or a machine.",
            "/daily-use-sandpaper",
            "See the household sanding guide",
        ),
    ]
    items = ""
    for heading, slug, name, note, url, action in jobs:
        p = by_slug[slug]
        record = next(r for r in p["items"] if r["name"] == name)
        grade = e(record["grade"].replace("-", "–"))
        items += f"""<article><h3>{e(heading)}</h3><div class="specimen">{link(path(p), name)}<strong>{grade}</strong></div>
        <small>{e(record["grain"])} · {e(record["mode"])}</small>
        <p>{e(note)}</p>{link(url, action + " →")}</article>"""
    return items


home_faq = [
    (
        "How do I ask for wholesale or dealership rates?",
        "List each format, size and grit with the quantity required. For resale, include your shop name, delivery PIN code and whether you need assorted packs, full rolls or cartons.",
    ),
    (
        "Can I order a few sheets for a repair?",
        "Yes. We serve retail buyers as well as trade customers. Ask for the pack size and price for your chosen grade.",
    ),
    (
        "Can I order a belt to fit my machine?",
        "Share the width and full loop length, the machine model and the material you sand. We can check the backing, joint and dimensions for your application.",
    ),
    (
        "Is every grit in the listed range in stock?",
        "The ranges describe product applications. Ask us to confirm the exact grade, dimensions, price and current availability before ordering.",
    ),
    (
        "What if I don’t know which abrasive to buy?",
        "Tell us what you are sanding, what you need to remove and the finish you want. If you have an old sheet or belt, attach a photo of the printed backing when you send your WhatsApp message.",
    ),
]
page(
    "/",
    "Sandpaper & Abrasives Supplier in India | Mahajan Traders",
    "Buy waterproof sandpaper, emery rolls, sanding belts, Velcro discs and industrial abrasives from Mahajan Traders. Established in 1981. Pan-India supply.",
    fragment("home").format(
        showcase=showcase(),
        gst=biz["gst"],
        udyam=biz["udyam"],
        directory=directory(),
        download=download,
        finder=finder(),
        jobs=workshop(),
        industries=links(industries),
        disc_url=path(by_slug["velcro-sanding-discs"]),
        belt_url=path(by_slug["sanding-belts"]),
        roll_url=path(by_slug["abrasive-cloth-rolls"]),
        quoteform=quotation(buyer=True),
        faq=faq(home_faq),
    ),
)
page(
    "/catalog",
    "Sandpaper Catalogue & Grit Finder | Mahajan Traders",
    "Compare industrial abrasives by grit, backing, grain and application. Download the product catalogue or ask for a wholesale quotation.",
    f"""<small>Technical catalogue</small><h1>Sandpaper &amp; abrasives</h1><p>{download} · <a href="#technical-diagrams">Size &amp; format charts</a></p><section id="spec-sheet">{finder()}{cards()}<h2>Application &amp; abrasive selection chart</h2>{table(data)}</section>"""
    + fragment("charts"),
)
page(
    "/contact",
    "Contact Mahajan Traders | Sandpaper Dealer in Ghaziabad",
    "Request a quotation for retail, wholesale or dealership supply from Sahibabad, Ghaziabad. Contact Bhavika Mahajan by phone, WhatsApp or email.",
    f"""<h1>Contact Mahajan Traders</h1><p>{call} · {mail} · {download}</p>{quotation()}<section><h2>Registered office &amp; dispatch</h2><p>{link("https://maps.google.com/?q=" + quote(address), address)}</p>Proprietor · Bhavika Mahajan<br>GSTIN (Regular) · {biz["gst"]} · Registered 8 June 2019 (current unit)<br>Udyam (MSME, Micro) · {biz["udyam"]} · NIC 47522</section>"""
    + fragment("coverage"),
)
tips = [
    "Tell us the surface and whether you are levelling primer or refining clearcoat. Confirm the wet sanding grade before use.",
    "Specify sheet or roll, width and whether the workpiece has curved edges.",
    "Include roll width, required length, grain and the machine or hand operation.",
    "Measure belt width and full loop length. Include the joint type and wet or dry operation.",
    "Check the diameter, hole pattern and whether your pad takes hook and loop or adhesive discs.",
    "Specify bench or spindle mounting, wheel diameter, face width and bore or shaft size.",
    "Include grinder size and the Type 27 or Type 29 profile marked on the existing disc.",
    "Include diameter, centre hole and the metal you intend to grind.",
    "Distinguish bare wood, lacquer, wall putty and plaster. Tell us whether you need sheets or discs.",
    "Measure diameter and working length. Include whether the holder is cylindrical or tapered.",
    "Describe the target finish and give the current pad colour or grade. Pad grades are separate from P-grits.",
    "Specify foam, film or mesh, the contact area and the number of abrasive sides for a sponge.",
    "Quote the wool number on the pack, including any leading zeros. It is a separate scale from P-grit.",
]
related = [
    (4, 11),
    (2, 9),
    (1, 3),
    (2, 9),
    (0, 8),
    (6, 10),
    (5, 7),
    (6, 3),
    (4, 11),
    (3, 5),
    (5, 12),
    (0, 10),
    (10, 1),
]
for p, tip, pair in zip(data, tips, related, strict=True):
    name = p["name"]
    body = f"""<section class="hero"><div><small>Product specifications</small><h1>{e(name)}</h1><p>{e(p["description"])}</p>{wa(name)} {link("/contact?category=" + p["slug"] + "#quick-inquiry", "Detailed quote", "btn outline")}<p>{call} · {mail}</p></div><figure>{photo(p["image"], True)}<figcaption>From our abrasives range · {alts[p["image"]]}</figcaption></figure></section><section><h2>Grades &amp; applications by industry</h2><p>These are reference ranges. Confirm the exact size, grade and availability before ordering.</p>{table([p])}<p><a href="/catalog#technical-diagrams">Dimensions and technical diagrams →</a></p></section>
<section>{faq([("What should I specify when ordering " + name.lower() + "?", tip)])}</section><section><h2>Related products</h2><div class="links">{links({data[j]["name"]: path(data[j]) for j in pair})}</div></section>"""
    page(
        path(p),
        name + " | Mahajan Traders",
        f"Compare {name.lower()} for your workshop. {tip}",
        body,
        p,
    )
for key, title, desc in [
    (
        "punjab",
        "Sandpaper Supplier in Punjab",
        "For engineering workshops in Ludhiana and Jalandhar, include belt dimensions and joint type. For hardware counters, list quantities by grit and pack size.",
    ),
    (
        "jammu-kashmir",
        "Sandpaper Supplier in Jammu & Kashmir",
        "For walnut furniture in Srinagar, specify the existing finish. For Jammu body shops, include the sanding stage and disc hole pattern.",
    ),
    (
        "automotive-paint-sandpaper",
        "Automotive Sandpaper Supplier in India",
        "Compare sanding grades for putty, primer, clearcoat and headlight restoration.",
    ),
    (
        "daily-use-sandpaper",
        "Household Sandpaper for Wood & Walls",
        "Select hand sanding sheets for wooden doors, furniture, plaster and painted walls.",
    ),
    (
        "firearm-care-sandpaper",
        "Licensed Firearm Care Sandpaper",
        "Reference guide to abrasive formats for licensed restoration workshops.",
    ),
]:
    body = (
        fragment(key)
        .replace("Fast North-India highway dispatch", "Dispatch")
        .replace("Supply for Punjab", "Supplier in Punjab")
        .replace("Supply for Jammu", "Supplier in Jammu")
    )
    if key in ["punjab", "jammu-kashmir"]:
        body += f'<section><h2>Planning your order</h2><p>{e(desc)} Include the destination PIN code for dispatch from Sahibabad, Ghaziabad.</p><a href="/contact#quick-inquiry">Request a delivered quote</a></section>'
    page("/" + key, title + " | Mahajan Traders", desc, body)
page(
    "/grit-guide",
    "Sandpaper Grit Chart & Knowledge Centre | Mahajan Traders",
    "Learn to compare P-grits, wet sanding sheets and abrasive backings for automotive refinishing, woodworking and metal fabrication.",
    f"""<small>Knowledge Centre</small><h1>Sandpaper grit guide</h1><p>Higher P numbers mean finer abrasive grains. Start with the least aggressive grade that removes the defect. Test on scrap and inspect the scratch pattern before changing grades.</p><section><h2>Grit chart by task</h2>{table([data[i] for i in (0, 3, 8)])}</section>
<section><h2>Choosing a backing</h2><p>Flexible cloth follows curves. Paper works well on flat surfaces. For wet sanding, check the waterproof rating of the backing and use equipment rated for wet work.</p>
<div class="links">{links({"Waterproof sandpaper": path(data[0]), "Automotive sanding": "/automotive-paint-sandpaper", "Woodworking and home repairs": "/daily-use-sandpaper", "Industrial abrasives and belt joints": "/catalog#technical-diagrams"})}</div></section>""",
)
(out / "sitemap.xml").write_text(
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{url}</loc></url>" for url in urls)
    + "</urlset>"
)
(out / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {domain}/sitemap.xml\n"
)
page(
    "/404",
    "Page not found | Mahajan Traders",
    "Return to the catalogue or contact Mahajan Traders.",
    '<h1>Page not found</h1><p><a href="/catalog">Find an abrasive</a> or <a href="/contact">contact our team</a>.</p>',
)
for config in ["_headers", "_redirects"]:
    shutil.copy(config, out)
# Root publishing remains compatible with the original Cloudflare Pages settings.
if "--sync-root" in sys.argv:
    for route in urls:
        rel = (route.removeprefix(domain).strip("/") or "index") + ".html"
        Path(rel).parent.mkdir(exist_ok=True)
        shutil.copy(out / rel, rel)
    for rel in ["sitemap.xml", "robots.txt", "catalogue.pdf", "assets/brand.webp"]:
        shutil.copy(out / rel, rel)
    for image in (out / "assets/images").glob("*-[0-9]*.webp"):
        shutil.copy(image, "assets/images")
