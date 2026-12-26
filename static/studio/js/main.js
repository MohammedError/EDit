// The editor page: which step is open (from the address) and what each of the five steps shows.

import { editorFor } from "./blocks.js";
import { experiencePanel } from "./designer.js";
import { load, paint } from "./artwork.js";
import { fill, announce, checkbox, config, field, grow, h, icon, listJoin, menu, numberInput, plural, sortable, t, textArea, textInput, uid } from "./dom.js";
import { setActions } from "./finder.js";
import { drawJourney, drawStage, firstOpen, progress, stationOf, stepLink, STEPS, whatIsLeft, where } from "./journey.js";
import { calm, play, rearrange, SCENE, scene } from "./motion.js";
import { adder, drawOutline, expand, issueCount, lessonName, moduleName, refreshOutline } from "./outline.js";
import * as look from "./preview.js";
import { readPlan } from "./plan.js";
import { conflicts, countAudience, edit, find, flush, lessons, moduleOf, on, pending, publish, refusalFor, resolve, rewind, run, start, store, trash, write } from "./store.js";

const main = document.getElementById("canvas");
const bench = document.getElementById("main");
const saveBox = document.getElementById("save");
const stage = document.getElementById("stage");
const onward = document.getElementById("onward");
const outline = document.getElementById("outline");
const toastBox = document.getElementById("toast");
let view = { page: null, lesson: null };
let focusNext = null; // what to focus once the canvas has been redrawn
let published = null;
const placeKey = `studio:place:${config.urls.course}`;

const clock = (iso) => { // 14 05, never with a colon
  const parts = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZone: config.timezone }).formatToParts(new Date(iso));
  const part = (type) => parts.find((p) => p.type === type)?.value ?? "";
  return config.language === "ar" ? `${part("hour")} و${part("minute")}` : `${part("hour")} ${part("minute")}`;
};
const day = (iso) => new Intl.DateTimeFormat(config.language === "ar" ? "ar-SA-u-ca-gregory-nu-latn" : "en-GB", { dateStyle: "long", timeZone: config.timezone }).format(new Date(iso));
// Course words are written in the language being edited, which is not the language of the Studio around them.
const content = () => ({ lang: store.state.course.editing, dir: store.state.course.editing === "ar" ? "rtl" : "ltr" });
const writingOther = () => store.state.course.editing !== store.state.course.language;
const sourceHint = (text) => (writingOther() && text ? h("p", { class: "source", lang: store.state.course.language, dir: store.state.course.language === "ar" ? "rtl" : "ltr" },
  h("span", { class: "source__label" }, t("source_label", { lang: t(`language_${store.state.course.language}`) })), " ", h("bdi", {}, text)) : null);

