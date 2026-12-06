// The five situations and their interactions.
//
// A scene has three beats: the situation arrives and tries to rush the person (a draining "waiting for your reply"
// line); they press the pause control and time stops; then they look closely (spot the signs, choose a response,
// or put steps in order) and leave with one habit. Interaction progress lives in `memo`, so switching language
// mid-scene keeps what the person already did.

import { bidiText, fill, h, icons } from "./dom.js";
import { t } from "./strings.js";

// ---- Situations -----------------------------------------------------------------------------------------------

function piece(part, spot) {
  if (!part.item || !spot) return bidiText(part.text);
  return spot.mark(part.item, part.text);
}

function smsView(situation, lang, spot) {
  const from = situation.from || {};
  return h("div", { class: "device art-sms", role: "group", "aria-label": situation.label },
    h("div", { class: "device-top" },
      h("span", { class: "device-from", dir: "ltr" }, from.item && spot ? spot.mark(from.item, from.text) : from.text),
      h("span", { dir: "ltr" }, situation.time)),
    h("p", { class: "bubble" }, (situation.parts || []).map((part) => piece(part, spot))));
}

// A transcript: the speaker in the margin, each line as a quotation.
function callView(situation, lang) {
  return h("div", { class: "device call-screen art-call", role: "group", "aria-label": situation.label },
    h("div", { class: "device-top", "aria-hidden": "true" }, h("span", { class: "live" }, "●"), h("span", { dir: "ltr" }, "00:47")),
    h("p", { class: "caller" }, situation.caller),
    h("p", { class: "call-number", dir: "ltr" }, situation.number),
    h("div", { class: "call-lines" }, (situation.lines || []).map((line, i, lines) => h("div", { class: "line" },
      h("span", { class: "who" }, i && lines[i - 1].who === line.who ? "" : t(lang, line.who === "you" ? "callYou" : "callCaller")),
      h("p", {}, bidiText(line.text))))));
}

function noticeView(situation) {
  return h("div", { class: "device notice-mail art-notice", role: "group", "aria-label": situation.label },
    h("div", { class: "device-top" }, h("span", { class: "device-from" }, situation.sender)),
    h("p", { class: "notice-headline" }, situation.headline),
    h("p", {}, bidiText(situation.text)),
    situation.aside ? h("p", { class: "notice-aside" }, situation.aside) : null);
}

function linksView(situation) {
  return h("div", { class: "device art-links", role: "group", "aria-label": situation.label },
    h("p", { class: "links-context" }, bidiText(situation.context)));
}

function signinView(situation) {
  return h("div", { class: "device art-signin", role: "group", "aria-label": situation.label },
    h("div", { class: "browser-bar", dir: "ltr" }, h("span", { "aria-hidden": "true" }, "⌂"), h("span", {}, address(situation.address))),
    h("p", { class: "browser-status" }, situation.status),
    situation.note ? h("p", { class: "muted" }, situation.note) : null);
}

const VIEWS = { sms: smsView, call: callView, notice: noticeView, links: linksView, signin: signinView };

export function situationView(situation, lang, spot) {
  return (VIEWS[situation.type] || linksView)(situation, lang, spot);
}

// ---- Interactions ---------------------------------------------------------------------------------------------

// Web addresses break after a dot or a slash, never mid-word, so "login-check" and the domain stay readable.
function address(text) {
  return text.split(/(?<=[./])/).flatMap((part, i) => (i ? [h("wbr"), part] : [part]));
}

const LETTERS = { en: ["A", "B", "C", "D", "E", "F"], ar: ["أ", "ب", "ج", "د", "هـ", "و"] };
const letter = (lang, i) => h("span", { class: "letter", "aria-hidden": "true" }, LETTERS[lang === "ar" ? "ar" : "en"][i] || String(i + 1));

const stateTag = (good, lang) => [good ? icons.check() : icons.cross(), good ? t(lang, "chooseRight") : t(lang, "chooseWrong")];

/*
 * Spot: tap the warning signs. Pieces can sit inside the situation (an SMS) or be listed as their own buttons
 * (addresses). Done when every risk is found, or when the person asks to see what they missed.
 */
