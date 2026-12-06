// Realistic but fictitious situations for each scene, drawn with type and hairlines, plus the optional
// interaction: "spot the signs" (hotspots) or "choose the safest reply" (practice choices).
// Everything is operable by keyboard and screen reader; results are given in words, never colour alone.

import { announce, bidiText, h, icons } from "./dom.js";
import { t } from "./strings.js";

let uid = 0;
const nextId = (prefix) => `${prefix}-${++uid}`;

// `memory` ({found: [], choice: null}) keeps what the person has done in this scene, so re-drawing the scene in
// the other language keeps their progress.
export function renderSituation(block, lang, fill, memory = { found: [], choice: null }) {
  const situation = block.situation;
  const interaction = block.interaction || null;
  const spot = interaction && interaction.type === "spot" ? createSpot(interaction, lang, fill, memory) : null;

  const builders = { email: emailArtefact, chat: chatArtefact, call: callArtefact, desk: deskArtefact, browser: browserArtefact };
  const artefact = (builders[situation.type] || chatArtefact)(situation, lang, fill, spot);

  const figure = h("figure", { class: "situation" },
    h("figcaption", { class: "situation__label" }, fill(situation.label)),
    artefact.element,
    situation.caption ? h("p", { class: "artefact__caption" }, ...bidiText(fill(situation.caption))) : null,
  );

  let interactionNode = null;
  if (spot) {
    interactionNode = spot.panel(artefact.unplaced);
    spot.replay();
  } else if (interaction && interaction.type === "choose") {
    interactionNode = choosePractice(interaction, lang, fill, memory);
  }
  return h("div", {}, figure, interactionNode);
}

// ---- Artefacts ----------------------------------------------------------------------------------------------

function row(key, ...value) {
  return h("span", { class: "artefact__row" }, h("span", { class: "artefact__key" }, key), h("span", {}, ...value));
}

function emailArtefact(sit, lang, fill, spot) {
  const from = row(t(lang, "from"), sit.from_name, " ", h("bdi", { dir: "ltr", class: "mono" }, `<${sit.from_address}>`));
  const subject = row(t(lang, "subject"), h("span", { class: "artefact__subject" }, ...bidiText(fill(sit.subject))));
  const link = h("span", {},
    h("span", { class: "fake-link" }, fill(sit.link_text)),
    h("bdi", { dir: "ltr", class: "fake-url mono" }, sit.link_url));
  const parts = { sender: from, deadline: subject, link };
  const place = (key, node) => (spot && spot.has(key) ? spot.hotspot(key, node) : h("div", {}, node));

  const element = h("div", { class: "artefact artefact--email" },
    h("div", { class: "artefact__head" }, place("sender", from), place("deadline", subject)),
    h("div", { class: "artefact__body" },
      h("p", {}, fill(sit.greeting)),
      ...(sit.lines || []).map((line) => h("p", {}, ...bidiText(fill(line)))),
      place("link", link),
      h("p", {}, fill(sit.signature)),
    ),
  );
  return { element, unplaced: spot ? spot.keys().filter((key) => !(key in parts)) : [] };
}

function chatArtefact(sit, lang, fill) {
  const element = h("div", { class: "artefact artefact--chat" },
    h("div", { class: "artefact__head" }, row(t(lang, "from"), fill(sit.from_name || ""))),
    h("div", { class: "artefact__body" },
      ...(sit.messages || []).map((message) => h("p", { class: "chat__message" }, ...bidiText(fill(message))))),
  );
  return { element, unplaced: [] };
}

function callArtefact(sit, lang, fill) {
  const [open, close] = lang === "ar" ? ["«", "»"] : ["“", "”"];
  const element = h("div", { class: "artefact artefact--call" },
    h("div", { class: "artefact__head" }, row(t(lang, "incomingCall"), fill(sit.caller), " · ", fill(sit.caller_claim))),
    h("div", { class: "artefact__body" },
      h("p", { class: "call__transcript" }, open, ...bidiText(fill(sit.transcript)), close),
      sit.sms ? h("div", { class: "call__sms" },
        h("p", { class: "artefact__key" }, t(lang, "textMessage")),
        h("p", {}, ...bidiText(fill(sit.sms)))) : null,
    ),
  );
  return { element, unplaced: [] };
}

function deskArtefact(sit, lang, fill, spot) {
  // The desk is its objects: each one is a hotspot (or a plain line when there is no interaction).
  const items = spot ? spot.items() : [];
  const element = h("div", { class: "artefact artefact--desk" },
    h("ul", { class: "desk" },
      ...items.map((item) => h("li", {}, spot.hotspot(item.key, h("span", {}, ...bidiText(fill(item.label || item.key))))))),
  );
  return { element, unplaced: [] };
}

function browserArtefact(sit, lang, fill) {
  const element = h("div", { class: "artefact artefact--browser" },
    h("div", { class: "browser-bar" },
      h("span", { class: "browser-bar__dot", "aria-hidden": "true" }),
      h("bdi", { dir: "ltr", class: "browser-bar__address mono" }, sit.address)),
    h("div", { class: "artefact__body" },
      h("p", { class: "artefact__subject" }, fill(sit.page_title)),
      h("div", {},
        h("span", { class: "small ink-2" }, fill(sit.field_label)),
        h("div", { class: "fake-input", "aria-hidden": "true" }, "••••••••••")),
    ),
  );
  return { element, unplaced: [] };
}