// ---- Header: the true state of saving ----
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
    loading: [], saving: [h("span", { class: "ring", "aria-hidden": "true" }), t("saving")], unsaved: [t("unsaved")],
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
    list.push(h("div", { class: "banner", role: "alert" }, h("p", {}, h("strong", {}, `${name} `), t("conflict")),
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

const issuesOf = (blockId) => {
  const blocking = store.state.issues.filter((i) => i.at === "block" && i.id === blockId).map((i) => t(`issue_${i.code}`)).join(listJoin());
  return blocking || store.state.notes.filter((n) => n.at === "block" && n.id === blockId).map((n) => t(n.code).split("\n")[0]).join(listJoin());
};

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
    h("div", { class: "block__bar" }, handle, h("span", {}, name), h("span", { class: "block__issues" }, writingOther() && block.untranslated ? t("untranslated") : issuesOf(block.id)),
      menu(t("actions_for", { name }), () => [
        { label: t("move_up"), keys: "Alt ↑", disabled: index === 0, run: () => moveBlock(block, index - 1) },
        { label: t("move_down"), keys: "Alt ↓", disabled: index === last, run: () => moveBlock(block, index + 1) },
        { label: t("duplicate"), run: () => run("block.duplicate", { id: block.id }) },
        { label: t("delete"), danger: true, run: () => run("block.delete", { id: block.id }) },
      ])),
    sourceHint(block.source),
    h("div", { class: "block__body" }, editorFor(block, (data) => edit("block", block.id, data), {
      // A reveal only means something after a practice question: the option is offered there, or kept where it is on.
      revealable: (() => {
        const asked = lesson.blocks.slice(0, index).reverse().find((b) => b.kind === "question");
        return Boolean(asked && asked.data.required === false);
      })(),
      insert: {
      items: [...config.kinds.content, ...config.kinds.activity].filter((kind) => kind !== "text").map((kind) => ({ name: kind, label: t(`kind_${kind}`) })),
      pick: (kind, empty) => run("block.add", { lesson: lesson.id, kind, index: index + 1, ...(empty ? { replace: block.id } : {}) }),
      } })));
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

// While writing another language: how much of it is still unwritten, and a way straight to the next piece of it.
function nextUnwritten(lesson) {
  if (!writingOther()) return null;
  const order = lessons().map((x) => x.id);
  const gaps = store.state.gaps.filter((g) => g.at === "block" || g.at === "lesson");
  if (!gaps.length) return h("p", { class: "unwritten unwritten--done" }, t("unwritten_none", { lang: t(`language_${store.state.course.editing}`) }));
  const here = order.indexOf(lesson.id);
  const next = gaps.find((g) => order.indexOf(g.lesson) > here || (g.lesson === lesson.id && g.at === "block" && !main.querySelector(`[data-block="${g.id}"]:focus-within`))) ?? gaps[0];
  return h("p", { class: "unwritten" }, plural("count_unwritten", gaps.length), " ",
    h("a", { href: `#lesson/${next.lesson}${next.at === "block" ? `/${next.id}` : ""}` }, t("unwritten_next")));
}

function lessonView(lesson) {
  const module = moduleOf(lesson.id);
  const title = grow(h("textarea", {
    class: "title-input", rows: 1, maxlength: 200, value: lesson.title, placeholder: writingOther() && lesson.source ? lesson.source : t("lesson_title"), "aria-label": t("lesson_title"), ...content(),
    oninput: (e) => edit("lesson", lesson.id, { title: e.target.value.replace(/\n/g, " ") }),
    onkeydown: (e) => {
      if (e.key !== "Enter" || e.isComposing) return;
      e.preventDefault();
      main.querySelector(".blocks :is([contenteditable], textarea, input), .palette button")?.focus();
    },
  }));
  return h("div", { class: "canvas" },
    h("div", { class: "lesson-head" }, module.title ? h("p", {}, module.title) : null, title, nextUnwritten(lesson)),
    h("ol", { class: "blocks" }, lesson.blocks.flatMap((block, index) => [index ? inserter(index, lesson.id) : null, blockItem(block, index, lesson)])),
    palette(lesson.blocks.length, lesson.id, t(lesson.blocks.length ? "add_to_lesson" : "lesson_empty")),
    experiencePanel(lesson));
}

// The lessons station before there is a lesson: write the outline as it comes to mind, one title on each line (a
// heading line ending with a colon opens a module). What it will become is shown before anything is added.
function startView() {
  const result = h("p", { class: "start__result", role: "status" });
  let plan = [];
  const box = textArea("", (text) => {
    plan = text.trim() ? readPlan(text) : [];
    const lessonsCount = plan.reduce((n, m) => n + m.lessons.length, 0);
    const modules = plan.filter((m) => m.title).length;
    result.textContent = lessonsCount ? (modules > 1 ? `${plural("count_modules", modules)}${listJoin()}${plural("count_lessons", lessonsCount)}` : plural("count_lessons", lessonsCount)) : "";
    make.disabled = !lessonsCount;
  }, { rows: 6, class: "input start__box", "aria-describedby": "start-hint", placeholder: t("start_placeholder"), ...content() });
  const make = h("button", { type: "button", class: "button button--big", disabled: true, onclick: async () => {
    make.disabled = true;
    if (await run("outline.import", { modules: plan })) announce(t("plan_added")); else make.disabled = false;
  } }, t("start_make"));
  return h("div", { class: "start" },
    h("h3", {}, t("start_here")),
    h("label", { class: "label", for: box.id || (box.id = "start-box") }, t("start_label")),
    box, h("p", { class: "hint", id: "start-hint" }, t("start_hint")),
    h("div", { class: "start__go" }, make, result));
}

// ---- Station 1, the idea: what the training is for, in three questions. Beside it, what an employee will see. ----
const WORDS = ["title", "summary", "goal", "audience"];
const details = () => ({
  ...Object.fromEntries([...WORDS, "minutes", "pass_mark", "cover", "certificate", "purpose", "scored"].map((name) => [name, store.state.course[name]])),
  languages: store.state.course.languages, intended: store.state.intended.rule,
});
const saveDetails = (changes) => edit("course", null, { ...details(), ...changes });
const artOf = (name) => config.covers.find((c) => c.name === name) ?? config.covers[0];

function poster() {
  const { course } = store.state;
  const art = h("div", { class: "poster__art art" });
  const title = h("strong", {});
  const about = h("p", {});
  const box = h("figure", { class: "poster" }, h("div", { class: "poster__sheet", ...content() }, art, h("div", { class: "poster__text" }, title, about)), h("figcaption", { class: "hint" }, t("poster")));
  const sheet = box.firstChild;
  box.write = () => { const now = store.state.course; title.textContent = now.title.trim() || t("new_title"); about.textContent = now.summary || now.goal; };
  box.wear = async (name, from = 1) => {
    sheet.className = `poster__sheet art--${name}`;
    const svg = await load(art, artOf(name).src, 1);
    if (svg && from < 1) paint(svg, 1, { from });
  };
  box.write();
  box.wear(course.cover);
  return box;
}

// What the training is for. A choice, not a form: it sets sensible defaults and says what usually fits.
function purposePicker() {
  const { course } = store.state;
  const name = uid();
  return h("fieldset", { class: "purposes" }, h("legend", { class: "label" }, t("field_purpose")), h("div", { class: "purposes__grid" },
    ["", ...config.purposes].map((value) => h("label", { class: "purpose" },
      h("input", { type: "radio", name, value, checked: (course.purpose || "") === value, onchange: () => saveDetails({ purpose: value }) }),
      h("span", {}, h("strong", {}, t(`purpose_${value || "none"}`)), h("span", {}, t(`purpose_${value || "none"}_about`)))))));
}

// Who the author has in mind, from the company's own units, with how many people that is and which languages they
// read. It assigns nobody: assigning is done later by whoever runs training, starting from this.
function audiencePicker() {
  const rule = structuredClone(store.state.intended.rule);
  const result = h("p", { class: "reach", role: "status" });
  const suggest = h("div", { class: "reach__suggest" });
  const kinds = ["departments", "roles", "branches", "groups"].filter((kind) => (config.units[kind] ?? []).length);
  let asking = 0;
  const tell = (found) => {
    suggest.replaceChildren();
    if (!found || found.total === null || found.total === undefined) { result.textContent = t("intended_none"); return; }
    const langs = found.languages.map((l) => `${t(`language_${l.code}`)} ${l.people}`).join(listJoin());
    result.textContent = `${plural("count_employees", found.total)}${langs ? ` ${langs}` : ""}`;
    for (const l of found.languages) {
      if (store.state.course.languages.includes(l.code)) continue;
      suggest.append(h("p", {}, t("intended_needs", { count: plural("count_employees", l.people), lang: t(`language_${l.code}`) }), " ",
        h("button", { type: "button", class: "plain", onclick: () => { saveDetails({ languages: [...store.state.course.languages, l.code] }); draw(); } }, t("language_add", { lang: t(`language_${l.code}`) }))));
    }
  };
  const save = async () => {
    store.state.intended.rule = structuredClone(rule);
    saveDetails({ intended: rule });
    const mine = ++asking;
    const found = await countAudience(rule).catch(() => null);
    if (mine === asking) { tell(found); if (found) { Object.assign(store.state.intended, found); refreshFacets(); } }
  };
  const chip = (kind, unit) => {
    const on = () => rule[kind].includes(unit.id);
    const button = h("button", { type: "button", class: "chip", "aria-pressed": String(on()), onclick: () => {
      rule[kind] = on() ? rule[kind].filter((x) => x !== unit.id) : [...rule[kind], unit.id];
      button.setAttribute("aria-pressed", String(on()));
      save();
    } }, h("bdi", {}, unit.name), h("span", { class: "chip__n" }, String(unit.people)));
    return button;
  };
  const groups = h("div", { class: "units", hidden: rule.everyone }, kinds.map((kind) => h("div", { class: "units__kind" },
    h("h4", { id: `intended-${kind}` }, t(`units_${kind}`)), h("div", { class: "chips", role: "group", "aria-labelledby": `intended-${kind}` }, config.units[kind].map((u) => chip(kind, u))))));
  const everyone = checkbox(t("intended_everyone", { count: plural("count_employees", config.units.staff) }), rule.everyone, (on) => { rule.everyone = on; groups.hidden = on; save(); });
  tell(store.state.intended);
  return h("section", { class: "intended" }, h("h3", {}, t("intended_heading")), h("p", { class: "hint" }, t("intended_hint")), everyone,
    kinds.length ? groups : h("p", { class: "hint" }, t("intended_no_units")), result, suggest);
}

// The languages the course is offered in, how complete each is, and writing in one of them.
function languagesPanel() {
  const { course, coverage } = store.state;
  return h("section", { class: "languages" }, h("h3", {}, t("languages_heading")), h("p", { class: "hint" }, t("languages_hint")),
    h("ul", { class: "languages__list" }, config.content_languages.map(([code]) => {
      const offered = course.languages.includes(code);
      const first = code === course.language;
      const done = coverage[code];
      return h("li", { class: offered ? "is-offered" : "" },
        h("strong", {}, t(`language_${code}`)),
        h("span", {}, first ? t("language_first") : offered ? t("language_done", { n: done?.percent ?? 0 }) : t("language_not_offered")),
        offered && !first && done ? h("progress", { class: "progress", max: 100, value: done.percent, "aria-hidden": "true" }) : h("span", {}),
        h("span", { class: "actions" },
          offered && code !== course.editing ? h("button", { type: "button", class: "button button--line", onclick: () => write(code) }, t("language_write", { lang: t(`language_${code}`) })) : null,
          !offered ? h("button", { type: "button", class: "plain", onclick: () => { saveDetails({ languages: [...course.languages, code] }); draw(); } }, t("language_add", { lang: t(`language_${code}`) })) : null,
          offered && !first && code !== course.editing ? h("button", { type: "button", class: "plain", onclick: () => { saveDetails({ languages: course.languages.filter((c) => c !== code) }); draw(); } }, t("language_drop")) : null));
    })));
}

// ---- Step 1, the course: its name and its goal are all it needs. A summary helps; the rest waits, optional, with
// sensible values already in place (docs/academy/studio/five-steps.md). ----
function aboutView() {
  const { course } = store.state;
  const shown = poster();
  const set = (name) => (value) => { saveDetails({ [name]: value }); shown.write(); };
  const source = course.source ?? {};
  const words = [
    field(t("field_title"), textArea(course.title, (v) => set("title")(v.replace(/\n/g, " ")), { class: "input input--title", maxlength: 200, placeholder: source.title ?? "", ...content(), onkeydown: (e) => { if (e.key === "Enter") e.preventDefault(); } })),
    sourceHint(source.title),
    field(t("field_goal"), textArea(course.goal, set("goal"), { maxlength: 1000, rows: 2, placeholder: t("goal_hint"), ...content() })),
    sourceHint(source.goal),
    field(t("field_summary"), textArea(course.summary, set("summary"), { maxlength: 600, rows: 2, ...content() }), t("summary_hint")),
    sourceHint(source.summary),
  ];
  const audience = [field(t("aim_audience_words"), textInput(course.audience, set("audience"), { maxlength: 300, placeholder: t("aim_audience_hint"), ...content() })), sourceHint(source.audience)];
  const wrong = h("p", { class: "wrong", id: "details-wrong", role: "alert" }, refusalFor("course", null));
  if (writingOther()) {
    return h("div", { class: "identity" }, h("div", { class: "identity__form" },
      h("p", { class: "banner banner--calm" }, t("writing_in", { lang: t(`language_${course.editing}`), first: t(`language_${course.language}`) })), wrong, ...words, ...audience), shown);
  }
  return h("div", { class: "stack stack--wide" },
    h("div", { class: "identity" }, h("div", { class: "identity__form" }, wrong, ...words), shown),
    h("details", { class: "disclose", id: "about-more", open: course.languages.length > 1 }, h("summary", {}, h("strong", {}, t("about_more")), h("span", { class: "hint" }, t("about_more_hint"))),
      h("div", { class: "stack" }, durationLine(), ...audience,
        coverPicker(course.cover, (name) => { saveDetails({ cover: name }); shown.wear(name, 0.4); drawJourney(view.page); }), languagesPanel())));
}

// The duration is worked out from the lessons. The author may set it, and may go back to the estimate at any time.
function durationLine() {
  const { course, estimate } = store.state;
  const box = h("div", { class: "duration" });
  const draw = () => {
    const own = store.state.course.minutes;
    if (own) {
      const input = numberInput(own, (v) => saveDetails({ minutes: v }), { min: 1, max: 6000 });
      box.replaceChildren(field(t("field_minutes"), input), h("button", { type: "button", class: "plain", onclick: () => { saveDetails({ minutes: null }); store.state.course.minutes = null; draw(); } }, t("estimate_auto")));
      return;
    }
    fill(box,
      h("p", { class: "duration__line" }, estimate ? t("estimate_line", { time: plural("count_minutes", estimate) }) : t("estimate_none")),
      estimate ? h("p", { class: "hint" }, t("estimate_from")) : null,
      h("button", { type: "button", class: "plain", onclick: () => { const v = estimate ?? 10; saveDetails({ minutes: v }); store.state.course.minutes = v; draw(); box.querySelector("input")?.focus(); } }, t("estimate_set")));
  };
  draw();
  return box;
}

// ---- Step 3, completion and passing: one decision when the course has questions (do they decide a pass), a pass
// mark already set to the Academy's own (75) once they do, and the certificate. Each activity's points, attempts and
// whether it is required keep their values unless the author opens the table to change them. ----
function assessView() {
  const asked = lessons().flatMap((lesson) => lesson.blocks.filter((b) => config.kinds.activity.includes(b.kind)).map((block) => ({ lesson, block })));
  const { course } = store.state;
  const scored = () => asked.filter(({ block }) => block.kind === "question" && block.data.required);
  const need = h("p", { class: "assess__need", role: "status" });
  const tell = () => {
    const total = scored().reduce((sum, { block }) => sum + block.data.points, 0);
    const mark = store.state.course.pass_mark;
    const scoredNow = store.state.course.scored;
    need.textContent = !total ? t("assess_no_questions") : scoredNow === false ? t("assess_practice_line") : mark ? t("assess_need", { need: Math.ceil((total * mark) / 100), total }) : t("assess_no_mark");
  };
  const row = ({ lesson, block }) => {
    const save = (changes) => { edit("block", block.id, { ...find("block", block.id).data, ...changes }); Object.assign(block.data, changes); tell(); };
    const text = block.data.prompt || block.data.statement || "";
    const label = (key) => ({ "aria-label": `${t(key)} ${text || t(`kind_${block.kind}`)}` });
    const number = (value, on, key, max, props = {}) => { const el = numberInput(value, on, { min: 1, max }); Object.entries({ ...label(key), ...props }).forEach(([k, v]) => el.setAttribute(k, v)); return el; };
    return h("li", { class: "ask", data: { block: block.id } },
      h("div", { class: "ask__what" }, h("span", {}, t(`kind_${block.kind}`)), h("strong", { ...content() }, h("bdi", {}, text || t("assess_edit"))),
        h("p", {}, `${t("assess_in", { name: lessonName(lesson) })} `, h("a", { href: `#lesson/${lesson.id}/${block.id}` }, t("assess_edit")))),
      block.kind === "question" ? h("label", { class: "ask__field" }, h("span", {}, t("assess_points")), number(block.data.points, (v) => save({ points: v ?? 1 }), "assess_points", 100)) : h("span", { class: "ask__field" }),
      block.kind === "question" ? h("label", { class: "ask__field" }, h("span", {}, t("assess_attempts")), number(block.data.attempts, (v) => save({ attempts: v }), "assess_attempts", 20, { placeholder: t("assess_unlimited") })) : h("span", { class: "ask__field" }),
      h("label", { class: "check" }, h("input", { type: "checkbox", checked: block.data.required, ...label("assess_required"), onchange: (e) => save({ required: e.target.checked }) }), h("span", {}, t("assess_required"))));
  };
  tell();
  const count = lessons().length;
  const required = asked.filter(({ block }) => block.data.required).length;
  return h("div", { class: "assess" },
    h("p", { class: "wrong", id: "details-wrong", role: "alert" }, refusalFor("course", null)),
    h("section", {}, h("h3", {}, t("assess_pass")), scoringChoice(scored().length > 0, tell), need),
    h("section", {}, h("h3", {}, t("complete_rule")), h("p", {}, count ? `${t("complete_lessons", { lessons: plural("count_lessons", count) })}${required ? ` ${t("complete_activities", { n: required })}` : ""}` : t("completion_body"))),
    asked.length ? h("details", { class: "disclose", id: "assess-each" }, h("summary", {}, h("strong", {}, t("assess_adjust")), h("span", { class: "hint" }, t("assess_adjust_hint"))),
      h("ol", { class: "asks" }, asked.map(row))) : h("p", { class: "hint" }, t("assess_none")),
    h("section", {}, h("h3", {}, t("certificate_heading")), checkbox(t("certificate_on"), course.certificate, (v) => saveDetails({ certificate: v })), h("p", { class: "hint" }, t("certificate_hint")),
      h("p", {}, h("a", { href: config.urls.certificate, target: "_blank", rel: "noopener" }, t("certificate_see")))));
}

// Whether the required questions decide a result. Not every training needs a pass mark: practice questions only
// help people learn, and completing the activities is what counts.
const PASS_MARK = 75;
function scoringChoice(hasQuestions, tell) {
  const { course } = store.state;
  if (!hasQuestions && course.scored !== true) return h("p", { class: "hint" }, t("scoring_no_questions"));
  const name = uid();
  const mark = field(t("field_pass_mark"), numberInput(course.pass_mark, (v) => { saveDetails({ pass_mark: v }); tell(); }, { min: 1, max: 100 }));
  mark.hidden = course.scored !== true;
  const option = (value, key) => h("label", { class: "purpose" }, h("input", { type: "radio", name, checked: course.scored === value, onchange: () => {
    // A scored course starts from the pass mark every Academy course uses; the author may change it.
    const passMark = value ? (store.state.course.pass_mark ?? PASS_MARK) : null;
    saveDetails({ scored: value, pass_mark: passMark });
    store.state.course.pass_mark = passMark;
    mark.querySelector("input").value = passMark ?? "";
    mark.hidden = !value;
    tell();
  } }), h("span", {}, h("strong", {}, t(`scoring_${key}`)), h("span", {}, t(`scoring_${key}_about`))));
  return h("div", { class: "stack" }, h("fieldset", { class: "purposes" }, h("legend", { class: "sr-only" }, t("assess_pass")),
    h("div", { class: "purposes__grid purposes__grid--two" }, option(true, "scored"), option(false, "practice"))), mark);
}

// Words across the course at an unhurried 180 a minute, plus half a minute for each activity.
function readingMinutes() {
  let words = 0;
  let activities = 0;
  for (const { blocks } of lessons()) for (const { kind, data } of blocks) {
    if (config.kinds.activity.includes(kind)) activities += 1;
    words += JSON.stringify(data).replace(/<[^>]+>|"(?:key|mode|asset)":"[^"]*"|"\w+":/g, " ").split(/[\s"{}[\],]+/).filter((w) => /\p{L}/u.test(w)).length;
  }
  return Math.max(1, Math.round(words / 180 + activities / 2));
}

