// Activities on the learner's page. The server marks and stores every answer; the page never knows the right one
// beforehand, and only shows something as done after the server has said so. The preview uses the same code against an
// address that marks with the same rules and stores nothing.

import { paint } from "./artwork.js";
import { chime } from "./chime.js";
import { calm, GLIDE, play } from "./motion.js";
import "./practice.js"; // practising the order of numbered steps (docs/academy/experience-research.md)
import "./scenario.js"; // branching scenarios, played on the page

const learner = document.querySelector(".learner");
const csrf = learner.querySelector("[name=csrfmiddlewaretoken]").value;
const preview = "preview" in learner.dataset;

const line = (text, tag = "p") => {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
};

const wrong = (text) => {
  const el = line(text);
  el.className = "wrong";
  return el;
};

const stored = (el) => (el.dataset.state ? JSON.parse(el.dataset.state) : null);

async function send(block, answer) {
  let response;
  try {
    response = await fetch(learner.dataset.answer, {
      method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify({ block, answer }),
    });
  } catch {
    throw new Error(learner.dataset.failed);
  }
  const reply = await response.json().catch(() => null);
  if (!response.ok || !reply) throw new Error(reply?.message ?? learner.dataset.failed);
  return reply;
}

// ---- What this lesson still asks for, and the course's artwork, both from what the server has stored ----
const here = document.getElementById("here");
const settled = new Set();
const paintings = [...learner.querySelectorAll("[data-painting]")].map((el) => ({ svg: el.querySelector("svg"), from: el.dataset.from }));
paintings.forEach(({ svg, from }) => { if (from !== undefined) paint(svg, Number(svg.dataset.progress), { from: Number(from) }); });

let opened = false; // false while the page fills in what was stored, true once the learner acts

// How far this lesson is, drawn as its part of the course line (scenes.css): every activity answered counts, the
// practice questions included, since they are most of what a lesson asks. The way on is marked once nothing required
// is left.
function drawLesson(open) {
  const all = [...learner.querySelectorAll("[data-activity]")];
  const answered = all.filter((el) => settled.has(el.id)).length;
  learner.querySelector(".track i.is-here")?.style.setProperty("--done", String(all.length ? answered / all.length : 1));
  const onward = learner.querySelector(".onward");
  if (!onward) return;
  if (open.length) delete onward.dataset.ready;
  else if (!onward.dataset.ready) onward.dataset.ready = opened ? "now" : "still";
}

function drawHere() {
  const required = [...learner.querySelectorAll("[data-activity][data-required]")];
  const open = required.filter((el) => !settled.has(el.id));
  drawLesson(open);
  if (!here) return;
  const { n, total } = here.dataset;
  const parts = [];
  if (open.length) {
    parts.push(line(here.dataset.left, "span"), ...open.map((el) => {
      const a = line(here.dataset[el.dataset.activity], "a");
      a.href = `#${el.id}`;
      return a;
    }));
  } else if (n !== undefined && "complete" in here.dataset) {
    parts.push(line(here.dataset.all, "span"));
    const on = learner.querySelector(".onward__next");
    if (on.getAttribute("href") === here.dataset.summary) on.querySelector(".button").textContent = here.dataset.result;
    else {
      const a = line(here.dataset.result, "a");
      a.href = here.dataset.summary;
      parts.push(a);
    }
  } else if (n !== undefined) parts.push(line(here.dataset.done.replace("{n}", n).replace("{total}", total), "span"));
  here.replaceChildren(...parts);
  // The same state in the lists of lessons, which the server drew when the page opened.
  if (n !== undefined) learner.querySelectorAll('a[aria-current="page"] .mark').forEach((el) => { el.dataset.state = open.length ? "partial" : "ready"; });
}

function settleBack(reply) { // an item was unticked: the lesson is open again
  here.dataset.n = reply.done;
  paintings.forEach(({ svg }) => paint(svg, reply.done / reply.total));
  drawHere();
}

function settle(el, reply) {
  settled.add(el.id);
  if (reply?.total) {
    here.dataset.n = reply.done;
    if (reply.complete) here.dataset.complete = "";
    paintings.forEach(({ svg }) => { if (Number(svg.dataset.progress) !== reply.done / reply.total) paint(svg, reply.done / reply.total); });
  }
  drawHere();
}

