/* Pizza dough calculator — a port of the dataviewjs block in the vault's
   "Pizza Dough Calculator" note. The site never executes code from notes, so
   the formula lives in both places: change one, change the other. */

const HYDRATION = {
  "Neapolitan": { min: 55, max: 62, default: 58 },
  "New York":   { min: 60, max: 70, default: 60 },
  "Detroit":    { min: 70, max: 80, default: 70 },
};
const WEIGHT = {
  "Regular": { min: 200, max: 280, step: 10, default: 260 },
  "Large":   { min: 290, max: 400, step: 10, default: 320 },
};
const PROOF_HOURS = {
  "Short":   { min: 1,  max: 7,  default: 4 },
  "Regular": { min: 8,  max: 24, default: 24 },
  "Long":    { min: 25, max: 48, default: 36 },
};
const YEAST = { instantYeast: "Instant dried", activeYeast: "Active dried", freshYeast: "Fresh" };
const SALT = [2, 2.1, 2.2, 2.3, 2.4, 2.5];
const MAX_PIZZAS = 20;
const FRIDGE = 5;

export const DEFAULTS = {
  pizzaType: "Neapolitan", pizzaSize: "Regular", proofType: "Room", proofLength: "Regular",
  numPizzas: 1, doughWeight: 260, hydration: 58, salt: 2.2,
  proofTime: 24, proofTemp: 20, yeastType: "instantYeast",
};

/* ================================ the math ================================ */

function yeastGrams(flour, s) {
  const degrees = s.proofTemp - 13;
  const hours = s.proofTime - 8;
  const base = flour / (91 + Math.sqrt(flour));
  const forType = (grams, instant = 1) =>
    grams * ({ activeYeast: 1.25, freshYeast: 3 }[s.yeastType] || instant);

  let grams;
  if (s.proofType === "Cold") {
    grams = forType(base * 0.23 * 0.98 ** hours);
  } else if (s.proofLength === "Short") {
    grams = forType(base * 0.81 ** degrees * 0.69 ** hours, 0.75);
  } else {
    grams = forType(base * 0.81 ** degrees * 0.899 ** hours);
    if (s.proofLength === "Long") grams *= (s.proofTime / 24) ** 2;
  }
  return Math.round((grams + Number.EPSILON) * 10000) / 10000;
}

export function calculate(s) {
  const total = s.numPizzas * s.doughWeight;
  const flourRaw = total / (1 + s.hydration / 100);
  const flour = Math.round(flourRaw);
  return {
    total,
    flour,
    water: Math.round(flour * (s.hydration / 100)),
    salt: Math.round(flour * (s.salt / 100)),
    yeast: yeastGrams(flourRaw, s),
  };
}

/* Set one field and settle whatever depends on it. */
export function change(s, key, value) {
  const next = { ...s, [key]: value };
  const settle = (field, range) => {
    if (next[field] < range.min || next[field] > range.max) next[field] = range.default;
  };
  if (key === "pizzaType") settle("hydration", HYDRATION[value]);
  if (key === "pizzaSize") settle("doughWeight", WEIGHT[value]);
  if (key === "proofType") {
    if (value === "Cold") {
      next.proofLength = "Long";
      next.proofTemp = FRIDGE;
    } else if (next.proofTemp === FRIDGE) {
      next.proofTemp = 20;
    }
  }
  if (key === "proofType" || key === "proofLength") {
    next.proofTime = PROOF_HOURS[next.proofLength].default;
  }
  return next;
}

/* ================================= the UI ================================= */

function steps({ min, max, step = 1 }) {
  const out = [];
  for (let v = min; v <= max; v += step) out.push(v);
  return out;
}

const degrees = (c) => `${c}°C / ${Math.round(c * 9 / 5 + 32)}°F`;

