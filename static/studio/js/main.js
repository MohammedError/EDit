// The editor page: which part is open (from the address), the lesson canvas, course details, and publishing.

import { editorFor } from "./blocks.js";
import { announce, checkbox, config, field, grow, h, icon, menu, numberInput, sortable, t, textArea, textInput, uid } from "./dom.js";
import { adder, drawOutline, expand, issueCount, lessonName, moduleName, refreshOutline } from "./outline.js";
import { conflicts, edit, find, flush, lessons, moduleOf, on, pending, publish, refusalFor, resolve, run, start, store } from "./store.js";

const main = document.getElementById("canvas");
const bench = document.getElementById("main");
const saveBox = document.getElementById("save");
const modesBox = document.getElementById("modes");
const toastBox = document.getElementById("toast");
let view = { page: "lesson", lesson: null };
let focusNext = null; // what to focus once the canvas has been redrawn
let published = null;

const clock = (iso) => new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: config.timezone }).format(new Date(iso));
const day = (iso) => new Intl.DateTimeFormat(config.language === "ar" ? "ar-SA-u-ca-gregory-nu-latn" : "en-GB", { dateStyle: "long", timeZone: config.timezone }).format(new Date(iso));
const content = () => ({ lang: store.state.course.language, dir: store.state.course.language === "ar" ? "rtl" : "ltr" });

// ---- Header: modes and the true state of saving ----
function drawModes() {
  const target = view.lesson ? `${config.urls.preview}${view.lesson}/` : config.urls.preview;
  const open = store.state.issues.length;
  const here = view.page === "publish" ? "publish" : "edit";
  modesBox.replaceChildren(
    h("a", { href: view.lesson ? `#lesson/${view.lesson}` : "#edit", "aria-current": here === "edit" ? "page" : null }, t("view_edit")),
    h("a", { href: target, onclick: leave }, t("view_preview")),
    h("a", { href: "#publish", "aria-current": here === "publish" ? "page" : null }, t("view_publish"),
      open ? h("span", { class: "tally", title: issueCount() }, String(open), h("span", { class: "sr-only" }, ` ${issueCount()}`)) : null));
}

// Leaving the page waits for the last change to be stored. If it can't be, the page stays and says so.
async function leave(event) {
  if (event.ctrlKey || event.metaKey || event.shiftKey || !pending()) return;
  event.preventDefault();
  const { href } = event.currentTarget;
  if (await flush()) window.location.assign(href);
  else document.getElementById("alert").textContent = saveBox.textContent;
}

let lastStatus = "";
function drawStatus(status) {
  const retry = h("button", { type: "button", class: "plain", onclick: flush }, t("save_retry"));
  const parts = {
    loading: [], saving: [t("saving")], unsaved: [t("unsaved")],
    saved: [store.savedAt ? t("saved", { time: clock(store.savedAt) }) : ""],
    offline: [h("span", {}, t("save_offline")), retry], failed: [h("span", {}, t("save_failed")), retry],
    signed_out: [h("span", {}, t("signed_out")), h("a", { href: config.urls.signin + encodeURIComponent(window.location.hash) }, t("sign_in_again"))],
  }[status];
  saveBox.dataset.state = status;
  saveBox.replaceChildren(...parts);
  // Ordinary saves are silent for screen readers; trouble, and its end, are spoken.
  const trouble = ["offline", "failed", "signed_out"].includes(status);
  if (trouble && status !== lastStatus) document.getElementById("alert").textContent = saveBox.firstChild.textContent;
  if (status === "saved" && lastStatus === "trouble") announce(saveBox.textContent);
  if (trouble || status === "saved") lastStatus = trouble ? "trouble" : "saved";
}

function toast(text, action) {
  const close = () => toastBox.replaceChildren();
  toastBox.replaceChildren(h("div", { class: "toast" }, h("p", {}, text),
    action ? h("button", { type: "button", class: "plain", onclick: () => { close(); action.run(); } }, action.label) : null,
    h("button", { type: "button", class: "plain", onclick: close }, t("close"))));
  announce(text);
}

