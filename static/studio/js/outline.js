// The course structure, drawn in two ways: "board" is the structure step, where lessons are added, named, ordered and
// moved; "rail" stands beside the lesson being written and only leads from one lesson to another.

import { announce, h, icon, iconButton, menu, plural, sortable, t, textArea } from "./dom.js";
import { readPlan } from "./plan.js";
import { edit, find, lessons, moduleOf, run, store } from "./store.js";

const root = document.getElementById("outline");
const collapsed = new Set();
let current = null;
let mode = "rail";
let wanted = ""; // what is typed in the lesson search
let adding = null; // the open "add" field: "module", or a module id for a lesson

export const lessonName = (lesson) => lesson.title.trim() || lesson.source?.trim() || t("untitled_lesson");
export const moduleName = (module) => module.title.trim() || module.source?.trim() || t("untitled_module");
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

const focusLesson = (id) => root.querySelector(`[data-lesson="${id}"] :is(.lesson__title, a)`)?.focus();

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
function railRow(lesson) {
  return h("li", { class: `lesson${lesson.id === current ? " is-current" : ""}`, data: { lesson: lesson.id } },
    h("a", { href: `#lesson/${lesson.id}`, "aria-current": lesson.id === current ? "page" : null },
      h("i", { class: "mark", title: t(`state_${lesson.state}`), data: { state: lesson.state } }),
      h("span", { class: `lesson__name${lesson.title.trim() ? "" : " is-untitled"}` }, lessonName(lesson)),
      h("span", { class: "sr-only lesson__state" }, t(`state_${lesson.state}`))));
}

function lessonRow(lesson, module) {
  if (mode === "rail") return railRow(lesson);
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
    h("i", { class: "mark", data: { state: lesson.state } }),
    h("input", {
      class: "lesson__title lesson__name", type: "text", value: lesson.title, maxlength: 200, autocomplete: "off", placeholder: t("lesson_title"), "aria-label": `${t("lesson_title")} ${at + 1}`,
      oninput: (e) => edit("lesson", lesson.id, { title: e.target.value }), onkeydown: (e) => { if (e.key === "Enter" && !e.isComposing) e.target.blur(); },
    }),
    h("span", { class: "sr-only lesson__state" }, t(`state_${lesson.state}`)),
    h("span", { class: "lesson__size" }, lesson.blocks.length ? plural("count_elements", lesson.blocks.length) : t("state_empty")),
    h("a", { class: "lesson__open", href: `#lesson/${lesson.id}`, "aria-label": `${t("write_lesson")} ${name}` }, t("write_lesson")),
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
  if (grouped() && mode === "rail") box.append(h("h3", { class: "module__name" }, moduleName(module)));
  else if (grouped()) {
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
      toggle.setAttribute("aria-label", `${t(shut ? "expand" : "collapse")} ${moduleName(module)}`);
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
        { label: t("duplicate"), run: () => run("module.duplicate", { id: module.id }) },
        { label: t("delete"), danger: true, run: () => run("module.delete", { id: module.id }) },
      ])));
  }
  box.append(list, add);
  return box;
}

