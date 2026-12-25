// The channel map (docs/academy/experience/verification-lab.md): a designed experience over the Security Awareness
// lesson "real and formal verification", drawn from the lesson's own words. One explanatory model follows the lesson:
// a message reaches you through its own channel from a source the message alone cannot reveal (the two circles of the
// lens: the real party, or whoever faked it). A check either goes back through that same channel, where whoever sent
// the message answers, or through a channel you already know, which reaches the real party whoever sent it.
// - In each situation the model shows the message arriving; once the lesson's own question is answered, the option
//   chosen is drawn as the route it takes, with that option's own feedback.
// - After the two notices the learner explores both ways of checking; at the closing rule the model settles.
// The lesson's activities, answers, progress and assessment are its own: this only shows where each decision leads.
// With reduced motion every state is drawn at once, and every word of the model is also in the lesson's text.

import { GLIDE, SCENE, calm } from "./motion.js";

const SVG = "http://www.w3.org/2000/svg";
const data = JSON.parse(document.getElementById("lesson-experience").textContent);
const words = data.words;
const learner = document.querySelector(".learner");
const rtl = getComputedStyle(learner).direction === "rtl";

const make = (tag, className, text = "") => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
};

const draw = (name, attrs, parent) => {
  const el = document.createElementNS(SVG, name);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
  parent.append(el);
  return el;
};

// Long labels break into lines of about `width` characters, at spaces only.
function lines(text, width) {
  const out = [""];
  for (const word of text.split(" ")) {
    if (out[out.length - 1] && (out[out.length - 1] + " " + word).length > width) out.push(word);
    else out[out.length - 1] = out[out.length - 1] ? `${out[out.length - 1]} ${word}` : word;
  }
  return out;
}

class ChannelMap {
  constructor(real, kind) {
    this.real = real;
    this.route = "rest";
    this.figure = make("figure", `channels channels--${kind}`);
    this.figure.append(make("p", "channels__name", words.map));
    this.stage = make("div", "channels__stage");
    this.svg = document.createElementNS(SVG, "svg");
    this.svg.setAttribute("aria-hidden", "true");
    this.svg.setAttribute("focusable", "false");
    this.stage.append(this.svg);
    this.caption = make("figcaption", "channels__caption");
    this.figure.append(this.stage, this.caption);
    new ResizeObserver(() => this.layout()).observe(this.stage);
  }

  // Where everything sits for a width, in the reading direction: you at the side reading starts, the source at the
  // other, the message's channel between, the channel you know arching around it. Positions are mirrored for right to
  // left; text anchors stay logical (start and end), so the text direction mirrors them by itself.
  geometry(w) {
    const flip = (x) => (rtl ? w - x : x);
    if (w >= 520) {
      const h = 292;
      const r = 40;
      const lens = w - 150;
      const you = { x: flip(72), y: 150 };
      const real = { x: flip(lens), y: 122 };
      const fake = { x: flip(lens), y: 178 };
      const meet = { x: flip(lens - r * 0.94), y: real.y - r * 0.34 }; // where the channel you know reaches the real party
      return {
        h, r, you, real, fake,
        message: `M ${flip(lens - 33)} 150 L ${flip(72 + 34)} 150`,
        known: `M ${you.x} ${you.y - 34} C ${you.x} 40 ${flip(lens - 180)} ${real.y - 64} ${meet.x} ${meet.y}`,
        labels: [
          { x: you.x, y: you.y + 58, text: words.you, anchor: "middle", strong: true },
          { x: flip((72 + lens) / 2), y: 140, text: words.channel_message, anchor: "middle" },
          { x: flip((72 + lens) / 2 - 40), y: 36, text: words.channel_known, anchor: "middle", known: true },
          { x: real.x, y: real.y - r - 14, text: this.real, anchor: "middle", strong: true, width: 26, up: true },
          { x: fake.x, y: fake.y + r + 24, text: words.faker, anchor: "middle", soft: true, width: 24 },
        ],
      };
    }
    const h = 372;
    const r = 38;
    const top = 132;
    const you = { x: w / 2, y: h - 72 };
    const real = { x: flip(w / 2 - 26), y: top };
    const fake = { x: flip(w / 2 + 26), y: top };
    const half = Math.max(10, Math.floor((w / 2 - 8) / 7.5)); // characters a half width holds at the label size
    return {
      h, r, you, real, fake,
      message: `M ${w / 2} ${top + r - 4} L ${w / 2} ${you.y - 34}`,
      known: `M ${flip(w / 2 - 30)} ${you.y + 12} C ${flip(8)} ${you.y + 12} ${flip(6)} ${top + 60} ${flip(w / 2 - 26 - r * 0.86)} ${top + r * 0.5}`,
      labels: [
        { x: you.x, y: you.y + 58, text: words.you, anchor: "middle", strong: true },
        { x: flip(w / 2 + 12), y: (top + you.y) / 2 + 30, text: words.channel_message, anchor: "start", width: half - 2 },
        { x: flip(w / 2 - 14), y: (top + you.y) / 2 - 10, text: words.channel_known, anchor: "end", known: true, width: half - 6 },
        { x: flip(w * 0.26), y: top - r - 16, text: this.real, anchor: "middle", strong: true, width: half, up: true },
        { x: flip(w * 0.74), y: top - r - 16, text: words.faker, anchor: "middle", soft: true, width: half, up: true },
      ],
    };
  }

