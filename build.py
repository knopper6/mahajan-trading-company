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
    s="coarse-sandpaper-sheets",
    h="hero-abrasives",
    a="cat-auto-paint",
    r="cat-industrial-rolls",
    c="cat-wheels-discs",
    d="cat-daily-wood",
)
alts = dict(
    s="Illustration of stacked coarse sandpaper sheets",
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
mobile_plate = "assets/images/industrial-abrasives-phone.avif"
with Image.open("assets/images/industrial-abrasives-phone.webp") as source:
    source.resize((680, 374), Image.Resampling.LANCZOS).save(
        out / mobile_plate, quality=45, speed=6
    )
with Image.open("assets/logo-mahajan-traders.webp") as source:
    source.resize((320, 84), Image.Resampling.LANCZOS).save(
        out / "assets/brand-small.webp", quality=82
    )
for name in images.values():
    with Image.open(f"assets/images/{name}.webp") as im:
        im.resize((768, 576), Image.Resampling.LANCZOS).save(
            out / f"assets/images/{name}-768.webp", quality=77
        )
        im.resize((512, 384), Image.Resampling.LANCZOS).save(
            out / f"assets/images/{name}-512.webp", quality=80
        )


def photo(
    key, hero=False, sizes="(max-width:760px) 92vw, (max-width:1350px) 44vw, 595px"
):
    src = "/assets/images/" + images[key]
    loading = 'fetchpriority="high"' if hero else 'loading="lazy"'
    return f'<img src="{src}.webp" srcset="{src}-512.webp 512w, {src}-768.webp 768w, {src}.webp {Image.open("assets/images/" + images[key] + ".webp").width}w" sizes="{sizes}" width="960" height="720" alt="{alts[key]}" {loading}>'


def link(url, label, cls=""):
    return f'<a class="{cls}" href="{e(url)}">{e(label)}</a>'


def path(p):
    return "/products/" + p["slug"]


def wa(product="abrasives", label="WhatsApp quote", *, icon=False):
    url = (
        "https://wa.me/"
        + phone
        + "?text="
        + quote(
            f"Hello Mahajan Traders,\n\nPlease quote for {product}. Please share your best price and availability.",
            safe="",
        )
    )
    if icon:
        title = "WhatsApp quote for " + e(product)
        return f'<a class="btn" href="{e(url)}" title="{title}" aria-label="{title}">{symbol("chat")}</a>'
    return link(url, label, "btn")


def fragment(name):
    return Path("content/" + name + ".inc").read_text().replace("919711007729", phone)


call = link("tel:+" + phone, "+" + phone)
mail = link("mailto:" + email, email)
download = '<a href="/catalogue.pdf" download>Download Product Catalogue ↓</a>'
products = {p["name"]: path(p) for p in data}
industries = {
    "Defence & Ammunition Manufacturing": "/#defence-industry",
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


def masthead(home):
    if home:
        location = "<div>" + symbol("place") + "Sahibabad, Ghaziabad, India</div>"
        contact = f'<a href="tel:+{phone}">{symbol("phone")}+{phone}</a> <a href="mailto:{email}">{symbol("mail")}{email}</a>'
    else:
        location = "Sahibabad, Ghaziabad · Pan-India supply"
        contact = f"{call}　 {mail}"
    brand = (
        f'<picture><source media="(max-width:760px)" srcset="/assets/brand-small.webp">{logo}</picture>'
        if home
        else logo
    )
    return f"""<a href="#main" class="skip">Skip to content</a><div class="bar" role="region" aria-label="Business information"><div class="wrap">{location} <span>{contact}</span></div></div>
<header><div class="wrap"><a href="/">{brand}</a><button id="toggle" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Main"><a href="/">Home</a>{menu("Products", {"All products & specifications": "/catalog", **products})}{menu("Industries", industries)}
<a href="/grit-guide">Grit Guide</a>{menu("Locations", locations)}<a href="/#about-mahajan-traders">About Us</a><a href="/contact">Contact</a></nav><a class="btn" href="/contact#quick-inquiry">{symbol("quote") if home else ""}Get Quote</a></div></header>"""


def foot(home):
    name = (
        '<img src="/assets/logo-mahajan-traders-footer.webp" width="880" height="231" alt="Mahajan Traders" loading="lazy">'
        if home
        else "<strong>Mahajan Traders</strong>"
    )
    return f"""<footer><div class="wrap grid"><div>{name}<p>{address}, India</p>{call}<br>{mail}</div><div>{links({"Product catalogue": "/catalog", "Knowledge Centre": "/grit-guide", "Technical charts": "/catalog#technical-diagrams", "Contact & quotations": "/contact"})}</div><div>{pdf_link() if home else download}<p>GSTIN {biz["gst"]}<br>{biz["udyam"]}</p></div></div></footer>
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
        img = domain + "/assets/images/industrial-abrasives.webp"
    home_css = (
        f'<link rel="preload" as="image" type="image/avif" media="(max-width: 760px)" href="/{mobile_plate}" fetchpriority="high">'
        '<link rel="preload" href="/assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>'
        '<link rel="preload" href="/assets/fonts/oswald.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/home.css">'
        if route == "/"
        else ""
    )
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
<link rel="icon" href="/favicon.png"><link rel="manifest" href="/site.webmanifest"><link rel="stylesheet" href="/styles.css">{home_css}
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph})}</script><script type="module" src="/app.mjs"></script></head>
<body>{masthead(route == "/")}<main class="wrap" id="main">{trail}{body}</main>{foot(route == "/")}</body></html>'''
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
            "Defence & ammunition manufacturing",
            "Automotive",
            "Metal working & engineering",
            "Woodworking",
            "Daily use",
            "SS & bathroom fittings",
            "Leather",
            "Glass & stone",
            "Licensed firearm care",
        ],
        [
            "defence",
            "auto",
            "metal",
            "wood",
            "hand",
            "bathroom",
            "leather",
            "glass",
            "firearm",
        ],
    )
)


def select(name, title, mapping, first):
    return f'<label>{title}<select name="{name}"><option value="">{first}</option>{options(mapping)}</select></label>'


def finder(home=False):
    controls = f"""{select("category", "Product group", categories, "All products")}{select("app", "Application", apps, "All applications")}
<label>Required grit<input name="grit" type="number" min="1" max="9999" placeholder="e.g. 800"></label>
{select("grain", "Abrasive grain", {x: x for x in ["Aluminium Oxide", "Silicon Carbide", "Zirconia", "Ceramic", "Non-Woven", "Steel Wool"]}, "All grains")}
{select("mode", "Sanding method", {x: x for x in ["Wet", "Dry", "Oil"]}, "All methods")}
"""
    status = '<p role="status" id="count"></p>'
    if home:
        controls = f'<details class="refine"><summary>More filters</summary><div>{controls}</div></details>'
    return f"""<form action="/catalog" id="finder"><label class="wide">Search by product, application or grit<input name="q" type="search" placeholder="Try waterproof 1200 grit" maxlength="90" list="suggestions"></label><datalist id="suggestions">{options({k: k for k in categories})}</datalist>
{controls}<button>Find products</button><button type="reset">Clear filters</button>{status if home else ""}</form>{"" if home else status}<div id="empty" hidden>Try a different grit or remove a filter. {wa("an unlisted abrasive", "Ask on WhatsApp")}</div><p>Ranges indicate suitability. Please confirm individual grades, dimensions and stock before ordering.</p>"""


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
    intro = (
        f'<div><div class="eyebrow">Trade &amp; retail</div><h2>Request a quotation</h2><p>Choose a product group or describe your requirement. Other fields are optional.</p><p>Have a sample? Attach a photo of its printed backing after you open WhatsApp.</p><a class="jump" href="tel:+{phone}">{symbol("phone")} +{phone}</a></div>'
        if buyer
        else "<small>Wholesale · Retail · Dealership</small><h2>Request a quotation</h2><p>Choose a product group or describe your requirement. Other fields are optional.</p>"
    )
    sheet = by_slug["p36-sandpaper-sheets"]
    return f'''<section id="quick-inquiry">{intro}
<form method="dialog" id="quote" data-sheet="{sheet["slug"]}" data-grade="{sheet["items"][0]["grade"]}" data-phone="{phone}" data-email="{email}">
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
            quote_name = (
                r["name"]
                if r["grade"] in r["name"].split()
                else r["name"] + " · " + r["grade"]
            )
            rows += f'''<tr data-group="{p["slug"]}" data-index="{i}">{cells}<td data-label="Quote">{wa(quote_name, "WhatsApp")}</td></tr>'''
    return (
        "<table><thead><tr>"
        + "".join("<th>" + x + "</th>" for x in [*cols.values(), "Quote"])
        + "</tr></thead><tbody>"
        + rows
        + "</tbody></table>"
    )


def faq(items, *, grouped=False):
    rows = "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items
    )
    return "<h2>Frequently asked questions</h2>" + (
        f"<div>{rows}</div>" if grouped else rows
    )


# A catalogue record can be referenced from several places on the homepage.
by_slug = {p["slug"]: p for p in data}


def symbol(key):
    paths = {
        "chat": "M4.1 17.1a9.4 9.4 0 1 1 3 3.1L2 22Zm4-10 1.6-.1 1.1 2.8-1.2 1.5a9 9 0 0 0 3.6 3.3l1.2-1.4 2.8 1.1c0 2.4-1.4 3.6-4.2 2.5-3.8-1.5-7.9-6.7-4.9-9.7Z",
        "place": "M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0",
        "phone": "M5 3H9L11 8L8 11Q10 15 14 16L17 13L22 15V19Q22 22 18 21Q5 19 3 6Q3 3 5 3Z",
        "mail": "M2 5h20v14H2ZM2 6l10 8L22 6",
        "retail": "M2 9l10-5 10 5-10 5L2 9Zm0 4 10 5 10-5M2 17l10 5 10-5",
        "factory": "M2 21V10l7-4v5l7-4v5h6v9H2ZM18 12l1-10h2l1 10M6 16v2m5-2v2m5-2v2",
        "shop": "M4 11v10h16V11M2 9l2-6h16l2 6a2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0ZM9 21v-6h6v6M7 9l1-6m4 6V3m5 6-1-6",
        "gst": "M14 2H4v20h16V8L14 2v6h6M8 12h8M8 16h5",
        "msme": "M5 9a7 7 0 1 0 14 0 7 7 0 1 0-14 0M9 9l2 2 4-4M8 15l-2 7 6-3 6 3-2-7",
        "truck": "M5 18H2V5h13v13H9m6-10h4l3 5v5h-1m-4 0h-2m0-5h7M5 18a2 2 0 1 0 4 0 2 2 0 1 0-4 0m12 0a2 2 0 1 0 4 0 2 2 0 1 0-4 0",
        "search": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6",
        "download": "M12 2v13m-5-5 5 5 5-5M3 15v6h18v-6",
        "quote": "M3 4h18v13H9l-6 4ZM8 9h8m-8 4h5",
        "next": "M4 12h16m-6-6 6 6-6 6",
    }
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{paths[key]}"/></svg>'


def pdf_link():
    return (
        f'<a href="/catalogue.pdf" download>{symbol("download")}Download catalogue</a>'
    )


def showcase():
    labels = [
        ("sanding-belts", "Sanding belts"),
        ("abrasive-cloth-rolls", "Cloth rolls"),
        ("flap-discs", "Flap discs"),
        ("velcro-sanding-discs", "Sanding discs"),
    ]
    pins = "".join(
        f'<a href="{path(by_slug[slug])}" aria-label="{label}" class="pin pin-{i}"><span>{label}</span></a>'
        for i, (slug, label) in enumerate(labels, 1)
    )
    return f"""<figure class="sample"><div><picture>
      <source type="image/avif" media="(max-width: 760px)" srcset="/{mobile_plate}">
      <source media="(max-width: 760px)" srcset="/assets/images/industrial-abrasives-phone.webp">
      <img src="/assets/images/industrial-abrasives.webp" width="2042" height="770" fetchpriority="high" alt="Abrasive rolls, a sanding belt, sheets, an orbital sanding disc and a flap disc">
    </picture>{pins}</div></figure>"""


def swatches():
    return "".join(
        f'<a href="/catalog?grit={grit}" data-grit="{grit}">P{grit}</a>'
        for grit in [36, 40, 80, 120, 220, 320, 400, 600, 1000, 1200, 2000, 5000]
    )


def directory():
    groups = [
        (
            "d",
            "Sheets & hand finishing",
            "Coarse sheets to fine finishing",
            [
                "p36-sandpaper-sheets",
                "waterproof-sandpaper",
                "wood-wall-sandpaper",
                "sanding-sponges",
                "steel-wool",
            ],
        ),
        (
            "r",
            "Rolls, belts & sleeves",
            "Turning and calibration",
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
            "Sanding and weld blending",
            [
                "velcro-sanding-discs",
                "flap-wheels",
                "flap-discs",
                "resin-fibre-discs",
                "non-woven-abrasives",
            ],
        ),
    ]
    labels = {
        "p36-sandpaper-sheets": "Coarse sandpaper sheets",
        "waterproof-sandpaper": "Waterproof sandpaper",
        "wood-wall-sandpaper": "Wood & wall sheets",
        "sanding-sponges": "Sponges, film & mesh",
        "steel-wool": "Steel wool",
        "emery-cloth-rolls": "Emery sheets & rolls",
        "abrasive-cloth-rolls": "Abrasive cloth rolls",
        "sanding-belts": "Sanding belts",
        "sanding-sleeves": "Sleeves & bands",
        "velcro-sanding-discs": "Velcro & PSA discs",
        "flap-wheels": "Flap wheels",
        "flap-discs": "Flap discs",
        "resin-fibre-discs": "Resin fibre discs",
        "non-woven-abrasives": "Non-woven abrasives",
    }
    formats = {
        "p36-sandpaper-sheets": "Our best seller · coarse grit",
        "waterproof-sandpaper": "Wet & dry · silicon carbide",
        "wood-wall-sandpaper": "Wood, wall putty & plain discs",
        "sanding-sponges": "Foam pads, film & mesh",
        "steel-wool": "Metal fibres · ask by wool grade",
        "emery-cloth-rolls": "Flexible cotton · dry or oil",
        "abrasive-cloth-rolls": "Coated rolls · 25–1,350 mm wide",
        "sanding-belts": "Narrow, wide & waterproof",
        "sanding-sleeves": "Cylindrical, conical & spiral",
        "velcro-sanding-discs": "5, 6 & 8 inch · plain or perforated",
        "flap-wheels": "Bench & spindle",
        "flap-discs": "Type 27 / 29 · angle grinders",
        "resin-fibre-discs": "4, 5 & 7 inch · heavy grinding",
        "non-woven-abrasives": "Scuff pads & conditioning wheels",
    }
    sections = []
    for key, heading, intro, slugs in groups:
        items = ""
        for slug in slugs:
            p = by_slug[slug]
            # Give the span of the group, with individual grades on the product page.
            limits = [n for r in p["items"] for n in r["limits"]]
            grade = f"<b>P{min(limits)}–P{max(limits)}</b>" if limits else ""
            if len(p["items"]) == 1 and p["items"][0]["grades"]:
                grade = f"<b>{e(p['items'][0]['grade'])}</b>"
            detail = f"{grade}<span>{e(formats[slug])}</span>"
            items += f'<li id="{p["anchor"]}"><a href="{path(p)}">{e(labels[slug])}{detail}</a>{wa(p["name"], icon=True)}</li>'
        sections.append(
            f"""<article>{photo(key, sizes="(max-width:760px) 90vw, (max-width:940px) 38vw, (max-width:1422px) 29vw, 405px")}<h3>{e(heading)}</h3><p>{e(intro)}</p><ul>{items}</ul></article>"""
        )
    return "".join(sections)


def workshop():
    jobs = [
        (
            "Automotive refinishing",
            "waterproof-sandpaper",
            "Ultra-Fine Wet Sheet",
            "For fine work on clearcoat or headlight lenses, choose waterproof latex paper. For dry primer sanding, match a disc to the extraction holes on your pad.",
            "automotive-sanding",
            "/automotive-paint-sandpaper",
            "Paint stage chart",
        ),
        (
            "Metal fabrication",
            "flap-discs",
            "Flap Disc (T27 / T29)",
            "For weld blending, check the grinder diameter and disc profile. For a satin finish on stainless steel, compare non-woven conditioning pads.",
            "weld-blending",
            "/catalog?app=metal",
            "Metalworking range",
        ),
        (
            "Wood & furniture",
            "wood-wall-sandpaper",
            "Stearated Wood Paper",
            "Use stearated paper to limit clogging on lacquer. For a moulded edge, flexible cloth follows the profile more closely than a flat block.",
            "sanding-wood",
            "/catalog?app=wood",
            "Woodworking range",
        ),
        (
            "Painting & wall prep",
            "wood-wall-sandpaper",
            "Wall Putty Sheet",
            "For dry putty or plaster, use a flat block to keep the pressure even. Choose a finer grade for the final pass and clear dust before priming.",
            "smoothing-plaster",
            "/daily-use-sandpaper",
            "Hand sanding guide",
        ),
    ]
    items = ""
    for heading, slug, name, note, image, url, action in jobs:
        p = by_slug[slug]
        record = next(r for r in p["items"] if r["name"] == name)
        grade = e(record["grade"].replace("-", "–"))
        items += f"""<article><img loading="lazy" src="/assets/images/{image}.webp" width="600" height="400" alt="">
        <div><h3>{e(heading)}</h3><p>{e(note)}</p>
        <div class="specimen">{link(path(p), name)}<strong>{grade}</strong></div>
        <small>{e(record["grain"])} / {e(record["mode"])}</small>
        <a href="{url}">{action} {symbol("next")}</a></div></article>"""
    return items


best_seller = by_slug["p36-sandpaper-sheets"]
home_faq = [
    (
        "Can I request a bulk quote for P36 sheets?",
        "Yes. Select P36 sandpaper sheets and tell us the sheet dimensions, quantity and delivery city. Include any required grain, backing or pack size so we can confirm the specification and price.",
    ),
    (
        "How do I get trade rates?",
        "List each format, size and grit with the quantity required. For resale, include your shop name, delivery PIN code and whether you need assorted packs, full rolls or cartons.",
    ),
    (
        "Can I buy individual sheets?",
        "Yes. We serve retail buyers as well as trade customers. Ask for the pack size and price for your chosen grade.",
    ),
    (
        "Can you supply custom belts?",
        "Share the width and full loop length, the machine model and the material you sand. We can check the backing, joint and dimensions for your application.",
    ),
    (
        "Which grits are in stock?",
        "The ranges describe product applications. Ask us to confirm the exact grade, dimensions, price and current availability before ordering.",
    ),
    (
        "How do I choose an abrasive?",
        "Tell us what you are sanding, what you need to remove and the finish you want. If you have an old sheet or belt, attach a photo of the printed backing when you send your WhatsApp message.",
    ),
]
page(
    "/",
    "Sandpaper & Abrasives Supplier in India | Mahajan Traders",
    "Request prices for P36 sandpaper sheets, emery rolls, belts and discs. Established in 1981, Mahajan Traders supplies industrial buyers across India.",
    fragment("home").format(
        showcase=showcase(),
        sheet_url=path(best_seller),
        sheet_name=e(best_seller["name"]),
        sheet_slug=best_seller["slug"],
        sheet_photo=photo(
            best_seller["image"],
            sizes="(max-width:760px) 90vw, (max-width:1440px) 40vw, 560px",
        ),
        next=symbol("next"),
        search=symbol("search"),
        shop=symbol("shop"),
        tax=symbol("gst"),
        msme=symbol("msme"),
        truck=symbol("truck"),
        gst=biz["gst"],
        udyam=biz["udyam"],
        directory=directory(),
        download=pdf_link(),
        finder=finder(home=True),
        swatches=swatches(),
        retail=symbol("retail"),
        factory=symbol("factory"),
        jobs=workshop(),
        industries=links(industries),
        disc_url=path(by_slug["velcro-sanding-discs"]),
        belt_url=path(by_slug["sanding-belts"]),
        roll_url=path(by_slug["abrasive-cloth-rolls"]),
        quoteform=quotation(buyer=True),
        faq=faq(home_faq, grouped=True),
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
product_guidance = {
    "p36-sandpaper-sheets": [
        "Give the sheet width and length, quantity and delivery PIN code. If your purchase order specifies grain, backing or use with water, confirm these details before ordering.",
        ["waterproof-sandpaper", "wood-wall-sandpaper"],
    ],
    "waterproof-sandpaper": [
        "Tell us the surface and whether you are levelling primer or refining clearcoat. Confirm the wet sanding grade before use.",
        ["velcro-sanding-discs", "sanding-sponges"],
    ],
    "emery-cloth-rolls": [
        "Specify sheet or roll, width and whether the workpiece has curved edges.",
        ["abrasive-cloth-rolls", "sanding-sleeves"],
    ],
    "abrasive-cloth-rolls": [
        "Include roll width, required length, grain and the machine or hand operation.",
        ["emery-cloth-rolls", "sanding-belts"],
    ],
    "sanding-belts": [
        "Measure belt width and full loop length. Include the joint type and wet or dry operation.",
        ["abrasive-cloth-rolls", "sanding-sleeves"],
    ],
    "velcro-sanding-discs": [
        "Check the diameter, hole pattern and whether your pad takes hook and loop or adhesive discs.",
        ["waterproof-sandpaper", "wood-wall-sandpaper"],
    ],
    "flap-wheels": [
        "Specify bench or spindle mounting, wheel diameter, face width and bore or shaft size.",
        ["flap-discs", "non-woven-abrasives"],
    ],
    "flap-discs": [
        "Include grinder size and the Type 27 or Type 29 profile marked on the existing disc.",
        ["flap-wheels", "resin-fibre-discs"],
    ],
    "resin-fibre-discs": [
        "Include diameter, centre hole and the metal you intend to grind.",
        ["flap-discs", "sanding-belts"],
    ],
    "wood-wall-sandpaper": [
        "Distinguish bare wood, lacquer, wall putty and plaster. Tell us whether you need sheets or discs.",
        ["velcro-sanding-discs", "sanding-sponges"],
    ],
    "sanding-sleeves": [
        "Measure diameter and working length. Include whether the holder is cylindrical or tapered.",
        ["sanding-belts", "flap-wheels"],
    ],
    "non-woven-abrasives": [
        "Describe the target finish and give the current pad colour or grade. Pad grades are separate from P-grits.",
        ["flap-wheels", "steel-wool"],
    ],
    "sanding-sponges": [
        "Specify foam, film or mesh, the contact area and the number of abrasive sides for a sponge.",
        ["waterproof-sandpaper", "non-woven-abrasives"],
    ],
    "steel-wool": [
        "Quote the wool number on the pack, including any leading zeros. It is a separate scale from P-grit.",
        ["non-woven-abrasives", "emery-cloth-rolls"],
    ],
}
for p in data:
    tip, pair = product_guidance[p["slug"]]
    name = p["name"]
    featured = p is best_seller
    label = "Our best seller" if featured else "Product specifications"
    caption = (
        "Illustrative image. Confirm the exact sheet and pack with us."
        if featured
        else "From our abrasives range · " + alts[p["image"]]
    )
    specs = (
        "Sheet specifications" if featured else "Grades &amp; applications by industry"
    )
    intro = (
        "A P-grade describes grain size. Two sheets marked P36 can have different backings and abrasive materials."
        if featured
        else "These are reference ranges. Confirm the exact size, grade and availability before ordering."
    )
    specifications = table([p])
    if featured:
        sheet = p["items"][0]
        specifications = f"""<table><thead><tr><th>Grade</th><th>Format</th><th>For a quote</th><th>Confirm before ordering</th></tr></thead>
        <tbody><tr><td data-label="Grade">{e(sheet["grade"])}</td><td data-label="Format">Sandpaper sheets</td>
        <td data-label="For a quote">Width × length, number of sheets and delivery PIN code</td>
        <td data-label="Confirm before ordering">Grain, backing, wet or dry compatibility, pack size and availability</td></tr></tbody></table>"""
    questions = [
        (
            "What should I specify when ordering "
            + (name if featured else name.lower())
            + "?",
            tip,
        )
    ]
    if featured:
        questions.append(
            (
                "Is P36 suitable for routine firearm cleaning?",
                "P36 is a coarse abrasive that can damage finished surfaces. For cleaning and maintenance, follow the firearm manufacturer’s instructions and consult a licensed gunsmith.",
            )
        )
    body = f"""<section class="hero"><div><small>{label}</small><h1>{e(name)}</h1><p>{e(p["description"])}</p>{wa(name)} {link("/contact?category=" + p["slug"] + "#quick-inquiry", "Detailed quote", "btn outline")}<p>{call} · {mail}</p></div><figure>{photo(p["image"], True)}<figcaption>{caption}</figcaption></figure></section><section><h2>{specs}</h2><p>{intro}</p>{specifications}<p><a href="/catalog#technical-diagrams">Dimensions and technical diagrams →</a></p></section>
<section>{faq(questions)}</section><section><h2>Related products</h2><div class="links">{links({by_slug[j]["name"]: path(by_slug[j]) for j in pair})}</div></section>"""
    page(
        path(p),
        name + " | Mahajan Traders",
        "Request a P36 sandpaper sheets quote from Mahajan Traders in Ghaziabad. Specify sheet size, quantity and destination for wholesale supply across India."
        if featured
        else f"Compare {name.lower()} for your workshop. {tip}",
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
    f"""<small>Knowledge Centre</small><h1>Sandpaper grit guide</h1><p>Higher P numbers mean finer abrasive grains. Start with the least aggressive grade that removes the defect. Test on scrap and inspect the scratch pattern before changing grades.</p><section><h2>Grit chart by task</h2>{table([by_slug[key] for key in ("p36-sandpaper-sheets", "waterproof-sandpaper", "sanding-belts", "wood-wall-sandpaper")])}</section>
<section><h2>Choosing a backing</h2><p>Flexible cloth follows curves. Paper works well on flat surfaces. For wet sanding, check the waterproof rating of the backing and use equipment rated for wet work.</p>
<div class="links">{links({"Waterproof sandpaper": path(by_slug["waterproof-sandpaper"]), "Automotive sanding": "/automotive-paint-sandpaper", "Woodworking and home repairs": "/daily-use-sandpaper", "Industrial abrasives and belt joints": "/catalog#technical-diagrams"})}</div></section>""",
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
    for rel in [
        "sitemap.xml",
        "robots.txt",
        "catalogue.pdf",
        "assets/brand.webp",
        "assets/brand-small.webp",
        mobile_plate,
    ]:
        shutil.copy(out / rel, rel)
    for image in (out / "assets/images").glob("*-[0-9]*.webp"):
        shutil.copy(image, "assets/images")
