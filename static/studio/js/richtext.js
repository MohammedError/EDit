// A small writing surface: paragraphs, one heading level, bold, two kinds of list, links. Nothing else can get in,
// because pasted content is rebuilt from the same short list the server enforces (apps/courses/richtext.py).

import { h, t } from "./dom.js";

const BLOCK = { P: "p", DIV: "p", H1: "h3", H2: "h3", H3: "h3", H4: "h3", H5: "h3", H6: "h3", LI: "li", UL: "ul", OL: "ol" };
const DROP = new Set(["SCRIPT", "STYLE", "TEMPLATE", "HEAD", "TITLE", "SVG", "IFRAME", "OBJECT", "META", "LINK"]);

export function safeLink(value) {
  try {
    const url = new URL(value.trim());
    return ["http:", "https:", "mailto:"].includes(url.protocol) ? url.href : "";
  } catch {
    return "";
  }
}

function copyInto(target, source) {
  for (const node of source.childNodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      target.append(node.data.replace(/\s+/g, " "));
      continue;
    }
    if (node.nodeType !== Node.ELEMENT_NODE || DROP.has(node.tagName.toUpperCase())) continue;
    const name = node.tagName;
    let into = target;
    if (BLOCK[name]) into = document.createElement(BLOCK[name]);
    else if (name === "B" || name === "STRONG") into = document.createElement("strong");
    else if (name === "BR") into = document.createElement("br");
    else if (name === "A" && safeLink(node.getAttribute("href") ?? "")) {
      into = document.createElement("a");
      into.href = safeLink(node.getAttribute("href"));
    }
    copyInto(into, node);
    if (into !== target && (into.textContent.trim() || name === "BR")) target.append(into);
  }
}

// Parsing happens in an inert document, so nothing in the markup runs or loads.
function clean(html) {
  const box = document.createElement("div");
  copyInto(box, new DOMParser().parseFromString(html, "text/html").body);
  return box.innerHTML;
}

const escapeText = (text) => h("div", {}, text).innerHTML;

export function richText({ html, label, placeholder, language, onvalue }) {
  const area = h("div", {
    class: "rich__text", contenteditable: "true", role: "textbox", "aria-multiline": "true", "aria-label": label,
    lang: language, dir: language === "ar" ? "rtl" : "ltr", spellcheck: "true", data: { placeholder },
  });
  area.innerHTML = clean(html);

  const blank = () => area.classList.toggle("is-empty", !area.textContent.trim() && !area.querySelector("li"));
  const changed = () => {
    blank();
    onvalue(area.textContent.trim() ? area.innerHTML : "");
  };

  const exec = (command, value) => {
    area.focus();
    document.execCommand("styleWithCSS", false, false);
    document.execCommand(command, false, value);
    changed();
    refresh();
  };
  const inside = (tag) => {
    const node = document.getSelection()?.anchorNode;
    const el = node?.nodeType === Node.TEXT_NODE ? node.parentElement : node;
    const found = el?.closest?.(tag);
    return found && area.contains(found) ? found : null;
  };

  const tools = {
    heading: [() => inside("h3"), () => exec("formatBlock", inside("h3") ? "p" : "h3")],
    bold: [() => inside("strong,b"), () => exec("bold")],
    bullets: [() => inside("ul"), () => exec("insertUnorderedList")],
    numbers: [() => inside("ol"), () => exec("insertOrderedList")],
    link: [() => inside("a"), () => openLink()],
  };
  const buttons = Object.entries(tools).map(([name, [, act]]) => h("button", {
    type: "button", "aria-pressed": "false", data: { tool: name }, onmousedown: (e) => e.preventDefault(), onclick: act,
  }, t(`tool_${name}`)));
  const bar = h("div", { class: "rich__tools", role: "group", "aria-label": t("formatting") }, buttons);

  const refresh = () => {
    for (const button of buttons) button.setAttribute("aria-pressed", String(Boolean(tools[button.dataset.tool][0]())));
  };

  let linkBox = null;
  function openLink() {
    if (linkBox) return;
    const selection = document.getSelection();
    if (!selection.rangeCount || !area.contains(selection.anchorNode)) return;
    const current = inside("a");
    const range = selection.getRangeAt(0).cloneRange();
    if (current) range.selectNodeContents(current);
    const input = h("input", { class: "input", type: "url", dir: "ltr", value: current?.getAttribute("href") ?? "https://", "aria-label": t("link_address") });
    const wrong = h("p", { class: "wrong", role: "alert" });
    const close = () => { linkBox?.remove(); linkBox = null; area.focus(); };
    const restore = () => { area.focus(); const s = document.getSelection(); s.removeAllRanges(); s.addRange(range); };
    const apply = () => {
      const href = safeLink(input.value);
      if (!href) { wrong.textContent = t("link_invalid"); input.setAttribute("aria-invalid", "true"); input.focus(); return; }
      restore();
      if (range.collapsed) document.execCommand("insertHTML", false, `<a href="${escapeText(href).replaceAll('"', "&quot;")}">${escapeText(href)}</a>`);
      else document.execCommand("createLink", false, href);
      close();
      changed();
    };
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); apply(); }
      if (e.key === "Escape") { e.stopPropagation(); restore(); close(); }
    });
    linkBox = h("div", { class: "rich__link" }, input,
      h("button", { type: "button", onclick: apply }, t("link_apply")),
      current ? h("button", { type: "button", onclick: () => { restore(); document.execCommand("unlink"); close(); changed(); } }, t("link_remove")) : null,
      h("button", { type: "button", onclick: () => { restore(); close(); } }, t("cancel")), wrong);
    bar.append(linkBox);
    input.focus();
    input.select();
  }

  area.addEventListener("focus", () => document.execCommand("defaultParagraphSeparator", false, "p"));
  area.addEventListener("input", () => {
    // The first characters typed into an empty surface have no paragraph yet.
    if (area.firstChild?.nodeType === Node.TEXT_NODE) document.execCommand("formatBlock", false, "p");
    changed();
  });
  area.addEventListener("keyup", refresh);
  area.addEventListener("pointerup", refresh);
  area.addEventListener("keydown", (e) => {
    if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
    if (["i", "u"].includes(e.key.toLowerCase())) e.preventDefault(); // not part of the format
    if (e.key.toLowerCase() === "k") { e.preventDefault(); openLink(); }
  });
  area.addEventListener("drop", (e) => e.preventDefault());
  area.addEventListener("paste", (e) => {
    e.preventDefault();
    const rich = e.clipboardData.getData("text/html");
    const plain = e.clipboardData.getData("text/plain");
    const html = rich ? clean(rich) : plain.split(/\n{2,}/).map((p) => `<p>${escapeText(p).replaceAll("\n", "<br>")}</p>`).join("");
    if (!rich && !plain.includes("\n")) document.execCommand("insertText", false, plain);
    else document.execCommand("insertHTML", false, html);
    changed();
  });

  blank();
  return h("div", { class: "rich" }, h("div", { class: "rich__bar" }, bar), area);
}