function fields(s) {
  const cold = s.proofType === "Cold";
  const same = (values, text = String) => values.map((v) => [v, text(v)]);
  return [
    ["pizzaType", "Style", same(Object.keys(HYDRATION))],
    ["pizzaSize", "Size", same(Object.keys(WEIGHT))],
    ["doughWeight", "Dough per pizza", same(steps(WEIGHT[s.pizzaSize]), (v) => `${v} g`)],
    ["hydration", "Hydration", same(steps(HYDRATION[s.pizzaType]), (v) => `${v}%`)],
    ["salt", "Salt", same(SALT, (v) => `${v.toFixed(1)}%`)],
    ["yeastType", "Yeast", Object.entries(YEAST)],
    ["proofType", "Proof", [["Room", "Room temp"], ["Cold", "Cold (fridge)"]]],
    ["proofLength", "Proof length",
      same(cold ? ["Long"] : Object.keys(PROOF_HOURS),
           (v) => `${v} ${PROOF_HOURS[v].min}–${PROOF_HOURS[v].max} h`), cold],
    ["proofTime", "Proof time", same(steps(PROOF_HOURS[s.proofLength]), (v) => `${v} h`)],
    ["proofTemp", "Proof temp",
      cold ? [[FRIDGE, "4–7°C/40–45°F"]] : same(steps({ min: 13, max: 33 }), degrees), cold],
  ];
}

function controlsHTML(s) {
  return fields(s).map(([key, name, options, locked]) => `
    <label class="dough-field">
      <span class="eyebrow">${name}</span>
      <select data-dough="${key}"${locked ? " disabled" : ""}>${options.map(([v, text]) =>
        `<option value="${v}"${v === s[key] ? " selected" : ""}>${text}</option>`).join("")}</select>
    </label>`).join("");
}

function resultsHTML(s) {
  const r = calculate(s);
  const n = s.numPizzas;
  const each = (grams, places = 0) => Number((grams / n).toFixed(places));
  const row = (key, name, detail, grams) => `
    <div class="dough-row" data-result="${key}">
      <span class="ing-name"><span>${name} <small>${detail}</small></span></span>
      <span class="ing-amt">${grams} g</span>
    </div>`;
  const proof = s.proofType === "Cold" ? "in the fridge" : `at ${degrees(s.proofTemp)}`;
  return `
    ${row("flour", "Flour", "", r.flour)}
    ${row("water", "Water", `${s.hydration}%`, r.water)}
    ${row("salt", "Salt", `${s.salt.toFixed(1)}%`, r.salt)}
    ${row("yeast", "Yeast", YEAST[s.yeastType].toLowerCase(), r.yeast)}
    <p class="dough-note">${n} × ${s.doughWeight} g = ${r.total} g of dough${n > 1
      ? `<br>Each ball: ${each(r.flour)} g flour, ${each(r.water)} g water, ${
          each(r.salt)} g salt, ${each(r.yeast, 4)} g yeast` : ""}</p>
    <p class="dough-note print-only">${s.pizzaType}, proofed ${s.proofTime} h ${proof}</p>`;
}

// Module-level, so the settings survive a trip to another recipe and back.
let state = { ...DEFAULTS };

export function mountDough(root) {
  root.innerHTML = `
    <div class="dough-results" aria-live="polite"></div>
    <div class="scaler dough-count" role="group" aria-label="Number of pizzas">
      <button class="scaler-btn" type="button" data-dough-step="-1" aria-label="Fewer pizzas">−</button>
      <span class="scaler-v"></span>
      <button class="scaler-btn" type="button" data-dough-step="1" aria-label="More pizzas">+</button>
    </div>
    <div class="dough-fields"></div>`;
  const find = (sel) => root.querySelector(sel);

  const draw = () => {
    find(".dough-results").innerHTML = resultsHTML(state);
    find(".scaler-v").innerHTML = `<b>${state.numPizzas}</b> pizza${state.numPizzas === 1 ? "" : "s"}`;
    find('[data-dough-step="-1"]').disabled = state.numPizzas <= 1;
    find('[data-dough-step="1"]').disabled = state.numPizzas >= MAX_PIZZAS;
  };
  const drawFields = () => { find(".dough-fields").innerHTML = controlsHTML(state); };

  root.addEventListener("change", (event) => {
    const key = event.target.dataset.dough;
    if (!key) return;
    const raw = event.target.value;
    state = change(state, key, typeof DEFAULTS[key] === "number" ? Number(raw) : raw);
    drawFields();
    find(`[data-dough="${key}"]`).focus();   // the redraw replaced the focused select
    draw();
  });
  root.addEventListener("click", (event) => {
    const button = event.target.closest("[data-dough-step]");
    if (!button) return;
    const n = state.numPizzas + Number(button.dataset.doughStep);
    state = change(state, "numPizzas", Math.min(MAX_PIZZAS, Math.max(1, n)));
    draw();
  });

  drawFields();
  draw();
}