function coverPicker(chosen, pick) {
  const name = uid();
  return h("fieldset", { class: "covers" }, h("legend", { class: "label" }, t("field_cover")), h("p", { class: "hint" }, t("cover_hint")), h("div", { class: "covers__grid" },
    config.covers.map((cover) => h("label", { class: "covers__item" },
      h("input", { type: "radio", name, value: cover.name, class: "sr-only", checked: cover.name === chosen, onchange: () => pick(cover.name) }),
      h("img", { src: cover.src, alt: "", width: 400, height: 300, loading: "lazy" }), h("span", {}, cover.label)))));
}

// ---- Recently deleted ----
function trashView() {
  const list = h("ul", { class: "trash" });
  trash().then((gone) => {
    if (!gone.length) { list.replaceWith(h("p", { class: "hint" }, t("trash_empty"))); return; }
    list.replaceChildren(...gone.map((item) => {
      const name = item.at === "block" ? t(`kind_${item.kind}`) : item.title || t(item.at === "module" ? "untitled_module" : "untitled_lesson");
      const about = [item.at === "module" ? t("module_title") : item.at === "lesson" ? t("lesson_title") : "", item.text, item.lesson ? t("trash_in", { name: item.lesson }) : "", t("trash_when", { when: `${day(item.when)} ${clock(item.when)}` })].filter(Boolean);
      return h("li", {}, h("div", {}, h("strong", {}, h("bdi", {}, name)), h("p", { class: "hint" }, about.map((x, i) => [i ? h("span", { "aria-hidden": "true" }, ", ") : null, h("bdi", {}, x)]).flat())),
        h("button", { type: "button", class: "button button--line", "aria-label": `${t("trash_restore")} ${name}`, onclick: () => run(`${item.at}.restore`, { id: item.id }) }, t("trash_restore")));
    }));
  }, (error) => { list.replaceWith(h("p", { class: "wrong" }, error.message)); });
  return h("div", { class: "panel" }, h("h2", {}, t("trash")), list);
}

