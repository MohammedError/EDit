// The draft improves (docs/academy/experience/system.md). A question whose situation holds a draft and whose options
// reword it (Marketing Basics): once the right wording is chosen, the draft line is shown struck and the chosen wording
// in its place, under the situation. Both are the lesson's own words; nothing is recorded here and a wrong choice
// leaves the draft as it was.

import { GLIDE, MOVE, calm, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

export function mount(part, words) {
  const form = document.getElementById(`a-${part.block}`);
  const result = form?.querySelector(".result");
  if (!form || !result || !part.draft) return;
  const box = make("div", "rewrite");
  box.setAttribute("role", "group");
  box.setAttribute("aria-label", `${words.draft_before} ${words.draft_after}`);
  box.hidden = true;
  const before = make("p", "rewrite__before");
  before.append(make("span", "rewrite__label", words.draft_before), make("del", "rewrite__draft", part.draft));
  const after = make("p", "rewrite__after");
  const chosen = make("ins", "rewrite__chosen");
  after.append(make("span", "rewrite__label", words.draft_after), chosen);
  box.append(before, after);
  (form.querySelector(".activity__situation") ?? form.firstElementChild).after(box);

  let shown = false;
  const draw = () => {
    const right = result.dataset.passed === "true" && result.children.length > 0;
    const pick = form.querySelector(".choice input:checked")?.closest(".choice")?.querySelector("span:not([class])")?.textContent.trim();
    if (!right || !pick) { box.hidden = true; shown = false; return; }
    chosen.textContent = pick;
    box.hidden = false;
    if (shown || calm()) { shown = true; return; }
    shown = true;
    // Only the new wording moves: it is written in from the side the reading starts. The struck draft keeps its full
    // contrast, so it stays readable.
    const from = getComputedStyle(form).direction === "rtl" ? "inset(0 0 0 100%)" : "inset(0 100% 0 0)";
    play(chosen, [{ clipPath: from }, { clipPath: "inset(0 0 0 0)" }], { duration: MOVE + 200, easing: GLIDE });
  };
  new MutationObserver(draw).observe(result, { childList: true, attributes: true, attributeFilter: ["data-passed"] });
  draw();
}
