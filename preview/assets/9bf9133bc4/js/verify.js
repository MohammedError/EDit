// Public certificate verification: /verify/?id=PA-XXXX-XXXX-XXXX (the QR code on every certificate opens this).
// Shows only what confirming a certificate needs: name, experience, date, issuer and whether it is valid.

import { ApiError, createApi } from "./api.js";
import { CONTENT } from "./content.js";
import { announce, busy, h, icons } from "./dom.js";
import { clock, formatDate, t } from "./strings.js";

const LANG_KEY = "pause.lang";
const CROCKFORD = /^[0-9ABCDEFGHJKMNPQRSTVWXYZ]{12}$/;
const PREFIXES = ["PA", "EA"];

const view = { lang: initialLanguage(), api: createApi(), id: "", result: null };
const tr = (key, vars) => t(view.lang, key, vars);

function initialLanguage() {
  const query = new URLSearchParams(window.location.search).get("lang");
  if (query === "ar" || query === "en") return query;
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === "ar" || saved === "en") return saved;
  } catch { /* storage unavailable */ }
  return (navigator.languages || [navigator.language || "ar"]).some((l) => String(l).toLowerCase().startsWith("ar"))
    ? "ar" : "en";
}

// Mirrors public_id_candidates() on the server: case, spaces and dashes don't matter; I and L read as 1, O as 0;
// the prefix may be left out (the server then tries every known prefix).
export function normaliseId(value) {
  let raw = String(value ?? "")
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660))
    .replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x06f0))
    .replace(/[^\p{L}\p{N}]/gu, "")
    .toUpperCase()
    .replace(/[IL]/g, "1")
    .replace(/O/g, "0");
  let prefix = "";
  if (raw.length === 14 && PREFIXES.includes(raw.slice(0, 2))) { prefix = raw.slice(0, 2); raw = raw.slice(2); }
  if (!CROCKFORD.test(raw)) return null;
  const body = `${raw.slice(0, 4)}-${raw.slice(4, 8)}-${raw.slice(8)}`;
  return prefix ? `${prefix}-${body}` : body;
}

function setAddress(id) {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set("id", id); else url.searchParams.delete("id");
  url.searchParams.delete("lang");
  history.replaceState(null, "", url.pathname + url.search);
}

async function lookup(id) {
  try {
    const data = await view.api.verifyCertificate(id);
    return { kind: data.status === "valid" ? "valid" : "revoked", data };
  } catch (error) {
    if (error instanceof ApiError && error.code === "not_found") return { kind: "missing" };
    if (error instanceof ApiError && error.code === "rate_limited") return { kind: "limited", retry: error.retryAfter };
    return { kind: "unavailable" };
  }
}

const ltr = (text) => h("bdi", { dir: "ltr", translate: "no" }, text);

function withId(text, id) {
  const [before, after = ""] = text.split("{id}");
  return [before, ltr(id), after];
}

function facts(cert) {
  const issuer = typeof cert.issuer === "object" && cert.issuer ? cert.issuer[view.lang] : cert.issuer;
  const rows = [
    ["verifyHolder", h("bdi", {}, cert.holder_name)],
    ["verifyExperience", (cert.title && cert.title[view.lang]) || CONTENT.title[view.lang]],
    ["verifyDate", formatDate(cert.completed_on, view.lang)],
    ["verifyIssuer", issuer || tr("brand")],
    ["verifyNumber", ltr(cert.id)],
  ];
  return h("dl", { class: "facts" }, rows.flatMap(([label, value]) => [h("dt", {}, tr(label)), h("dd", {}, value)]));
}

function resultNode(result) {
  if (result.kind === "valid" || result.kind === "revoked") {
    const { certificate: cert, replaced_by: replaced, revoked_on: revokedOn } = result.data;
    const valid = result.kind === "valid";
    return h("div", { class: `verdict ${valid ? "valid" : "invalid"}` },
      h("div", { class: "verdict-head" }, h("h2", { tabindex: "-1" }, tr(valid ? "verifyValid" : "verifyRevoked"))),
      h("p", {}, valid ? tr("verifyValidLead") : tr("verifyRevokedLead", { date: revokedOn ? formatDate(revokedOn, view.lang) : "—" })),
      replaced ? h("p", {}, ...withId(tr("verifyReplaced"), replaced)) : null,
      facts(cert),
      replaced ? h("p", {}, h("a", { href: `?id=${encodeURIComponent(replaced)}` }, tr("verifyOpenReplacement"))) : null);
  }
  if (result.kind === "missing") {
    return h("div", { class: "verdict invalid" },
      h("div", { class: "verdict-head" }, h("h2", { tabindex: "-1" }, tr("verifyNotFound"))),
      h("p", {}, tr("verifyNotFoundLead")));
  }
  if (result.kind === "limited") {
    return h("div", { class: "notice notice--warn", role: "alert" }, icons.alert(),
      h("p", {}, tr("errRateLimited", { time: clock(result.retry || 60) })));
  }
  return h("div", { class: "notice notice--warn", role: "alert" }, icons.alert(),
    h("div", {}, h("h2", { class: "small", tabindex: "-1" }, tr("unavailableTitle")), h("p", {}, tr("unavailableLead"))));
}