// ---- Notices above the canvas ----
function banners() {
  const list = [];
  if (store.recovered) {
    const box = h("div", { class: "banner banner--calm", role: "status" }, h("p", {}, t("recovered")),
      h("button", { type: "button", class: "plain", onclick: () => { store.recovered = false; box.remove(); } }, t("close")));
    list.push(box);
  }
  for (const entry of conflicts()) {
    const item = find(entry.kind, entry.id);
    const name = entry.kind === "course" ? t("details") : entry.kind === "block" ? t(`kind_${item?.kind}`) : entry.kind === "lesson" ? lessonName(entry.data) : moduleName(entry.data);
    list.push(h("div", { class: "banner", role: "alert" }, h("p", {}, h("strong", {}, `${name}: `), t("conflict")),
      h("button", { type: "button", class: "plain", onclick: () => resolve(entry, true) }, t("conflict_mine")),
      h("button", { type: "button", class: "plain", onclick: () => resolve(entry, false) }, t("conflict_theirs"))));
  }
  return list;
}

function drawBanners() {
  document.getElementById("banners")?.replaceChildren(...banners());
}

// ---- The lesson canvas ----
function palette(index, lessonId, heading) {
  const add = (kind) => h("button", { type: "button", onclick: () => run("block.add", { lesson: lessonId, kind, index }) }, t(`kind_${kind}`));
  const group = (key, kinds) => { const id = uid(); return [h("h3", { id }, t(key)), h("div", { role: "group", "aria-labelledby": id }, kinds.map(add))]; };
  return h("section", { class: "palette", "aria-label": t("add_to_lesson") }, heading ? h("h2", {}, heading) : null,
    group("group_content", config.kinds.content), group("group_activity", config.kinds.activity));
}

function inserter(index, lessonId) {
  const box = h("li", { class: "insert" });
  const button = h("button", { type: "button", "aria-expanded": "false", onclick: () => {
    const open = box.querySelector(".palette");
    if (open) open.remove();
    else { box.append(palette(index, lessonId)); box.querySelector(".palette button").focus(); }
    button.setAttribute("aria-expanded", String(!open));
  } }, t("insert_here"));
  box.append(button);
  box.addEventListener("keydown", (e) => { if (e.key === "Escape" && box.querySelector(".palette")) { button.click(); button.focus(); } });
  return box;
}

const issuesOf = (blockId) => store.state.issues.filter((i) => i.at === "block" && i.id === blockId).map((i) => t(`issue_${i.code}`)).join(config.language === "ar" ? "، " : ", ");

async function moveBlock(block, index) {
  const name = t(`kind_${block.kind}`);
  focusNext = { at: "block", id: block.id, tool: true };
  if (await run("block.move", { id: block.id, index })) announce(t("moved", { name, n: index + 1 }));
}

function blockItem(block, index, lesson) {
  const name = t(`kind_${block.kind}`);
  const last = lesson.blocks.length - 1;
  const handle = h("span", { class: "icon handle", title: t("drag"), "aria-hidden": "true" }, icon("handle"));
  const item = h("li", { class: "block", data: { block: block.id, kind: block.kind }, "aria-label": name },
    h("div", { class: "block__bar" }, handle, h("span", {}, name), h("span", { class: "block__issues" }, issuesOf(block.id)),
      menu(t("actions_for", { name }), () => [
        { label: t("move_up"), keys: "Alt ↑", disabled: index === 0, run: () => moveBlock(block, index - 1) },
        { label: t("move_down"), keys: "Alt ↓", disabled: index === last, run: () => moveBlock(block, index + 1) },
        { label: t("duplicate"), run: () => run("block.duplicate", { id: block.id }) },
        { label: t("delete"), danger: true, run: () => run("block.delete", { id: block.id }) },
      ])),
    h("div", { class: "block__body" }, editorFor(block, (data) => edit("block", block.id, data))));
  item.addEventListener("keydown", (e) => {
    if (!e.altKey || !["ArrowUp", "ArrowDown"].includes(e.key)) return;
    e.preventDefault();
    const to = index + (e.key === "ArrowUp" ? -1 : 1);
    if (to >= 0 && to <= last) moveBlock(block, to);
  });
  sortable(handle, item, () => {
    const rest = lesson.blocks.filter((b) => b.id !== block.id);
    return rest.flatMap((b, at) => {
      const el = main.querySelector(`[data-block="${b.id}"]`);
      return [{ el, edge: "before", drop: () => moveBlock(block, at) }, ...(at === rest.length - 1 ? [{ el, edge: "after", drop: () => moveBlock(block, at + 1) }] : [])];
    });
  });
  return item;
}

