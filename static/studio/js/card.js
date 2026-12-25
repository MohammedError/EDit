// A card that grows lesson by lesson (docs/academy/experience/system.md). In a course whose lessons each add a rule to
// one card (Security Awareness: the pause and check card), the notice that closes this lesson becomes the card: the
// rules of the earlier lessons above, read from their own notices, and this lesson's notice joining them. The words
// are the lessons' own. The notice stays in the page, hidden, so other parts that read it (the channel map's rule) still
// find it; its words are shown on the card.

import { GLIDE, MOVE, SCENE, calm, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

export function mount(part, words) {
  const notice = document.getElementById(`n-${part.block}`)?.closest(".notice");
  if (!notice) return;
  const card = make("section", "rule-card");
  const title = make("h2", "rule-card__title", words.card);
  title.id = `card-${part.block}`;
  card.setAttribute("aria-labelledby", title.id);
  const list = make("ol", "rule-card__rules");
  for (const rule of part.rules) {
    const item = make("li", "rule-card__rule");
    item.append(make("span", "rule-card__words", rule));
    list.append(item);
  }
  const fresh = make("li", "rule-card__rule rule-card__rule--new");
  fresh.append(make("span", "rule-card__badge", words.card_new));
  const body = notice.querySelector(".prose");
  if (body) fresh.append(body.cloneNode(true)); // the notice's own words, now in their place on the card
  list.append(fresh);
  card.append(title, list);
  notice.after(card);
  notice.hidden = true;

  // The new rule joins the card once the card is read, not before.
  if (calm()) return;
  card.dataset.waiting = "";
  const watch = new IntersectionObserver((entries) => {
    if (!entries.some((e) => e.isIntersecting)) return;
    watch.disconnect();
    delete card.dataset.waiting;
    play(fresh, [{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }], { duration: MOVE + 120, easing: GLIDE });
    play(fresh.querySelector(".rule-card__badge"), [{ opacity: 0 }, { opacity: 1 }], { duration: SCENE, delay: MOVE });
  }, { threshold: 0.6 });
  watch.observe(card);
}
