// The lesson's designed experience in the Creation Center (docs/academy/experience/system.md). Under the lesson's blocks
// the author builds the experience from parts: which part types the lesson can carry is offered from its blocks; each
// part is configured with plain controls (situations to include, a route for each option, the real party in the
// language being written); problems are said in words before anything is published; the preview shows the draft
// exactly as the employee will see it; whoever may publish courses publishes the experience. No code, no data entry:
// every choice points at the lesson's own blocks.

import { checkbox, field, h, t, textInput } from "./dom.js";
import { on, quietly, store } from "./store.js";

const ROUTES = ["known", "same", "act"];
const plain = (text, n = 70) => (text || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, n);
const ownName = (block) => {
  if (block.kind === "question") return plain(block.data.prompt || block.data.situation);
  if (block.kind === "notice") return plain(block.data.html);
  if (block.kind === "details") return plain((block.data.items || []).map((i) => i.title).join(" "));
  return "";
};

const boxes = new Map(); // lesson id → its editor, redrawn on its own when the state comes back
let next = null; // where the keyboard goes after the redraw an action causes (a moved, added or removed part)
const timers = new Map(); // lesson id → the save waiting for the author to pause typing
const tidy = (text) => text.split(/\s+/).filter(Boolean).join(" ");

// Every control has a key (data-field), so a redraw puts the keyboard back where it was, or where the action leads.
on("experience", () => {
  for (const [id, box] of boxes) {
    if (!box.isConnected) { boxes.delete(id); continue; }
    const active = box.contains(document.activeElement) ? document.activeElement : null;
    const focused = active?.dataset.field;
    const caret = active?.selectionStart;
    const typed = active?.type === "text" ? active.value : null;
    box.lesson = store.state.modules.flatMap((m) => m.lessons).find((x) => x.id === id) || box.lesson;
    box.replaceChildren(...inside(box.lesson).filter(Boolean));
    const wanted = (next && box.querySelector(`[data-field="${next}"]`)) || (focused && box.querySelector(`[data-field="${focused}"]`));
    next = null;
    if (!wanted) continue;
    wanted.focus();
    // What the author is still typing stays as typed: the saved copy is tidied (spaces), and keys pressed while the
    // save was on its way are sent with the next one.
    if (typed !== null && wanted.dataset.field === focused && wanted.value !== typed) {
      const behind = tidy(typed) !== wanted.value;
      wanted.value = typed;
      if (behind) wanted.dispatchEvent(new Event("input", { bubbles: true }));
    }
    if (wanted.setSelectionRange && typeof caret === "number") wanted.setSelectionRange(caret, caret);
  }
});

export function experiencePanel(lesson) {
  if (!store.state.experiences?.[lesson.id]) return null;
  const box = h("section", { class: "experience-editor", "aria-labelledby": `experience-${lesson.id}` });
  box.lesson = lesson;
  box.append(...inside(lesson).filter(Boolean));
  boxes.set(lesson.id, box);
  return box;
}