// ---- Stage 6, sources and review: every lesson names its sources, the links are checked, and the author reviews ----
const hasSource = (lesson) => lesson.blocks.some((b) => b.kind === "sources" && b.data.items.some((i) => i.title.trim()));
const csrf = () => document.querySelector("[name=csrfmiddlewaretoken]")?.value ?? "";

function linkChecker() {
  const result = h("div", { class: "links", role: "status" });
  const button = h("button", { type: "button", class: "button button--line", onclick: async () => {
    button.disabled = true;
    result.replaceChildren(h("p", {}, h("span", { class: "ring", "aria-hidden": "true" }), t("sources_links_checking")));
    try {
      let found = await (await fetch(config.urls.links, { method: "POST", credentials: "same-origin", headers: { "X-CSRFToken": csrf(), Accept: "application/json" } })).json();
      for (let n = 0; n < 40 && found.state === "checking"; n += 1) {
        await new Promise((go) => { setTimeout(go, 1500); });
        found = await (await fetch(config.urls.links, { credentials: "same-origin", headers: { Accept: "application/json" } })).json();
      }
      if (!found.checked) result.replaceChildren(h("p", {}, t("sources_links_none")));
      else if (!found.bad.length) result.replaceChildren(h("p", { class: "links__ok" }, t("sources_links_ok"), ` ${plural("count_links", found.checked)}`));
      else result.replaceChildren(h("p", { class: "wrong" }, t("sources_links_bad")), h("ul", { class: "links__bad" }, found.bad.map((b) => h("li", {},
        h("bdi", { dir: "ltr" }, b.url), " ", h("span", { class: "hint" }, b.status ? String(b.status) : t("sources_links_unreachable")),
        b.lesson ? [" ", h("a", { href: `#lesson/${b.lesson}` }, h("bdi", {}, lessonName(find("lesson", b.lesson))))] : null))));
    } catch {
      result.replaceChildren(h("p", { class: "wrong" }, t("error_generic")));
    }
    button.disabled = false;
  } }, t("sources_links"));
  return h("section", { class: "stack" }, h("h3", {}, t("sources_links")), h("p", { class: "hint" }, t("sources_links_hint")), h("div", {}, button), result);
}

function reviewList() {
  const { review } = store.state;
  const confirmed = new Set(review.confirmed);
  const save = async (key, on) => {
    if (on) confirmed.add(key); else confirmed.delete(key);
    await run("review.confirm", { keys: [...confirmed] });
    document.getElementById(`check-${key}`)?.focus();
  };
  const blocking = store.state.issues.filter((i) => i.code !== "review_unconfirmed").length;
  return h("section", { class: "stack review-list" }, h("h3", {}, t("review_heading")), h("p", { class: "hint" }, t("review_hint")),
    blocking ? h("p", { class: "banner banner--calm" }, t("review_wait", { count: plural("count_left", blocking) })) : null,
    h("ul", { class: "checks-list" }, review.checks.map((key) => h("li", {}, h("label", { class: "check check--big" },
      h("input", { type: "checkbox", id: `check-${key}`, checked: confirmed.has(key), onchange: (e) => save(key, e.target.checked) }),
      h("span", {}, t(`check_${key}`)))))));
}

// Notes that do not stop publishing, in two levels, each with why it matters and a way straight to the place.
const NOTE_STAGE = { note_summary: "#about", note_audience: "#aim", note_no_activity: "#content" }; // #aim opens the optional details
function noteHref(note) {
  if (note.at === "course") return NOTE_STAGE[note.code] ?? "#content";
  if (note.at === "lesson") return `#lesson/${note.lesson}`;
  return `#lesson/${note.lesson}/${note.id}`;
}
function notesPanel() {
  const { notes } = store.state;
  const group = (level) => {
    const rows = notes.filter((n) => n.level === level);
    if (!rows.length) return null;
    return h("section", { class: `notes notes--${level}` }, h("h3", {}, t(`notes_${level}`)), h("p", { class: "hint" }, t(`notes_${level}_hint`)),
      h("ul", { class: "notes__list" }, rows.map((n) => {
        const [what, why] = t(n.code).split("\n");
        const place = n.lesson ? lessonName(find("lesson", n.lesson)) : "";
        return h("li", {}, h("div", {}, h("strong", {}, what), place ? h("span", { class: "hint" }, ` ${t("assess_in", { name: place })}`) : null, why ? h("p", { class: "hint" }, why) : null),
          h("a", { class: "button button--line", href: noteHref(n) }, t("note_fix")));
      })));
  };
  const parts = [group("quality"), group("suggestion")].filter(Boolean);
  return parts.length ? h("div", { class: "stack" }, ...parts) : h("p", { class: "hint" }, t("notes_none"));
}

function sourcesView() {
  const all = lessons();
  if (!all.length) return h("p", { class: "hint" }, t("review_look_empty"));
  const rows = all.map((lesson) => {
    const ok = hasSource(lesson);
    const block = lesson.blocks.find((b) => b.kind === "sources");
    const count = block ? block.data.items.filter((i) => i.title.trim()).length : 0;
    const add = async () => {
      const done = await run("block.add", { lesson: lesson.id, kind: "sources", index: lesson.blocks.length });
      if (done) window.location.hash = `#lesson/${lesson.id}`;
    };
    return h("li", { class: ok ? "is-ok" : "is-missing" },
      h("span", { class: "sourced__mark", "aria-hidden": "true" }),
      h("div", { class: "sourced__what" }, h("strong", {}, h("bdi", {}, lessonName(lesson))),
        h("p", { class: "hint" }, ok ? `${t("sources_ok")} ${plural("count_sources", count)}` : t("sources_missing"))),
      block ? h("a", { class: "button button--line", href: `#lesson/${lesson.id}/${block.id}` }, t("assess_edit"))
        : h("button", { type: "button", class: "button button--line", onclick: add }, t("sources_add")));
  });
  return h("div", { class: "stack stack--wide" },
    h("section", { class: "stack" }, h("h3", {}, t("sources_heading")), h("p", { class: "hint" }, t("sources_hint")), h("ol", { class: "sourced" }, rows)),
    linkChecker(), notesPanel(), reviewList());
}

// ---- Step 4, review and preview: every lesson names its sources, the course is seen as an employee will see it,
// then the six checks are confirmed. ----
function reviewView() {
  if (!lessons().length) return sourcesView();
  const see = h("section", { class: "stack", id: "review-see" }, h("h3", {}, t("review_see")), previewView());
  const sources = sourcesView();
  sources.insertBefore(see, sources.children[1] ?? null); // after the sources, before the links, notes and the six checks
  return sources;
}

