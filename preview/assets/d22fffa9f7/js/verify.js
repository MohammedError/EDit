// Public certificate verification: /verify/?id=EA-XXXX-XXXX-XXXX (the QR code on every certificate opens this).
// Shows only what is needed to confirm a certificate: holder, experience, date, issuer and whether it is valid.

import { createApi, SAMPLE_ID } from "./api.js";
import { CONFIG } from "./config.js";
import { CONTENT } from "./content.js";
import { announce, bidiText, busy, h, icons } from "./dom.js";
import { applyLanguage, formatDate, initialLanguage, rememberLanguage, renderFrame, setTitle, wireSkipLink } from "./frame.js";
import { minutesText, t } from "./strings.js";

const DEMO = CONFIG.mode === "demo";
const CROCKFORD = /^[0-9ABCDEFGHJKMNPQRSTVWXYZ]{12}$/;

const view = { lang: "ar", api: null, id: "", result: null, rendered: false };

// Mirrors normalise_public_id() on the server: case, spaces and dashes don't matter; I, L and O read as 1, 1, 0.
export function normaliseId(value) {
  let raw = String(value ?? "")
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660))
    .replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x06f0))
    .replace(/[^\p{L}\p{N}]/gu, "")
    .toUpperCase()
    .replace(/[IL]/g, "1")
    .replace(/O/g, "0");
  if (raw.length === 14 && raw.startsWith("EA")) raw = raw.slice(2);
  if (!CROCKFORD.test(raw)) return null;
  return `EA-${raw.slice(0, 4)}-${raw.slice(4, 8)}-${raw.slice(8)}`;
}

function setAddress(id) {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set("id", id);
  else url.searchParams.delete("id");
  history.replaceState(null, "", url.pathname + url.search);
}

async function lookup(id) {
  if (DEMO) return { kind: id === SAMPLE_ID ? "sample" : "demo" };
  try {
    const data = await view.api.verifyCertificate(id);
    return { kind: data.status === "valid" ? "valid" : "revoked", data };
  } catch (error) {
    if (error.code === "not_found") return { kind: "missing" };
    if (error.code === "rate_limited") return { kind: "limited", retry: error.retryAfter };
    return { kind: "unavailable" };
  }
}

function metaList(rows) {
  return h("dl", { class: "meta" }, ...rows.filter(Boolean).flatMap(([label, value]) => [h("dt", {}, label), h("dd", {}, value)]));
}

function resultNode(result) {
  const L = view.lang;
  const notice = (tone, text) => h("p", { class: `notice notice--${tone}`, role: tone === "error" ? "alert" : "status" }, ...bidiText(text));
  switch (result.kind) {
    case "valid":
    case "revoked": {
      const cert = result.data.certificate;
      const valid = result.kind === "valid";
      const replaced = result.data.replaced_by;
      return h("div", { class: `verdict verdict--${result.kind}` },
        h("h2", { class: "verdict__state", tabindex: "-1" }, valid ? icons.check() : icons.cross(),
          t(L, valid ? "verifyValid" : "verifyRevoked")),
        metaList([
          [t(L, "verifyHolder"), h("bdi", {}, cert.holder_name)],
          [t(L, "verifyExperience"), (cert.title && cert.title[L]) || CONTENT.title[L]],
          [t(L, "verifyCompleted"), formatDate(L, cert.completed_on)],
          [t(L, "verifyIssuer"), h("bdi", {}, cert.issuer)],
          !valid && result.data.revoked_on ? [t(L, "verifyRevokedOn"), formatDate(L, result.data.revoked_on)] : null,
          !valid && replaced ? [t(L, "verifyReplaced"),
            h("a", { href: `?id=${encodeURIComponent(replaced)}` }, h("bdi", { dir: "ltr", class: "mono" }, replaced))] : null,
          [t(L, "verifyLabel"), h("bdi", { dir: "ltr", class: "mono" }, cert.id)],
        ]));
    }
    case "missing":
      return h("div", { class: "verdict verdict--missing" },
        h("h2", { class: "verdict__state", tabindex: "-1" }, icons.cross(), t(L, "verifyMissing")),
        h("p", { class: "small ink-2" }, t(L, "verifyMissingText")));
    case "limited":
      return notice("error", t(L, "rateLimited", { minutes: minutesText(L, result.retry || 60) }));
    case "sample":
      return notice("demo", t(L, "verifySample"));
    case "demo":
      return notice("demo", t(L, "verifyDemo"));
    default:
      return notice("error", t(L, "verifyUnavailable"));
  }
}

