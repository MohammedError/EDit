// Three stations from an idea to a published course: the idea (what it is for), the lessons (outline and writing, in one
// place, because the two are always edited together), and the review (everything checked on one page, then publish).
// Stations can be opened in any order: they show the way, they never lock it. "structure" is the lessons station seen
// as a board for arranging; "assess" is an older name for part of the review.

import { config, h, plural, t } from "./dom.js";
import { load, paint } from "./artwork.js";
import { lessonName, moduleName } from "./outline.js";
import { find, lessons, store } from "./store.js";

export const STEPS = ["identity", "content", "publish"];
export const stationOf = (page) => ({ structure: "content", assess: "publish", trash: "content" })[page] ?? page;
const HOME = { identity: "#identity", content: "#content", publish: "#publish" };
const stepOf = (issue) => {
  if (issue.at === "course") return ["pass_mark", "scoring"].includes(issue.code) ? "publish" : "identity";
  return "content";
};

// What the server's review says, by station. A station is done when its part of the course could be published as it is.
// A station nobody has started yet is "later", never an error: nobody is told off for what they have not begun.
export function progress() {
  const { issues, versions, changed } = store.state;
  const left = Object.fromEntries(STEPS.map((name) => [name, issues.filter((i) => stepOf(i) === name)]));
  const begun = { identity: true, content: lessons().length > 0, publish: versions.length > 0 || (lessons().length > 0 && !left.content.length) };
  const done = { identity: !left.identity.length, content: begun.content && !left.content.length,
    publish: versions.length > 0 && !changed && !issues.length };
  return STEPS.map((name) => ({ name, left: begun[name] ? left[name] : [], done: done[name], begun: begun[name] }));
}

export const firstOpen = () => progress().find((s) => !s.done)?.name ?? "publish";

// Where an issue is put right, and what that place is called.
export function where(issue) {
  if (issue.at === "course") return [stepOf(issue) === "publish" ? "#publish/completion" : "#identity", t(`step_${stepOf(issue)}`)];
  if (issue.at === "outline") return ["#content", t("step_content")];
  if (issue.at === "module") return [`#module/${issue.id}`, moduleName(find("module", issue.id))];
  return [`#lesson/${issue.lesson}${issue.at === "block" ? `/${issue.id}` : ""}`, lessonName(find("lesson", issue.lesson))];
}
export const whatIsLeft = (issue) => (issue.at === "block" ? `${t(`kind_${find("block", issue.id)?.kind}`)} ${t(`issue_${issue.code}`)}` : t(`issue_${issue.code}`));

const nav = document.getElementById("journey");
export function drawJourney(current) {
  const here = stationOf(current);
  const steps = progress();
  nav.replaceChildren(h("ol", {}, steps.map(({ name, left, done }, n) => {
    const note = done ? t("step_done") : left.length ? plural("count_left", left.length) : t("step_later");
    return h("li", { data: { step: name, state: done ? "done" : left.length ? "left" : "later" } },
      h("a", { href: HOME[name], "aria-current": name === here ? "step" : null },
        h("span", { class: "journey__bar", "aria-hidden": "true" }),
        h("span", { class: "journey__name" }, h("b", { "aria-hidden": "true" }, String(n + 1)), ` ${t(`step_${name}`)}`),
        h("span", { class: "journey__note" }, note)));
  })));
  paintCourse(steps.filter((s) => s.done).length);
}

// The course's artwork in the header is painted by one third for each station that is done.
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

// The head of the open station: what it is for and, in place, the first things it still needs.
export function drawStage(stage, current) {
  const here = stationOf(current);
  const n = STEPS.indexOf(here);
  const { left } = progress()[n];
  const rows = here === "publish" ? [] : left.slice(0, 3);
  stage.replaceChildren(...[
    h("p", { class: "stage__count" }, t("step_of", { n: n + 1 })),
    h("h2", { tabindex: "-1" }, t(current === "structure" ? "step_structure" : `step_${here}`)),
    h("p", { class: "stage__lead" }, t(current === "structure" ? "lead_structure" : `lead_${here}`)),
    rows.length ? h("ul", { class: "stage__left", "aria-label": plural("count_left", left.length) }, rows.map((issue) => {
      const [href, name] = where(issue);
      return h("li", {}, h("a", { href }, whatIsLeft(issue)), issue.lesson ? h("span", {}, ` ${t("assess_in", { name })}`) : null);
    }), left.length > rows.length ? h("li", {}, h("a", { href: "#publish" }, plural("count_left", left.length))) : null) : null,
  ].filter(Boolean));
}

export const stepLink = (name, key, cls) => h("a", { class: cls, href: HOME[name] }, t(key, { name: t(`step_${name}`) }));
