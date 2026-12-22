// The administration shows no punctuation or symbols in its own words. Django writes separators into its templates
// (breadcrumb arrows, dashes, ellipses) and its widgets add sentences after the page loads, so every text node of the
// interface is tidied, now and whenever the page changes. Typed values are never touched: form fields, code, the rows
// of a list, read only values and anything that holds an email address are left as they are.
(() => {
  const MARKS = /[.,:;!?\u061f\u060c\u061b"\u201c\u201d'\u2018\u2019()\[\]<>\u00ab\u00bb\u2026\u2014\u2013|\u203a\u2039\u00b7\u2022*#\/\\]+|-{2,}/g;
  const EMAIL = /[\w.+-]+@[\w.-]+\.\w+/g; // an address keeps its own characters, the words around it do not
  const IDENT = /\b[a-z]+(?:_[a-z]+)+\b/g; // stored names such as campaign_admin read as words
  const keep = (el) => !el || el.closest("input, textarea, code, pre, script, style, [contenteditable], #result_list td, #result_list th, .readonly");
  const words = (text) => text.replace(MARKS, " ").replace(IDENT, (w) => w.replace(/_/g, " "));
  const plain = (text) => {
    let out = "", last = 0;
    for (const m of text.matchAll(EMAIL)) { out += words(text.slice(last, m.index)) + m[0]; last = m.index + m[0].length; }
    return (out + words(text.slice(last))).replace(/[ \t]{2,}/g, " ");
  };
  const tidyText = (node) => {
    if (node.nodeType !== 3 || keep(node.parentElement)) return;
    const text = plain(node.nodeValue);
    if (text !== node.nodeValue) node.nodeValue = text;
  };
  const tidyAttrs = (el) => {
    if (el.nodeType !== 1) return;
    for (const name of ["aria-label", "title", "placeholder"]) {
      const v = el.getAttribute(name);
      if (v) { const p = plain(v).trim(); if (p !== v) el.setAttribute(name, p); }
    }
  };
  const tidy = (root) => {
    if (root.nodeType === 3) return tidyText(root);
    if (root.nodeType !== 1) return;
    tidyAttrs(root);
    for (const el of root.querySelectorAll("[aria-label], [title], [placeholder]")) tidyAttrs(el);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) tidyText(n);
  };
  const start = () => {
    tidy(document.body);
    new MutationObserver((changes) => {
      for (const c of changes) {
        if (c.type === "characterData") tidyText(c.target);
        else if (c.type === "attributes") tidyAttrs(c.target);
        else c.addedNodes.forEach(tidy);
      }
    }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["aria-label", "title", "placeholder"] });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