// The painted cue (decisions.md D8): once an answer is settled, the words of the situation that should have decided it
// fill like the course picture, from the side their sentence starts. The server sends them only when they may be seen.
function clearCue(situation) {
  if (!situation) return;
  situation.querySelectorAll("mark.cue").forEach((mark) => mark.replaceWith(...mark.childNodes));
  situation.normalize();
}

function paintCue(situation, phrases, still) {
  clearCue(situation);
  if (!situation) return [];
  const found = [];
  phrases.forEach((phrase) => {
    const walker = document.createTreeWalker(situation, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const at = node.parentElement.closest("mark") ? -1 : node.data.indexOf(phrase);
      if (at < 0) continue;
      const range = document.createRange();
      range.setStart(node, at);
      range.setEnd(node, at + phrase.length);
      const mark = document.createElement("mark");
      mark.className = "cue";
      if (still) mark.dataset.still = "";
      else mark.style.setProperty("--order", String(found.length));
      range.surroundContents(mark);
      found.push(phrase);
      break;
    }
  });
  return found;
}

for (const form of document.querySelectorAll("[data-activity=question]")) {
  const button = form.querySelector("button");
  const result = form.querySelector(".result");
  const situation = form.querySelector(".activity__situation");
  const inputs = [...form.querySelectorAll("input[name=answer]")];
  const limit = Number(form.dataset.attempts) || Infinity;
  const ask = button.textContent;
  let used = 0;
  let marked = false;
  let before = stored(form); // what was answered on an earlier visit

  const show = (reply) => {
    marked = true;
    inputs.forEach((i) => { i.disabled = true; });
    result.dataset.passed = String(reply.passed);
    const verdict = line("");
    verdict.append(line(reply.passed ? button.dataset.right : button.dataset.wrong, "strong"));
    // What was said about an answer stands inside that answer; a screen reader hears it with the verdict.
    inputs.filter((i) => i.checked).forEach((i) => {
      const choice = i.closest(".choice");
      choice.dataset.mark = reply.passed ? "right" : inputs[0].type === "radio" ? "wrong" : "";
      const said = reply.feedback.find((f) => f.key === i.value);
      if (!said) return;
      const why = line(said.text, "span");
      why.className = "choice__why";
      why.setAttribute("aria-hidden", "true");
      choice.append(why);
      if (!before) play(why, [{ opacity: 0, transform: "translateY(-6px)" }, { opacity: 1, transform: "none" }]);
    });
    const heard = line(reply.feedback.map((f) => f.text).join(" "));
    heard.className = "sr-only";
    const out = preview ? used >= limit : reply.left === 0;
    // A scored question still open keeps its cue back (the server already does so for learners; the preview counts here)
    const open = form.hasAttribute("data-required") && !reply.passed && !out;
    const painted = open ? [] : paintCue(situation, reply.cue || [], Boolean(before));
    const cue = line([button.dataset.cue, ...painted].join("\n"));
    cue.className = "sr-only";
    result.replaceChildren(verdict, heard, ...(painted.length ? [cue] : []), ...(reply.explanation ? [line(reply.explanation)] : []),
      ...(reply.left_text ? [line(reply.left_text)] : []));
    // What waited for this answer (a reveal) arrives now, under the question, in the order it was written. A screen
    // reader hears it with the verdict, since nothing else would tell it that new text appeared below.
    const revealed = [...learner.querySelectorAll(`[data-reveal="${form.dataset.block}"][hidden]`)];
    revealed.forEach((el, n) => {
      el.hidden = false;
      if (!before) play(el, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { delay: 160 + n * 80 });
    });
    const sentences = (el) => [...el.querySelectorAll("p, li")].map((x) => x.textContent.trim()).filter(Boolean).join("\n") || el.textContent.trim();
    if (revealed.length && !before) heard.textContent = [heard.textContent, ...revealed.map(sentences)].join("\n");
    const hadFocus = document.activeElement === button;
    button.hidden = reply.passed || out;
    button.textContent = button.dataset.again;
    // A button that disappears under the keyboard would leave focus on the page itself: it moves to the result.
    if (hadFocus && button.hidden && !before) { result.tabIndex = -1; result.focus({ preventScroll: true }); }
  };

  const reset = () => {
    marked = false;
    clearCue(situation);
    result.replaceChildren();
    delete result.dataset.passed;
    inputs.forEach((i) => { i.disabled = false; i.checked = false; delete i.closest(".choice").dataset.mark; });
    form.querySelectorAll(".choice__why").forEach((el) => el.remove());
    button.textContent = ask;
    inputs[0].focus();
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (marked) return reset();
    if (button.getAttribute("aria-busy") === "true") return null;
    button.setAttribute("aria-busy", "true");
    try {
      const reply = await send(form.dataset.block, inputs.filter((i) => i.checked).map((i) => i.value));
      used += 1;
      show(reply);
      settle(form, reply);
    } catch (error) {
      result.replaceChildren(wrong(error.message));
    } finally {
      button.removeAttribute("aria-busy");
    }
    return null;
  });

  if (before) {
    inputs.forEach((i) => { i.checked = before.answer.includes(i.value); });
    show(before);
    before = null;
    settled.add(form.id);
  }
}

