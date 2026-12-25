// The path of decisions (docs/academy/experience/system.md). A lesson made of situations becomes one path: the lesson
// bar carries a node for each decision (where the learner is, and what each decision came to: right, to rethink, or not
// decided yet), each situation says where it stands on the path, a way on appears once a decision is made, and a closing
// summary shows what was decided, each line leading back to its situation. Everything is read from the lesson's own
// questions as the page shows them; nothing is stored here and nothing changes what is asked or recorded.

import { GLIDE, MOVE, calm, play } from "./motion.js";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

const fill = (text, n, total) => text.replace("{n}", n).replace("{total}", total);

export function mount(part, words) {
  const forms = part.blocks.map((key) => document.getElementById(`a-${key}`)).filter(Boolean);
  if (forms.length < 2) return;
  const total = forms.length;
  const heads = forms.map((form, i) => {
    const head = make("p", "decisions__case", fill(words.case, i + 1, total));
    head.id = `${form.id}-case`;
    head.tabIndex = -1;
    form.prepend(head);
    return head;
  });

  // The path, under the lesson's title. The sticky lesson bar above already fills as activities are settled; each
  // situation also says where it stands, so the bar stays slim however many decisions the lesson has.
  const path = make("nav", "decisions");
  path.setAttribute("aria-label", words.path);
  const list = make("ol", "decisions__nodes");
  const nodes = forms.map((form, i) => {
    const item = make("li", "");
    const node = make("a", "decisions__node", String(i + 1));
    node.href = `#${heads[i].id}`;
    node.addEventListener("click", (event) => { event.preventDefault(); go(i); });
    item.append(node);
    list.append(item);
    return node;
  });
  path.append(make("span", "decisions__label", words.path), list);
  (document.querySelector(".lesson-title") || forms[0]).after(path);

  // A way on after each decision but the last.
  const onward = forms.map((form, i) => {
    if (i === total - 1) return null;
    const next = make("a", "button decisions__next", words.next);
    next.href = `#${heads[i + 1].id}`;
    next.hidden = true;
    next.addEventListener("click", (event) => { event.preventDefault(); go(i + 1); });
    form.after(next);
    return next;
  });

  // What was decided, at the end of the lesson.
  const summary = make("section", "decisions__summary");
  summary.setAttribute("aria-labelledby", "decisions-summary");
  const heading = make("h2", "decisions__title", words.summary);
  heading.id = "decisions-summary";
  const lines = make("ol", "decisions__lines");
  summary.append(heading, lines);
  summary.hidden = true;
  (document.getElementById("here") || forms[total - 1]).before(summary);

  function go(i) {
    heads[i].scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
    heads[i].focus({ preventScroll: true });
  }

  const stateOf = (form) => {
    const result = form.querySelector(".result");
    if (!result || !result.children.length || !result.dataset.passed) return "open";
    return result.dataset.passed === "true" ? "right" : "wrong";
  };
  const chosenText = (form) => [...form.querySelectorAll(".choice")].filter((c) => c.querySelector("input:checked"))
    .map((c) => c.querySelector("span:not([class])")?.textContent.trim() || "").filter(Boolean).join(" ");

  let before = forms.map(() => "open");
  function draw(moving) {
    const states = forms.map(stateOf);
    states.forEach((state, i) => {
      const node = nodes[i];
      node.dataset.state = state;
      node.setAttribute("aria-label", `${fill(words.case, i + 1, total)} ${words[state]}`);
      if (moving && state !== before[i] && state !== "open") play(node, [{ transform: "scale(0.7)" }, { transform: "none" }], { duration: MOVE, easing: GLIDE });
      if (onward[i]) onward[i].hidden = state === "open";
    });
    const decided = states.filter((s) => s !== "open").length;
    summary.hidden = decided === 0;
    lines.replaceChildren(...forms.map((form, i) => {
      const line = make("li", `decisions__line decisions__line--${states[i]}`);
      const link = make("a", "", fill(words.case, i + 1, total));
      link.href = `#${heads[i].id}`;
      link.addEventListener("click", (event) => { event.preventDefault(); go(i); });
      line.append(link, make("span", "decisions__chosen", states[i] === "open" ? "" : chosenText(form)), make("span", "decisions__state", words[states[i]]));
      return line;
    }));
    before = states;
  }

  forms.forEach((form) => {
    const result = form.querySelector(".result");
    if (result) new MutationObserver(() => draw(true)).observe(result, { childList: true, attributes: true, attributeFilter: ["data-passed"] });
  });

  // Where the learner is: the decision nearest the top of the reading.
  const watch = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      const i = forms.indexOf(entry.target);
      if (entry.isIntersecting) nodes.forEach((node, n) => { if (n === i) node.setAttribute("aria-current", "step"); else node.removeAttribute("aria-current"); });
    }
  }, { rootMargin: "-30% 0px -60% 0px" });
  forms.forEach((form) => watch.observe(form));
  draw(false);
}
