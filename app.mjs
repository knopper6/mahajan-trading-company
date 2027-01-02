import { matches } from "./search.mjs";
const $ = (s) => document.querySelector(s);
const all = (s) => [...document.querySelectorAll(s)];
const params = new URLSearchParams(location.search);
const ga = $("meta[name=ga4]")?.content;
function track(event, fields = {}) {
  if (ga) window.gtag("event", event, fields);
}
if (ga) {
  window.dataLayer = [];
  window.gtag = function () {
    window.dataLayer.push(arguments);
  };
  const script = document.createElement("script");
  script.src = "https://www.googletagmanager.com/gtag/js?id=" + ga;
  window.gtag("js", new Date());
  window.gtag("config", ga, {
    page_location: location.origin + location.pathname,
    page_referrer: "",
    allow_google_signals: false,
  });
  document.head.append(script);
  if (location.pathname.startsWith("/products/")) track("product_view");
}
document.addEventListener("click", (event) => {
  if (!(event.target instanceof Element)) return;
  const a = event.target.closest("a");
  if (!a) return;
  for (const [prefix, name] of Object.entries({
    "tel:": "phone_click",
    "mailto:": "email_click",
    "https://wa.me/": "whatsapp_click",
    "/catalogue.pdf": "catalogue_download",
  })) {
    if (a.getAttribute("href").startsWith(prefix)) track(name);
  }
});
const toggle = $("#toggle"),
  nav = $("#nav");
function closeMenu() {
  nav.classList.remove("open");
  toggle.setAttribute("aria-expanded", "false");
  all("#nav details").forEach((d) => (d.open = false));
}
toggle.onclick = () => {
  if (nav.classList.contains("open")) closeMenu();
  else {
    nav.classList.add("open");
    toggle.setAttribute("aria-expanded", "true");
  }
};
for (const d of all("#nav details"))
  d.ontoggle = () => {
    if (d.open)
      all("#nav details")
        .filter((x) => x !== d)
        .forEach((x) => (x.open = false));
  };