function render({ focusResult = false, keepFocus = false } = {}) {
  document.title = `${tr("verifyTitle")} | ${tr("brand")}`;
  const error = h("p", { class: "error", id: "certificate-id-error", hidden: true, role: "alert" }, icons.alert(), h("span", {}));
  const input = h("input", {
    class: "input input--id", id: "certificate-id", name: "id", type: "text", dir: "ltr", autocomplete: "off",
    autocapitalize: "characters", spellcheck: "false", maxlength: "40", value: view.id,
    "aria-describedby": "certificate-id-hint certificate-id-error",
    oninput: (event) => { view.id = event.target.value; error.hidden = true; input.setAttribute("aria-invalid", "false"); },
  });
  const submit = h("button", { type: "submit", class: "btn" }, tr("verifyButton"));
  const form = h("form", { novalidate: true, role: "search", onsubmit: async (event) => {
    event.preventDefault();
    const id = normaliseId(input.value);
    if (!id) {
      error.querySelector("span").textContent = tr("verifyInvalid");
      error.hidden = false;
      input.setAttribute("aria-invalid", "true");
      input.focus();
      return;
    }
    view.id = id;
    input.value = id;
    setAddress(id);
    await busy(submit, tr("verifying"), async () => { view.result = await lookup(id); });
    render({ focusResult: true });
  } },
  h("div", { class: "field" },
    h("label", { for: "certificate-id" }, tr("verifyLabel")),
    h("p", { class: "hint", id: "certificate-id-hint" }, tr("verifyHint")),
    h("div", { class: "search-row" }, input, submit),
    error));

  const slot = h("div", { class: "verify-result", "aria-live": "off" });
  if (view.result) slot.append(resultNode(view.result));
  const another = view.result ? h("p", {}, h("button", { type: "button", class: "text-link", onclick: () => {
    view.id = ""; view.result = null; setAddress(""); render();
    document.getElementById("certificate-id").focus();
  } }, tr("verifyAnother"))) : null;

  document.getElementById("main").replaceChildren(h("section", { class: "screen screen--verify" },
    h("p", { class: "folio" }, h("span", {}, tr("experience")), h("span", {}, tr("verifyFolio"))), h("div", { class: "column" },
    h("h1", { tabindex: "-1" }, tr("verifyTitle")),
    h("p", { class: "lead" }, tr("verifyLead")),
    form, slot, another,
    h("p", { class: "meta-line" }, tr("verifyPrivacy")))));

  if (keepFocus) document.querySelector(".lang-switch")?.focus();
  else if (focusResult) {
    slot.querySelector("h2")?.focus();
    announce(slot.textContent.trim());
  }
}

function drawFrame() {
  document.documentElement.lang = view.lang;
  document.documentElement.dir = view.lang === "ar" ? "rtl" : "ltr";
  const skip = document.querySelector(".skip-link");
  if (skip) skip.textContent = tr("skip");
  document.getElementById("header").replaceChildren(
    h("a", { class: "brand", href: "../", translate: "no" }, h("span", { class: "mark", "aria-hidden": "true" }), tr("brand")),
    h("div", { class: "header-actions" }, h("button", {
      type: "button", class: "quiet-button lang-switch", lang: tr("otherLanguageCode"), onclick: switchLanguage,
    }, tr("otherLanguage"))));
  document.getElementById("footer").replaceChildren(
    h("div", { class: "footer-text" }, h("p", {}, tr("footerIndependent"))),
    h("div", { class: "footer-links" },
      h("a", { href: "../" }, tr("landingStart")),
      h("a", { href: "../#/retrieve" }, tr("footerRetrieve"))));
}

function switchLanguage() {
  view.lang = view.lang === "ar" ? "en" : "ar";
  try { localStorage.setItem(LANG_KEY, view.lang); } catch { /* memory only */ }
  drawFrame();
  render({ keepFocus: true });
}

async function boot() {
  drawFrame();
  const asked = new URLSearchParams(window.location.search).get("id");
  if (asked) {
    const id = normaliseId(asked);
    view.id = id || asked;
    render();
    if (id) {
      view.result = await lookup(id);
      render({ focusResult: true });
      return;
    }
  }
  render();
  document.querySelector("h1")?.focus({ preventScroll: true });
}

boot();
