// The writing surface, on ProseMirror. Its schema is the server's allowlist (apps/courses/richtext.py) and nothing more:
// paragraphs, one heading level, two kinds of list, bold, links, line breaks. Content that does not fit the schema cannot
// exist in the document, so pasting from Word or a web page needs no separate clean-up.

import { h, t, uid } from "./dom.js";
import {
  baseKeymap, chainCommands, DOMParser, DOMSerializer, EditorState, EditorView, history, inputRules, InputRule, keymap,
  liftListItem, redo, Schema, setBlockType, splitListItem, TextSelection, toggleMark, undo, wrapInList, wrappingInputRule,
} from "../vendor/prosemirror.js";

export function safeLink(value) {
  try {
    const url = new URL(value.trim());
    return ["http:", "https:", "mailto:"].includes(url.protocol) ? url.href : "";
  } catch {
    return "";
  }
}

const schema = new Schema({
  nodes: {
    doc: { content: "block+" },
    paragraph: { group: "block", content: "inline*", parseDOM: [{ tag: "p" }], toDOM: () => ["p", 0] },
    heading: { group: "block", content: "text*", marks: "link", defining: true, parseDOM: ["h1", "h2", "h3", "h4", "h5", "h6"].map((tag) => ({ tag })), toDOM: () => ["h3", 0] },
    bullet_list: { group: "block", content: "list_item+", parseDOM: [{ tag: "ul" }], toDOM: () => ["ul", 0] },
    ordered_list: { group: "block", content: "list_item+", parseDOM: [{ tag: "ol" }], toDOM: () => ["ol", 0] },
    list_item: { content: "paragraph", defining: true, parseDOM: [{ tag: "li" }], toDOM: () => ["li", 0] },
    text: { group: "inline" },
    hard_break: { inline: true, group: "inline", selectable: false, parseDOM: [{ tag: "br" }], toDOM: () => ["br"] },
  },
  marks: {
    link: {
      attrs: { href: {} }, inclusive: false,
      parseDOM: [{ tag: "a[href]", getAttrs: (el) => { const href = safeLink(el.getAttribute("href")); return href ? { href } : false; } }],
      toDOM: (mark) => ["a", { href: mark.attrs.href }, 0],
    },
    strong: { parseDOM: [{ tag: "strong" }, { tag: "b" }], toDOM: () => ["strong", 0] },
  },
});
const { nodes, marks } = schema;
const parser = DOMParser.fromSchema(schema);
const serializer = DOMSerializer.fromSchema(schema);

function read(html) {
  // An inert document: nothing in the markup runs or loads while it is being parsed.
  return parser.parse(new window.DOMParser().parseFromString(html, "text/html").body);
}

// Word processors say "bold" with styles. Turn those into the mark before the styles are dropped; the site's security
// policy would block them anyway.
// Pasted HTML is read in an inert document first (no scripts run and no pictures load there), and anything that could
// run or load is removed before ProseMirror reads it. The schema never kept them anyway, but on 25 December 2026 Chrome
// 158 reported a security policy violation for a pasted image's onerror while reading it (nothing ran).
const RUNS_OR_LOADS = "script, style, link, meta, base, img, picture, source, video, audio, iframe, frame, object, embed, svg, math, form, input, button, textarea, select";
function inert(html) {
  // Handlers go before anything parses the text: Chrome 158 reports a policy violation for one it merely parses
  const doc = new window.DOMParser().parseFromString(html.replace(/\s+on[a-z]+\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)/gi, ""), "text/html");
  doc.querySelectorAll(RUNS_OR_LOADS).forEach((el) => el.remove());
  for (const el of doc.querySelectorAll("*")) {
    for (const { name, value } of [...el.attributes]) {
      if (/^on/i.test(name) || /^\s*(?:javascript|data|vbscript):/i.test(value)) el.removeAttribute(name);
    }
  }
  return doc.body.innerHTML;
}

const withoutStyles = (html) => inert(html)
  .replace(/<b\b[^>]*font-weight:\s*(?:normal|400)[^>]*>/gi, "<span>")
  .replace(/<span\b[^>]*font-weight:\s*(?:bold|[6-9]00)[^>]*>([\s\S]*?)<\/span>/gi, "<strong>$1</strong>")
  .replace(/\sstyle\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)/gi, "");

function write(doc) {
  if (!doc.textContent.trim()) return "";
  const box = h("div");
  box.append(serializer.serializeFragment(doc.content));
  for (const p of box.querySelectorAll("li > p")) p.replaceWith(...p.childNodes); // the server stores list items without paragraphs
  return box.innerHTML;
}

const parentOf = (state, type) => {
  const { $from } = state.selection;
  for (let depth = $from.depth; depth > 0; depth -= 1) if ($from.node(depth).type === type) return { node: $from.node(depth), pos: $from.before(depth) };
  return null;
};

