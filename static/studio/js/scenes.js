// Scenes, the move that answers the learner (docs/academy/visual/README.md). Loaded only with ACADEMY_SCENES, after
// learner.js. After an answer, learner.js shows the verdict at once; the explanation under it then rises from the
// verdict, so the eye goes from "right or wrong" to "why". Only the explanation moves: not the line for screen
// readers, not the attempts left. A page that comes back already answered (learner.js fills it before this module
// runs) does not replay. With reduced motion play() does nothing and everything is simply there.

import { GLIDE, MOVE, play } from "./motion.js";

for (const result of document.querySelectorAll("[data-activity=question] .result")) {
  new MutationObserver(() => {
    const explanation = [...result.children].slice(1).find((line) => !line.classList.contains("sr-only"));
    if (explanation) play(explanation, [{ opacity: 0, transform: "translateY(-4px)" }, { opacity: 1, transform: "none" }], { duration: MOVE, easing: GLIDE });
  }).observe(result, { childList: true });
}