export function createSpot(interaction, lang, memo, { inline, onDone, say }) {
  memo.found = memo.found || [];
  const items = interaction.items;
  const risks = items.filter((item) => item.risk);
  const byKey = Object.fromEntries(items.map((item) => [item.key, item]));
  const marks = {};
  let active = false;

  const status = h("p", { class: "task-status", "aria-live": "polite" });
  const finds = h("ul", { class: "finds", "aria-label": t(lang, "spotYourFinds") });
  const showRest = h("button", { type: "button", class: "text-link", onclick: () => { memo.revealed = true; refresh(); finish(); } },
    t(lang, "spotShowRest"));
  const list = inline ? null : h("div", { class: "choices" }, items.map((item) => listButton(item)));
  const done = h("div", { class: "feedback good", hidden: true });

  function listButton(item) {
    const button = h("button", { type: "button", class: "choice link-choice", "aria-pressed": "false", disabled: true,
      dataset: { key: item.key }, onclick: () => tap(item.key) }, h("span", { class: "text", dir: "ltr" }, address(item.label)), h("span", { class: "state" }));
    marks[item.key] = button;
    return button;
  }

  // A sign inside the message is a true inline element, not a <button> (which renders as an inline block and breaks
  // the sentence apart when it spans two lines). Role, focus and keys make it behave like a toggle button.
  function mark(key, text) {
    const el = h("span", { class: "spot-mark", role: "button", tabindex: "-1", "aria-pressed": "false",
      "aria-disabled": "true", dataset: { key }, onclick: () => tap(key), onkeydown: (event) => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); tap(key); }
      } }, bidiText(text));
    marks[key] = el;
    return el;
  }

  function tap(key) {
    if (!active || memo.found.includes(key)) return;
    memo.found.push(key);
    const item = byKey[key];
    say(`${item.risk ? t(lang, "spotRisk") : t(lang, "spotNotRisk")}: ${item.label}. ${item.note}`);
    refresh();
    if (risks.every((risk) => memo.found.includes(risk.key))) finish();
  }

  function refresh() {
    const foundRisks = risks.filter((risk) => memo.found.includes(risk.key)).length;
    status.textContent = t(lang, "spotFound", { n: foundRisks, total: risks.length });
    for (const item of items) {
      const button = marks[item.key];
      if (!button) continue;
      const found = memo.found.includes(item.key);
      const missed = memo.revealed && item.risk && !found;
      button.classList.toggle("found-risk", Boolean((found || missed) && item.risk));
      button.classList.toggle("found-safe", Boolean(found && !item.risk));
      button.setAttribute("aria-pressed", String(found));
      const off = !active || found || memo.complete;
      if (inline) { button.setAttribute("aria-disabled", String(off)); button.tabIndex = off ? -1 : 0; }
      else button.disabled = off;
      if (!inline) {
        button.classList.toggle("is-wrong", Boolean((found || missed) && item.risk));
        button.classList.toggle("is-right", Boolean(found && !item.risk));
        const tag = button.querySelector(".state");
        tag.replaceChildren(...(found || missed ? [item.risk ? icons.alert() : icons.check(),
          item.risk ? t(lang, "spotRisk") : t(lang, "spotNotRisk")] : []));
      }
    }
    const shown = items.filter((item) => memo.found.includes(item.key) || (memo.revealed && item.risk));
    finds.replaceChildren(...shown.map((item) => h("li", {
      class: `${item.risk ? "risk" : "safe"}${memo.revealed && item.risk && !memo.found.includes(item.key) ? " missed" : ""}`,
    }, item.risk ? icons.alert() : icons.check(), h("div", {},
      h("strong", {}, inline ? item.label : h("bdi", { dir: "ltr", class: "address" }, address(item.label))),
      h("span", { class: "tag", "data-missed": t(lang, "spotMissed") }, item.risk ? t(lang, "spotRisk") : t(lang, "spotNotRisk")),
      h("p", {}, bidiText(item.note))))));
    showRest.hidden = memo.complete || memo.found.length === 0;
  }

  function finish() {
    if (memo.complete) { renderDone(); return; }
    memo.complete = true;
    refresh();
    renderDone();
    onDone();
  }

  function renderDone() {
    done.hidden = false;
    done.replaceChildren(h("p", {}, bidiText(interaction.done)));
  }

  return {
    mark,
    controls: h("div", {}, list, status, finds, h("div", { class: "actions" }, showRest), done),
    activate() {
      active = true;
      refresh();
      if (memo.complete) renderDone();
    },
  };
}

