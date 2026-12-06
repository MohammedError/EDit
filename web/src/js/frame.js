// The page frame shared by the journey and the verification page: language, header, footer and titles.
// The language choice is the only thing this site keeps in localStorage (a presentation preference).

import { h } from "./dom.js";
import { t } from "./strings.js";

const LANG_KEY = "ea.lang";
const LANGS = ["ar", "en"];

// ?lang= (from an invitation link) wins, then the person's earlier choice, then the browser; Arabic by default.
export function initialLanguage() {
  const url = new URL(window.location.href);
  const asked = url.searchParams.get("lang");
  if (LANGS.includes(asked)) {
    rememberLanguage(asked);
    // Drop it from the address so a later switch isn't undone by a reload.
    url.searchParams.delete("lang");
    history.replaceState(history.state, "", url.pathname + url.search + url.hash);
    return asked;
  }
  try {
    const stored = localStorage.getItem(LANG_KEY);
    if (LANGS.includes(stored)) return stored;
  } catch { /* storage unavailable */ }
  const preferred = (navigator.languages && navigator.languages[0]) || navigator.language || "";
  return preferred.toLowerCase().startsWith("en") ? "en" : "ar";
}

export function rememberLanguage(lang) {
  try { localStorage.setItem(LANG_KEY, lang); } catch { /* storage unavailable */ }
}

export function applyLanguage(lang) {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
}

export function renderFrame({ lang, demo, home, footer, onSwitch }) {
  const other = lang === "ar" ? "en" : "ar";
  const skip = document.querySelector(".skip-link");
  if (skip) skip.textContent = t(lang, "skip");

  document.getElementById("strip").replaceChildren(
    ...(demo ? [h("p", { class: "demo-strip" }, t(lang, "demoStrip"))] : []));

  document.getElementById("header").replaceChildren(
    h("a", { class: "wordmark", href: home },
      h("span", { class: "wordmark__brand", lang: "en" }, "EVE'S ARTS"),
      h("span", { class: "wordmark__product" }, t(lang, "brandProduct"))),
    h("button", {
      type: "button", class: "lang-switch", lang: other, "aria-label": t(lang, "switchLabel"), onclick: onSwitch,
    }, t(lang, "switchTo")),
  );

  document.getElementById("footer").replaceChildren(h("div", { class: "site-footer__inner" }, ...footer));
}

// The skip link must not change the hash (the journey uses hash routes), so it moves focus itself.
export function wireSkipLink() {
  const link = document.querySelector(".skip-link");
  const main = document.getElementById("main");
  if (!link || !main) return;
  link.addEventListener("click", (event) => {
    event.preventDefault();
    main.focus();
    main.scrollIntoView();
  });
}

export function setTitle(lang, label) {
  const base = `EVE'S ARTS | ${t(lang, "brandProduct")}`;
  document.title = label ? `${label} — ${base}` : base;
}

// "6 December 2026" / "6 ديسمبر 2026": Gregorian calendar and Western digits in both languages, like the certificate.
export function formatDate(lang, iso) {
  const [year, month, day] = String(iso || "").split("-").map(Number);
  if (!year || !month || !day) return String(iso || "");
  const locale = lang === "ar" ? "ar-SA-u-ca-gregory-nu-latn" : "en-GB";
  try {
    return new Intl.DateTimeFormat(locale, { day: "numeric", month: "long", year: "numeric" })
      .format(new Date(year, month - 1, day));
  } catch {
    return String(iso);
  }
}
