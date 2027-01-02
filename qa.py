import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from lxml import etree, html
from playwright.sync_api import sync_playwright

root = Path("dist")
docs = {
    "/"
    + str(f.relative_to(root).with_suffix("")).removesuffix("index"): html.fromstring(
        f.read_text()
    )
    for f in root.rglob("*.html")
}
urls = {
    urlsplit(s).path
    for s in etree.parse("dist/sitemap.xml").xpath('//*[local-name()="loc"]/text()')
}
assert urls == docs.keys() - {"/404"}
assert "https://mahajansandpaper.com/sitemap.xml" in Path("dist/robots.txt").read_text()
for attr in ["//title/text()", '//meta[@name="description"]/@content']:
    assert len({d.xpath(attr)[0] for d in docs.values()}) == len(docs)
for route, d in docs.items():
    assert len(d.xpath("//h1")) == 1
    assert d.xpath('//link[@rel="canonical"]/@href') == [
        "https://mahajansandpaper.com" + route
    ]
    assert json.loads(d.xpath('//script[@type="application/ld+json"]/text()')[0])[
        "@graph"
    ]
    for s in d.xpath("//a/@href|//img/@src|//link/@href|//script/@src"):
        u = urlsplit(s)
        if u.scheme:
            if u.scheme == "tel":
                assert s == "tel:+919711007729"
            if u.scheme == "mailto":
                assert u.path == "bhavika1tb@gmail.com"
            if u.hostname == "wa.me":
                assert u.path == "/919711007729"
            continue
        target = u.path or route
        assert target in docs or (root / target.lstrip("/")).is_file(), (route, s)
        if u.fragment:
            assert docs[target].xpath("//*[@id=$id]", id=u.fragment), (route, s)
