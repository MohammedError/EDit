// Scenes, the moves that answer the learner (docs/academy/visual/learning-motion.md). Loaded with ACADEMY_SCENES, after
// learner.js, so a page that comes back already answered (learner.js fills it before this module runs) does not replay.
// An answer is told in one short sequence, under a second in all:
//   1. the verdict rises from the decision;
//   2. the chosen answer is painted (right) or outlined from where its sentence starts (wrong), in scenes.css;
//   3. the words of the situation that decide it are painted (learner.js), and the situation's stem meets them;
//   4. the explanation follows, so the eye goes from "right or wrong" to "why".
// Only the verdict and the explanation move here: not the line for screen readers, not the attempts left. With reduced
// motion play() does nothing and scenes.css declares no animation, so everything is simply there.

import { GLIDE, MOVE, QUICK, play } from "./motion.js";

for (const form of document.querySelectorAll("[data-activity=question]")) {
  const result = form.querySelector(".result");
  const situation = form.querySelector(".activity__situation");
  new MutationObserver(() => {
    if (!result.children.length) { // a new attempt: what this answer set off is cleared
      form.querySelectorAll("[data-now]").forEach((el) => { delete el.dataset.now; });
      if (situation) delete situation.dataset.met;
      return;
    }
    form.querySelectorAll(".choice[data-mark]").forEach((choice) => { choice.dataset.now = ""; });
    const [verdict, ...rest] = result.children;
    play(verdict, [{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }], { duration: MOVE, easing: GLIDE });
    if (situation?.querySelector("mark.cue")) situation.dataset.met = "";
    const explanation = rest.find((line) => !line.classList.contains("sr-only"));
    if (explanation) {
      play(explanation, [{ opacity: 0, transform: "translateY(-4px)" }, { opacity: 1, transform: "none" }],
        { duration: MOVE, easing: GLIDE, delay: QUICK * 2 });
    }
  }).observe(result, { childList: true });
}
