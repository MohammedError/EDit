// Ctrl+K: go to any lesson or step, or do one of a few things, by typing a few letters of its name.

import { h, t, uid } from "./dom.js";
import { lessonName, plain } from "./outline.js";
import { STEPS } from "./journey.js";
import { lessons, moduleOf } from "./store.js";
import { play } from "./motion.js";

const button = document.getElementById("find");
let actions = [];
export const setActions = (list) => { actions = list; };

function everything() {
  return [
    ...STEPS.map((name) => ({ kind: t("find_step"), label: t(`step_${name}`), run: () => { window.location.hash = `#${name}`; } })),
    ...lessons().map((x) => ({ kind: moduleOf(x.id).title || t("find_lesson"), label: lessonName(x), run: () => { window.location.hash = `#lesson/${x.id}`; } })),
    ...actions.map((a) => ({ kind: t("find_do"), ...a })),
  ];
}

export function open() {
  if (document.querySelector("dialog.finder")) return;
  const all = everything();
  const id = uid();
  let at = 0;
  let found = [];
  const list = h("div", { class: "finder__list", role: "listbox", id, "aria-label": t("find") });
  const input = h("input", { class: "input", type: "text", role: "combobox", "aria-expanded": "true", "aria-controls": id, "aria-autocomplete": "list",
    "aria-label": t("find"), placeholder: t("find_placeholder"), autocomplete: "off", spellcheck: "false" });
  const box = h("dialog", { class: "finder", "aria-label": t("find") }, input, list);
  const choose = (item) => { box.close(); item?.run(); };
  const draw = () => {
    const words = plain(input.value.trim()).split(/\s+/).filter(Boolean);
    found = all.filter((x) => words.every((w) => plain(`${x.label} ${x.kind}`).includes(w))).slice(0, 12);
    at = Math.min(at, Math.max(found.length - 1, 0));
    list.replaceChildren(...(found.length ? found.map((x, n) => h("div", { class: "finder__item", role: "option", id: `${id}-${n}`, "aria-selected": String(n === at), onclick: () => choose(x) },
      h("bdi", {}, x.label), h("span", {}, x.kind))) : [h("p", { class: "hint", role: "status" }, t("find_none"))]));
    input.setAttribute("aria-activedescendant", found.length ? `${id}-${at}` : "");
    list.querySelector("[aria-selected=true]")?.scrollIntoView({ block: "nearest" });
  };
  input.addEventListener("input", () => { at = 0; draw(); });
  input.addEventListener("keydown", (e) => {
    const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
    if (step && found.length) { e.preventDefault(); at = (at + step + found.length) % found.length; draw(); }
    if (e.key === "Enter") { e.preventDefault(); choose(found[at]); }
  });
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
  box.addEventListener("close", () => box.remove());
  document.body.append(box);
  draw();
  box.showModal();
  input.focus();
  play(box, [{ opacity: 0, transform: "translateY(-10px)" }, { opacity: 1, transform: "none" }], { duration: 180 });
}

button.addEventListener("click", open);
document.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k" && !e.target.closest?.(".rich__text")) { e.preventDefault(); open(); } });