/* Choose: pick a response. A wrong choice explains why and lets the person try again. */
export function createChoose(interaction, lang, memo, { onDone, say }) {
  memo.tried = memo.tried || [];
  const feedback = h("div", { class: "feedback", hidden: true, "aria-live": "polite" });
  let active = false;
  const buttons = interaction.options.map((option, i) => h("button", {
    type: "button", class: "choice", disabled: true, dataset: { key: option.key }, onclick: () => pick(option),
  }, letter(lang, i), h("span", { class: "text" }, bidiText(option.label)), h("span", { class: "state" })));

  function pick(option) {
    if (!active || memo.complete || memo.tried.includes(option.key)) return;
    memo.tried.push(option.key);
    if (option.correct) memo.complete = true;
    refresh(option);
    say(`${option.correct ? t(lang, "chooseRight") : t(lang, "chooseWrong")}. ${option.feedback}`);
    if (option.correct) onDone();
  }

  function refresh(last) {
    interaction.options.forEach((option, index) => {
      const button = buttons[index];
      const tried = memo.tried.includes(option.key);
      button.classList.toggle("is-right", Boolean(tried && option.correct));
      button.classList.toggle("is-wrong", Boolean(tried && !option.correct));
      button.classList.toggle("is-faded", Boolean(memo.complete && !option.correct && !tried));
      button.disabled = !active || memo.complete || tried;
      fill(button.querySelector(".state"), tried ? stateTag(option.correct, lang) : null);
    });
    const shown = last || interaction.options.find((option) => option.key === memo.tried[memo.tried.length - 1]);
    if (shown) {
      feedback.hidden = false;
      feedback.className = `feedback ${shown.correct ? "good" : "bad"}`;
      fill(feedback, h("strong", {}, shown.correct ? t(lang, "chooseRight") : t(lang, "chooseWrong")),
        h("p", {}, bidiText(shown.feedback)), shown.correct ? null : h("p", { class: "muted" }, t(lang, "chooseAgain")));
    }
  }

  return {
    controls: h("div", {}, h("div", { class: "choices" }, buttons), feedback),
    activate() { active = true; refresh(); },
  };
}

/* Order: tap the steps in the order you would take them. Only the right next step is accepted. */
export function createOrder(interaction, lang, memo, { onDone, say, shuffle }) {
  memo.placed = memo.placed || [];
  const items = interaction.items;
  const shown = shuffle(items);
  const hint = h("p", { class: "error", hidden: true, role: "status" }, icons.alert(), h("span", {}, t(lang, "orderNotYet")));
  const done = h("div", { class: "feedback good", hidden: true });
  let active = false;
  const buttons = shown.map((item) => h("button", { type: "button", class: "step", disabled: true, dataset: { key: item.key }, onclick: () => place(item) },
    h("span", { class: "slot" }), h("span", {}, bidiText(item.label))));

  function place(item) {
    if (!active || memo.complete || memo.placed.includes(item.key)) return;
    const expected = items[memo.placed.length];
    const button = buttons[shown.indexOf(item)];
    if (item.key !== expected.key) {
      hint.hidden = false;
      button.classList.add("is-nudged");
      window.setTimeout(() => button.classList.remove("is-nudged"), 900);
      say(t(lang, "orderNotYet"));
      return;
    }
    hint.hidden = true;
    memo.placed.push(item.key);
    say(`${t(lang, "orderStep", { n: memo.placed.length })}: ${item.label}`);
    if (memo.placed.length === items.length) {
      memo.complete = true;
      onDone();
    }
    refresh();
  }

  function refresh() {
    shown.forEach((item, index) => {
      const button = buttons[index];
      const position = memo.placed.indexOf(item.key);
      button.classList.toggle("is-placed", Boolean(position >= 0));
      const slot = button.querySelector(".slot");
      fill(slot, position >= 0 ? [h("span", { class: "visually-hidden" }, `${t(lang, "orderStep", { n: "" }).trim()} `),
        String(position + 1), h("span", { class: "visually-hidden" }, ": ")] : null);
      button.disabled = !active || position >= 0 || memo.complete;
    });
    if (memo.complete) {
      done.hidden = false;
      done.replaceChildren(h("p", {}, bidiText(interaction.done)));
    }
  }

  return {
    controls: h("div", {}, h("div", { class: "steps" }, buttons), hint, done),
    activate() { active = true; refresh(); },
  };
}