function render({ keepFocus = false, focusResult = false } = {}) {
  const L = view.lang;
  setTitle(L, t(L, "verifyTitle"));

  const input = h("input", {
    class: "input", id: "certificate-id", name: "id", type: "text", dir: "ltr", autocomplete: "off",
    autocapitalize: "characters", spellcheck: "false", maxlength: "40", "aria-describedby": "certificate-id-hint",
  });
  input.value = view.id;
  input.addEventListener("input", () => { view.id = input.value; });
  const error = h("p", { class: "field__error", id: "certificate-id-error", hidden: true });
  const submit = h("button", { type: "submit", class: "button" }, t(L, "verifyButton"));
  const field = h("div", { class: "field" },
    h("label", { for: "certificate-id", class: "field__label" }, t(L, "verifyLabel")),
    h("p", { class: "field__hint", id: "certificate-id-hint" }, ...bidiText(t(L, "verifyHint"))),
    error,
    h("div", { class: "search" }, input, submit));
  const form = h("form", { novalidate: true, role: "search" }, field);
  const resultSlot = h("div", { class: "verify-result" });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const id = normaliseId(input.value);
    if (!id) {
      error.replaceChildren(icons.alert(),
        h("span", {}, h("span", { class: "visually-hidden" }, `${t(L, "errorPrefix")} `), ...bidiText(t(L, "verifyInvalid"))));
      error.hidden = false;
      field.classList.add("field--error");
      input.setAttribute("aria-invalid", "true");
      input.setAttribute("aria-describedby", "certificate-id-hint certificate-id-error");
      input.focus();
      return;
    }
    input.value = id;
    view.id = id;
    setAddress(id);
    await busy(submit, t(L, "busy"), async () => {
      view.result = await lookup(id);
    });
    render({ focusResult: true });
  });

  const another = view.result ? h("p", { class: "verify-another" }, h("button", {
    type: "button", class: "link-button",
    onclick: () => {
      view.id = "";
      view.result = null;
      setAddress("");
      render();
      document.getElementById("certificate-id").focus();
    },
  }, t(L, "verifyAnother"))) : null;
  if (view.result) resultSlot.append(resultNode(view.result));

  document.getElementById("main").replaceChildren(h("section", { class: "page screen" },
    h("h1", {}, t(L, "verifyTitle")),
    h("p", { class: "lead" }, t(L, "verifyLead")),
    DEMO ? h("p", { class: "notice notice--demo verify-demo" }, t(L, "verifyDemo")) : null,
    form,
    resultSlot,
    another,
    h("p", { class: "small muted verify-privacy" }, t(L, "verifyPrivacy"))));

  if (keepFocus) {
    document.querySelector(".lang-switch")?.focus();
  } else if (focusResult) {
    const state = resultSlot.querySelector(".verdict__state");
    if (state) state.focus();
    announce(resultSlot.textContent.trim());
  }
}

function switchLanguage() {
  view.lang = view.lang === "ar" ? "en" : "ar";
  rememberLanguage(view.lang);
  applyLanguage(view.lang);
  drawFrame();
  render({ keepFocus: true });
}

function drawFrame() {
  renderFrame({
    lang: view.lang,
    demo: DEMO,
    home: "../",
    footer: [h("a", { href: "../" }, `EVE'S ARTS | ${t(view.lang, "brandProduct")}`)],
    onSwitch: switchLanguage,
  });
}

async function boot() {
  view.lang = initialLanguage();
  applyLanguage(view.lang);
  view.api = createApi(CONFIG, CONTENT);
  drawFrame();
  wireSkipLink();
  const asked = new URLSearchParams(window.location.search).get("id");
  if (asked) {
    const id = normaliseId(asked);
    view.id = id || asked;
    if (id) view.result = await lookup(id);
  }
  render();
}

boot();
