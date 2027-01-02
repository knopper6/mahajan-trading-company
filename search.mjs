const aliases = [
  [/\bdefense\b/g, "defence"],
  [/\bsand\s*papers?\b/g, "sandpaper"],
  [/\bwater\s*proof\b/g, "waterproof"],
  [/\bdisks?\b|\bdiscs\b/g, "disc"],
  [/\bfiber/g, "fibre"],
  [/aluminum/g, "aluminium"],
  [/\bsic\b/g, "silicon carbide"],
  [/\b(alox|ao)\b/g, "aluminium oxide"],
  [/\b(auto(motive)?|car)\b/g, "car"],
  [/\bss\b/g, "stainless steel"],
  [/\bwoodworking/g, "wood"],
  [/\bemery paper/g, "emery"],
];
function normal(s) {
  let v = s
    .toLowerCase()
    .replace(/[-/&,().]+/g, " ")
    .replace(/\s+/g, " ");
  for (const [pattern, value] of aliases) v = v.replace(pattern, value);
  return v
    .replace(/\b(belt|sheet|roll|wheel|sponge|pad|sleeve)s\b/g, "$1")
    .trim();
}
export function matches(
  p,
  r,
  { q = "", grit = "", category = "", app = "", grain = "", mode = "" } = {},
) {
  if (
    (category && p.slug !== category) ||
    (app && app !== r.app) ||
    (grain && !r.grain.includes(grain)) ||
    (mode && !r.mode.includes(mode))
  )
    return false;
  const raw = q
    .trim()
    .toLowerCase()
    .replace(/type\s*(27|29)/g, "t$1")
    .replace(/non[- ]woven/g, "non woven");
  if (/\d[.,]\d|^-\d|\bp--|\d-\d/.test(raw)) return false;
  const numbers = [];
  const words = normal(
    raw.replace(/\b(?:p\s*-?\s*)?(\d+)\s*(?:grits?)?\b/g, (_, n) => {
      numbers.push(n);
      return " ";
    }),
  );
  if (grit) numbers.push(String(grit));
  if (
    (raw && !numbers.length && !words) ||
    numbers.length > 2 ||
    new Set(numbers).size > 1
  )
    return false;
  if (numbers.length) {
    const n = numbers[0];
    if (n === "0000") {
      if (p.slug !== "steel-wool") return false;
    } else if (
      !/^[1-9]\d{0,3}$/.test(n) ||
      !(r.grades.length
        ? r.grades.includes(+n)
        : r.limits.length === 2 && +n >= r.limits[0] && +n <= r.limits[1])
    )
      return false;
  }
  const text = normal(
    [
      p.name,
      p.slug,
      r.name,
      r.use,
      r.grain,
      r.backing,
      r.mode,
      r.note,
      r.app,
      r.grade.match(/[a-z]{2}/i) ? r.grade : "",
      r.app === "auto"
        ? "automotive"
        : r.app === "hand"
          ? "household daily use"
          : r.app === "metal"
            ? "fabrication industrial engineering"
            : "",
      p.items.length === 1 ? p.description : "",
    ].join(" "),
  );
  return words.split(" ").every((word) => text.includes(word));
}
