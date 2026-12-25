// A branching scenario (docs/academy/experience-research.md). The learner is in a situation, decides, sees what follows
// from that decision, and goes on to the scene it leads to, until an outcome; then they see the path they took and can
// try another. Played on the page from the scenes the lesson already shows (without script they are all listed, with
// every choice and what follows from it). Practice: nothing is stored and nothing counts toward progress or a score.
// Motion: a new scene arrives from the side the reading goes to; what follows a decision unfolds under it.

import { GLIDE, MOVE, SCENE, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

const button = (className, text, onclick) => {
  const el = make("button", className, text);
  el.type = "button";
  el.addEventListener("click", onclick);
  return el;
};

for (const root of document.querySelectorAll(".scenario")) {
  const map = root.querySelector(".scenario__map");
  const scenes = new Map([...map.children].map((li) => [li.dataset.key, {
    text: li.querySelector(".scenario__text").textContent,
    ending: li.dataset.ending || "",
    choices: [...li.querySelectorAll(".scenario__choices > li")].map((c) => ({
      to: c.dataset.to, text: c.querySelector(".scenario__choice").textContent, feedback: c.querySelector(".scenario__feedback").textContent,
    })),
  }]));
  const first = map.firstElementChild?.dataset.key;
  if (!first) continue;
  const stage = make("div", "scenario__stage");
  const status = make("p", "sr-only");
  status.setAttribute("role", "status");
  const along = document.documentElement.dir === "rtl" ? -1 : 1; // the side the reading goes to
  let path = [];

  function show(key, moving) {
    const scene = scenes.get(key);
    if (!scene) return;
    const card = make("div", "scenario__card");
    if (scene.ending) card.dataset.ending = scene.ending;
    const text = make("p", "scenario__text", scene.text);
    text.tabIndex = -1;
    card.append(make("p", "scenario__step", root.dataset.step.replace("{n}", path.length + 1)), text);
    if (scene.ending) {
      card.append(make("p", "scenario__outcome", scene.ending === "good" ? root.dataset.good : root.dataset.poor));
      if (path.length) {
        const taken = make("ol", "scenario__path");
        path.forEach((choice) => {
          const step = make("li", "");
          step.append(make("strong", "", choice.text), make("span", "", choice.feedback));
          taken.append(step);
        });
        card.append(make("p", "scenario__path-title", root.dataset.path), taken);
      }
      card.append(button("button scenario__again", root.dataset.again, () => { path = []; show(first, true); }));
    } else {
      const options = make("div", "scenario__options");
      scene.choices.forEach((choice) => {
        options.append(button("scenario__option", choice.text, (event) => decide(card, options, event.currentTarget, choice)));
      });
      card.append(options);
    }
    stage.replaceChildren(card);
    if (moving) {
      play(card, [{ opacity: 0, transform: `translateX(${along * 32}px)` }, { opacity: 1, transform: "none" }], { duration: SCENE, easing: GLIDE });
      text.focus({ preventScroll: true });
      card.scrollIntoView({ block: "nearest" });
    }
  }

  function decide(card, options, chosen, choice) {
    options.querySelectorAll("button").forEach((b) => { b.disabled = true; });
    chosen.dataset.chosen = "";
    chosen.setAttribute("aria-pressed", "true");
    const follows = make("p", "scenario__consequence", choice.feedback);
    options.after(follows);
    play(follows, [{ opacity: 0, clipPath: "inset(0 0 100% 0)" }, { opacity: 1, clipPath: "inset(0 0 0 0)" }], { duration: MOVE, easing: GLIDE });
    status.textContent = choice.feedback;
    path.push(choice);
    const go = button("button scenario__continue", root.dataset.continue, () => show(choice.to, true));
    go.disabled = !scenes.has(choice.to); // only in a draft that is not finished yet
    follows.after(go);
    go.focus({ preventScroll: true });
  }

  map.hidden = true;
  root.append(make("p", "scenario__hint", root.dataset.hint), stage, status);
  show(first, false);
}