for (const list of document.querySelectorAll("[data-activity=checklist]")) {
  const boxes = [...list.querySelectorAll("input")];
  const status = list.querySelector("[role=status]");
  const trouble = list.querySelector("[role=alert]");
  let saved = stored(list)?.ticked ?? [];
  let queue = Promise.resolve();
  const ticked = () => boxes.filter((b) => b.checked).map((b) => b.value);
  const show = (keys) => {
    boxes.forEach((b) => { b.checked = keys.includes(b.value); });
    status.textContent = list.dataset.progress.replace("{n}", keys.length).replace("{total}", boxes.length);
  };
  list.addEventListener("change", () => {
    const wanted = ticked();
    show(wanted);
    if (preview) { if (wanted.length === boxes.length) settle(list); return; }
    // One at a time and in order, so the last tick is the one that stays. A failure goes back to what is stored.
    queue = queue.then(async () => {
      try {
        const reply = await send(list.dataset.block, wanted);
        saved = wanted;
        if (wanted.length === boxes.length) settle(list, reply);
        else if (!("complete" in here.dataset)) { settled.delete(list.id); settleBack(reply); }
        trouble.textContent = "";
      } catch (error) {
        show(saved);
        trouble.textContent = error.message;
      }
    });
  });
  show(saved);
  if (saved.length === boxes.length) settled.add(list.id);
}

for (const form of document.querySelectorAll("[data-activity=acknowledgment]")) {
  const button = form.querySelector("button");
  const result = form.querySelector(".result");
  const confirmed = () => {
    button.hidden = true;
    result.replaceChildren(line(result.dataset.done));
  };
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (preview) { settle(form); return confirmed(); }
    if (button.getAttribute("aria-busy") === "true") return null;
    button.setAttribute("aria-busy", "true");
    try {
      const reply = await send(form.dataset.block, true);
      confirmed();
      settle(form, reply);
    } catch (error) {
      result.replaceChildren(wrong(error.message));
    } finally {
      button.removeAttribute("aria-busy");
    }
    return null;
  });
  if (stored(form)?.done) { confirmed(); settled.add(form.id); }
}
drawHere();
opened = true;

// ---- Coming back to a long lesson: an offer to go on from the same paragraph, never a jump ----
const flow = document.getElementById("flow");
if (flow && !preview) {
  const key = `learn:at:${window.location.pathname}`;
  const pieces = [...flow.querySelectorAll(":scope > *, .prose > *")];
  let place = 0;
  try { place = Number(localStorage.getItem(key)) || 0; } catch { /* storage disabled */ }
  const resume = document.getElementById("resume");
  if (!window.location.hash && place > 1 && place < pieces.length - 1 && pieces[place].getBoundingClientRect().top > window.innerHeight) {
    resume.hidden = false;
    resume.addEventListener("click", () => {
      pieces[place].scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
      pieces[place].tabIndex = -1;
      pieces[place].focus({ preventScroll: true });
      resume.hidden = true;
    });
  }
  let waiting = 0;
  window.addEventListener("scroll", () => {
    clearTimeout(waiting);
    waiting = setTimeout(() => {
      const at = pieces.findIndex((el) => el.getBoundingClientRect().bottom > 0);
      try { if (window.scrollY > 200) localStorage.setItem(key, at); } catch { /* not remembered */ }
    }, 300);
  }, { passive: true });
}