function toggleList(type) {
  return (state, dispatch, view) => {
    if (parentOf(state, type)) return liftListItem(nodes.list_item)(state, dispatch);
    const other = parentOf(state, type === nodes.bullet_list ? nodes.ordered_list : nodes.bullet_list);
    if (other) {
      dispatch?.(state.tr.setNodeMarkup(other.pos, type));
      return true;
    }
    if (parentOf(state, nodes.heading)) {
      setBlockType(nodes.paragraph)(state, dispatch);
      return wrapInList(type)(view.state, dispatch);
    }
    return wrapInList(type)(state, dispatch);
  };
}

const toggleHeading = (state, dispatch) => setBlockType(state.selection.$from.parent.type === nodes.heading ? nodes.paragraph : nodes.heading)(state, dispatch);
const lineBreak = (state, dispatch) => {
  if (state.selection.$from.parent.type === nodes.heading) return false;
  dispatch?.(state.tr.replaceSelectionWith(nodes.hard_break.create()).scrollIntoView());
  return true;
};

const rules = inputRules({ rules: [
  wrappingInputRule(/^\s*[-*•]\s$/, nodes.bullet_list),
  wrappingInputRule(/^\s*(?:1|١)[.)]\s$/, nodes.ordered_list),
  new InputRule(/^#{1,3}\s$/, (state, _match, start, end) => {
    const $start = state.doc.resolve(start);
    if ($start.node(-1) !== state.doc && $start.depth > 1) return null;
    return state.tr.delete(start, end).setBlockType(start, start, nodes.heading);
  }),
] });

