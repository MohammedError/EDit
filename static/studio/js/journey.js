// Eight stages from an idea to a published course. Each has its own workspace; together they make one course.
// A stage is done when nothing in it, or before it, stops publishing (the same rule as services.steps_done).
// Stages can be opened in any order: the rail shows the way and what is left, it never locks a stage.

import { config, h, plural, t } from "./dom.js";
import { load, paint } from "./artwork.js";
import { lessonName, moduleName } from "./outline.js";
import { find, lessons, store } from "./store.js";

export const STEPS = ["about", "aim", "structure", "content", "assess", "sources", "preview", "publish", "share"];
export const stationOf = (page) => ({ trash: "content", identity: "about", idea: "about", review: "sources" })[page] ?? page;
const HOME = Object.fromEntries(STEPS.map((name) => [name, `#${name}`]));
const STRUCTURE = new Set(["no_lessons", "module_title", "module_empty", "lesson_title"]);

export function stepOf(issue) {
  const { code } = issue;
  if (code === "course_title") return "about";
  if (code === "course_goal") return "aim";
  if (code === "scoring" || code === "pass_mark") return "assess";
  if (code === "lesson_no_source" || code === "review_unconfirmed") return "sources";
  if (STRUCTURE.has(code)) return "structure";
  return "content";
}

export function progress() {
  const { issues, versions, changed } = store.state;
  const hasLessons = lessons().length > 0;
  const left = Object.fromEntries(STEPS.map((name) => [name, issues.filter((i) => stepOf(i) === name)]));
  const done = {};
  STEPS.forEach((name, n) => {
    if (name === "about" || name === "aim") done[name] = !left[name].length;
    else if (name === "preview") done[name] = done.sources;
    else if (name === "publish") done[name] = versions.length > 0 && !changed && !issues.length;
    else if (name === "share") done[name] = done.publish && Boolean(store.state.opening?.open || store.state.opening?.library);
    else done[name] = hasLessons && !left[name].length && (n === 0 || done[STEPS[n - 1]]);
  });
  // A stage nobody could have started yet is "later", never an error: nobody is told off for what they have not begun.
  const begun = { about: true, aim: true, structure: true, content: hasLessons, assess: hasLessons, sources: hasLessons, preview: hasLessons, publish: hasLessons, share: versions.length > 0 };
  return STEPS.map((name) => ({ name, left: begun[name] ? left[name] : [], done: done[name], begun: begun[name] }));
}

export const firstOpen = () => progress().find((s) => !s.done)?.name ?? "publish";

// Where an issue is put right, and what that place is called.
export function where(issue) {
  const step = stepOf(issue);
  if (issue.at === "course" || issue.at === "outline") return [HOME[step], t(`step_${step}`)];
  if (issue.at === "module") return [`#module/${issue.id}`, moduleName(find("module", issue.id))];
  if (issue.code === "lesson_no_source") return ["#sources", lessonName(find("lesson", issue.lesson))];
  return [`#lesson/${issue.lesson}${issue.at === "block" ? `/${issue.id}` : ""}`, lessonName(find("lesson", issue.lesson))];
}
export const whatIsLeft = (issue) => (issue.at === "block" ? `${t(`kind_${find("block", issue.id)?.kind}`)} ${t(`issue_${issue.code}`)}` : t(`issue_${issue.code}`));

const tick = () => {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.innerHTML = '<path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>';
  return svg;
};

// The rail: eight stages, each with its number, its name and whether it is done, has something left, or comes later.
const nav = document.getElementById("journey");
export function drawJourney(current) {
  const here = stationOf(current);
  const steps = progress();
  const at = STEPS.indexOf(here);
  nav.style.setProperty("--done", String(steps.filter((s) => s.done).length / STEPS.length));
  nav.replaceChildren(
    h("p", { class: "journey__count" }, h("strong", {}, t(`step_${here}`))),
    h("ol", { class: "journey__list" }, steps.map(({ name, left, done }, n) => {
      const note = done ? t("stage_done_mark") : left.length ? t("stage_left", { n: left.length }) : "";
      return h("li", { data: { step: name, state: done ? "done" : left.length ? "left" : "later" } },
        h("a", { href: HOME[name], "aria-current": name === here ? "step" : null, title: note || null },
          h("span", { class: "journey__dot", "aria-hidden": "true" }, done ? tick() : ""),
          h("span", { class: "journey__name" }, t(`step_${name}`)),
          note ? h("span", { class: "sr-only" }, ` ${note}`) : null));
    })));
  paintCourse(steps.filter((s) => s.done).length);
}

// The course's artwork in the header fills by one eighth for each stage that is done.
const art = document.getElementById("art");
let shown = null;
async function paintCourse(done) {
  const { cover } = store.state.course;
  const src = config.covers.find((c) => c.name === cover)?.src;
  const label = t("art_progress", { n: done });
  if (art.title !== label) { art.title = label; document.getElementById("art-text").textContent = label; }
  const share = done / STEPS.length;
  if (shown?.cover !== cover) {
    shown = { cover, done };
    const svg = await load(art, src, share);
    if (svg && shown.cover === cover) shown.svg = svg;
  } else if (shown.svg && shown.done !== done) {
    paint(shown.svg, share);
    shown.done = done;
  }
}

// The head of the open stage: its name, what it is for, and in place the first things it still needs.
export function drawStage(stage, current) {
  const here = stationOf(current);
  const n = STEPS.indexOf(here);
  const { left } = progress()[n];
  const rows = ["publish", "sources", "share"].includes(here) ? [] : left.slice(0, 3);
  stage.replaceChildren(...[
    h("h2", { tabindex: "-1" }, t(`step_${here}`)),
    t(`stage_${here}_lead`) ? h("p", { class: "stage__lead" }, t(`stage_${here}_lead`)) : null,
    rows.length ? h("ul", { class: "stage__left", "aria-label": plural("count_left", left.length) }, rows.map((issue) => {
      const [href, name] = where(issue);
      return h("li", {}, h("a", { href }, whatIsLeft(issue)), issue.lesson ? h("span", {}, ` ${t("assess_in", { name })}`) : null);
    }), left.length > rows.length ? h("li", {}, h("a", { href: "#publish" }, plural("count_left", left.length))) : null) : null,
  ].filter(Boolean));
}

export const stepLink = (name, key, cls) => h("a", { class: cls, href: HOME[name] }, t(key, { name: t(`step_${name}`) }));