// A plan that already exists somewhere is pasted once instead of typed line by line. The result is shown first.
function planBox() {
  const box = h("div", { class: "plan" });
  const closed = () => h("div", { class: "add" }, h("button", { type: "button", class: "plain", "aria-expanded": "false", onclick: open }, t("plan_open")));
  const shut = () => { box.replaceChildren(closed()); box.querySelector("button").focus(); };
  function open() {
    let plan = [];
    const found = h("div", { class: "plan__found", role: "status" });
    const submit = h("button", { type: "button", class: "button", disabled: true, onclick: async () => {
      submit.disabled = true;
      if (await run("outline.import", { modules: plan })) announce(t("plan_added"));
      else submit.disabled = false;
    } }, t("plan_submit"));
    const area = textArea("", (text) => {
      plan = text.trim() ? readPlan(text) : [];
      const count = plan.reduce((n, m) => n + m.lessons.length, 0);
      const titled = plan.filter((m) => m.title).length;
      submit.disabled = !count && !titled;
      found.replaceChildren(...(count || titled ? [
        h("p", {}, titled ? t("plan_found", { lessons: plural("count_lessons", count), modules: plural("count_modules", titled) }) : t("plan_found_flat", { lessons: plural("count_lessons", count) })),
        ...plan.map((m) => h("div", {}, m.title ? h("strong", {}, h("bdi", {}, m.title)) : null, h("ol", {}, m.lessons.map((x) => h("li", {}, h("bdi", {}, x)))))),
      ] : text.trim() ? [h("p", { class: "wrong" }, t("error_plan_empty"))] : []));
    }, { "aria-label": t("plan_label"), rows: 6, class: "input plan__text" });
    box.replaceChildren(h("div", { class: "plan__open" }, h("p", { class: "label" }, t("plan_label")), h("p", { class: "hint" }, t("plan_hint")), area, found,
      h("div", { class: "actions" }, submit, h("button", { type: "button", class: "plain", onclick: shut }, t("cancel")))));
    area.focus();
  }
  box.append(closed());
  return box;
}

// Long courses get a search box. It hides what does not match and never changes the order.
const LONG = 9;
export const plain = (s) => s.normalize("NFD").replace(/[\u0300-\u036f\u064b-\u065f]/g, "").replace(/[أإآ]/g, "ا").replace(/ة/g, "ه").toLowerCase();

function applySearch() {
  const query = plain(wanted.trim());
  let found = 0;
  for (const row of root.querySelectorAll(".lesson")) {
    const name = row.querySelector(".lesson__name");
    const hit = !query || plain(name.value ?? name.textContent).includes(query);
    row.hidden = !hit;
    found += hit ? 1 : 0;
  }
  for (const box of root.querySelectorAll(".module[data-module]")) box.hidden = Boolean(query) && !box.querySelector(".lesson:not([hidden])");
  const none = root.querySelector(".outline__none");
  if (none) none.hidden = found > 0;
}

function searchBox() {
  if (lessons().length < LONG) { wanted = ""; return null; }
  return h("div", { class: "outline__search" }, h("input", {
    class: "input", type: "search", value: wanted, placeholder: t("outline_search"), "aria-label": t("outline_search"), oninput: (e) => { wanted = e.target.value; applySearch(); },
  }), h("p", { class: "hint outline__none", hidden: true, role: "status" }, t("outline_none")));
}

export function drawOutline(view = {}) {
  if ("lesson" in view) current = view.lesson;
  mode = view.mode ?? mode;
  if (mode === "rail") collapsed.clear();
  const { modules } = store.state;
  const empty = !lessons().length && !grouped();
  root.dataset.mode = mode;
  root.replaceChildren(...(mode === "rail" ? [
    searchBox(), ...modules.filter((m) => m.lessons.length || grouped()).map(moduleBox), h("a", { class: "outline__link", href: "#structure" }, t("open_structure")),
  ] : [
    searchBox(), ...(empty ? [h("div", { class: "module", data: { module: modules[0].id } }, adder({ label: t("lesson_title"), submit: (title) => run("lesson.add", { title }) }))] : modules.map(moduleBox)),
    h("div", { class: "outline__more" }, empty ? null : addArea("module", t("add_module"), (title) => run("module.add", { title })), planBox(), h("a", { class: "outline__link", href: "#trash" }, t("trash"))),
  ]).filter(Boolean));
  applySearch();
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
    if (name.matches("input")) continue; // the author may be typing in it
    name.textContent = lessonName(lesson);
    name.classList.toggle("is-untitled", !lesson.title.trim());
  }
}

export const issueCount = () => plural("count_issues", store.state.issues.length);
export const expand = (lessonId) => { const m = moduleOf(lessonId); if (m) collapsed.delete(m.id); };
