// The employee's own page, beside the work or over it. It serves the step that is open: the cover while the course is
// being introduced, the lesson while it is being written. It reloads after each save and keeps its place.

import { config, h, icon, t } from "./dom.js";
import { GLIDE, play } from "./motion.js";
import { store } from "./store.js";

const box = document.getElementById("live");
const bench = document.getElementById("main");
const button = document.getElementById("look");
const wide = window.matchMedia("(min-width: 1180px)");
const remember = (value) => { try { localStorage.setItem("studio:look", value); } catch { /* not remembered */ } };
let mode = null; // null, "side" or "full"
try { if (localStorage.getItem("studio:look") === "side") mode = "side"; } catch { /* storage disabled: starts closed */ }
let address = () => config.urls.preview;
let timer = 0;

const frame = () => box.querySelector("iframe");
export const isOpen = () => mode !== null;

function draw() {
  const now = mode === "side" && !wide.matches ? null : mode;
  bench.classList.toggle("has-live", now === "side");
  document.documentElement.classList.toggle("is-looking", now === "full");
  box.dataset.mode = now ?? "";
  box.hidden = !now;
  button.setAttribute("aria-pressed", String(Boolean(now)));
  if (!now) { box.replaceChildren(); return; }
  // The preview shows the language being written, even before every word of it is.
  const language = store.state?.course?.editing ?? "";
  const src = `${address()}?embed=1&language=${language}`;
  const page = `${address()}?language=${language}`;
  if (!frame()) {
    const size = (value, key) => h("button", { type: "button", data: { size: value }, onclick: () => show(value) }, t(key));
    box.replaceChildren(h("div", { class: "look__bar" },
      h("div", { role: "group", "aria-label": t("look_size") }, size("side", "look_phone"), size("full", "look_full")),
      h("a", { href: page, target: "_blank", rel: "noopener" }, t("look_new")),
      h("button", { type: "button", class: "icon", "aria-label": t("look_close"), title: t("look_close"), onclick: close }, icon("remove"))),
    h("iframe", { title: t("look"), src, data: { src } }));
  } else if (frame().dataset.src !== src) {
    frame().dataset.src = src;
    frame().contentWindow.location.replace(src);
  }
  box.querySelector(".look__bar a").href = page;
  for (const el of box.querySelectorAll("[data-size]")) el.setAttribute("aria-pressed", String(el.dataset.size === now));
}

function show(next) {
  const opening = mode === null;
  mode = next === "side" && !wide.matches ? "full" : next;
  remember(mode === "side" ? "side" : "");
  draw();
  if (opening) play(box, mode === "full" ? [{ clipPath: "inset(100% 0 0 0)" }, { clipPath: "inset(0 0 0 0)" }] : [{ opacity: 0 }, { opacity: 1 }], { duration: 360, easing: GLIDE });
  if (mode === "full") box.querySelector(".look__bar .icon").focus();
}
export function close() {
  if (mode === null) return;
  mode = null;
  remember("");
  draw();
  button.focus();
}
export const open = () => show(wide.matches ? "side" : "full");

export function follow(url) { address = url; draw(); }
export function refresh() {
  clearTimeout(timer);
  timer = setTimeout(() => {
    const el = frame();
    if (!el?.contentWindow) return;
    const top = el.contentWindow.scrollY;
    el.addEventListener("load", () => el.contentWindow.scrollTo(0, top), { once: true });
    el.contentWindow.location.reload();
  }, 350);
}

button.addEventListener("click", () => (mode ? close() : open()));
wide.addEventListener("change", draw);
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && mode === "full" && !e.defaultPrevented) close(); });
