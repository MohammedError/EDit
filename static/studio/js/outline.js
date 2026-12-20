// The course structure beside the lesson: open, add, rename, reorder, move between modules, duplicate, delete.

import { announce, h, icon, iconButton, menu, plural, sortable, t } from "./dom.js";
import { edit, find, lessons, moduleOf, run, store } from "./store.js";

const root = document.getElementById("outline");
const collapsed = new Set();
let current = null;
let adding = null; // the open "add" field: "module", or a module id for a lesson

export const lessonName = (lesson) => lesson.title.trim() || t("untitled_lesson");
export const moduleName = (module) => module.title.trim() || t("untitled_module");
const grouped = () => store.state.modules.length > 1 || Boolean(store.state.modules[0].title);

// ---- Moving, shared by the menu, the keyboard and dragging ----
async function moveLesson(id, module, index) {
  const done = await run("lesson.move", { id, module, index });
  if (done) announce(t("moved", { name: lessonName(find("lesson", id)), n: find("module", module).lessons.findIndex((x) => x.id === id) + 1 }));
  focusLesson(id);
}

// Up from the first place goes to the end of the module above, and the reverse.
function stepLesson(id, by) {
  const { modules } = store.state;
  const home = moduleOf(id);
  const at = home.lessons.findIndex((x) => x.id === id);
  if (home.lessons[at + by]) return moveLesson(id, home.id, at + by);
  const next = modules[modules.indexOf(home) + by];
  return next ? moveLesson(id, next.id, by > 0 ? 0 : next.lessons.length) : null;
}

async function stepModule(id, by) {
  const at = store.state.modules.findIndex((m) => m.id === id);
  if (!store.state.modules[at + by]) return;
  const done = await run("module.move", { id, index: at + by });
  if (done) announce(t("moved", { name: moduleName(find("module", id)), n: at + by + 1 }));
  root.querySelector(`[data-module="${id}"] .module__title`)?.focus();
}

const focusLesson = (id) => root.querySelector(`[data-lesson="${id}"] a`)?.focus();

// ---- Adding ----
export function adder({ label, submit, cancel }) {
  const input = h("input", { class: "input", type: "text", maxlength: 200, placeholder: label, "aria-label": label, autocomplete: "off" });
  const form = h("form", { class: "adder", onsubmit: async (e) => {
    e.preventDefault();
    const title = input.value.trim();
    if (!title) return input.focus();
    input.readOnly = true;
    const done = await submit(title);
    input.readOnly = false;
    if (done) input.value = "";
    return input.isConnected && input.focus();
  } }, input, h("button", { class: "button" }, t("add")));
  input.addEventListener("keydown", (e) => { if (e.key === "Escape" && cancel) { e.stopPropagation(); cancel(); } });
  return form;
}

function addArea(key, label, submit) {
  const box = h("div");
  const closed = () => h("div", { class: "add" }, h("button", { type: "button", class: "plain", onclick: open }, label));
  const shut = () => { adding = null; box.replaceChildren(closed()); box.querySelector("button").focus(); };
  const form = () => adder({ label, submit, cancel: shut });
  function open() {
    adding = key;
    box.replaceChildren(form());
    box.querySelector("input").focus();
  }
  box.append(adding === key ? form() : closed());
  return box;
}

// ---- Drawing ----
function lessonRow(lesson, module) {
  const { modules } = store.state;
  const name = lessonName(lesson);
  const at = module.lessons.indexOf(lesson);
  const place = modules.indexOf(module);
  const row = h("li", { class: `lesson${lesson.id === current ? " is-current" : ""}`, data: { lesson: lesson.id } });
  const handle = h("span", { class: "icon handle", title: t("drag"), "aria-hidden": "true" }, icon("handle"));
  sortable(handle, row, () => modules.flatMap((m) => {
    const rest = m.lessons.filter((x) => x.id !== lesson.id);
    const box = root.querySelector(`[data-module="${m.id}"]`);
    if (!rest.length) return [{ el: box.querySelector(".module__head") ?? box, edge: "after", drop: () => moveLesson(lesson.id, m.id, 0) }];
    return rest.flatMap((x, index) => {
      const el = root.querySelector(`[data-lesson="${x.id}"]`);
      if (!el || !el.offsetParent) return [];
      return [{ el, edge: "before", drop: () => moveLesson(lesson.id, m.id, index) },
        ...(index === rest.length - 1 ? [{ el, edge: "after", drop: () => moveLesson(lesson.id, m.id, index + 1) }] : [])];
    });
  }));
  row.append(handle,
    h("a", { href: `#lesson/${lesson.id}`, "aria-current": lesson.id === current ? "page" : null },
      h("i", { class: "mark", data: { state: lesson.state } }),
      h("span", { class: `lesson__name${lesson.title.trim() ? "" : " is-untitled"}` }, name),
      h("span", { class: "sr-only lesson__state" }, t(`state_${lesson.state}`))),
    menu(t("actions_for", { name }), () => [
      { label: t("move_up"), keys: "Alt ↑", disabled: at === 0 && place === 0, run: () => stepLesson(lesson.id, -1) },
      { label: t("move_down"), keys: "Alt ↓", disabled: at === module.lessons.length - 1 && place === modules.length - 1, run: () => stepLesson(lesson.id, 1) },
      ...modules.filter((m) => m !== module).map((m) => ({ label: t("move_to", { name: moduleName(m) }), run: () => moveLesson(lesson.id, m.id, m.lessons.length) })),
      { label: t("duplicate"), run: () => run("lesson.duplicate", { id: lesson.id }) },
      { label: t("delete"), danger: true, run: () => run("lesson.delete", { id: lesson.id }) },
    ]));
  row.querySelector(".mark").title = t(`state_${lesson.state}`);
  row.addEventListener("keydown", (e) => {
    if (!e.altKey || !["ArrowUp", "ArrowDown"].includes(e.key)) return;
    e.preventDefault();
    stepLesson(lesson.id, e.key === "ArrowUp" ? -1 : 1);
  });
  return row;
}

