// The editing surface of each kind of block. Every editor gets its data and a save(data) callback; it keeps its own
// working copy, so an answer from the server never moves the cursor of someone who is typing.

import { checkbox, config, field, h, iconButton, newKey, numberInput, t, textArea, textInput, uid } from "./dom.js";
import { richText } from "./richtext.js";
import { store, upload } from "./store.js";

const language = () => store.state.course.editing; // the language being written, not the Studio's
const content = () => ({ lang: language(), dir: language() === "ar" ? "rtl" : "ltr" });
const assetUrl = (id) => config.urls.asset.replace("00000000-0000-0000-0000-000000000000", id);

function size(bytes) {
  const units = bytes >= 1048576 ? [bytes / 1048576, "MB"] : [Math.max(1, Math.round(bytes / 1024)), "KB"];
  return `${Number(units[0].toFixed(1))} ${units[1]}`;
}

// Rows of short text: add, remove, reorder, Enter for the next one, Backspace to remove an empty one.
function rows({ list, name, mark, main, blank, addLabel, changed, minimum = 1, rowClass = "" }) {
  const box = h("ol", { class: "rows" });
  const draw = (focusKey) => {
    box.replaceChildren(...list().map((item, index) => {
      const label = t(name, { n: index + 1 });
      const move = (by) => {
        const items = list();
        items.splice(index + by, 0, ...items.splice(index, 1));
        changed();
        draw(item.key);
      };
      const remove = () => {
        const items = list();
        items.splice(index, 1);
        changed();
        draw(items[Math.max(0, index - 1)]?.key);
      };
      const insert = () => {
        const next = list()[index + 1];
        if (next && !Object.entries(next).some(([k, v]) => k !== "key" && v)) return draw(next.key); // already an empty one
        const fresh = { key: newKey(), ...blank() };
        list().splice(index + 1, 0, fresh);
        changed();
        return draw(fresh.key);
      };
      const row = h("li", { class: `row ${rowClass}`, data: { key: item.key } },
        h("div", { class: "row__mark" }, mark(item, index, draw)),
        h("div", { class: "row__main" }, main(item, label, { insert, remove })),
        h("div", { class: "row__tools" },
          iconButton("up", `${t("move_up")} ${label}`, () => move(-1), { disabled: index === 0 }),
          iconButton("down", `${t("move_down")} ${label}`, () => move(1), { disabled: index === list().length - 1 }),
          iconButton("remove", t("remove_n", { name: label }), remove, { disabled: list().length <= minimum })));
      return row;
    }));
    if (focusKey) box.querySelector(`[data-key="${focusKey}"] :is(textarea, input[type=text], [contenteditable])`)?.focus();
  };
  draw();
  const add = h("button", { type: "button", class: "plain", onclick: () => {
    const fresh = { key: newKey(), ...blank() };
    list().push(fresh);
    changed();
    draw(fresh.key);
  } }, addLabel);
  return { el: h("div", {}, box, add), draw };
}

const line = (item, prop, label, changed, { insert, remove }, props = {}) => textArea(item[prop], (v) => { item[prop] = v.replace(/\n/g, " "); changed(); }, {
  "aria-label": label, ...content(), ...props,
  onkeydown: (e) => {
    if (e.isComposing) return;
    if (e.key === "Enter") { e.preventDefault(); insert(); }
    if (e.key === "Backspace" && !e.target.value && !e.target.closest("li").matches(":only-child")) { e.preventDefault(); remove(); }
  },
});

function uploader(kind, data, save, after) {
  const box = h("div");
  const accept = kind === "image" ? "image/png,image/jpeg,image/webp" : ".pdf,.docx,.xlsx,.pptx";
  const draw = (message = "", busy = false) => {
    const asset = store.state.assets[data.asset];
    const input = h("input", { type: "file", accept, class: "sr-only", id: uid(), disabled: busy, onchange: () => input.files[0] && send(input.files[0]) });
    const label = asset ? t("replace") : t(kind === "image" ? "choose_image" : "choose_file");
    const drop = h("div", { class: `upload${asset ? " upload--done" : ""}` },
      asset && kind === "file" ? h("p", {}, h("bdi", {}, asset.name), " ", h("bdi", { class: "hint", dir: "ltr" }, size(asset.size))) : null,
      input, h("label", { for: input.id, class: "button button--line" }, busy ? t("uploading") : label),
      asset ? null : h("p", { class: "hint" }, t(kind === "image" ? "image_rules" : "file_rules")),
      message ? h("p", { class: "wrong", role: "alert" }, message) : null);
    drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
    drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
    drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (e.dataTransfer.files[0]) send(e.dataTransfer.files[0]); });
    box.replaceChildren(
      ...(asset && kind === "image" ? [h("div", { class: "picture" }, h("img", { src: assetUrl(asset.id), alt: data.alt, width: asset.width, height: asset.height }))] : []),
      drop);
    after?.hidden(!asset);
  };
  const send = async (file) => {
    if (file.size > 10 * 1024 * 1024) return draw(t("error_file_size"));
    draw("", true);
    try {
      const asset = await upload(kind, file);
      data.asset = asset.id;
      save(data);
      draw();
    } catch (error) {
      draw(error.status === 0 || error.code === "generic" ? t("error_upload") : error.message);
    }
    return null;
  };
  draw();
  return box;
}