  layout() {
    const w = Math.round(this.stage.clientWidth);
    if (!w || w === this.width) return;
    this.width = w;
    const g = this.geometry(w);
    this.svg.setAttribute("viewBox", `0 0 ${w} ${g.h}`);
    this.svg.setAttribute("height", String(g.h));
    this.svg.replaceChildren();
    this.known = draw("path", { d: g.known, class: "channels__known" }, this.svg);
    this.message = draw("path", { d: g.message, class: "channels__message" }, this.svg);
    draw("circle", { cx: g.real.x, cy: g.real.y, r: g.r, class: "channels__real" }, this.svg);
    draw("circle", { cx: g.fake.x, cy: g.fake.y, r: g.r, class: "channels__fake" }, this.svg);
    draw("circle", { cx: g.you.x, cy: g.you.y, r: 24, class: "channels__you" }, this.svg);
    for (const label of g.labels) {
      const text = draw("text", { x: label.x, y: label.y, "text-anchor": label.anchor,
        class: `channels__label${label.strong ? " channels__label--strong" : ""}${label.soft ? " channels__label--soft" : ""}${label.known ? " channels__label--known" : ""}` }, this.svg);
      const parts = label.width ? lines(label.text, label.width) : [label.text];
      parts.forEach((part, i) => draw("tspan", { x: label.x, dy: i ? "1.25em" : "0" }, text).append(part));
      if (label.up && parts.length > 1) text.setAttribute("y", String(label.y - (parts.length - 1) * 17)); // grows upward, away from its circle
    }
    this.pulses = draw("g", {}, this.svg);
    this.figure.dataset.route = this.route;
  }

  pulse(path, { back = false, tone = "navy", delay = 0, duration = 900 } = {}) {
    const length = path.getTotalLength();
    const frames = Array.from({ length: 25 }, (_, i) => {
      const point = path.getPointAtLength(length * (back ? 1 - i / 24 : i / 24));
      return { transform: `translate(${point.x}px, ${point.y}px)` };
    });
    const dot = draw("circle", { r: 7, class: `channels__pulse channels__pulse--${tone}` }, this.pulses);
    const moving = dot.animate(frames, { duration, delay, easing: "cubic-bezier(0.45, 0, 0.2, 1)", fill: "both" });
    return moving.finished.catch(() => {}).finally(() => dot.remove());
  }

  stroke(path) {
    const length = path.getTotalLength();
    path.style.strokeDasharray = String(length);
    return path.animate([{ strokeDashoffset: length }, { strokeDashoffset: 0 }], { duration: SCENE, easing: GLIDE, fill: "backwards" })
      .finished.catch(() => {});
  }

  say(text) {
    this.caption.textContent = text;
    if (!calm() && text) this.caption.animate([{ opacity: 0 }, { opacity: 1 }], { duration: SCENE, easing: GLIDE });
  }

