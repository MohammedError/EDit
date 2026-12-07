// Tiny DOM helpers. Text is always inserted as text nodes, never as HTML.

const SVG_NS = "http://www.w3.org/2000/svg";

function setAttributes(el, attrs) {
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") el.setAttribute("class", value);
    else if (key === "text") el.textContent = value;
    else if (key.startsWith("on") && typeof value === "function") el.addEventListener(key.slice(2), value);
    else if (key === "dataset") Object.assign(el.dataset, value);
    else if (key === "value" && "value" in el) el.value = value;
    else if (value === true) el.setAttribute(key, "");
    else el.setAttribute(key, String(value));
  }
}

function appendChildren(el, children) {
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
}

export function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  setAttributes(el, attrs);
  appendChildren(el, children);
  return el;
}

// Replace an element's children; like h(), it flattens arrays and skips null/false (replaceChildren does neither).
export function fill(el, ...children) {
  el.replaceChildren();
  appendChildren(el, children);
  return el;
}

export function s(tag, attrs, ...children) {
  const el = document.createElementNS(SVG_NS, tag);
  setAttributes(el, attrs);
  appendChildren(el, children);
  return el;
}

// Small line icons that carry meaning (never decoration); always paired with text.
export const icons = {
  back: () => s("svg", { viewBox: "0 0 12 12", "aria-hidden": "true", focusable: "false" },
    s("path", { d: "M8 1.5 3.5 6 8 10.5", fill: "none", stroke: "currentColor", "stroke-width": "1.6" })),
  forward: () => s("svg", { viewBox: "0 0 12 12", "aria-hidden": "true", focusable: "false", class: "flip" },
    s("path", { d: "M4 1.5 8.5 6 4 10.5", fill: "none", stroke: "currentColor", "stroke-width": "1.6" })),
  check: () => s("svg", { viewBox: "0 0 20 20", "aria-hidden": "true", focusable: "false" },
    s("circle", { cx: "10", cy: "10", r: "9", fill: "none", stroke: "currentColor", "stroke-width": "1.5" }),
    s("path", { d: "M6 10.2 8.7 13 14 7.4", fill: "none", stroke: "currentColor", "stroke-width": "1.7",
      "stroke-linecap": "round", "stroke-linejoin": "round" })),
  cross: () => s("svg", { viewBox: "0 0 20 20", "aria-hidden": "true", focusable: "false" },
    s("circle", { cx: "10", cy: "10", r: "9", fill: "none", stroke: "currentColor", "stroke-width": "1.5" }),
    s("path", { d: "M7 7l6 6M13 7l-6 6", fill: "none", stroke: "currentColor", "stroke-width": "1.7",
      "stroke-linecap": "round" })),
  alert: () => s("svg", { viewBox: "0 0 20 20", "aria-hidden": "true", focusable: "false" },
    s("circle", { cx: "10", cy: "10", r: "9", fill: "none", stroke: "currentColor", "stroke-width": "1.5" }),
    s("path", { d: "M10 5.5v5.5", fill: "none", stroke: "currentColor", "stroke-width": "1.8", "stroke-linecap": "round" }),
    s("circle", { cx: "10", cy: "14.2", r: "1.1", fill: "currentColor" })),
  pause: () => s("svg", { viewBox: "0 0 40 40", "aria-hidden": "true", focusable: "false" },
    s("circle", { cx: "20", cy: "20", r: "18.5", fill: "none", stroke: "currentColor", "stroke-width": "1.5" }),
    s("path", { d: "M16 14v12M24 14v12", fill: "none", stroke: "currentColor", "stroke-width": "1.8", "stroke-linecap": "round" })),
};

const live = () => document.getElementById("live");

export function announce(text) {
  const region = live();
  if (!region) return;
  region.textContent = "";
  window.setTimeout(() => { region.textContent = text; }, 60);
}

export function focusHeading(root) {
  const heading = root.querySelector("h1");
  if (!heading) return;
  heading.setAttribute("tabindex", "-1");
  heading.focus({ preventScroll: true });
}

// Wrap e-mail addresses, web addresses, certificate IDs and key combinations in LTR isolates so they read
// correctly inside Arabic text.
const LTR_TOKEN = /([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+(?:\/[^\s،,]*)?|[PE]A-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}|\+?\d[\d ,.]*\d)/g;

// Short evidence (a phone number, a certificate ID, an e-mail or web address) must not break at its hyphens:
// "PA-K0SF-K3FN-" on one line and "DP3A" on the next is unreadable. Longer tokens may still wrap on phones.
export function unbroken(token) {
  const length = String(token).length;
  return length <= 20 ? "nobr" : length <= 40 ? "nobr nobr--long" : null;
}

// Keep hyphenated words whole in headings ("look-alike" never splits across two lines).
export function wholeWords(text) {
  return String(text).split(/(\S+-\S+)/).filter(Boolean).map((part) => (/\S-\S/.test(part) ? h("span", { class: "nobr" }, part) : part));
}

// The creator credit in the footer of both pages. The organisation's name stays in Latin script, reads left to
// right inside Arabic and is never translated.
export const ORGANISATION = "EVE'S ARTS";

export function credit(text) {
  const [before, after = ""] = String(text).split("{org}");
  return [before, h("bdi", { dir: "ltr", class: "nobr", translate: "no" }, ORGANISATION), after];
}

export function bidiText(text) {
  const parts = [];
  let last = 0;
  for (const match of String(text).matchAll(LTR_TOKEN)) {
    if (match.index > last) parts.push(text.slice(last, match.index));
    parts.push(h("bdi", { dir: "ltr", class: unbroken(match[0]) }, match[0]));
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return parts;
}

// Mark a button busy after a short delay (no flicker on fast responses) and block double submits.
export async function busy(button, label, work) {
  if (!button) return work();
  const original = [...button.childNodes];
  const hadFocus = document.activeElement === button;
  button.disabled = true;
  const timer = window.setTimeout(() => {
    button.setAttribute("aria-busy", "true");
    button.replaceChildren(label);
  }, 300);
  try {
    return await work();
  } finally {
    window.clearTimeout(timer);
    if (button.isConnected) {
      button.disabled = false;
      button.removeAttribute("aria-busy");
      button.replaceChildren(...original);
      // Disabling a focused button drops focus to the page; give it back unless the work moved focus on purpose.
      const active = document.activeElement;
      if (hadFocus && !button.hidden && (!active || active === document.body)) button.focus();
    }
  }
}