const required = (data, save) => checkbox(t("required"), data.required, (v) => { data.required = v; save(data); });

// Predict, then reveal: a paragraph or notice may wait until the employee answers the practice question before it.
const reveal = (data, save, tools) => (tools.revealable || data.reveal === true
  ? checkbox(t("reveal_after"), data.reveal === true, (v) => { if (v) data.reveal = true; else delete data.reveal; save(data); })
  : null);

const editors = {
  text: (data, save, tools) => h("div", { class: "stack" },
    richText({ html: data.html, label: t("kind_text"), placeholder: t("slash_hint"), language: language(), insert: tools.insert, onvalue: (v) => { data.html = v; save(data); } }),
    reveal(data, save, tools)),

  notice: (data, save, tools) => h("div", { class: "stack" }, h("div", { class: "boxed boxed--notice" },
    richText({ html: data.html, label: t("kind_notice"), placeholder: t("notice_placeholder"), language: language(), onvalue: (v) => { data.html = v; save(data); } })),
    reveal(data, save, tools)),

  image(data, save) {
    const alt = textArea(data.alt, (v) => { data.alt = v; save(data); }, { ...content(), maxlength: 300 });
    const altField = field(t("image_alt"), alt);
    altField.hidden = data.decorative;
    const more = h("div", { class: "stack" }, altField,
      checkbox(t("image_decorative"), data.decorative, (v) => { data.decorative = v; altField.hidden = v; save(data); }),
      field(t("image_caption"), textInput(data.caption, (v) => { data.caption = v; save(data); }, { ...content(), maxlength: 300 })));
    return h("div", { class: "stack" }, uploader("image", data, save, { hidden: (v) => { more.hidden = v; } }), more);
  },

  file(data, save) {
    const more = field(t("file_label"), textInput(data.label, (v) => { data.label = v; save(data); }, { ...content(), maxlength: 200 }));
    return h("div", { class: "stack" }, uploader("file", data, save, { hidden: (v) => { more.hidden = v; } }), more);
  },

  // Numbered steps, and whether employees may practise putting them back in order (on unless the author turns it off).
  steps: (data, save) => h("div", { class: "stack" }, rows({
    list: () => data.items, name: "step_n", addLabel: t("add_step"), blank: () => ({ text: "" }), changed: () => save(data),
    mark: (_item, index) => h("span", { "aria-hidden": "true" }, String(index + 1)),
    main: (item, label, act) => line(item, "text", label, () => save(data), act, { maxlength: 600 }),
  }).el, checkbox(t("steps_practice"), data.practice !== false, (v) => { data.practice = v; save(data); })),

  details: (data, save) => rows({
    list: () => data.items, name: "item_n", addLabel: t("add_details"), blank: () => ({ title: "", html: "" }), changed: () => save(data),
    mark: (_item, index) => h("span", { "aria-hidden": "true" }, String(index + 1)),
    main: (item) => [
      textInput(item.title, (v) => { item.title = v; save(data); }, { "aria-label": t("details_title"), placeholder: t("details_title"), maxlength: 200, ...content() }),
      richText({ html: item.html, label: t("details_body"), placeholder: t("details_body"), language: language(), onvalue: (v) => { item.html = v; save(data); } }),
    ],
  }).el,

  // The references a lesson rests on: who published it, its title, the link, when it was published, and what was used.
  sources: (data, save) => rows({
    list: () => data.items, name: "item_n", addLabel: t("sources_add_row"), blank: () => ({ title: "", publisher: "", url: "", date: "", note: "" }), changed: () => save(data),
    mark: (_item, index) => h("span", { "aria-hidden": "true" }, String(index + 1)),
    main: (item) => {
      const put = (name) => (v) => { item[name] = v; save(data); };
      const wide = (name, props = {}) => textInput(item[name], put(name), { "aria-label": t(`sources_${name}`), placeholder: t(`sources_${name}`), ...props });
      return h("div", { class: "source-row" },
        wide("publisher", { maxlength: 200, ...content() }),
        wide("title", { maxlength: 300, ...content() }),
        wide("url", { maxlength: 600, type: "url", dir: "ltr", inputmode: "url", spellcheck: false }),
        wide("date", { maxlength: 60, ...content() }),
        wide("note", { maxlength: 400, ...content() }));
    },
  }).el,

  // A branching scenario: scenes in order (the first is where it starts), each either asking for a decision with its
  // choices, or ending well or badly. Every choice says what follows from it and which scene it leads to.
  scenario(data, save) {
    const box = h("div", { class: "stack scenario-editor" });
    const changed = () => save(data);
    const label = (scene) => t("scenario_scene_n", { n: data.scenes.indexOf(scene) + 1 });
    const prune = () => { // choices of a scene that is gone go with it; a link to it is emptied
      const keys = new Set(data.scenes.map((s) => s.key));
      data.choices = data.choices.filter((c) => keys.has(c.scene));
      data.choices.forEach((c) => { if (!keys.has(c.to)) c.to = ""; });
    };
    const rebuild = () => {
      const at = document.activeElement?.closest("[data-key]")?.dataset.key;
      box.replaceChildren(...build());
      if (at) box.querySelector(`[data-key="${at}"] textarea`)?.focus();
    };
    const choicesOf = (scene) => {
      const mine = data.choices.filter((c) => c.scene === scene.key);
      const items = mine.map((choice, index) => {
        const to = h("select", { class: "input" }, h("option", { value: "" }, t("scenario_to_none")),
          data.scenes.filter((s) => s.key !== scene.key).map((s) => h("option", { value: s.key, selected: choice.to === s.key }, label(s))));
        to.addEventListener("change", () => { choice.to = to.value; changed(); });
        const name = t("scenario_choice_n", { n: index + 1 });
        return h("fieldset", { class: "scenario-choice" }, h("legend", {}, name),
          field(t("scenario_choice_text"), textInput(choice.text, (v) => { choice.text = v; changed(); }, { maxlength: 400, ...content() })),
          field(t("scenario_feedback"), textArea(choice.feedback, (v) => { choice.feedback = v; changed(); }, { maxlength: 800, ...content() })),
          field(t("scenario_to"), to),
          h("button", { type: "button", class: "plain", onclick: () => { data.choices.splice(data.choices.indexOf(choice), 1); changed(); rebuild(); } },
            t("remove_n", { name })));
      });
      return h("div", { class: "stack" }, ...items, h("button", { type: "button", class: "plain", onclick: () => {
        data.choices.push({ key: newKey(), scene: scene.key, text: "", feedback: "", to: "" });
        changed();
        rebuild();
      } }, t("scenario_add_choice")));
    };
    const build = () => [h("p", { class: "hint" }, t("scenario_start")), rows({
      list: () => data.scenes, name: "scenario_scene_n", addLabel: t("scenario_add_scene"), minimum: 2, rowClass: "scenario-scene",
      blank: () => ({ text: "", ending: "" }),
      changed: () => { prune(); changed(); queueMicrotask(rebuild); },
      mark: (_scene, index) => h("span", { "aria-hidden": "true" }, String(index + 1)),
      main: (scene, name) => {
        const kind = h("select", { class: "input" }, ["", "good", "poor"].map((v) => h("option", { value: v, selected: scene.ending === v },
          t(v ? `scenario_kind_${v}` : "scenario_kind_decide"))));
        kind.addEventListener("change", () => {
          scene.ending = kind.value;
          if (scene.ending) data.choices = data.choices.filter((c) => c.scene !== scene.key);
          changed();
          rebuild();
        });
        return h("div", { class: "stack" },
          textArea(scene.text, (v) => { scene.text = v; changed(); }, { "aria-label": `${name} ${t("scenario_text")}`, placeholder: t("scenario_text"), maxlength: 1500, ...content() }),
          field(t("scenario_kind"), kind),
          scene.ending ? null : choicesOf(scene));
      },
    }).el];
    box.append(...build());
    return box;
  },

  divider: () => h("hr", { class: "rule" }),

  question(data, save) {
    const group = uid();
    const changed = () => save(data);
    const kept = {}; // answers written for another type, in case the author switches back
    const answers = rows({
      list: () => data.options, name: "option_n", addLabel: t("add_option"), minimum: 2, rowClass: "option", changed,
      blank: () => ({ text: "", correct: false, feedback: "" }),
      mark: (item, index) => h("input", {
        type: data.mode === "multiple" ? "checkbox" : "radio", name: group, checked: item.correct,
        "aria-label": `${t("option_n", { n: index + 1 })} ${t("option_correct")}`, title: t("option_correct"),
        onchange: (e) => {
          if (data.mode !== "multiple") data.options.forEach((o) => { o.correct = false; });
          item.correct = e.target.checked;
          changed();
        },
      }),
      main: (item, label, act) => [
        line(item, "text", label, changed, act, { maxlength: 400, placeholder: label }),
        textArea(item.feedback, (v) => { item.feedback = v; changed(); }, { class: "input row__note", "aria-label": `${label} ${t("option_feedback")}`, placeholder: t("option_feedback"), maxlength: 600, ...content() }),
      ],
    });
    const fixed = () => answers.el.classList.toggle("is-fixed", data.mode === "truefalse");
    fixed();
    const modes = h("fieldset", {}, h("legend", { class: "label" }, t("question_mode")), h("div", { class: "modes-of-answer" },
      ["single", "multiple", "truefalse"].map((mode) => h("label", { class: "check" }, h("input", {
        type: "radio", name: `${group}-mode`, checked: data.mode === mode, onchange: () => {
          const before = data.mode;
          if ((before === "truefalse") !== (mode === "truefalse")) {
            kept[before] = data.options;
            data.options = (mode === "truefalse" ? kept.truefalse : kept.single ?? kept.multiple)
              ?? (mode === "truefalse" ? config.answers[language()] : ["", ""]).map((text) => ({ key: newKey(), text, correct: false, feedback: "" }));
          }
          data.mode = mode;
          if (mode !== "multiple") {
            const first = data.options.find((o) => o.correct);
            data.options.forEach((o) => { o.correct = o === first; });
          }
          fixed();
          answers.draw();
          changed();
        },
      }), h("span", {}, t(`mode_${mode}`))))));
    const area = (prop, max) => textArea(data[prop], (v) => { data[prop] = v; changed(); checkCue(); }, { maxlength: max, ...content() });
    // The painted cue: words copied from the situation, one phrase a line. Selecting them in the situation and pressing
    // the button copies them exactly; a phrase that is not in the situation as written is named straight away.
    const phrases = (text) => (text || "").split("\n").map((x) => x.split(/\s+/).filter(Boolean).join(" ")).filter(Boolean);
    const situation = area("situation", 2000);
    const cue = area("cue", 400);
    const missing = h("p", { class: "hint", role: "status" });
    function checkCue() {
      const lost = phrases(data.cue).filter((x) => !(data.situation || "").includes(x));
      missing.textContent = lost.length ? [t("question_cue_missing"), ...lost].join("\n") : "";
    }
    const take = h("button", {
      type: "button", class: "button button--line", onclick: () => {
        const picked = phrases(situation.value.slice(situation.selectionStart, situation.selectionEnd).replace(/\n/g, " "))[0];
        const now = phrases(data.cue);
        if (!picked) { situation.focus(); return; }
        if (now.includes(picked) || now.length >= 3) return;
        cue.value = [...now, picked].join("\n");
        cue.dispatchEvent(new Event("input")); // saves and grows through the box's own handler
      },
    }, t("question_cue_take"));
    checkCue();
    return h("div", { class: "boxed stack" },
      field(t("question_prompt"), area("prompt", 600)), modes, answers.el,
      h("details", { class: "settings" }, h("summary", {}, t("settings")), h("div", { class: "stack" },
        field(t("question_situation"), situation, t("question_situation_hint")),
        h("div", { class: "stack" }, field(t("question_cue"), cue, t("question_cue_hint")), take, missing),
        field(t("question_explanation"), area("explanation", 1500), t("question_explanation_hint")),
        h("div", { class: "pair" },
          field(t("question_points"), numberInput(data.points, (v) => { data.points = v ?? 1; changed(); }, { min: 1, max: 100 })),
          field(t("question_attempts"), numberInput(data.attempts, (v) => { data.attempts = v; changed(); }, { min: 1, max: 20 }), t("question_attempts_hint"))),
        required(data, save))));
  },

  checklist: (data, save) => h("div", { class: "boxed stack" },
    field(t("checklist_prompt"), textInput(data.prompt, (v) => { data.prompt = v; save(data); }, { maxlength: 400, ...content() })),
    rows({
      list: () => data.items, name: "item_n", addLabel: t("add_item"), blank: () => ({ text: "" }), changed: () => save(data),
      mark: (_item, index) => h("span", { "aria-hidden": "true" }, String(index + 1)),
      main: (item, label, act) => line(item, "text", label, () => save(data), act, { maxlength: 400 }),
    }).el,
    required(data, save)),

  acknowledgment: (data, save) => h("div", { class: "boxed stack" },
    field(t("ack_statement"), textArea(data.statement, (v) => { data.statement = v; save(data); }, { maxlength: 1000, ...content() }), t("ack_hint")),
    required(data, save)),
};

export const editorFor = (block, save, tools = {}) => editors[block.kind](structuredClone(block.data), save, tools);