function moduleBox(module, index) {
  const list = h("ol", { class: "lessons", id: `m-${module.id}`, hidden: collapsed.has(module.id) }, module.lessons.map((lesson) => lessonRow(lesson, module)));
  const add = addArea(module.id, t("add_lesson"), (title) => run("lesson.add", { module: module.id, title }));
  add.hidden = collapsed.has(module.id);
  const box = h("section", { class: "module", data: { module: module.id }, "aria-label": module.title || t("module_n", { n: index + 1 }) });
  if (grouped()) {
    const { modules } = store.state;
    const toggle = iconButton("turn", "", () => {
      if (!collapsed.delete(module.id)) collapsed.add(module.id);
      const shut = collapsed.has(module.id);
      list.hidden = add.hidden = shut;
      label();
    }, { class: "icon icon--turn", "aria-controls": list.id });
    const label = () => {
      const shut = collapsed.has(module.id);
      toggle.setAttribute("aria-expanded", String(!shut));
      toggle.setAttribute("aria-label", `${t(shut ? "expand" : "collapse")}: ${moduleName(module)}`);
      toggle.title = t(shut ? "expand" : "collapse");
    };
    label();
    box.append(h("div", { class: "module__head" }, toggle,
      h("input", {
        class: "module__title", type: "text", value: module.title, maxlength: 200, autocomplete: "off",
        placeholder: t("module_title"), "aria-label": `${t("module_title")} ${index + 1}`,
        oninput: (e) => edit("module", module.id, { title: e.target.value }),
        onkeydown: (e) => {
          if (e.key === "Enter") e.target.blur();
          if (e.altKey && ["ArrowUp", "ArrowDown"].includes(e.key)) { e.preventDefault(); stepModule(module.id, e.key === "ArrowUp" ? -1 : 1); }
        },
      }),
      menu(t("actions_for", { name: moduleName(module) }), () => [
        { label: t("move_up"), keys: "Alt ↑", disabled: index === 0, run: () => stepModule(module.id, -1) },
        { label: t("move_down"), keys: "Alt ↓", disabled: index === modules.length - 1, run: () => stepModule(module.id, 1) },
        { label: t("delete"), danger: true, run: () => run("module.delete", { id: module.id }) },
      ])));
  }
  box.append(list, add);
  return box;
}

export function drawOutline(view = {}) {
  if ("lesson" in view) current = view.lesson;
  const { modules } = store.state;
  root.replaceChildren(
    h("a", { class: "outline__details", href: "#details", "aria-current": view.page === "details" ? "page" : null }, t("details")),
    ...(lessons().length || grouped() ? modules.map(moduleBox) : []),
    h("div", { class: "module" }, addArea("module", t("add_module"), (title) => run("module.add", { title }))));
  root.querySelector(".is-current")?.scrollIntoView({ block: "nearest" });
}

// After a save only names and marks can have changed. Nothing is rebuilt, so typing in the outline is never cut off.
export function refreshOutline() {
  for (const lesson of lessons()) {
    const row = root.querySelector(`[data-lesson="${lesson.id}"]`);
    if (!row) continue;
    const mark = row.querySelector(".mark");
    mark.dataset.state = lesson.state;
    mark.title = row.querySelector(".lesson__state").textContent = t(`state_${lesson.state}`);
    const name = row.querySelector(".lesson__name");
    name.textContent = lessonName(lesson);
    name.classList.toggle("is-untitled", !lesson.title.trim());
  }
}

export const issueCount = () => plural("count_issues", store.state.issues.length);
export const expand = (lessonId) => { const m = moduleOf(lessonId); if (m) collapsed.delete(m.id); };
