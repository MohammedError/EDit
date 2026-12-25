// The details explorer (docs/academy/experience/system.md). The lesson's unfolding details become a set of titles and
// one reading panel: the learner chooses an item, reads it in the panel, and sees which items they have read. The words
// are the lesson's own, moved into the panel as they are; without script the native details stay as they were.

import { GLIDE, MOVE, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

export function mount(part, words) {
  const unfold = document.querySelector(`.unfold[data-block="${part.block}"]`);
  const items = unfold ? [...unfold.querySelectorAll(":scope > details")] : [];
  if (items.length < 2) return;
  const total = items.length;
  const box = make("div", "explorer");
  const titles = make("div", "explorer__items");
  const panel = make("div", "explorer__panel");
  panel.id = `explorer-${part.block}`;
  panel.tabIndex = -1;
  panel.setAttribute("aria-live", "polite");
  const count = make("p", "explorer__count");
  const read = new Set();
  panel.append(make("p", "explorer__hint", words.explore_hint));

  const buttons = items.map((item, i) => {
    const button = make("button", "explorer__item", item.querySelector("summary").textContent.trim());
    button.type = "button";
    button.setAttribute("aria-controls", panel.id);
    button.setAttribute("aria-expanded", "false");
    button.addEventListener("click", () => show(i));
    titles.append(button);
    return button;
  });

  function show(i) {
    buttons.forEach((b, n) => {
      b.setAttribute("aria-expanded", String(n === i));
      if (n === i) b.dataset.current = ""; else delete b.dataset.current;
    });
    read.add(i);
    buttons[i].dataset.read = "";
    const body = items[i].querySelector(".prose").cloneNode(true);
    const title = make("p", "explorer__title", buttons[i].textContent);
    panel.replaceChildren(title, body);
    play(panel, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: MOVE, easing: GLIDE });
    count.textContent = words.explored.replace("{n}", read.size).replace("{total}", total);
  }

  count.textContent = words.explored.replace("{n}", 0).replace("{total}", total);
  box.append(titles, panel, count);
  unfold.hidden = true; // the same words, now read through the explorer
  unfold.after(box);
}