// The course as an employee will see it, on a phone or a computer.
function previewView() {
  const { course } = store.state;
  if (!lessons().length) return h("p", { class: "hint" }, t("review_look_empty"));
  const src = `${config.urls.preview}?embed=1&language=${course.editing}`;
  const box = h("div", { class: "device device--phone" }, h("iframe", { class: "device__frame", title: t("review_see"), src }));
  const tools = h("div", { class: "device__tools", role: "group", "aria-label": t("review_see") });
  const pick = (name) => h("button", { type: "button", class: "chip", "aria-pressed": String(name === "phone"), onclick: () => {
    box.className = `device device--${name}`;
    tools.querySelectorAll(".chip").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.device === name)));
  }, data: { device: name } }, t(`preview_${name}`));
  tools.append(pick("phone"), pick("desktop"), h("a", { href: `${config.urls.preview}?language=${course.editing}`, target: "_blank", rel: "noopener" }, t("preview_open")));
  return h("div", { class: "stack stack--wide preview-stage" }, tools, box);
}

// ---- Availability: who the approved course reaches. The content is one; only the way to it differs. ----
function shareView() {
  const box = h("div", { class: "stack stack--wide share" }, h("p", { class: "hint" }, t("loading")));
  if (!store.state.versions.length) { box.replaceChildren(h("p", { class: "hint" }, t("share_unpublished")), stepLink("publish", "step_on", "button button--line")); return box; }
  const call = async (body) => {
    const response = await fetch(config.urls.share, { method: body ? "POST" : "GET", credentials: "same-origin",
      headers: { Accept: "application/json", "Content-Type": "application/json", "X-CSRFToken": csrf() }, body: body ? JSON.stringify(body) : undefined });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || t("error_generic"));
    return data;
  };
  let mode = "general";
  let againOpen = false; // once the author opens "make it available another way", it stays open while they work in it
  const draw = (share, message) => {
    if (store.state.opening) { store.state.opening.library = share.library; store.state.opening.open = share.assignments.length > 0; drawJourney(view.page); }
    const now = h("section", { class: "stack" }, h("h3", {}, t("share_now")),
      !share.library && !share.assignments.length ? h("p", { class: "hint" }, t("share_none")) : null,
      share.library ? h("div", { class: "share__row" }, h("span", {}, t("share_library_on")),
        h("button", { type: "button", class: "plain", onclick: () => act({ action: "library", open: false }) }, t("share_library_close"))) : null,
      ...share.assignments.map((a) => h("div", { class: "share__row" },
        h("div", {}, h("strong", {}, a.personal ? `${t("share_row_personal")} ${a.names[0] ?? ""}` : a.everyone ? t("share_row_everyone") : plural("count_employees", a.people)),
          h("p", { class: "hint" }, [a.required ? t("share_required") : t("share_optional"), a.due_on ? `${t("share_due")} ${a.due_on}` : "", a.personal ? t("share_private") : ""].filter(Boolean).join(" و")),
          a.sent ? h("p", { class: "hint" }, `${t("share_email_status")} ${t(a.sent.status === "accepted" || a.sent.status === "delivered" ? "share_sent" : a.sent.status === "failed" ? "share_failed" : "share_waiting")}`) : null),
        h("button", { type: "button", class: "plain", onclick: () => act({ action: "end", assignment: a.id }) }, t("share_end")))),
      // A new version reaches people who already began only when someone moves them, after saying what it does
      share.behind ? h("div", { class: "share__row" }, h("span", {}, t("share_behind", { n: share.behind })),
        h("button", { type: "button", class: "button button--line", onclick: () => {
          if (window.confirm(t("share_move_confirm", { version: share.version }))) act({ action: "move" });
        } }, t("share_move", { version: share.version }))) : null);
    // A training for one employee: no choice of who, only its review and one send (docs/academy/individual-training.md)
    if (share.recipient) {
      box.replaceChildren(...[message ? h("p", { class: "wrong", role: "alert" }, message) : null, now, share.personal ? null : personalForm(share)].filter(Boolean));
      return;
    }
    const pick = (value, key) => h("label", { class: "purpose" }, h("input", { type: "radio", name: "share-kind", checked: mode === value, onchange: () => { mode = value; draw(share); } }),
      h("span", {}, h("strong", {}, t(`share_${key}`)), h("span", {}, t(`share_${key}_about`))));
    const how = h("section", { class: "stack" }, h("h3", {}, t("share_kind")), h("div", { class: "purposes__grid purposes__grid--two" }, pick("general", "general"), pick("personal", "personal")),
      mode === "general" ? generalForm(share) : personalForm(share));
    // Already available: making it available again is a second, rarer task, folded under one line until it is wanted.
    const shared = share.library || share.assignments.length > 0;
    const again = shared ? h("details", { class: "share__again", open: againOpen || undefined, ontoggle: (e) => { againOpen = e.currentTarget.open; } },
      h("summary", {}, t("share_again")), how) : how;
    box.replaceChildren(...[message ? h("p", { class: "wrong", role: "alert" }, message) : null, now, again].filter(Boolean));
  };
  const act = async (body) => { try { last = (await call(body)).share; draw(last); } catch (error) { draw(last, error.message); } };
  let last = null;
  const status = (name, about) => h("label", { class: "purpose" }, h("input", { type: "radio", name: "share-status", value: name, checked: name === "required" }), h("span", {}, h("strong", {}, t(`share_${name}`)), h("span", {}, t(about))));
  // A due date and a note are optional: folded under one line, so the step asks only who and whether it is required.
  const extras = () => [h("details", { class: "share__extras" }, h("summary", {}, t("share_extras")), h("div", { class: "stack" },
    field(t("share_due"), h("input", { class: "input", type: "date", name: "due", min: new Date().toISOString().slice(0, 10) }), t("share_due_hint")),
    field(t("share_note"), h("textarea", { class: "input", name: "note", rows: 2, maxlength: 400 }), t("share_note_hint"))))];
  const read = (form) => ({ required: form.querySelector("[name=share-status]:checked")?.value !== "optional", due_on: form.querySelector("[name=due]").value, note: form.querySelector("[name=note]").value });
  const langNote = (share, people) => {
    const away = people.filter((p) => !share.ready.includes(p.language));
    return away.length ? h("p", { class: "banner banner--calm" }, t("share_lang_note", { names: away.map((p) => p.name).join(" و") })) : null;
  };

  function generalForm(share) {
    const chosen = new Set();
    const everyone = h("input", { type: "radio", name: "share-who", checked: true, onchange: () => { list.hidden = true; note.replaceChildren(); } });
    const some = h("input", { type: "radio", name: "share-who", onchange: () => { list.hidden = false; } });
    const note = h("div", {});
    const list = h("div", { class: "chips", hidden: true }, share.employees.map((p) => {
      const chip = h("button", { type: "button", class: "chip", "aria-pressed": "false", onclick: () => {
        if (chosen.has(p.id)) chosen.delete(p.id); else chosen.add(p.id);
        chip.setAttribute("aria-pressed", String(chosen.has(p.id)));
        note.replaceChildren(...[langNote(share, share.employees.filter((x) => chosen.has(x.id)))].filter(Boolean));
      } }, h("bdi", {}, p.name));
      return chip;
    }));
    const form = h("form", { class: "stack", onsubmit: async (e) => {
      e.preventDefault();
      const data = read(form);
      if (everyone.checked && !data.required && !data.due_on && !data.note) await act({ action: "library", open: true });
      else await act({ action: "general", everyone: everyone.checked, people: [...chosen], ...data });
    } },
      h("fieldset", { class: "stack" }, h("legend", { class: "label" }, t("share_who")),
        h("label", { class: "check" }, everyone, h("span", {}, t("share_everyone"))), h("label", { class: "check" }, some, h("span", {}, t("share_some"))), list, note),
      h("fieldset", { class: "purposes" }, h("legend", { class: "label" }, t("share_status")), h("div", { class: "purposes__grid purposes__grid--two" }, status("required", "share_required_about"), status("optional", "share_optional_about"))),
      ...extras(), h("div", {}, h("button", { class: "button button--big" }, t("share_go"))));
    return form;
  }

  function personalForm(share) {
    const fixed = share.recipient;
    if (fixed?.refused) return h("p", { class: "wrong", role: "alert" }, t("share_recipient_refused"));
    if (!fixed && !share.employees.length) return h("p", { class: "hint" }, t("share_none_employees"));
    const key = crypto.randomUUID();
    const select = h("select", { class: "input", name: "person" }, h("option", { value: "" }, t("share_employee_pick")), share.employees.map((p) => h("option", { value: p.id }, p.name)));
    const email = h("input", { class: "input", type: "email", name: "email", dir: "ltr", autocomplete: "off" });
    const note = h("div", {});
    const shown = h("div", { class: "stack" });
    const result = h("div", { role: "status" });
    const send = h("button", { type: "button", class: "button button--big", hidden: true }, t(fixed ? "share_recipient_send" : "share_send"));
    const who = () => (fixed ? {} : { person: select.value || null, email: select.value ? "" : email.value });
    const review = () => h("section", { class: "stack recipient" }, h("h3", {}, t("share_recipient_title")),
      h("dl", { class: "recipient__facts" },
        h("div", {}, h("dt", {}, t("share_recipient_who")), h("dd", {}, h("bdi", {}, fixed.name), h("bdi", { dir: "ltr", class: "recipient__email" }, fixed.email))),
        h("div", {}, h("dt", {}, t("share_recipient_course")), h("dd", {}, h("bdi", {}, store.state.course.title)))),
      h("p", { class: "hint" }, t(fixed.account ? "share_recipient_has" : "share_recipient_new")),
      stepLink("preview", "share_recipient_check", "plain"));
    select.addEventListener("change", () => {
      const p = share.employees.find((x) => String(x.id) === select.value);
      note.replaceChildren(...[p && !share.ready.includes(p.language) ? h("p", { class: "banner banner--calm" }, t("share_lang_note_one")) : null].filter(Boolean));
      send.hidden = true; shown.replaceChildren();
    });
    const form = h("form", { class: "stack", onsubmit: async (e) => {
      e.preventDefault();
      try {
        const { preview } = await call({ action: "preview", ...who(), ...read(form) });
        const query = new URLSearchParams(Object.entries({ ...who(), ...read(form) }).filter(([, v]) => v !== null && v !== "").map(([k, v]) => [k, String(v)]));
        shown.replaceChildren(h("p", {}, h("strong", { class: "mail-subject" }, preview.subject)), h("iframe", { class: "mail-preview", title: t("share_preview"), src: `${config.urls.share_preview}?${query}` }));
        if (!preview.preferred && !note.childElementCount) note.replaceChildren(h("p", { class: "banner banner--calm" }, t("share_lang_note_one")));
        send.hidden = false;
      } catch (error) { shown.replaceChildren(h("p", { class: "wrong", role: "alert" }, error.message)); }
    } },
      ...(fixed ? [review()] : [field(t("share_employee"), select), field(t("share_or_email"), email)]), note,
      h("fieldset", { class: "purposes" }, h("legend", { class: "label" }, t("share_status")), h("div", { class: "purposes__grid purposes__grid--two" }, status("required", "share_required_about"), status("optional", "share_optional_about"))),
      ...extras(), h("div", {}, h("button", { class: "button button--line" }, t("share_preview"))), shown, h("div", {}, send), result);
    send.addEventListener("click", async () => {
      send.disabled = true;
      result.replaceChildren(h("p", {}, h("span", { class: "ring", "aria-hidden": "true" }), t("share_sending")));
      try {
        const answer = await call({ action: "personal", key, ...who(), ...read(form) });
        let state = answer.email.status;
        for (let n = 0; n < 40 && ["queued", "sending"].includes(state); n += 1) {
          await new Promise((go) => { setTimeout(go, 1500); });
          state = (await (await fetch(`${config.urls.share}?email=${answer.email.id}`, { credentials: "same-origin", headers: { Accept: "application/json" } })).json()).status;
        }
        const ok = state === "accepted" || state === "delivered";
        fill(result, h("p", { class: ok ? "links__ok" : "wrong" }, t(ok ? "share_sent" : state === "failed" || state === "bounced" ? "share_failed" : "share_waiting")), ok ? h("p", { class: "hint" }, t("share_sent_hint")) : null);
        last = (await call()).share;
        const done = result.cloneNode(true);
        draw(last);
        box.prepend(done);
      } catch (error) {
        result.replaceChildren(h("p", { class: "wrong", role: "alert" }, error.message));
        send.disabled = false;
      }
    });
    return form;
  }

  call().then((data) => { last = data.share; draw(last); }, (error) => box.replaceChildren(h("p", { class: "wrong" }, error.message)));
  return box;
}