// ---- The unveiling (templates/courses/learn/summary.html) ----
// Three beats after the employee's own press: anticipation (the veil lifts like cloth drawn up), reveal (the last part of
// the painting paints in, the frame settles), and the label (its lines appear one after another). About three seconds;
// any key or a press on the stage finishes it at once; with less motion the veil simply goes. The server keeps that it
// happened, so it waits on any device until then, and it can be seen again from the same page.
const stage = learner.querySelector("[data-unveil]");
if (stage) {
  const svg = stage.querySelector(".finale__art svg");
  const frame = stage.querySelector(".unveil__frame");
  const label = stage.querySelector(".label");
  const said = document.getElementById("unveil-said");
  const again = stage.querySelector(".unveil__again");
  const before = Number(stage.dataset.before || 0);
  let running = [];

  const settle = () => {
    stage.querySelector(".unveil__veil")?.remove();
    stage.classList.remove("is-veiled");
    svg.querySelectorAll(".art-fill").forEach((el) => el.getAnimations().forEach((a) => a.finish()));
    if (again) again.hidden = false;
    said.textContent = "";
    requestAnimationFrame(() => { said.textContent = said.dataset.done; });
    label.focus({ preventScroll: true });
  };

  const ceremony = () => {
    const veil = stage.querySelector(".unveil__veil");
    if (stage.hasAttribute("data-sound")) chime(); // inside the press itself, as browsers require
    const from = frame.getBoundingClientRect().top;
    stage.classList.remove("is-veiled"); // the label takes its place under the frame
    const shift = from - frame.getBoundingClientRect().top;
    label.focus({ preventScroll: true }); // the pressed button goes away: focus moves to what is being revealed
    if (calm() || !veil) {
      paint(svg, 1, { from: before });
      if (veil) veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 240, fill: "forwards" }).finished.then(settle, settle);
      else settle();
      return;
    }
    const lines = [...label.children];
    running = [
      // the frame glides up to make room for its label instead of jumping
      ...(shift ? [frame.animate([{ transform: `translateY(${shift}px)` }, { transform: "none" }], { duration: 1150, easing: GLIDE })] : []),
      label.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, delay: 1400, fill: "backwards" }),
      veil.animate([{ transform: "none" }, { transform: "translateY(-36%) scaleY(0.82)", offset: 0.45 }, { transform: "translateY(-104%) scaleY(0.55)" }],
        { duration: 1150, easing: "cubic-bezier(0.65, 0, 0.25, 1)", fill: "forwards" }),
      frame.animate([{ outlineOffset: "12px" }, { outlineOffset: "4px" }, { outlineOffset: "12px" }], { duration: 1300, delay: 650, easing: GLIDE }),
      ...lines.map((el, n) => el.animate([{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }],
        { duration: 520, delay: 1450 + n * 120, easing: GLIDE, fill: "backwards" })),
    ];
    const reveal = setTimeout(() => paint(svg, 1, { from: before }), 600);
    const finishNow = () => {
      clearTimeout(reveal);
      paint(svg, 1, { from: 1 });
      running.forEach((a) => a.finish());
    };
    const early = (event) => { if (event.type === "keydown" || !event.target.closest("a, button")) finishNow(); };
    document.addEventListener("keydown", early, { once: true });
    stage.addEventListener("pointerdown", early, { once: true });
    Promise.all(running.map((a) => a.finished.catch(() => {}))).then(() => {
      document.removeEventListener("keydown", early);
      stage.removeEventListener("pointerdown", early);
      settle();
    });
  };

  const form = stage.querySelector(".unveil__form");
  form?.addEventListener("submit", (event) => {
    event.preventDefault();
    const body = new FormData(form);
    form.remove();
    ceremony();
    fetch(stage.dataset.unveil, { method: "POST", body, headers: { Accept: "application/json" }, credentials: "same-origin" })
      .catch(() => { /* kept on the page; the next visit asks again */ });
  });

  // Seeing it again: the veil comes back down where it hung and the ceremony runs from the press, sound included.
  again?.addEventListener("click", () => {
    const veil = document.createElement("div");
    veil.className = "unveil__veil";
    veil.setAttribute("aria-hidden", "true");
    frame.append(veil);
    paint(svg, before, { from: before });
    stage.classList.add("is-veiled");
    again.hidden = true;
    ceremony();
  });
  if (again) again.hidden = false;
}

// Preview width, remembered while moving between lessons.
if (document.getElementById("width")) {
  const stage = document.getElementById("stage");
  const widths = document.getElementById("width");
  const apply = (value) => {
    stage.dataset.width = value;
    widths.querySelector(`[value=${value}]`).checked = true;
  };
  widths.addEventListener("change", (event) => {
    apply(event.target.value);
    sessionStorage.setItem("studio:width", event.target.value);
  });
  apply(sessionStorage.getItem("studio:width") === "phone" ? "phone" : "wide");
}