for (const type of ["click", "focusin"])
  document.addEventListener(type, (e) => {
    if (!(e.target instanceof Element)) return;
    if (
      !e.target.closest("header") ||
      (type === "click" && e.target.closest("header a"))
    )
      closeMenu();
    else if (!e.target.closest("details"))
      all("#nav details").forEach((d) => (d.open = false));
  });
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  const open = $("#nav details[open]");
  if (open) {
    open.open = false;
    open.querySelector("summary").focus();
  } else if (nav.classList.contains("open")) {
    closeMenu();
    toggle.focus();
  }
});
const form = $("#quote");
if (form) {
  const category = form.elements.Category;
  if (params.get("category")) category.value = params.get("category");
  const product = form.elements.Product;
  const notes = form.elements.Requirements;
  const update = () => {
    product.setCustomValidity("");
    form.querySelector("[role=status]").textContent = "";
  };
  form.oninput = update;
  const grit = form.elements.Grit;
  const sheet = form.dataset.sheet;
  const grade = form.dataset.grade;
  const sheetName = [...category.options].find((o) => o.value === sheet)?.text;
  if (sheet && sheetName && grade) {
    const chooseSheet = () => {
      category.value = sheet;
      product.value = sheetName;
      grit.value = grade;
      update();
    };
    if (category.value === sheet) chooseSheet();
    for (const link of all("[data-quote-sheet]")) {
      if (link.dataset.quoteSheet === sheet)
        link.addEventListener("click", chooseSheet);
    }
    category.addEventListener("change", () => {
      if (category.value === sheet) chooseSheet();
      else if (product.value === sheetName) {
        product.value = "";
        if (grit.value === grade) grit.value = "";
      }
    });
  }
  for (const link of all("[data-buyer]")) {
    link.addEventListener("click", () => {
      form.elements["Enquiry type"].value = link.dataset.buyer;
      update();
    });
  }
  form.onsubmit = (e) => {
    e.preventDefault();
    if (!category.value && !product.value.trim() && !notes.value.trim()) {
      product.setCustomValidity(
        "Choose a group, name a product or describe your requirements.",
      );
      product.reportValidity();
      return;
    }
    if (form.dataset.busy) return;
    const fields = new FormData(form);
    if (category.value) {
      const name = category.selectedOptions[0].textContent;
      if (name === product.value) fields.delete("Category");
      else fields.set("Category", name);
    }
    const lines = [...fields]
      .filter(([, v]) => String(v).trim())
      .map(([k, v]) => k + ": " + String(v).trim());
    const body = encodeURIComponent(
      [
        "Hello Mahajan Traders,",
        "",
        "I would like a quotation for the following:",
        "",
        ...lines,
        "",
        "Please share your best price and availability.",
      ].join("\n"),
    );
    const email = e.submitter?.value === "email";
    form.dataset.busy = "1";
    setTimeout(() => delete form.dataset.busy, 1800);
    track("quote_request", { method: email ? "email" : "whatsapp" });
    track(email ? "email_click" : "whatsapp_click");
    form.querySelector("[role=status]").textContent =
      "Opening a draft. Check the details and send it in your app.";
    if (email)
      location.href =
        "mailto:" +
        form.dataset.email +
        "?subject=Quotation%20request&body=" +
        body;
    else
      window.open(
        "https://wa.me/" + form.dataset.phone + "?text=" + body,
        "_blank",
        "noopener,noreferrer",
      );
  };
}
const finder = $("#finder");
if (finder) {
  const home = $("#results");
  for (const field of finder.elements)
    if (field.name && params.has(field.name))
      field.value = params.get(field.name);
  const rows = all("[data-group]");
  const grades = all("[data-grit]");
  const refine = finder.querySelector(".refine");
  if (
    refine &&
    [...refine.querySelectorAll("input,select")].some((field) => field.value)
  )
    refine.open = true;
  let timer;
  fetch("/products.json")
    .then((r) => r.json())
    .then((data) => {
      function filter(send = false) {
        const f = Object.fromEntries(
          [...new FormData(finder)].map(([key, value]) => [key, String(value)]),
        );
        const url = new URLSearchParams(Object.entries(f).filter(([, v]) => v));
        if (!home)
          history.replaceState(
            null,
            "",
            location.pathname + (url.size ? "?" + url : "") + location.hash,
          );
        const found = new Map();
        let total = 0;
        for (const p of data) {
          const idx = p.items.flatMap((r, i) => (matches(p, r, f) ? [i] : []));
          if (idx.length) found.set(p.slug, idx);
          total += idx.length;
        }
        if (!home)
          for (const row of rows) {
            const ids = found.get(row.dataset.group);
            row.hidden =
              !ids ||
              (row.hasAttribute("data-index") &&
                !ids.includes(+row.dataset.index));
          }
        $("#empty").hidden = !!total;
        $("#count").textContent =
          found.size +
          " product group" +
          (found.size === 1 ? "" : "s") +
          " · " +
          total +
          " specification" +
          (total === 1 ? "" : "s");
        const hits = data.filter((p) => found.has(p.slug));
        $("#suggestions").replaceChildren(
          ...hits.map((p) => new Option(p.name, p.name)),
        );
        if (home) {
          home.replaceChildren();
          for (const grade of grades) {
            if (grade.dataset.grit === f.grit)
              grade.setAttribute("aria-current", "true");
            else grade.removeAttribute("aria-current");
          }
          if (refine) {
            const count = [...refine.querySelectorAll("input,select")].filter(
              (field) => field.value,
            ).length;
            refine.querySelector("summary").textContent = count
              ? "Filters (" + count + ")"
              : "More filters";
          }
          for (const p of url.size ? hits : []) {
            const a = document.createElement("a");
            a.href = "/products/" + p.slug;
            a.textContent = p.name;
            const specs = document.createElement("small");
            const ranges = found
              .get(p.slug)
              .map((i) => p.items[i].grade.replace("-", "–"));
            specs.textContent = [...new Set(ranges)].join(" · ");
            a.append(specs);
            home.append(a);
          }
        } else $("table").hidden = !total;
        if (send) {
          clearTimeout(timer);
          timer = setTimeout(() => {
            if (f.q) track("product_search", { result_count: total });
            if (!total) track("zero_search_results");
            if (url.size > Number(!!f.q)) track("filter_usage");
          }, 550);
        }
      }
      for (const grade of grades) {
        grade.addEventListener("click", (event) => {
          if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
            return;
          event.preventDefault();
          const { q, grit } = finder.elements;
          // Replace only the P-grade and retain product terms and other filters.
          q.value = q.value
            .replace(/\b(?:p\s*-?\s*)?\d+(?:\s*grits?)?\b/gi, " ")
            .replace(/\s+/g, " ")
            .trim();
          grit.value =
            grit.value === grade.dataset.grit ? "" : grade.dataset.grit;
          filter(true);
        });
      }
      finder.oninput = (event) => {
        if (
          home &&
          event.target === finder.elements.q &&
          /\d/.test(event.target.value)
        )
          finder.elements.grit.value = "";
        filter(true);
      };
      finder.onreset = () => setTimeout(() => filter(), 0);
      if (!home)
        finder.onsubmit = (e) => {
          e.preventDefault();
          filter(true);
          $("#count").scrollIntoView();
        };
      filter();
    })
    .catch(
      () =>
        ($("#count").textContent =
          "Search could not load. Reload or browse the product directory."),
    );
}