// ---- Step 5: publishing ----
// Replacing the draft is explained and confirmed in place, where the version is, not in a dialog.
function restoreButton(n) {
  const box = h("span", { class: "restore" });
  const ask = h("button", { type: "button", class: "plain", "aria-label": `${t("version_restore")} ${t("version_n", { n })}`, onclick: () => {
    const go = h("button", { type: "button", class: "button", onclick: async () => { go.disabled = true; if (await rewind("restore", n)) toast(t("restored", { n })); else go.disabled = false; } }, t("version_restore_confirm"));
    box.replaceChildren(h("span", { class: "hint" }, t("version_restore_hint", { n })), go, h("button", { type: "button", class: "plain", onclick: () => { box.replaceChildren(ask); ask.focus(); } }, t("cancel")));
    go.focus();
  } }, t("version_restore"));
  box.append(ask);
  return box;
}

// Who takes the published course. Publishing assigns it to nobody: whoever runs training assigns it, and the author
// sees counts here, never names.
function openingView() {
  const now = store.state.opening;
  const { course, coverage } = store.state;
  const section = h("section", {}, h("h3", {}, t("who_heading")));
  const unready = course.languages.filter((code) => coverage[code]?.percent < 100);
  if (unready.length) section.append(h("p", {}, t("who_unready", { langs: unready.map((c) => `${t(`language_${c}`)} ${coverage[c].percent} ${t("percent")}`).join(listJoin()) })));
  section.append(h("p", {}, now.open ? t("who_assigned", { count: plural("count_employees", now.reach), n: now.assignments }) : t("who_none")));
  if (now.started) section.append(h("p", {}, t("open_numbers", now)));
  if (now.behind) section.append(h("p", { class: "hint" }, plural("count_behind", now.behind)));
  // Making it available, and moving people to a new version, happen in the availability step
  section.append(course.can_assign ? h("p", {}, stepLink("share", "who_assign", "button button--line")) : h("p", { class: "hint" }, t("who_by_manager")));
  return section;
}

// The moment of publishing: the last piece of the artwork is painted and the version gets its number.
function sealed(number) {
  const { course, opening: open } = store.state;
  const art = h("div", { class: "sealed__art art" });
  load(art, artOf(course.cover).src, 1).then((svg) => svg && paint(svg, 1, { from: 0.15 }));
  const stamp = h("p", { class: "sealed__number", "aria-hidden": "true" }, String(number));
  if (!calm()) requestAnimationFrame(() => play(stamp, [{ opacity: 0, transform: "scale(1.5)" }, { opacity: 1, transform: "none" }], { duration: SCENE, delay: 900 }));
  return h("div", { class: `sealed art--${course.cover}` }, art, h("div", { class: "sealed__text" }, stamp,
    h("h3", {}, t("sealed")), h("p", {}, t(open?.open ? "sealed_again" : "sealed_body", { n: number }))));
}

// ---- Station 3, the review: the whole course checked on one page before it is published ----
// Each part of the course is one row: what it is now, and "Change", which opens it in place (a "check answers" page).
// A row opens by itself when something in it stops publishing, or when a link points at it.
let opened = null; // the row a link asked for, e.g. #publish/completion

function check(key, label, value, body, { open = false, wrong = false } = {}) {
  const row = h("details", { class: `facet${wrong ? " facet--wrong" : ""}`, id: `check-${key}`, open: open || opened === key },
    h("summary", {}, h("span", { class: "facet__label" }, label), h("span", { class: "facet__value" }, value),
      h("span", { class: "facet__change", "aria-hidden": "true" }, t("review_change")), h("span", { class: "sr-only" }, t("review_change_of", { name: label }))),
    h("div", { class: "facet__body" }, body));
  return row;
}

function completionLine() {
  const { course } = store.state;
  const asked = lessons().flatMap((x) => x.blocks).filter((b) => config.kinds.activity.includes(b.kind) && b.data.required);
  const questions = asked.some((b) => b.kind === "question");
  if (!asked.length) return t("review_completion_lessons");
  if (questions && course.scored === null) return t("review_completion_undecided");
  if (questions && course.scored) return course.pass_mark ? t("review_completion_scored", { mark: course.pass_mark }) : t("review_completion_no_mark");
  return t("review_completion_done", { n: asked.length });
}

