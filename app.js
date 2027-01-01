/* Mahajan Trading Company — Progressive Enhancement Script
 * Mobile nav disclosure, live FlexiCut catalog filter, and WhatsApp/Email inquiry builder.
 */
(function () {
  "use strict";

  var PHONE_E164 = "919711007729";
  var EMAIL = "bhavika1tb@gmail.com";

  /* 1. Mobile navigation disclosure */
  var menuBtn = document.querySelector("[data-menu-toggle]");
  var nav = document.getElementById("primary-nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var expanded = menuBtn.getAttribute("aria-expanded") === "true";
      menuBtn.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
      menuBtn.setAttribute("aria-label", expanded ? "Open menu" : "Close menu");
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        menuBtn.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
        menuBtn.focus();
      }
    });
  }

  /* 2. Catalog technical spec table filter */
  var specSearch = document.querySelector("[data-spec-search]");
  var specCategory = document.querySelector("[data-spec-category]");
  var specGrain = document.querySelector("[data-spec-grain]");
  var specCount = document.querySelector("[data-spec-count]");
  var specReset = document.querySelector("[data-spec-reset]");
  var specRows = Array.prototype.slice.call(
    document.querySelectorAll("[data-spec-row]")
  );

  function filterSpecs() {
    if (!specRows.length) return;
    var q = specSearch ? specSearch.value.trim().toLowerCase() : "";
    var cat = specCategory ? specCategory.value : "";
    var grain = specGrain ? specGrain.value : "";
    var visible = 0;

    specRows.forEach(function (row) {
      var matchCat = !cat || row.getAttribute("data-category") === cat;
      var rowGrain = (row.getAttribute("data-grain") || "").toLowerCase();
      var matchGrain = !grain || rowGrain.indexOf(grain.toLowerCase()) !== -1;
      var text = row.textContent.toLowerCase();
      var matchQ = !q || text.indexOf(q) !== -1;
      var show = matchCat && matchGrain && matchQ;
      row.hidden = !show;
      if (show) visible++;
    });

    if (specCount) {
      specCount.textContent =
        "Showing " + visible + " of " + specRows.length + " product grades";
    }
  }

  if (specRows.length) {
    if (specSearch) specSearch.addEventListener("input", filterSpecs);
    if (specCategory) specCategory.addEventListener("change", filterSpecs);
    if (specGrain) specGrain.addEventListener("change", filterSpecs);
    if (specReset) {
      specReset.addEventListener("click", function () {
        if (specSearch) specSearch.value = "";
        if (specCategory) specCategory.value = "";
        if (specGrain) specGrain.value = "";
        filterSpecs();
      });
    }
    filterSpecs();
  }

  /* 3. Quick WhatsApp & Email inquiry builder */
  var forms = Array.prototype.slice.call(
    document.querySelectorAll("[data-inquiry-form]")
  );

  function buildMessage(form) {
    var get = function (name) {
      var el = form.elements[name];
      return el ? el.value.trim() : "";
    };
    var lines = ["Hello Mahajan Trading Company,"];
    var product = get("product");
    var grit = get("grit");
    var qty = get("quantity");
    var state = get("location");
    var name = get("name");
    var phone = get("phone");
    var notes = get("notes");

    lines.push("I would like a quote and dispatch details:");
    if (product) lines.push("• Product / Use: " + product);
    if (grit) lines.push("• Grit / Size: " + grit);
    if (qty) lines.push("• Quantity: " + qty);
    if (state) lines.push("• Delivery City / State: " + state);
    if (name) lines.push("• Name: " + name);
    if (phone) lines.push("• Contact Phone: " + phone);
    if (notes) lines.push("• Notes: " + notes);
    lines.push("Please share rate and availability. Thank you.");
    return lines.join("\n");
  }

  forms.forEach(function (form) {
    var statusEl = form.querySelector("[data-form-status]");
    var emailBtn = form.querySelector("[data-email-send]");
    var phoneInput = form.elements["phone"];

    function validate() {
      var valid = true;
      var productEl = form.elements["product"];
      if (productEl && !productEl.value.trim()) {
        productEl.setAttribute("aria-invalid", "true");
        valid = false;
      } else if (productEl) {
        productEl.removeAttribute("aria-invalid");
      }

      if (phoneInput && phoneInput.value.trim()) {
        var digits = phoneInput.value.replace(/\D/g, "");
        if (digits.length < 10) {
          phoneInput.setAttribute("aria-invalid", "true");
          if (statusEl) {
            statusEl.textContent =
              "Phone number looks short. Enter a 10-digit mobile number or leave it blank.";
          }
          return false;
        }
        phoneInput.removeAttribute("aria-invalid");
      }
      if (!valid && statusEl) {
        statusEl.textContent =
          "Select a product or application so we can quote the right grit and rate.";
      } else if (statusEl) {
        statusEl.textContent = "";
      }
      return valid;
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!validate()) return;
      var text = buildMessage(form);
      var url =
        "https://wa.me/" + PHONE_E164 + "?text=" + encodeURIComponent(text);
      window.open(url, "_blank", "noopener,noreferrer");
      if (statusEl) {
        statusEl.textContent =
          "Opening WhatsApp with your prepared inquiry to +91 97110 07729.";
      }
    });

    if (emailBtn) {
      emailBtn.addEventListener("click", function () {
        if (!validate()) return;
        var product = form.elements["product"]
          ? form.elements["product"].value.trim()
          : "Sandpaper & Abrasives";
        var subject =
          "Sandpaper Quote Inquiry — " +
          product +
          " (Mahajan Trading Company)";
        var body = buildMessage(form);
        var mailto =
          "mailto:" +
          EMAIL +
          "?subject=" +
          encodeURIComponent(subject) +
          "&body=" +
          encodeURIComponent(body);
        window.location.href = mailto;
        if (statusEl) {
          statusEl.textContent =
            "Opening your email client addressed to " + EMAIL + ".";
        }
      });
    }
  });
})();