  // A state of the model, drawn at once or told with motion.
  show(route, text, moving) {
    this.layout();
    this.route = route;
    this.figure.dataset.route = route;
    this.say(text);
    if (!moving || calm() || !this.message) return;
    if (route === "arrive") {
      this.stroke(this.message);
      this.pulse(this.message, { duration: 1100 });
    } else if (route === "known" || route === "real" || route === "rule") {
      this.stroke(this.known);
      if (route !== "rule") this.pulse(this.known, { duration: 1000, delay: 120 });
    } else if (route === "same") {
      this.pulse(this.message, { back: true, duration: 800 }).then(() => this.pulse(this.message, { tone: "attention", duration: 800 }));
    } else if (route === "act") {
      this.pulse(this.message, { back: true, tone: "attention", duration: 900 });
    } else if (route === "formal") {
      [0, 180, 360].forEach((delay) => this.pulse(this.message, { back: true, delay, duration: 800 }));
      this.pulse(this.message, { tone: "attention", delay: 1000, duration: 800 });
    }
  }

  whenSeen(then) {
    const watch = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) { watch.disconnect(); then(); }
    }, { threshold: 0.55 });
    watch.observe(this.figure);
  }
}

const noticeOf = (key) => document.getElementById(`n-${key}`)?.closest(".notice");
const linesOf = (notice) => [...notice.querySelectorAll(".prose p")].map((p) => p.textContent.trim()).filter(Boolean);

// A situation: the message arrives; once the lesson's question is answered, the chosen option takes its route.
function message(scene) {
  const form = document.getElementById(`a-${scene.block}`);
  const situation = form?.querySelector(".activity__situation");
  const result = form?.querySelector(".result");
  if (!situation || !result) return;
  const map = new ChannelMap(scene.real, "message");
  situation.after(map.figure);
  const chosen = () => form.querySelector(".choice[data-mark] input");
  const feedback = () => form.querySelector(".choice[data-mark] .choice__why")?.textContent.trim() || "";
  const settled = chosen();
  if (settled && scene.routes[settled.value]) map.show(scene.routes[settled.value], feedback(), false); // seen again later
  else {
    map.show("rest", words.arrives, false);
    map.whenSeen(() => { if (map.route === "rest") map.show("arrive", words.arrives, true); });
  }
  new MutationObserver(() => {
    if (!result.children.length) { map.show("arrive", words.arrives, false); return; } // a new attempt
    const input = chosen();
    if (input && scene.routes[input.value]) map.show(scene.routes[input.value], feedback(), true);
  }).observe(result, { childList: true });
}

// The two notices: once read, both ways of checking are explored on the model, each told in its notice's own words.
function compare(scene) {
  const notices = scene.blocks.map(noticeOf);
  if (notices.some((n) => !n)) return;
  const said = notices.map(linesOf);
  const map = new ChannelMap(scene.real, "compare");
  const ways = make("div", "channels__ways");
  ways.setAttribute("role", "group");
  ways.setAttribute("aria-label", words.compare_hint);
  map.caption.setAttribute("aria-live", "polite");
  ["formal", "real"].forEach((route, i) => {
    const button = make("button", "channels__way", said[i][0]);
    button.type = "button";
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
      ways.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
      map.show(route, said[i].slice(1).join("\n"), true);
    });
    ways.append(button);
  });
  map.figure.insertBefore(ways, map.stage);
  notices[1].after(map.figure);
  map.show("rest", words.compare_hint, false);
}

// The closing rule: the channel you know stands, the message's own channel steps back.
function rule(scene) {
  const notice = noticeOf(scene.block);
  if (!notice) return;
  const said = linesOf(notice);
  const map = new ChannelMap(scene.real, "rule");
  notice.before(map.figure);
  map.show("rest", "", false);
  map.whenSeen(() => map.show("rule", said.slice(1).join("\n"), true));
}

for (const scene of data.scenes) ({ message, compare, rule })[scene.type]?.(scene);
learner.classList.add("has-experience");