// What each review row says now. Rows are re-read after every change, so an open row and its summary never disagree.
function facetValues() {
  const { course, coverage, intended } = store.state;
  const shown = lessons();
  return {
    look: shown.length ? plural("count_lessons", shown.length) : t("review_none_yet"),
    completion: completionLine(),
    audience: intended.total ? plural("count_employees", intended.total) : t("review_audience_none"),
    languages: course.languages.map((code) => code === course.language ? t(`language_${code}`) : `${t(`language_${code}`)} ${coverage[code]?.percent ?? 0} ${t("percent")}`).join(listJoin()),
    cover: config.covers.find((c) => c.name === course.cover)?.label ?? "",
    kind: t(`purpose_${course.purpose || "none"}`),
  };
}

function refreshFacets() {
  if (view.page !== "publish") return;
  for (const [key, text] of Object.entries(facetValues())) {
    const spot = document.querySelector(`#check-${key} .facet__value`);
    if (spot && spot.textContent !== text) spot.textContent = text;
  }
  const wrong = store.state.issues.some((i) => ["pass_mark", "scoring"].includes(i.code));
  document.getElementById("check-completion")?.classList.toggle("facet--wrong", wrong);
}

function reviewChecks() {
  const { course, issues } = store.state;
  const shown = lessons();
  const values = facetValues();
  const wrongCompletion = issues.some((i) => ["pass_mark", "scoring"].includes(i.code));
  const look = h("div", { class: "stack" },
    h("p", {}, shown.length ? t("review_look_body", { lessons: plural("count_lessons", shown.length) }) : t("review_look_empty")),
    h("div", { class: "actions" }, course.languages.map((code) => h("a", { class: "button button--line", href: `${config.urls.preview}?language=${code}`, target: "_blank", rel: "noopener", lang: code },
      t("review_look_in", { lang: t(`language_${code}`) })))));
  return h("section", { class: "checks", "aria-labelledby": "checks-title" },
    h("h3", { id: "checks-title" }, t("review_checks")),
    check("look", t("review_look"), values.look, look),
    check("completion", t("review_completion"), values.completion, assessView(), { open: wrongCompletion, wrong: wrongCompletion }),
    check("audience", t("review_audience"), values.audience, audiencePicker()),
    check("languages", t("review_languages"), values.languages, languagesPanel()),
    check("cover", t("review_cover"), values.cover, coverPicker(course.cover, (name) => {
      saveDetails({ cover: name });
      drawJourney(view.page);
      refreshFacets(); // the row says what was chosen at once
    })),
    check("kind", t("review_kind"), values.kind, purposePicker()));
}

function publishView() {
  const { issues, versions, course, changed } = store.state;
  const next = (versions[0]?.number ?? 0) + 1;
  const panel = h("div", { class: "panel review" });
  if (published) {
    panel.append(sealed(published));
    published = null;
  }
  // First what stops publishing, each one a link to the exact place; then the checks; then the decision.
  if (issues.length) {
    panel.append(h("section", { class: "todo-steps" }, h("h3", {}, t("review_by_step")), h("ul", { class: "todo" }, progress().filter((s) => s.left.length || (s.name === "content" && !lessons().length)).map(({ name, left }) => h("li", {},
      h("h4", {}, t(`step_${name}`)), h("ul", {}, (left.length ? left : issues.filter((i) => i.at === "outline")).map((issue) => { const [href, place] = where(issue); return h("li", {}, h("a", { href }, whatIsLeft(issue)), issue.lesson || issue.at === "module" ? h("span", {}, ` ${t("assess_in", { name: place })}`) : null); })))))));
  }
  if (store.state.notes.length) panel.append(notesPanel());
  if (issues.length) {
    panel.append(h("p", { class: "review__wait" }, t("review_wait", { count: plural("count_left", issues.length) })));
  } else if (!changed) {
    panel.append(h("p", {}, t("publish_nothing", { n: versions[0].number })));
  } else if (!course.can_publish) {
    panel.append(h("p", {}, t("publish_ready")), h("p", {}, t("publish_denied")));
  } else {
    const note = textInput("", () => {}, { maxlength: 300, ...content() });
    const button = h("button", { class: "button button--big" }, t("publish_submit", { n: next }));
    panel.append(h("section", { class: "ready" }, h("h3", {}, t("all_ready")), h("h4", {}, t("what_happens")), h("ol", { class: "happens" }, [1, 2, 3].map((n) => h("li", {}, t(`happens_${n}`)))),
      h("form", { class: "stack", onsubmit: async (e) => {
        e.preventDefault();
        if (button.disabled) return;
        button.disabled = true;
        const number = await publish(note.value);
        button.disabled = false;
        if (number) { published = number; draw(); announce(t("published_now", { n: number })); window.scrollTo(0, 0); stage.querySelector("h2").focus({ preventScroll: true }); }
      } }, versions.length ? field(t("publish_note"), note) : null, h("div", {}, button))));
  }
  if (versions.length) panel.append(h("section", { class: "stack", id: "availability" }, h("h3", {}, t("step_share")), h("p", { class: "hint" }, t("stage_share_lead")), shareView()));
  if (versions.length) {
    const { backup } = store.state;
    if (backup) {
      panel.append(h("div", { class: "banner banner--calm" }, h("p", {}, `${t("backup_line", { n: backup.number })} ${day(backup.at)} ${clock(backup.at)}`),
        h("button", { type: "button", class: "plain", onclick: async () => { if (await rewind("undo")) toast(t("restored_back")); } }, t("backup_undo"))));
    }
    panel.append(h("section", {}, h("h3", {}, t("versions")), h("ol", { class: "versions" }, versions.map((v) => h("li", {},
      h("strong", {}, t("version_n", { n: v.number })),
      h("div", {}, v.note ? h("p", {}, h("bdi", {}, v.note)) : null, h("p", { class: "hint" }, `${day(v.at)} ${clock(v.at)} ${t("version_by", { name: v.by })}`)),
      h("div", { class: "actions" }, h("a", { href: `${config.urls.preview}?version=${v.number}`, "aria-label": `${t("version_open")} ${t("version_n", { n: v.number })}` }, t("version_open")),
        v.number === versions[0].number && !changed ? null : restoreButton(v.number)))))));
    if (store.state.opening) panel.append(openingView());  // how it is going, in counts only, never names
  }
  return panel;
}

// The languages of the course, beside the journey: which one is being written and how complete each is.
function drawLanguages() {
  const box = document.getElementById("languages");
  const { course, coverage } = store.state;
  box.hidden = course.languages.length < 2;
  if (box.hidden) { box.replaceChildren(); return; }
  box.replaceChildren(...course.languages.map((code) => h("button", { type: "button", class: "writing__one", "aria-pressed": String(code === course.editing), lang: code,
    onclick: () => { if (code !== course.editing) write(code); } },
    h("span", {}, t(`language_${code}`)), code === course.language ? null : h("span", { class: "writing__n" }, `${coverage[code]?.percent ?? 0} ${t("percent")}`))));
}

// ---- Drawing and moving around ----
const firstUnfinished = () => (lessons().find((x) => x.state !== "ready") ?? lessons()[0])?.id ?? null;