// `insert`, when given, lists what typing "/" at the start of a line can add: { items: [{ name, label }], pick(name, isEmpty) }.
export function richText({ html, label, placeholder, language, onvalue, insert }) {
  const place = h("div", { class: "rich__place" });
  let view = null;

  const exec = (command) => { command(view.state, view.dispatch, view); view.focus(); };
  const hasMark = (type) => {
    const { from, $from, to, empty } = view.state.selection;
    return empty ? Boolean(type.isInSet(view.state.storedMarks ?? $from.marks())) : view.state.doc.rangeHasMark(from, to, type);
  };
  const tools = {
    heading: [() => parentOf(view.state, nodes.heading), () => exec(toggleHeading)],
    bold: [() => hasMark(marks.strong), () => exec(toggleMark(marks.strong))],
    bullets: [() => parentOf(view.state, nodes.bullet_list), () => exec(toggleList(nodes.bullet_list))],
    numbers: [() => parentOf(view.state, nodes.ordered_list), () => exec(toggleList(nodes.ordered_list))],
    link: [() => hasMark(marks.link), () => openLink()],
  };
  const buttons = Object.entries(tools).map(([name, [, act]]) => h("button", {
    type: "button", "aria-pressed": "false", data: { tool: name }, onmousedown: (e) => e.preventDefault(), onclick: act,
  }, t(`tool_${name}`)));
  const bar = h("div", { class: "rich__tools", role: "group", "aria-label": t("formatting") }, buttons);

  // ---- Links ----
  let linkBox = null;

  function linkRange() {
    const { $from, from, to, empty } = view.state.selection;
    const mark = marks.link.isInSet($from.marks());
    if (!mark) return { from, to, empty, href: "" };
    let start = $from.parentOffset;
    let end = start;
    const { parent } = $from;
    parent.forEach((node, offset) => { if (mark.isInSet(node.marks) && offset <= start && offset + node.nodeSize >= start) { start = offset; end = offset + node.nodeSize; } });
    return { from: $from.start() + start, to: $from.start() + end, empty: false, href: mark.attrs.href };
  }

  function openLink() {
    if (linkBox) return;
    const range = linkRange();
    const input = h("input", { class: "input", type: "url", dir: "ltr", value: range.href || "https://", "aria-label": t("link_address") });
    const wrong = h("p", { class: "wrong", role: "alert" });
    const close = () => { linkBox?.remove(); linkBox = null; view.focus(); };
    const apply = () => {
      const href = safeLink(input.value);
      if (!href) { wrong.textContent = t("link_invalid"); input.setAttribute("aria-invalid", "true"); input.focus(); return; }
      const { tr } = view.state;
      const mark = marks.link.create({ href });
      if (range.empty) tr.insert(range.from, schema.text(href, [mark]));
      else tr.removeMark(range.from, range.to, marks.link).addMark(range.from, range.to, mark);
      view.dispatch(tr);
      close();
    };
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); apply(); }
      if (e.key === "Escape") { e.stopPropagation(); close(); }
    });
    linkBox = h("div", { class: "rich__link" }, input,
      h("button", { type: "button", onclick: apply }, t("link_apply")),
      range.href ? h("button", { type: "button", onclick: () => { view.dispatch(view.state.tr.removeMark(range.from, range.to, marks.link)); close(); } }, t("link_remove")) : null,
      h("button", { type: "button", onclick: close }, t("cancel")), wrong);
    bar.append(linkBox);
    input.focus();
    input.select();
  }

  // ---- "/" adds an element without leaving the keyboard ----
  let slash = null; // { list, items, at }

  const closeSlash = () => {
    slash?.list.remove();
    slash = null;
    view.dom.removeAttribute("aria-controls");
    view.dom.removeAttribute("aria-activedescendant");
  };

  function pick(name) {
    const { $from } = view.state.selection;
    closeSlash();
    view.dispatch(view.state.tr.delete($from.start(), $from.pos));
    insert.pick(name, !view.state.doc.textContent.trim());
  }

  function showSlash() {
    const { $from, empty } = view.state.selection;
    const before = $from.parent.textBetween(0, $from.parentOffset);
    const match = insert && empty && $from.depth === 1 && $from.parent.type === nodes.paragraph && /^\/(\S*)$/.exec(before);
    if (!match || !view.hasFocus()) { if (slash) closeSlash(); return; }
    if (slash?.dismissed === before) return;
    const plain = (s) => s.normalize("NFD").replace(/[\u064b-\u065f]/g, "").replace(/[أإآ]/g, "ا").toLowerCase();
    const items = insert.items.filter((item) => plain(item.label).includes(plain(match[1])));
    const at = Math.min(slash?.at ?? 0, Math.max(items.length - 1, 0));
    const list = slash?.list ?? h("div", { class: "slash", id: uid() });
    list.setAttribute("role", "listbox");
    list.setAttribute("aria-label", t("insert_menu"));
    list.replaceChildren(...(items.length ? items.map((item, index) => h("div", {
      class: "slash__item", role: "option", id: `${list.id}-${index}`, "aria-selected": String(index === at),
      onmousedown: (e) => { e.preventDefault(); pick(item.name); },
    }, item.label)) : [h("p", { class: "hint" }, t("insert_none"))]));
    if (!slash) place.append(list);
    slash = { list, items, at };
    view.dom.setAttribute("aria-controls", list.id);
    if (items.length) view.dom.setAttribute("aria-activedescendant", `${list.id}-${at}`);
    list.querySelector("[aria-selected=true]")?.scrollIntoView({ block: "nearest" });
  }

  function slashKeys(event) {
    if (!slash) return false;
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (step && !event.altKey && slash.items.length) {
      slash.at = (slash.at + step + slash.items.length) % slash.items.length;
      showSlash();
      return true;
    }
    if (event.key === "Enter" && slash.items.length) { pick(slash.items[slash.at].name); return true; }
    if (event.key === "Escape") { event.stopPropagation(); closeSlash(); return true; }
    return false;
  }

  // ---- The editor ----
  const refresh = () => {
    for (const button of buttons) button.setAttribute("aria-pressed", String(Boolean(tools[button.dataset.tool][0]())));
    const { doc } = view.state;
    view.dom.classList.toggle("is-empty", doc.childCount === 1 && doc.firstChild.isTextblock && !doc.textContent);
  };

  view = new EditorView(place, {
    state: EditorState.create({
      doc: read(html),
      plugins: [
        rules,
        keymap({
          "Mod-z": undo, "Mod-y": redo, "Mod-Shift-z": redo, "Mod-b": toggleMark(marks.strong), "Mod-k": () => { openLink(); return true; },
          Enter: splitListItem(nodes.list_item), "Shift-Enter": lineBreak,
        }),
        keymap({ Enter: chainCommands(liftListItem(nodes.list_item), baseKeymap.Enter) }),
        keymap(baseKeymap),
        history(),
      ],
    }),
    attributes: {
      class: "rich__text", role: "textbox", "aria-multiline": "true", "aria-label": label, lang: language,
      dir: language === "ar" ? "rtl" : "ltr", spellcheck: "true", "data-placeholder": placeholder,
    },
    transformPastedHTML: withoutStyles,
    handleKeyDown: (_view, event) => slashKeys(event),
    handleDOMEvents: { blur: () => { if (slash) closeSlash(); return false; } },
    dispatchTransaction(tr) {
      view.updateState(view.state.apply(tr));
      refresh();
      if (tr.docChanged) onvalue(write(view.state.doc));
      if (insert) showSlash();
    },
  });
  refresh();

  const box = h("div", { class: "rich" }, h("div", { class: "rich__bar" }, bar), place);
  box.focusEnd = () => { view.focus(); view.dispatch(view.state.tr.setSelection(TextSelection.atEnd(view.state.doc))); };
  return box;
}
