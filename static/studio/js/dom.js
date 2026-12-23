// Small helpers shared by the editor: copy, elements, icons, menus, growing text areas.

export const config = JSON.parse(document.getElementById("studio-config").textContent);

export function t(key, values = {}) {
  let text = config.strings[key] ?? key;
  for (const [name, value] of Object.entries(values)) text = text.replace(`{${name}}`, value);
  return text;
}

// Lists read as words: "A and B and C", never with commas.
export const listJoin = () => (config.language === "ar" ? " و" : " and ");

// The same four forms as strings.count() on the server: one, two, three to ten, eleven and more.
export function plural(key, n) {
  const forms = config.strings[key];
  const last = n % 100;
  return (n === 1 ? forms[0] : n === 2 ? forms[1] : last >= 3 && last <= 10 ? forms[2] : forms[3]).replace("{n}", n);
}

// replaceChildren with what is there: the DOM would write an absent child (null) as the word "null" on the page.
export function fill(el, ...children) {
  el.replaceChildren(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (value === undefined || value === null) continue;
    if (name === "class") el.className = value;
    else if (name === "data") Object.assign(el.dataset, value);
    else if (name.startsWith("on")) el.addEventListener(name.slice(2), value);
    else if (name in el && typeof value === "boolean") el[name] = value;
    else if (name === "value") el.value = value;
    else if (value !== false) el.setAttribute(name, value);
  }
  el.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false).flatMap(lines));
  return el;
}

// Interface text carries no punctuation: separate sentences are separate lines, shown as line breaks.
function lines(child) {
  if (typeof child !== "string" || !child.includes("\n")) return [child];
  return child.split("\n").flatMap((part, i) => (i ? [document.createElement("br"), part] : [part]));
}

const PATHS = {
  handle: "M3 5.5h10M3 10.5h10",
  more: "M3 4h10M3 8h10M3 12h6",
  turn: "M3.5 6 8 10.5 12.5 6",
  up: "M8 13V3M4 7l4-4 4 4",
  down: "M8 3v10M4 9l4 4 4-4",
  remove: "M4 4l8 8M12 4l-8 8",
};

export function icon(name) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  const path = document.createElementNS(ns, "path");
  for (const [k, v] of Object.entries({ viewBox: "0 0 16 16", width: 16, height: 16, "aria-hidden": "true" })) svg.setAttribute(k, v);
  for (const [k, v] of Object.entries({ d: PATHS[name], fill: "none", stroke: "currentColor", "stroke-width": 1.6, "stroke-linecap": "round", "stroke-linejoin": "round" })) path.setAttribute(k, v);
  svg.append(path);
  return svg;
}

export function iconButton(name, label, onclick, props = {}) {
  return h("button", { type: "button", class: "icon", "aria-label": label, title: label, onclick, ...props }, icon(name));
}

export const newKey = () => Array.from(crypto.getRandomValues(new Uint8Array(4)), (b) => b.toString(16).padStart(2, "0")).join("");

let counter = 0;
export const uid = () => `f${(counter += 1)}`;

export function announce(text) {
  const live = document.getElementById("spoken");
  live.textContent = "";
  setTimeout(() => { live.textContent = text; }, 60);
}

export function grow(area) {
  const fit = () => {
    area.style.height = "auto";
    area.style.height = `${area.scrollHeight + 2}px`;
  };
  area.addEventListener("input", fit);
  requestAnimationFrame(fit);
  return area;
}

// A labelled control. `make` receives the id; the hint is tied to the control for screen readers.
export function field(label, control, hint) {
  const id = uid();
  control.id = id;
  if (hint) control.setAttribute("aria-describedby", `${id}-hint`);
  return h("div", { class: "field" }, h("label", { for: id }, label), control, hint ? h("p", { class: "hint", id: `${id}-hint` }, hint) : null);
}

export function textInput(value, onvalue, props = {}) {
  return h("input", { class: "input", type: "text", value: value ?? "", autocomplete: "off", oninput: (e) => onvalue(e.target.value), ...props });
}

export function textArea(value, onvalue, props = {}) {
  return grow(h("textarea", { class: "input", rows: 1, value: value ?? "", oninput: (e) => onvalue(e.target.value), ...props }));
}

export function numberInput(value, onvalue, { min, max }) {
  const input = h("input", { class: "input narrow", type: "number", inputmode: "numeric", min, max, step: 1, value: value ?? "", dir: "ltr" });
  input.addEventListener("input", () => {
    if (input.validity.badInput) return;
    onvalue(input.value === "" ? null : Number(input.value));
  });
  return input;
}

export function checkbox(label, checked, onvalue) {
  return h("label", { class: "check" }, h("input", { type: "checkbox", checked: Boolean(checked), onchange: (e) => onvalue(e.target.checked) }), h("span", {}, label));
}