function lessonView(lesson) {
  const module = moduleOf(lesson.id);
  const title = grow(h("textarea", {
    class: "title-input", rows: 1, maxlength: 200, value: lesson.title, placeholder: t("lesson_title"), "aria-label": t("lesson_title"), ...content(),
    oninput: (e) => edit("lesson", lesson.id, { title: e.target.value.replace(/\n/g, " ") }),
    onkeydown: (e) => {
      if (e.key !== "Enter" || e.isComposing) return;
      e.preventDefault();
      main.querySelector(".blocks :is([contenteditable], textarea, input), .palette button")?.focus();
    },
  }));
  return h("div", { class: "canvas" },
    h("div", { class: "lesson-head" }, module.title ? h("p", {}, module.title) : null, title),
    h("ol", { class: "blocks" }, lesson.blocks.flatMap((block, index) => [index ? inserter(index, lesson.id) : null, blockItem(block, index, lesson)])),
    palette(lesson.blocks.length, lesson.id, t(lesson.blocks.length ? "add_to_lesson" : "lesson_empty")));
}

const startView = () => h("div", { class: "start" }, h("h2", {}, t("start_here")),
  adder({ label: t("lesson_title"), submit: (title) => run("lesson.add", { title }) }), h("p", { class: "hint" }, t("start_hint")));

// ---- Course details ----
function detailsView() {
  const { course } = store.state;
  const data = { title: course.title, goal: course.goal, audience: course.audience, language: course.language, minutes: course.minutes, pass_mark: course.pass_mark };
  const save = () => edit("course", null, data);
  const set = (name) => (value) => { data[name] = value; save(); };
  const asks = lessons().some((x) => x.blocks.some((b) => b.kind === "question"));
  const language = h("select", { class: "input narrow", onchange: (e) => set("language")(e.target.value) },
    ["ar", "en"].map((code) => h("option", { value: code, selected: course.language === code }, t(`language_${code}`))));
  return h("div", { class: "panel" }, h("h2", {}, t("details")),
    h("p", { class: "wrong", id: "details-wrong", role: "alert" }, refusalFor("course", null)),
    field(t("field_title"), textInput(data.title, set("title"), { maxlength: 200, ...content() })),
    field(t("field_goal"), textArea(data.goal, set("goal"), { maxlength: 1000, ...content() })),
    field(t("field_audience"), textInput(data.audience, set("audience"), { maxlength: 300, ...content() })),
    field(t("field_language"), language),
    field(t("field_minutes"), numberInput(data.minutes, set("minutes"), { min: 1, max: 6000 })),
    h("section", {}, h("h3", {}, t("completion")), h("p", {}, t("completion_body")),
      asks || data.pass_mark
        ? field(t("field_pass_mark"), numberInput(data.pass_mark, set("pass_mark"), { min: 1, max: 100 }), t("pass_mark_hint"))
        : h("p", { class: "hint" }, `${t("field_pass_mark")}: ${t("pass_mark_unused")}`)));
}