// ---- Spot the signs -----------------------------------------------------------------------------------------

function createSpot(interaction, lang, fill, memory) {
  const items = interaction.items;
  const byKey = Object.fromEntries(items.map((item) => [item.key, item]));
  const riskTotal = items.filter((item) => item.risk).length;
  const found = [];
  const buttons = {};
  const notes = h("ol", { class: "notes" });
  const status = h("p", { class: "interaction__status" }, t(lang, "spotFound", { n: 0, total: riskTotal }));
  const doneLine = h("p", { class: "done-line", hidden: true }, fill(interaction.done));

  function press(key, { silent = false } = {}) {
    const item = byKey[key];
    if (!item || !buttons[key]) return;
    if (found.includes(key)) {
      // Pressing a found item again repeats its note for screen-reader users.
      if (!silent) announce(`${t(lang, item.risk ? "spotRisk" : "spotSafe")}. ${fill(item.note)}`);
      return;
    }
    found.push(key);
    if (!memory.found.includes(key)) memory.found.push(key);
    const riskIndex = found.filter((k) => byKey[k].risk).length;
    const mark = item.risk ? String(riskIndex) : "✓";
    const title = t(lang, item.risk ? "spotRisk" : "spotSafe");
    const noteId = nextId("note");
    const button = buttons[key];
    button.setAttribute("aria-pressed", "true");
    button.setAttribute("aria-describedby", noteId);
    button.prepend(h("span", { class: "hotspot__mark", "aria-hidden": "true" }, mark));
    notes.append(h("li", { class: `note${item.risk ? "" : " note--safe"}`, id: noteId },
      h("span", { class: "note__mark", "aria-hidden": "true" }, mark),
      h("span", {}, h("span", { class: "note__title" }, title, ". "), ...bidiText(fill(item.note)))));
    const count = found.filter((k) => byKey[k].risk).length;
    status.textContent = t(lang, "spotFound", { n: count, total: riskTotal });
    let message = `${title}. ${fill(item.note)} ${status.textContent}.`;
    if (count === riskTotal && doneLine.hidden) {
      doneLine.hidden = false;
      message += ` ${fill(interaction.done)}`;
    }
    if (!silent) announce(message);
  }

  return {
    has: (key) => key in byKey,
    keys: () => items.map((item) => item.key),
    items: () => items,
    replay() {
      for (const key of [...memory.found]) press(key, { silent: true });
    },
    hotspot(key, content) {
      const item = byKey[key];
      const button = h("button", {
        type: "button",
        class: `hotspot${item.risk ? "" : " hotspot--safe"}`,
        "aria-pressed": "false",
        onclick: () => press(key),
      }, content);
      buttons[key] = button;
      return button;
    },
    panel(unplacedKeys) {
      // Items the artefact could not place (none in the shipped content) get a plain list so nothing is lost.
      const extra = unplacedKeys.length
        ? h("ul", { class: "desk artefact" }, ...unplacedKeys.map((key) =>
          h("li", {}, this.hotspot(key, h("span", {}, fill(byKey[key].label || key))))))
        : null;
      return h("div", { class: "interaction" },
        h("p", { class: "interaction__prompt" }, fill(interaction.prompt)),
        status, extra, notes, doneLine);
    },
  };
}

// ---- Choose (practice inside a scene; nothing is scored) -----------------------------------------------------

function choosePractice(interaction, lang, fill, memory) {
  const name = nextId("practice");
  const feedback = h("div", { class: "feedback", hidden: true, "aria-live": "polite" });
  const choices = interaction.options.map((option) => {
    const input = h("input", { type: "radio", name, value: option.key });
    input.addEventListener("change", () => {
      memory.choice = option.key;
      show(option);
    });
    if (memory.choice === option.key) {
      input.checked = true;
      show(option);
    }
    return h("label", { class: "choice" }, input, h("span", { class: "choice__text" }, ...bidiText(fill(option.label))));
  });

  function show(option) {
    const right = option.correct === true;
    feedback.hidden = false;
    feedback.className = `feedback feedback--${right ? "correct" : "incorrect"}`;
    feedback.replaceChildren(
      h("p", { class: "feedback__title" }, right ? icons.check() : icons.cross(), t(lang, right ? "practiceRight" : "practiceWrong")),
      h("p", {}, ...bidiText(fill(stripVerdict(option.feedback, lang)))),
    );
  }

  return h("fieldset", { class: "interaction" },
    h("legend", { class: "interaction__prompt" }, fill(interaction.prompt)),
    h("div", { class: "choices" }, ...choices),
    feedback);
}

// The content's feedback for the right option already starts with "Right:" / "صحيح:"; the interface adds its own
// verdict line, so drop the duplicate word.
function stripVerdict(text, lang) {
  const prefix = lang === "ar" ? /^صحيح[:：]\s*/ : /^Right[:,]\s*/;
  const stripped = String(text).replace(prefix, "");
  return stripped.charAt(0).toLocaleUpperCase(lang) + stripped.slice(1);
}