function inside(lesson) {
  const state = store.state.experiences[lesson.id];
  const course = store.state.course;
  const code = course.editing;
  const writing = { lang: code, dir: code === "ar" ? "rtl" : "ltr" };
  const parts = structuredClone(state.draft);
  const names = state.names || {};
  // In the language being written, or the first language's words where this one has none yet.
  const nameOf = (block) => ownName(block) || names[block.id]?.name || "";
  const optionName = (question, option) => plain(option.text, 90) || names[question.id]?.options?.[option.key] || option.key;
  const of = (kind) => lesson.blocks.filter((b) => b.kind === kind);
  const inSituation = (q) => Boolean(q.data.situation || names[q.id]?.situation); // shared by every language
  const rewordable = (q) => inSituation(q) && q.data.mode !== "multiple";
  // The rule notices of the lessons before this one, in course order: what a card can gather. Each is offered with its
  // lesson's name and the rule it adds (the notice's last paragraph), in the first language where needed.
  const earlierRules = () => {
    const all = store.state.modules.flatMap((m) => m.lessons);
    return all.slice(0, Math.max(0, all.findIndex((x) => x.id === lesson.id))).flatMap((x) => {
      const known = store.state.experiences[x.id]?.names || {};
      const last = [...x.blocks].reverse().find((b) => b.kind === "notice");
      return last ? [{ id: last.id, label: `${x.title || ""} ${known[last.id]?.rule || plain(last.data.html)}`.trim() }] : [];
    });
  };
  const linesOf = (q) => {
    const own = (q.data.situation || "").split("\n");
    const first = names[q.id]?.lines || [];
    return (own.some((x) => x.trim()) ? own : first).map((x, i) => [String(i), plain(x, 90) || first[i] || String(i + 1)]);
  };
  const questions = of("question");
  const notices = of("notice");
  const details = of("details");
  const save = () => {
    clearTimeout(timers.get(lesson.id));
    timers.delete(lesson.id);
    return quietly("experience.save", { lesson: lesson.id, parts });
  };
  const saveSoon = () => { clearTimeout(timers.get(lesson.id)); timers.set(lesson.id, setTimeout(save, 700)); };

  const choose = (label, value, options, onchange, key) => {
    const select = h("select", { class: "input", data: { field: key } },
      h("option", { value: "" }, t("e_choose")),
      options.map(([v, text]) => h("option", { value: v, selected: v === value }, text)));
    select.addEventListener("change", () => onchange(select.value));
    return field(label, select);
  };
  const realField = (part, at) => field(t("e_real"), textInput(part.real?.[code] || "", (v) => {
    part.real = { ...(part.real || {}), [code]: v };
    saveSoon();
  }, { maxlength: 60, data: { field: `real-${at}` }, onchange: () => save(), ...writing })); // sent at once when the field is left

  const fresh = (type) => {
    if (type === "decisions") return { type, blocks: questions.map((q) => q.id) };
    if (type === "explorer") return { type, block: details[0]?.id || "" };
    if (type === "channel") return { type, block: questions.find(inSituation)?.id || "", routes: {}, real: {} };
    if (type === "compare") return { type, blocks: notices.slice(0, 2).map((n) => n.id), real: {} };
    if (type === "card") return { type, block: notices[notices.length - 1]?.id || "", earlier: earlierRules().map((r) => r.id) };
    if (type === "rewrite") return { type, block: questions.find(rewordable)?.id || "", line: 0 };
    return { type, block: notices[notices.length - 1]?.id || "", real: {} };
  };

  const tool = (label, disabled, key, onclick) => h("button", { type: "button", class: "plain", disabled, data: { field: key }, onclick }, label);
  const go = (key, action) => () => { next = key; action(); save(); };

  const partView = (part, at) => {
    const name = `${t("e_part_n", { n: at + 1 })} ${t(`e_type_${part.type}`)}`;
    const body = [];
    if (part.type === "decisions") {
      body.push(h("fieldset", { class: "experience-part__choices" }, h("legend", {}, t("e_questions")),
        questions.map((q, i) => {
          const box = checkbox(nameOf(q) || `${i + 1}`, (part.blocks || []).includes(q.id), (checked) => {
            part.blocks = questions.filter((x) => (x.id === q.id ? checked : (part.blocks || []).includes(x.id))).map((x) => x.id);
            save();
          });
          box.querySelector("input").dataset.field = `pick-${at}-${q.id}`;
          return box;
        })));
    } else if (part.type === "explorer") {
      body.push(choose(t("e_details"), part.block, details.map((d) => [d.id, nameOf(d)]), (v) => { part.block = v; save(); }, `block-${at}`));
    } else if (part.type === "channel") {
      body.push(choose(t("e_question"), part.block, questions.filter(inSituation).map((q) => [q.id, nameOf(q)]),
        (v) => { part.block = v; part.routes = {}; save(); }, `block-${at}`));
      const question = questions.find((q) => q.id === part.block);
      (question?.data.options || []).forEach((option) => body.push(choose(optionName(question, option), part.routes?.[option.key],
        ROUTES.map((r) => [r, t(`e_route_${r}`)]), (v) => { part.routes = { ...(part.routes || {}), [option.key]: v }; save(); },
        `route-${at}-${option.key}`)));
      body.push(realField(part, at));
    } else if (part.type === "compare") {
      [0, 1].forEach((i) => body.push(choose(t(i ? "e_notice_second" : "e_notice_first"), part.blocks?.[i], notices.map((n) => [n.id, nameOf(n)]),
        (v) => { const keys = [...(part.blocks || ["", ""])]; keys[i] = v; part.blocks = keys; save(); }, `notice-${at}-${i}`)));
      body.push(realField(part, at));
    } else if (part.type === "rule") {
      body.push(choose(t("e_notice"), part.block, notices.map((n) => [n.id, nameOf(n)]), (v) => { part.block = v; save(); }, `block-${at}`));
      body.push(realField(part, at));
    } else if (part.type === "card") {
      body.push(choose(t("e_card_notice"), part.block, notices.map((n) => [n.id, nameOf(n)]), (v) => { part.block = v; save(); }, `block-${at}`));
      const rules = earlierRules();
      body.push(h("fieldset", { class: "experience-part__choices" }, h("legend", {}, t("e_card_earlier")), h("p", { class: "hint" }, t("e_card_earlier_hint")),
        rules.length ? rules.map((rule) => {
          const box = checkbox(rule.label, (part.earlier || []).includes(rule.id), (checked) => {
            part.earlier = rules.filter((r) => (r.id === rule.id ? checked : (part.earlier || []).includes(r.id))).map((r) => r.id);
            save();
          });
          box.querySelector("input").dataset.field = `earlier-${at}-${rule.id}`;
          return box;
        }) : h("p", { class: "hint" }, t("e_none"))));
    } else if (part.type === "rewrite") {
      body.push(choose(t("e_question"), part.block, questions.filter(rewordable).map((q) => [q.id, nameOf(q)]),
        (v) => { part.block = v; part.line = 0; save(); }, `block-${at}`));
      const question = questions.find((q) => q.id === part.block);
      if (question) body.push(choose(t("e_rewrite_line"), String(part.line ?? 0), linesOf(question), (v) => { part.line = Number(v) || 0; save(); }, `line-${at}`));
    }
    const issues = state.problems.filter((p) => p.part === at);
    const last = parts.length - 1;
    return h("li", { class: "experience-part", data: { type: part.type } },
      h("div", { class: "experience-part__head" },
        h("h4", { tabindex: "-1", data: { field: `part-${at}` } }, name),
        h("div", { class: "experience-part__tools" },
          tool(t("move_up"), at === 0, `up-${at}`, go(at - 1 ? `up-${at - 1}` : "down-0", () => parts.splice(at - 1, 0, ...parts.splice(at, 1)))),
          tool(t("move_down"), at === last, `down-${at}`, go(at + 1 === last ? `up-${last}` : `down-${at + 1}`, () => parts.splice(at + 1, 0, ...parts.splice(at, 1)))),
          tool(t("e_duplicate"), part.type === "decisions", `copy-${at}`, go(`part-${at + 1}`, () => parts.splice(at + 1, 0, structuredClone(part)))),
          tool(t("remove_n", { name }), false, `remove-${at}`, go(last ? `part-${Math.min(at, last - 1)}` : "add", () => parts.splice(at, 1))))),
      h("p", { class: "hint" }, t(`e_about_${part.type}`)),
      ...body,
      issues.length ? h("ul", { class: "experience-part__issues" }, issues.map((p) => h("li", {}, t(`e_problem_${p.code}`)))) : null);
  };

  const status = state.published.length
    ? (state.live ? (state.changed ? "e_state_draft" : "e_state_live") : "e_state_waiting")
    : (state.changed ? "e_state_draft" : "e_state_none");
  const whole = state.problems.filter((p) => p.part === null);
  const canPublish = course.can_publish && state.changed && !state.problems.length;
  return [
    h("div", { class: "experience-editor__head" },
      h("h3", { id: `experience-${lesson.id}`, tabindex: "-1", data: { field: `experience-${lesson.id}` } }, t("e_title")),
      h("p", { class: `experience-editor__state experience-editor__state--${status.slice(8)}`, role: "status" }, t(status))),
    h("p", { class: "hint" }, t("e_intro")),
    parts.length ? h("ol", { class: "experience-parts" }, parts.map(partView)) : h("p", { class: "experience-editor__empty" }, t("e_none")),
    whole.length ? h("ul", { class: "experience-part__issues" }, whole.map((p) => h("li", {}, t(`e_problem_${p.code}`)))) : null,
    state.offered.length ? h("div", { class: "experience-editor__add", role: "group", "aria-labelledby": `experience-add-${lesson.id}` },
      h("span", { id: `experience-add-${lesson.id}`, tabindex: "-1", data: { field: "add" } }, t("e_add")),
      state.offered.filter((type) => type !== "decisions" || !parts.some((p) => p.type === "decisions")).map((type) =>
        h("button", { type: "button", class: "button button--line", data: { field: `add-${type}` }, onclick: go(`part-${parts.length}`, () => parts.push(fresh(type))) }, t(`e_type_${type}`)))) : null,
    h("p", { class: "hint" }, t("e_preview")),
    h("div", { class: "experience-editor__actions" },
      course.can_publish ? h("button", { type: "button", class: "button", disabled: !canPublish, data: { field: "publish" },
        onclick: () => { next = `experience-${lesson.id}`; quietly("experience.publish", { lesson: lesson.id }); } }, t("e_publish"))
        : h("p", { class: "hint" }, t("e_need_publisher")),
      state.changed && state.published.length ? h("button", { type: "button", class: "plain", data: { field: "discard" },
        onclick: () => { next = `experience-${lesson.id}`; quietly("experience.discard", { lesson: lesson.id }); } }, t("e_discard")) : null),
  ];
}