// ---- Publishing ----
function where(issue) {
  if (issue.at === "course") return ["#details", t("details")];
  if (issue.at === "outline") return ["#edit", t("outline")];
  if (issue.at === "module") return [`#module/${issue.id}`, moduleName(find("module", issue.id))];
  return [`#lesson/${issue.lesson}${issue.at === "block" ? `/${issue.id}` : ""}`, lessonName(find("lesson", issue.lesson))];
}

function publishView() {
  const { issues, versions, course, changed } = store.state;
  const next = (versions[0]?.number ?? 0) + 1;
  const panel = h("div", { class: "panel" }, h("h2", {}, t("publish_heading")));
  if (published) {
    panel.append(h("div", { class: "banner banner--calm" }, h("p", {}, t("published_now", { n: published }))));
    published = null;
  }
  if (issues.length) {
    const groups = new Map();
    for (const issue of issues) {
      const [href, name] = where(issue);
      const key = issue.lesson ?? `${issue.at}${issue.id ?? ""}`;
      if (!groups.has(key)) groups.set(key, { name, rows: [] });
      groups.get(key).rows.push(h("li", {}, h("a", { href }, issue.at === "block" ? `${t(`kind_${find("block", issue.id).kind}`)}: ${t(`issue_${issue.code}`)}` : t(`issue_${issue.code}`))));
    }
    panel.append(h("p", {}, issueCount()), h("ul", { class: "todo" }, [...groups.values()].map((g) => h("li", {}, h("h3", {}, h("bdi", {}, g.name)), h("ul", {}, g.rows)))));
  } else if (!changed) {
    panel.append(h("p", {}, t("publish_nothing", { n: versions[0].number })));
  } else if (!course.can_publish) {
    panel.append(h("p", {}, t("publish_ready")), h("p", {}, t("publish_denied")));
  } else {
    const note = textInput("", () => {}, { maxlength: 300, ...content() });
    const button = h("button", { class: "button" }, t("publish_submit", { n: next }));
    panel.append(h("p", {}, t("publish_ready")), h("form", { class: "stack", onsubmit: async (e) => {
      e.preventDefault();
      if (button.disabled) return;
      button.disabled = true;
      const number = await publish(note.value);
      button.disabled = false;
      if (number) { published = number; draw(); announce(t("published_now", { n: number })); main.focus(); }
    } }, versions.length ? field(t("publish_note"), note) : null, h("div", {}, button)),
    h("p", { class: "hint" }, t("publish_effect")), h("p", { class: "hint" }, t("publish_audience")));
  }
  if (versions.length) {
    panel.append(h("section", {}, h("h3", {}, t("versions")), h("ol", { class: "versions" }, versions.map((v) => h("li", {},
      h("strong", {}, t("version_n", { n: v.number })),
      h("div", {}, v.note ? h("p", {}, h("bdi", {}, v.note)) : null, h("p", { class: "hint" }, `${day(v.at)} ${clock(v.at)}, ${t("version_by", { name: v.by })}`)),
      h("a", { href: `${config.urls.preview}?version=${v.number}`, "aria-label": `${t("version_open")}: ${t("version_n", { n: v.number })}` }, t("version_open")))))));
  }
  return panel;
}

// ---- Drawing and moving around ----
function draw() {
  const { course } = store.state;
  document.getElementById("course-title").firstElementChild.textContent = course.title;
  document.title = document.title.replace(/^.*(?= \| )/, () => course.title);
  if (view.page === "lesson" && !find("lesson", view.lesson)) view = { page: "lesson", lesson: lessons()[0]?.id ?? null };
  const lesson = view.page === "lesson" && view.lesson ? find("lesson", view.lesson) : null;
  const body = view.page === "details" ? detailsView() : view.page === "publish" ? publishView() : lesson ? lessonView(lesson) : startView();
  main.replaceChildren(h("a", { class: "to-outline", href: "#outline" }, t("outline")), h("div", { id: "banners", class: "canvas" }, banners()), body);
  if (lesson) expand(lesson.id);
  drawOutline({ page: view.page, lesson: lesson?.id ?? null });
  drawModes();
  if (focusNext) {
    const target = focusNext;
    focusNext = null;
    focusOn(target);
  }
}

