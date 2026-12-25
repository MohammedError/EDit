// Practising a procedure (docs/academy/experience-research.md). Under numbered steps the learner can put them back in
// order from memory: the steps appear shuffled, each one chosen takes the next place on the line, and once all are
// placed the order is checked on the page against the order the lesson shows, which then comes back. Retrieval of a
// procedure, the practice the research supports most, made from the course's own steps with no new wording. Nothing is
// stored and nothing counts toward progress or a score: it is practice, not assessment.

import { GLIDE, MOVE, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

// A shuffled order that is never the right one, so there is always something to do.
function shuffle(n) {
  const order = [...Array(n).keys()];
  do {
    for (let i = n - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
  } while (order.every((value, i) => value === i));
  return order;
}

for (const box of document.querySelectorAll(".practice")) {
  const steps = box.parentElement.querySelector(".steps");
  const texts = [...steps.children].map((li) => li.textContent);
  const start = box.querySelector(".practice__start");
  const said = (status, text) => { status.textContent = text; };

  function stage() {
    const picked = [];
    const root = make("div", "practice__stage");
    root.setAttribute("role", "group");
    root.setAttribute("aria-label", start.textContent);
    const answer = make("ol", "steps practice__answer");
    const pool = make("div", "practice__pool");
    const status = make("p", "practice__said");
    status.setAttribute("role", "status");
    const undo = make("button", "plain practice__undo", box.dataset.undo);
    const check = make("button", "button practice__check", box.dataset.check);
    undo.type = check.type = "button";
    undo.disabled = check.disabled = true;

    const pieces = shuffle(texts.length).map((index) => {
      const piece = make("button", "practice__piece", texts[index]);
      piece.type = "button";
      piece.dataset.index = String(index);
      piece.addEventListener("click", () => {
        picked.push(index);
        const placed = make("li", "", texts[index]);
        placed.dataset.index = String(index);
        answer.append(placed);
        play(placed, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: MOVE, easing: GLIDE });
        piece.hidden = true;
        said(status, box.dataset.placed.replace("{n}", picked.length));
        const left = pieces.filter((p) => !p.hidden);
        undo.disabled = false;
        check.disabled = left.length > 0;
        (left[0] || check).focus();
      });
      return piece;
    });
    pool.append(...pieces);

    undo.addEventListener("click", () => {
      const index = picked.pop();
      answer.lastElementChild?.remove();
      const piece = pieces.find((p) => Number(p.dataset.index) === index);
      piece.hidden = false;
      piece.focus();
      undo.disabled = picked.length === 0;
      check.disabled = true;
      said(status, "");
    });

    check.addEventListener("click", () => {
      let right = 0;
      [...answer.children].forEach((placed, position) => {
        const ok = Number(placed.dataset.index) === position;
        placed.dataset.mark = ok ? "right" : "wrong";
        placed.dataset.now = "";
        if (ok) right += 1;
      });
      said(status, right === texts.length ? box.dataset.all : box.dataset.some.replace("{n}", right).replace("{total}", texts.length));
      pool.hidden = undo.hidden = check.hidden = true;
      // The right order comes back under the attempt, so the last thing read is the procedure itself.
      if (right < texts.length) {
        const order = steps.cloneNode(true);
        order.hidden = false; // the lesson's own list is still hidden while the practice is open
        order.classList.add("practice__order");
        order.setAttribute("aria-label", box.dataset.order);
        root.append(make("p", "practice__caption", box.dataset.order), order);
      }
      const again = make("button", "button practice__again", box.dataset.again);
      again.type = "button";
      again.addEventListener("click", () => {
        const next = stage();
        root.replaceWith(next);
        next.querySelector(".practice__piece").focus();
      });
      root.append(again);
      status.tabIndex = -1;
      status.focus({ preventScroll: true });
    });

    root.append(make("p", "practice__hint", box.dataset.hint), answer, pool, status);
    const tools = make("div", "practice__tools");
    tools.append(undo, check);
    root.insertBefore(tools, status);
    return root;
  }

  start.addEventListener("click", () => {
    steps.hidden = true; // the order is what is being recalled
    start.hidden = true;
    const first = stage();
    box.append(first);
    first.querySelector(".practice__piece").focus();
  });
  box.hidden = false; // without script there is nothing to practise with, so nothing is offered
}