print("HTML and sitemap checks passed", len(urls))
base = "http://127.0.0.1:8091"
with sync_playwright() as w:
    b = w.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    p = b.new_page()
    errors = []
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    for route in sorted(urls):
        assert p.goto(base + route).status == 200
        for width in [320, 375, 390, 430, 768, 1024, 1280, 1440]:
            p.set_viewport_size({"width": width, "height": 850})
            overflow = p.evaluate("document.documentElement.scrollWidth-innerWidth")
            if overflow:
                errors.append((route, width, overflow))
        if route in [
            "/",
            "/catalog",
            "/contact",
            "/products/waterproof-sandpaper",
            "/products/p36-sandpaper-sheets",
            "/punjab",
            "/grit-guide",
            "/automotive-paint-sandpaper",
        ]:
            p.add_script_tag(path=os.getenv("AXE", "node_modules/axe-core/axe.min.js"))
            for size in [390, 1440]:
                p.set_viewport_size({"width": size, "height": 850})
                violations = p.evaluate(
                    "async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes.length,v.nodes[0].target])"
                )
                print(route, size, violations)
                if violations:
                    errors.append((route, size, violations))
    print("layout, console, accessibility", errors)
    p.goto(base + "/")
    p.wait_for_selector("#count")
    assert p.evaluate(
        "async () => {await document.fonts.ready; return ['Oswald','Archivo'].every(name=>[...document.fonts].some(f=>f.family===name && f.status==='loaded'))}"
    )
    for width in [320, 375, 390, 430, 768, 1024, 1280, 1440]:
        p.set_viewport_size({"width": width, "height": 850})
        assert p.evaluate("""() => {
            const frame = document.querySelector('.sample > div').getBoundingClientRect()
            return [...document.querySelectorAll('.pin')].every(pin=>{
                const rect=pin.getBoundingClientRect()
                return rect.left>=frame.left && rect.right<=frame.right &&
                        rect.top>=frame.top && rect.bottom<=frame.bottom
            })
        }"""), width
        assert p.evaluate("""() => {
          const rect = selector => document.querySelector(selector).getBoundingClientRect()
          const label = rect("#finder .wide"), count = rect("#count")
          return count.top >= label.bottom && [...document.querySelectorAll(".pin")].every(pin=>{
            const box=pin.getBoundingClientRect()
            return document.elementFromPoint(box.left+box.width/2,box.top+box.height/2)?.closest("a") === pin
          })
        }"""), width
    assert p.locator(".families [aria-label^='WhatsApp quote for']").count() == 14
    product_paths = {x for x in urls if x.startswith("/products/")}
    assert (
        set(
            p.locator(".families li a:first-child").evaluate_all(
                "links => links.map(a => a.pathname)"
            )
        )
        == product_paths
    )
    assert p.locator(".pin").count() == 4
    for size in (320, 1440):
        p.set_viewport_size({"width": size, "height": 900})
        p.locator('label[for="disc-guide"]').click()
        for diagram in ("disc", "belt", "roll"):
            assert p.locator(".diagram." + diagram).is_visible()
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            p.keyboard.press("ArrowRight")
    p.fill("#finder [name=q]", "P1000")
    assert p.locator("#results a").count() == 3
    p.click("#finder [type=reset]")
    p.wait_for_selector("#results a", state="detached")
    for width in (320, 1440):
        p.set_viewport_size({"width": width, "height": 900})
        p.fill("#finder [name=q]", "waterproof 600 grit")
        p.click('[data-grit="1200"]')
        assert p.input_value("#finder [name=q]") == "waterproof"
        assert p.input_value("#finder [name=grit]") == "1200"
        assert p.locator("#results a").count() == 1
        assert "P800–P5000" in p.locator("#results small").inner_text()
        p.click(".refine summary")
        p.select_option("#finder [name=app]", "auto")
        assert "1 specification" in p.locator("#count").inner_text()
        p.click(".refine summary")
        p.click('[data-grit="40"]')
        assert p.is_visible("#empty")
        p.click("#finder [type=reset]")
        p.wait_for_selector("#empty", state="hidden")
        assert not p.locator(".grades [aria-current]").count()
        assert (
            p.locator("#count").inner_text() == "14 product groups · 30 specifications"
        )
    p.evaluate("window.open=url=>window.draft=url")
    p.click('[data-grit="36"]')
    assert (
        p.locator("#results a").first.get_attribute("href")
        == "/products/p36-sandpaper-sheets"
    )
    p.click("[data-quote-sheet]")
    assert p.input_value('#quote [name="Category"]') == "p36-sandpaper-sheets"
    assert p.input_value('#quote [name="Product"]') == "P36 Sandpaper Sheets"
    assert p.input_value('#quote [name="Grit"]') == "P36"
    p.fill('#quote [name="Quantity"]', "25 sheets")
    p.select_option("#quote [name=Category]", "sanding-belts")
    assert not p.input_value('#quote [name="Product"]') and not p.input_value(
        '#quote [name="Grit"]'
    )
    assert p.input_value('#quote [name="Quantity"]') == "25 sheets"
    for buyer in ("Retail", "Wholesale", "Dealership"):
        p.click(f'[data-buyer="{buyer}"]')
        assert p.input_value('#quote [name="Enquiry type"]') == buyer
    p.select_option("#quote [name=Category]", "sanding-belts")
    p.click("#quote button")
    message = parse_qs(urlsplit(p.evaluate("window.draft")).query)["text"][0]
    assert "Enquiry type: Dealership" in message and "Sanding Belts" in message
    p.goto(base + "/products/p36-sandpaper-sheets")
    p.get_by_text("Detailed quote", exact=True).click()
    p.evaluate("window.open=url=>window.draft=url")
    p.click("#quote button")
    message = parse_qs(urlsplit(p.evaluate("window.draft")).query)["text"][0]
    assert "Product: P36 Sandpaper Sheets" in message and "Grit: P36" in message
    p.goto(base + "/catalog")
    p.wait_for_selector("#count")
    p.fill("[name=q]", "waterproof 1200 grit")
    assert p.locator("tbody tr[data-group]:visible").count() == 3
    p.select_option("[name=app]", "auto")
    p.reload()
    p.wait_for_selector("#count")
    assert p.locator("tbody tr[data-group]:visible").count() == 1
    p.fill("[name=q]", "zzzz")
    assert p.is_visible("#empty")
    p.click("button[type=reset]")
    p.wait_for_selector("#empty", state="hidden")
    assert p.locator("tbody tr[data-group]:visible").count() == 30
    p.set_viewport_size({"width": 320, "height": 700})
    p.focus("#toggle")
    p.keyboard.press("Enter")
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.textContent") == "Home"
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.textContent") == "Products"
    p.keyboard.press("Enter")
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.pathname") == "/catalog"
    with p.expect_navigation(url=base + "/catalog"):
        p.keyboard.press("Enter")
    p.goto(base + "/contact?category=waterproof-sandpaper")
    p.evaluate("window.open=url=>window.draft=url")
    p.fill("[name=Mobile]", "123")
    assert not p.evaluate('document.querySelector("#quote").checkValidity()')
    p.fill("[name=Mobile]", "")
    p.fill("[name=Requirements]", "A & B + 50%")
    p.click("#quote button")
    draft = urlsplit(p.evaluate("window.draft"))
    assert (
        draft.hostname == "wa.me" and "A & B + 50%" in parse_qs(draft.query)["text"][0]
    )
    missing = p.request.get(base + "/missing-page")
    assert missing.status == 404 and "Page not found" in missing.text()
    print("Browser flow checks passed")
    assert not errors, errors