function focusOn({ at, id, tool }) {
  const el = at === "block" ? main.querySelector(`[data-block="${id}"]`) : at === "module" ? document.querySelector(`[data-module="${id}"]`) : main.querySelector(".lesson-head");
  if (!el) return;
  const inner = at === "module" ? el.querySelector(".module__title") : tool ? el.querySelector(".menu .icon") : el.querySelector(".block__body :is([contenteditable], textarea, input:not([type=radio])), .title-input") ?? el.querySelector(".menu .icon");
  inner?.focus({ preventScroll: true });
  el.scrollIntoView({ block: "center" });
}

function route() {
  const [page, id, block] = window.location.hash.slice(1).split("/");
  if (!store.state) return;
  bench.dataset.pane = page === "outline" || page === "module" ? "outline" : "canvas";
  if (page === "outline" && main.querySelector("#banners")) return; // already drawn: only the visible step changes
  const before = view;
  if (page === "module") { view = { ...view, page: view.page === "publish" ? "lesson" : view.page }; focusNext = { at: "module", id }; }
  else if (page === "details" || page === "publish") view = { page, lesson: before.lesson };
  else view = { page: "lesson", lesson: id ?? before.lesson };
  if (block) focusNext = { at: "block", id: block };
  draw();
  if (!block && page !== "module" && (before.page !== view.page || before.lesson !== view.lesson)) { window.scrollTo(0, 0); main.focus({ preventScroll: true }); }
}

on("status", drawStatus);
on("message", (text) => toast(text));
on("conflict", drawBanners);
on("refused", (entry) => { if (entry.kind === "course" && view.page === "details") document.getElementById("details-wrong").textContent = entry.message; else toast(entry.message); });
on("edited", ({ kind }) => {
  if (kind === "course") document.getElementById("course-title").firstElementChild.textContent = store.state.course.title;
  if (kind === "lesson") refreshOutline();
});
on("saved", () => {
  refreshOutline();
  drawModes();
  if (view.page === "details") document.getElementById("details-wrong").textContent = refusalFor("course", null);
  for (const item of main.querySelectorAll(".block")) item.querySelector(".block__issues").textContent = issuesOf(item.dataset.block);
});
on("structure", ({ op, focus, deleted }) => {
  if (focus?.at === "lesson" && op !== "lesson.move") { // moving a lesson does not open it
    // Adding from the outline keeps the cursor there for the next title; the new lesson opens beside it.
    const fromOutline = document.activeElement?.closest("#outline .adder");
    const open = view.page !== "lesson" || view.lesson !== focus.id;
    if (!fromOutline || !view.lesson) {
      view = { page: "lesson", lesson: focus.id };
      if (open) history.pushState(null, "", `#lesson/${focus.id}`);
      if (!fromOutline) focusNext = { at: "lesson", id: focus.id };
    }
    draw();
    if (fromOutline) document.querySelector("#outline .adder input")?.focus();
    return;
  }
  if (focus?.at === "block" && !focusNext) focusNext = focus;
  const adding = document.activeElement?.closest("#outline .adder");
  draw();
  if (adding) document.querySelector("#outline .adder input")?.focus();
  if (deleted) {
    toast(t(`deleted_${deleted.at}`), { label: t("undo"), run: () => run(`${deleted.at}.restore`, { id: deleted.id }) });
    main.focus({ preventScroll: true });
  }
});

window.addEventListener("hashchange", route);
document.querySelectorAll(".frame__course a").forEach((a) => a.addEventListener("click", leave));

try {
  await start();
  view.lesson = lessons()[0]?.id ?? null;
  route();
} catch (error) {
  main.replaceChildren(h("div", { class: "banner", role: "alert" }, h("p", {}, error.message),
    error.status === 401 ? h("a", { href: config.urls.signin }, t("sign_in_again")) : h("button", { type: "button", class: "plain", onclick: () => window.location.reload() }, t("save_retry"))));
}
