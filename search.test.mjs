import test from "node:test";
import assert from "node:assert/strict";
import { matches } from "./search.mjs";
import products from "./products.json" with { type: "json" };
const find = (q, f = {}) =>
  products.flatMap((p) =>
    p.items.filter((r) => matches(p, r, { q, ...f })).map((r) => r.name),
  );
for (const q of ["P1000", "p1000", "1000", "P-1000", "1000 grit", "P1200"]) {
  test(q, () => {
    const result = find(q);
    for (const name of [
      "Wet/Dry Sheet",
      "Ultra-Fine Wet Sheet",
      "Waterproof Sheet",
      "Foam Sanding Sponge",
    ])
      assert.ok(result.includes(name));
  });
}
test("limits", () => {
  for (const n of [59, 60, 5000, 5001])
    assert.equal(
      find(String(n)).includes("Waterproof Sheet"),
      n >= 60 && n <= 5000,
    );
});
test("invalid", () => {
  for (const q of [
    "0",
    "-1000",
    "P--1000",
    "10.5",
    "100000",
    "P12x",
    "@@",
    "P100 P200",
  ])
    assert.deepEqual(find(q), [], q);
});
test("combined", () => {
  assert.deepEqual(
    find("waterproof 1200 grit", {
      app: "auto",
      grain: "Silicon Carbide",
      mode: "Wet",
    }),
    ["Ultra-Fine Wet Sheet"],
  );
  assert.deepEqual(
    find("waterproof", {
      grit: "1200",
      mode: "Dry",
      category: "sanding-belts",
    }),
    [],
  );
});
test("aliases and partial", () => {
  assert.ok(find("fiber disk").length);
  assert.ok(find("aluminum velc").length);
  assert.ok(find("SiC latex").length);
});
test("explicit grades take priority", () => {
  const p = products[0];
  assert.equal(
    matches(p, { ...p.items[0], grades: [60, 80] }, { q: "70" }),
    false,
  );
});
test("every product suggestion finds its group", () => {
  for (const p of products)
    assert.ok(
      p.items.some((r) => matches(p, r, { q: p.name })),
      p.name,
    );
});

test("P36 sheets are listed before broader grit ranges", () => {
  for (const q of [
    "P36",
    "P-36",
    "36 grit",
    "36 grit sheets",
    "p36 sand paper",
    "P36 defense",
    "ammunition manufacturer",
  ]) {
    assert.equal(find(q)[0], "P36 Sandpaper Sheets", q);
  }
  assert.deepEqual(find("", { grit: "36", app: "defence" }), [
    "P36 Sandpaper Sheets",
  ]);
  assert.ok(find("P36").includes("Emery Cloth Roll"));
});
test("P36 sheets only match their exact grade and confirmed details", () => {
  for (const f of [
    { grit: "35" },
    { grit: "37" },
    { mode: "Wet" },
    { grain: "Aluminium Oxide" },
    { app: "firearm" },
  ]) {
    assert.deepEqual(find("", { category: "p36-sandpaper-sheets", ...f }), []);
  }
});