// Some controls only show while their part of the page has focus. Pressing a button moves the focus before the click
// lands, so hiding them at once would shift the button away from the pointer. They wait until the pointer is up.
let pressed = false;
const settleZones = () => document.querySelectorAll(".is-active").forEach((zone) => {
  if (!zone.contains(document.activeElement)) zone.classList.remove("is-active");
});
document.addEventListener("pointerdown", () => { pressed = true; }, true);
for (const end of ["pointerup", "pointercancel"]) document.addEventListener(end, () => { pressed = false; setTimeout(settleZones); }, true);
document.addEventListener("focusin", (e) => {
  for (let zone = e.target.closest(".rich, .option"); zone; zone = zone.parentElement.closest(".rich, .option")) zone.classList.add("is-active");
  if (!pressed) settleZones();
});
document.addEventListener("focusout", () => { if (!pressed) setTimeout(settleZones); });

// ---- The "more" menu: a button that discloses a short list of buttons ----
let openMenu = null;

export function closeMenu(refocus = false) {
  if (!openMenu) return;
  const { button, list } = openMenu;
  openMenu = null;
  list.remove();
  button.setAttribute("aria-expanded", "false");
  if (refocus) button.focus();
}

document.addEventListener("pointerdown", (e) => {
  if (openMenu && !openMenu.box.contains(e.target)) closeMenu();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && openMenu) {
    e.stopPropagation();
    closeMenu(true);
  }
});

export function menu(label, items) {
  const button = iconButton("more", label, () => {
    if (openMenu?.button === button) return closeMenu(true);
    closeMenu();
    const list = h("div", { class: "menu__list" }, items().filter(Boolean).map((item) => h("button", {
      type: "button", class: item.danger ? "is-delete" : null, disabled: Boolean(item.disabled),
      onclick: () => { closeMenu(true); item.run(); },
    }, item.label, item.keys ? h("kbd", {}, item.keys) : null)));
    box.append(list);
    button.setAttribute("aria-expanded", "true");
    openMenu = { button, list, box };
    list.querySelector("button:not([disabled])")?.focus();
    list.scrollIntoView({ block: "nearest" });
  }, { "aria-expanded": "false" });
  const box = h("div", { class: "menu" }, button);
  box.addEventListener("focusout", (e) => {
    if (openMenu?.box === box && e.relatedTarget && !box.contains(e.relatedTarget)) closeMenu();
  });
  box.addEventListener("keydown", (e) => {
    if (!["ArrowDown", "ArrowUp"].includes(e.key) || e.altKey || openMenu?.box !== box) return;
    e.preventDefault();
    const all = [...box.querySelectorAll(".menu__list button:not([disabled])")];
    const at = all.indexOf(document.activeElement);
    all[(at + (e.key === "ArrowDown" ? 1 : -1) + all.length) % all.length]?.focus();
  });
  return box;
}

// ---- Drag to reorder, with a pointer of any kind. Keyboard users have Alt+arrows and the menu. ----
// slots() lists the places an item can go: { el, edge: "before" | "after", drop() }.
export function sortable(handle, item, slots) {
  handle.addEventListener("pointerdown", (down) => {
    if (down.button) return;
    down.preventDefault();
    const places = slots();
    let target = null;
    const unmark = () => target?.el.classList.remove("drop-before", "drop-after");
    const move = (e) => {
      if (Math.abs(e.clientY - down.clientY) < 4 && !target) return;
      document.documentElement.classList.add("is-sorting");
      item.classList.add("is-dragged");
      if (e.clientY < 110) window.scrollBy(0, -14);
      else if (e.clientY > window.innerHeight - 60) window.scrollBy(0, 14);
      unmark();
      let best = Infinity;
      for (const place of places) {
        const box = place.el.getBoundingClientRect();
        const gap = Math.abs(e.clientY - (place.edge === "before" ? box.top : box.bottom));
        if (gap < best) { best = gap; target = place; }
      }
      target?.el.classList.add(`drop-${target.edge}`);
    };
    const end = (commit) => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", up);
      handle.removeEventListener("pointercancel", cancel);
      document.removeEventListener("keydown", escape, true);
      document.documentElement.classList.remove("is-sorting");
      item.classList.remove("is-dragged");
      unmark();
      if (commit && target && target.el !== item) target.drop();
    };
    const up = () => end(true);
    const cancel = () => end(false);
    const escape = (e) => { if (e.key === "Escape") { e.stopPropagation(); end(false); } };
    handle.setPointerCapture(down.pointerId);
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", up);
    handle.addEventListener("pointercancel", cancel);
    document.addEventListener("keydown", escape, true);
  });
  return handle;
}
