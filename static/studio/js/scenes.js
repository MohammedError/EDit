// Scenes, the moves that answer the learner (docs/academy/visual/README.md, section 2: Reveal). Loaded only with
// ACADEMY_SCENES, after learner.js. It never changes what the page says: it only lets what the learner caused rise
// from where it comes from. With reduced motion (system or account) play() does nothing and everything is simply there.

import { GLIDE, MOVE, QUICK, play } from "./motion.js";

const rise = [{ clipPath: "inset(0 0 100% 0)", transform: "translateY(-6px)" }, { clipPath: "inset(0 0 0 0)", transform: "none" }];

// An item the learner unfolds rises out of its own title.
for (const details of document.querySelectorAll(".unfold details")) {
  details.addEventListener("toggle", () => {
    const body = details.querySelector(".prose");
    if (details.open && body) play(body, rise, { duration: MOVE, easing: GLIDE });
  });
}

// After an answer, the verdict is shown at once by learner.js; the lines under it (the explanation, the attempts
// left) rise one after another, so the eye goes from the verdict to the reason. A page that comes back already
// answered (learner.js fills the result before this module runs) does not replay anything.
for (const result of document.querySelectorAll("[data-activity=question] .result")) {
  new MutationObserver(() => {
    const lines = [...result.children].slice(1);
    lines.forEach((line, n) => play(line, rise, { duration: MOVE, delay: QUICK + n * QUICK, easing: GLIDE }));
  }).observe(result, { childList: true });
}