function draw() {
  const { course } = store.state;
  document.getElementById("course-title").firstElementChild.textContent = course.title || course.source?.title || "";
  drawLanguages();
  document.title = `${course.title} ${t("at_academy")}`;
  if (view.page === "content" && !find("lesson", view.lesson)) view.lesson = firstUnfinished();
  const lesson = view.page === "content" && view.lesson ? find("lesson", view.lesson) : null;
  bench.dataset.step = view.page;
  bench.classList.toggle("is-translating", writingOther());
  if (view.page === "trash") stage.replaceChildren(h("h2", { tabindex: "-1" }, t("trash")));
  else drawStage(stage, view.page);
  const body = { trash: trashView, about: aboutView, assess: assessView, review: reviewView, publish: publishView,
    structure: () => (lessons().length ? null : startView()), content: () => (lesson ? lessonView(lesson) : startView()) }[view.page]();
  outline.hidden = !["structure", "content", "trash"].includes(view.page);
  bench.classList.toggle("has-outline", !outline.hidden);
  main.replaceChildren(...[h("div", { id: "banners", class: "canvas" }, banners()), body].filter(Boolean));
  if (lesson) expand(lesson.id);
  drawOutline({ mode: view.page === "structure" ? "board" : "rail", lesson: lesson?.id ?? null });
  drawJourney(view.page);
  drawOnward(lesson);
  if (view.page === "publish" && opened) { document.getElementById(`check-${opened}`)?.scrollIntoView({ block: "start" }); opened = null; }
  if (wanted) { // an older address: the place inside its step where that content now lives
    const spot = document.getElementById(wanted);
    if (spot?.tagName === "DETAILS") spot.open = true;
    spot?.scrollIntoView({ block: "start" });
    wanted = null;
  }
  const asks = null;
  const seen = lesson?.id ?? asks;
  look.follow(() => `${config.urls.preview}${seen ? `${seen}/` : ""}`);
  look.refresh();
  if (focusNext) {
    const target = focusNext;
    focusNext = null;
    focusOn(target);
  }
}

// Always one clear way on and one way back. While writing, the way on is the next lesson until there are no more.
function drawOnward(lesson) {
  const at = STEPS.indexOf(stationOf(view.page));
  if (view.page === "trash") { onward.replaceChildren(stepLink("content", "step_back", "button button--line")); return; }
  if (view.page === "structure") { onward.replaceChildren(stepLink("about", "step_back", "onward__back"), stepLink("content", "step_on", "button button--big")); return; }
  const all = lessons();
  const here = lesson ? all.indexOf(lesson) : -1;
  const to = (x, key, cls) => h("a", { class: cls, href: `#lesson/${x.id}` }, t(key, { name: lessonName(x) }));
  const back = here > 0 ? to(all[here - 1], "step_back", "onward__back") : at ? stepLink(STEPS[at - 1], "step_back", "onward__back") : null;
  const on = here >= 0 && all[here + 1] ? to(all[here + 1], "step_on", "button") : STEPS[at + 1] ? stepLink(STEPS[at + 1], "step_on", "button button--big") : null;
  onward.replaceChildren(...[back, on].filter(Boolean));
}

function focusOn({ at, id, tool }) {
  const el = at === "block" ? main.querySelector(`[data-block="${id}"]`) : at === "module" ? outline.querySelector(`[data-module="${id}"]`) : main.querySelector(".lesson-head");
  if (!el) return;
  if (at === "block" && !tool) { const text = el.querySelector(".block__body > .rich"); if (text) { text.focusEnd(); el.scrollIntoView({ block: "center" }); return; } }
  const inner = at === "module" ? el.querySelector(".module__title") : tool ? el.querySelector(".menu .icon") : el.querySelector(".block__body :is([contenteditable], textarea, input:not([type=radio])), .title-input") ?? el.querySelector(".menu .icon");
  inner?.focus({ preventScroll: true });
  el.scrollIntoView({ block: "center" });
}

// Older addresses still arrive where their content now lives: the aim is in the first step, sources and the preview
// in the review, sharing in the last step.
const ALIAS = { details: "about", idea: "about", identity: "about", aim: "about", outline: "structure", edit: "structure", lesson: "content", lessons: "content",
  module: "structure", sources: "review", preview: "review", completion: "assess", share: "publish" };
const SPOT = { share: "availability", preview: "review-see", aim: "about-more" };
let wanted = null;

function route() {
  if (!store.state) return;
  const [word, id, block] = window.location.hash.slice(1).split("/");
  const page = ALIAS[word] ?? (STEPS.includes(word) || word === "trash" || word === "structure" ? word : firstOpen());
  wanted = SPOT[word] ?? null;
  const before = view;
  view = { page, lesson: word === "lesson" && id ? id : before.lesson };
  if (word === "module") focusNext = { at: "module", id };
  if (block) focusNext = { at: "block", id: block };
  try { localStorage.setItem(placeKey, page === "content" && view.lesson ? `#lesson/${view.lesson}` : `#${page}`); } catch { /* not remembered */ }
  const moved = before.page !== view.page || before.lesson !== view.lesson;
  const led = Boolean(focusNext);
  const show = () => {
    draw();
    if (moved && !led) { window.scrollTo(0, 0); (page === "content" && before.page === "content" ? main : stage.querySelector("h2")).focus({ preventScroll: true }); }
  };
  if (!before.page || before.page === page) { if (moved && before.page) scene("turn", show); else show(); return; }
  scene(STEPS.indexOf(stationOf(page)) >= STEPS.indexOf(stationOf(before.page)) ? "forward" : "back", show);
}

on("status", drawStatus);
on("message", (text) => toast(text));
on("conflict", drawBanners);
on("refused", (entry) => { const spot = document.getElementById("details-wrong"); if (entry.kind === "course" && spot) spot.textContent = entry.message; else toast(entry.message); });
on("edited", ({ kind }) => {
  if (kind === "course") refreshFacets();
  if (kind === "course") document.getElementById("course-title").firstElementChild.textContent = store.state.course.title;
  if (kind === "lesson") refreshOutline();
});
on("saved", () => {
  refreshFacets();
  refreshOutline();
  look.refresh();
  drawJourney(view.page);
  if (view.page !== "trash" && !stage.contains(document.activeElement)) drawStage(stage, view.page);
  const spot = document.getElementById("details-wrong");
  if (spot) spot.textContent = refusalFor("course", null);
  for (const item of main.querySelectorAll(".block")) item.querySelector(".block__issues").textContent = issuesOf(item.dataset.block);
});
const redraw = () => (view.page === "structure" ? rearrange(outline, ".lesson, .module__head", (el) => el.dataset.lesson ?? el.parentElement.dataset.module, draw)
  : view.page === "content" ? rearrange(main, ".block", (el) => el.dataset.block, draw) : draw());

on("structure", ({ op, focus, deleted }) => {
  // In the structure step everything stays where it is and the cursor waits for the next title.
  const adding = document.activeElement?.closest("#outline .adder") && view.page === "structure";
  if (focus?.at === "lesson" && view.page !== "structure" && op !== "lesson.move") {
    const open = view.page !== "content" || view.lesson !== focus.id;
    view = { page: "content", lesson: focus.id };
    if (open) history.pushState(null, "", `#lesson/${focus.id}`);
    focusNext = { at: "lesson", id: focus.id };
    draw();
    return;
  }
  if (focus?.at === "block" && view.page === "trash") { // put back from the list: go to where it is now
    view = { page: "content", lesson: focus.lesson };
    history.pushState(null, "", `#lesson/${focus.lesson}`);
  }
  if (focus?.at === "block" && !focusNext) focusNext = focus;
  redraw();
  if (adding) outline.querySelector(".adder input")?.focus();
  if (deleted) {
    toast(t(`deleted_${deleted.at}`), { label: t("undo"), run: () => run(`${deleted.at}.restore`, { id: deleted.id }) });
    (view.page === "structure" ? stage.querySelector("h2") : main).focus({ preventScroll: true });
  }
});

setActions([
  { label: t("do_lesson"), run: () => { window.location.hash = "#structure"; setTimeout(() => (outline.querySelector(".adder input") ?? outline.querySelector(".add button"))?.focus(), 60); } },
  { label: t("do_preview"), run: () => { window.location.hash = "#preview"; } },
  { label: t("do_trash"), run: () => { window.location.hash = "#trash"; } },
]);

window.addEventListener("hashchange", route);
document.querySelectorAll(".frame__course a").forEach((a) => a.addEventListener("click", leave));

try {
  await start();
  // Coming back without an address: the same place as last time, or the first step that is not done.
  if (!window.location.hash) {
    let place = "";
    try { place = localStorage.getItem(placeKey) ?? ""; } catch { /* storage disabled */ }
    const [, lesson] = place.split("/");
    if (place && (!lesson || find("lesson", lesson))) { history.replaceState(null, "", place); announce(t("resume_here")); }
  }
  route();
} catch (error) {
  main.replaceChildren(h("div", { class: "banner", role: "alert" }, h("p", {}, error.message),
    error.status === 401 ? h("a", { href: config.urls.signin }, t("sign_in_again")) : h("button", { type: "button", class: "plain", onclick: () => window.location.reload() }, t("save_retry"))));
}
