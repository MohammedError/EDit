// A course's artwork that can be painted further while the page is open. The server draws it at the true progress
// (apps/courses/covers.py, live=True); this only moves the paint between two true values.

import { calm, GLIDE, SCENE } from "./motion.js";

export function paint(svg, progress, { from = null } = {}) {
  const fills = [...svg.querySelectorAll(".art-fill")];
  const amounts = (p) => fills.map((_, n) => Math.min(1, Math.max(0, Math.min(1, Math.max(0, p)) * fills.length - n)));
  const inset = (a) => `inset(${((1 - a) * 100).toFixed(2)}% -1% -1% -1%)`;
  const start = amounts(from ?? Number(svg.dataset.progress ?? 0));
  const end = amounts(progress);
  svg.dataset.progress = String(progress);
  const changing = fills.map((_, n) => n).filter((n) => start[n] !== end[n]);
  fills.forEach((el, n) => { el.style.clipPath = inset(end[n]); });
  if (calm()) return Promise.resolve();
  // Each piece takes its turn, in the order the picture is built, and the whole never lasts longer than 1.6 seconds.
  const step = Math.min(220, 1080 / Math.max(changing.length, 1));
  return Promise.all(changing.map((n, turn) => fills[n].animate([{ clipPath: inset(start[n]) }, { clipPath: inset(end[n]) }],
    { duration: SCENE, delay: turn * step, easing: GLIDE, fill: "backwards" }).finished.catch(() => {})));
}

// Fetch a painted-on-demand copy of an artwork file into a holder. Used where the artwork changes without a new page.
const cache = new Map();
export async function load(holder, src, progress = 1) {
  if (!cache.has(src)) cache.set(src, fetch(src).then((r) => (r.ok ? r.text() : Promise.reject(new Error("artwork")))));
  const markup = await cache.get(src).catch(() => { cache.delete(src); return null; });
  if (!markup) return null;
  const svg = document.importNode(new DOMParser().parseFromString(markup, "image/svg+xml").documentElement, true);
  holder.replaceChildren(svg);
  svg.dataset.progress = String(progress);
  paint(svg, progress, { from: progress });
  return svg;
}
