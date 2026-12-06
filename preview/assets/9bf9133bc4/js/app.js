// Pause, the public journey on one page: start → emailed code → name → five pauses → five questions → result →
// certificate. Hash routes (#/pause/2) work on GitHub Pages without server rewrites.
//
// The API (PostgreSQL) is the source of truth for progress, answers and certificates. The browser keeps only the
// language preference (localStorage) and, for this tab only, the sign-in in progress and the short-lived session
// token (sessionStorage).

import { ApiError, createApi } from "./api.js";
import { CONTENT } from "./content.js";
import { announce, bidiText, busy, fill, focusHeading, h, icons, unbroken, wholeWords } from "./dom.js";
import { createChoose, createOrder, createSpot, situationView } from "./scenes.js";
import { clock, formatDate, t } from "./strings.js";

const LANG_KEY = "pause.lang";
const SIGNIN_KEY = "pause.signin";
const SEED_KEY = "pause.seed";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const NAME_PUNCTUATION = new Set([" ", "-", "'", ".", "’"]);
const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)");

const app = {
  lang: initialLanguage(),
  api: createApi(),
  state: null,
  signin: readJson(SIGNIN_KEY),
  ui: { fields: {}, scenes: {}, questions: {}, notice: null },
  result: null,
  timers: [],
  blobs: [],
  retryDelay: 15,
};

// ---- Small helpers ----------------------------------------------------------------------------------------------

function initialLanguage() {
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === "ar" || saved === "en") return saved;
  } catch { /* storage unavailable */ }
  const query = new URLSearchParams(window.location.search).get("lang");
  if (query === "ar" || query === "en") return query;
  return (navigator.languages || [navigator.language || "ar"]).some((l) => String(l).toLowerCase().startsWith("ar"))
    ? "ar" : "en";
}

function readJson(key) {
  try { return JSON.parse(sessionStorage.getItem(key)) || {}; } catch { return {}; }
}

function saveSignin() {
  try { sessionStorage.setItem(SIGNIN_KEY, JSON.stringify(app.signin)); } catch { /* memory only */ }
}

const tr = (key, vars) => t(app.lang, key, vars);

// Interface text with each {value} isolated, so a Latin name or address reads correctly in Arabic.
function trNodes(key, vars) {
  const text = tr(key);
  const nodes = [];
  let last = 0;
  for (const match of text.matchAll(/\{(\w+)\}/g)) {
    if (match.index > last) nodes.push(text.slice(last, match.index));
    nodes.push(match[1] in vars ? h("bdi", { class: unbroken(vars[match[1]]) }, String(vars[match[1]])) : match[0]);
    last = match.index + match[0].length;
  }
  if (last < text.length) nodes.push(text.slice(last));
  return nodes;
}

// Mirrors apps/awareness/validators.py; the server still has the final word.
function cleanName(raw) {
  const name = String(raw ?? "").normalize("NFC").replaceAll("ـ", "").split(/\s+/).filter(Boolean).join(" ");
  const chars = [...name];
  if (chars.length < 2 || chars.length > 80) return null;
  let letters = 0;
  for (const ch of chars) {
    if (/\p{L}/u.test(ch)) letters += 1;
    else if (!/\p{M}/u.test(ch) && !NAME_PUNCTUATION.has(ch)) return null;
  }
  return letters >= 2 ? name : null;
}

// Accepts Arabic-Indic digits and stray spaces from a pasted code.
function digitsOnly(value) {
  return String(value ?? "")
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660))
    .replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x06f0))
    .replace(/\D/g, "");
}

// A stable shuffle per tab (so a reload keeps the order).
function shuffled(items, salt) {
  let seed = null;
  try { seed = sessionStorage.getItem(SEED_KEY); } catch { seed = null; }
  if (!seed) {
    seed = Math.random().toString(36).slice(2);
    try { sessionStorage.setItem(SEED_KEY, seed); } catch { /* memory only */ }
  }
  let hash = 2166136261;
  for (const ch of `${seed}:${salt}`) { hash ^= ch.codePointAt(0); hash = Math.imul(hash, 16777619); }
  const random = () => {
    hash = (hash + 0x6d2b79f5) | 0;
    let value = Math.imul(hash ^ (hash >>> 15), hash | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
  const out = [...items];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

// Chapter numbers are typographic: Arabic-Indic digits in Arabic, two-figure numbers in English. Codes, scores and
// certificate numbers stay in Western digits (they are typed and compared).
const ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩";
function numeral(n, { pad = false } = {}) {
  const text = pad && app.lang === "en" ? String(n).padStart(2, "0") : String(n);
  return app.lang === "ar" ? text.replace(/\d/g, (d) => ARABIC_DIGITS[Number(d)]) : text;
}
const LETTERS = { en: ["A", "B", "C", "D", "E", "F"], ar: ["أ", "ب", "ج", "د", "هـ", "و"] };
const letter = (i) => h("span", { class: "letter", "aria-hidden": "true" }, LETTERS[app.lang][i] || String(i + 1));

// A margin label beside the reading column on wide screens, a kicker above it on small ones.
const folio = (...lines) => h("p", { class: "folio" }, lines.filter(Boolean).map((line) => h("span", {}, line)));

const scenes = () => CONTENT.scenes;
const sceneIndex = (key) => scenes().findIndex((scene) => scene.key === key);
const questions = () => CONTENT.questions;

function every(seconds, fn) {
  fn();
  const id = window.setInterval(fn, seconds * 1000);
  app.timers.push(id);
  return id;
}

function clearScreen() {
  app.timers.forEach((id) => { window.clearInterval(id); window.clearTimeout(id); });
  app.timers = [];
  app.blobs.forEach((url) => URL.revokeObjectURL(url));
  app.blobs = [];
  document.querySelectorAll(".sweep").forEach((node) => node.remove());
}

// ---- Journey state -------------------------------------------------------------------------------------------

function firstUnseen(state = app.state) {
  return scenes().findIndex((scene) => !state.scenes_seen.includes(scene.key));
}

function openAnswers(state = app.state) {
  return (state.attempt && state.attempt.open && state.attempt.answered) || {};
}

function nextRoute(state = app.state) {
  if (!state) return "start";
  if (state.participant.name_needed) return "welcome";
  if (state.stage === "passed") return "certificate";
  if (state.stage === "assessment") {
    const answered = openAnswers(state);
    const index = questions().findIndex((q) => !(q.key in answered));
    if (index < 0) return `question/${questions().length}`;
    return Object.keys(answered).length ? `question/${index + 1}` : "questions";
  }
  const unseen = firstUnseen(state);
  if (unseen === 0) return "intro";
  return `pause/${unseen + 1}`;
}

async function ensureState() {
  if (app.state) return app.state;
  if (!app.api.hasSession()) return null;
  app.state = await app.api.me();
  return app.state;
}

// ---- Routing -----------------------------------------------------------------------------------------------------

function currentRoute() {
  return decodeURIComponent(window.location.hash.replace(/^#\/?/, "")).split("/").filter(Boolean);
}

function go(path, { replace = false } = {}) {
  const target = `#/${path}`;
  if (window.location.hash === target) { route(); return; }
  if (replace) { history.replaceState(null, "", target); route(); }
  else window.location.hash = target;
}

const ROUTES = {
  "": landing,
  start: startScreen,
  code: codeScreen,
  welcome: welcomeScreen,
  intro: introScreen,
  pause: sceneScreen,
  questions: questionsIntro,
  question: questionScreen,
  result: resultScreen,
  certificate: certificateScreen,
  retrieve: retrieveScreen,
  download: downloadScreen,
};

const PRIVATE = new Set(["welcome", "intro", "pause", "questions", "question", "result", "certificate"]);

async function route() {
  clearScreen();
  const [name = "", ...args] = currentRoute();
  const screen = ROUTES[name];
  if (!screen) { show(tr("notFoundTitle"), stateScreen("notFound")); return; }
  try {
    if (PRIVATE.has(name)) {
      const state = await ensureState();
      if (!state) { go(app.signin.email ? "code" : "start", { replace: true }); return; }
    }
    await screen(...args);
  } catch (error) {
    failed(error);
  }
}

function show(title, node, { focus = true } = {}) {
  const main = document.getElementById("main");
  main.replaceChildren(node);
  document.title = title === tr("brand") ? `${tr("brand")} | ${tr("experience")}` : `${title} | ${tr("brand")}`;
  drawHeader();
  if (focus) focusHeading(main);
  window.scrollTo({ top: 0 });
}

function failed(error) {
  const code = error instanceof ApiError ? error.code : "error";
  if (code === "unauthorized") {
    app.state = null;
    app.api.forget();
    show(tr("sessionTitle"), stateScreen("session"));
    return;
  }
  if (code === "offline" || code === "unavailable") {
    show(code === "offline" ? tr("offlineTitle") : tr("unavailableTitle"), stateScreen(code));
    return;
  }
  if (!(error instanceof ApiError)) console.error(error); // eslint-disable-line no-console
  show(tr("errGeneric"), stateScreen("generic"));
}

// ---- Frame -------------------------------------------------------------------------------------------------------

function applyLanguage() {
  document.documentElement.lang = app.lang;
  document.documentElement.dir = app.lang === "ar" ? "rtl" : "ltr";
  const skip = document.querySelector(".skip-link");
  if (skip) skip.textContent = tr("skip");
}

function drawHeader() {
  const header = document.getElementById("header");
  const actions = [h("button", {
    type: "button", class: "quiet-button lang-switch", lang: tr("otherLanguageCode"), onclick: switchLanguage,
  }, tr("otherLanguage"))];
  if (app.api.hasSession()) {
    actions.unshift(h("button", { type: "button", class: "quiet-button", onclick: signOut }, tr("signOut")));
  }
  header.replaceChildren(
    h("a", { class: "brand", href: "#/", translate: "no" }, h("span", { class: "mark", "aria-hidden": "true" }), tr("brand")),
    h("div", { class: "header-actions" }, actions));
}

function drawFooter() {
  document.getElementById("footer").replaceChildren(
    h("div", { class: "footer-text" }, h("p", {}, tr("footerIndependent")), h("p", {}, tr("footerPrivacy"))),
    h("div", { class: "footer-links" },
      h("a", { href: `verify/?lang=${app.lang}` }, tr("footerVerify")),
      h("a", { href: "#/retrieve" }, tr("footerRetrieve"))));
}

function switchLanguage() {
  app.lang = app.lang === "ar" ? "en" : "ar";
  try { localStorage.setItem(LANG_KEY, app.lang); } catch { /* memory only */ }
  applyLanguage();
  drawFooter();
  if (app.state && app.state.participant.language !== app.lang) {
    app.api.updateMe({ language: app.lang }).then((state) => { app.state = state; }).catch(() => {});
  }
  route();
  announce(tr("otherLanguage") === "English" ? "العربية" : "English");
}

async function signOut() {
  await app.api.logout();
  app.state = null;
  app.signin = {};
  saveSignin();
  app.ui = { fields: {}, scenes: {}, questions: {}, notice: null };
  go("");
}

// ---- Building blocks ---------------------------------------------------------------------------------------------

const screen = (...children) => h("section", { class: "screen" }, ...children);

function errorLine(id) {
  return h("p", { class: "error", id, hidden: true, role: "alert" }, icons.alert(), h("span", {}));
}

function setError(line, input, text) {
  line.hidden = !text;
  line.querySelector("span").replaceChildren(...(text ? bidiText(text) : []));
  if (input) input.setAttribute("aria-invalid", text ? "true" : "false");
}

function progress(index) {
  const total = scenes().length;
  return h("div", { class: "progress" },
    h("p", { class: "running-head", "aria-hidden": "true" },
      h("span", {}, tr("experience")), h("span", {}, `${numeral(index + 1)} / ${numeral(total)}`)),
    h("ol", { "aria-hidden": "true" }, scenes().map((scene, i) => h("li", {
      class: app.state.scenes_seen.includes(scene.key) && i !== index ? "done" : i === index ? "current" : "",
    }))),
    h("span", { class: "label" }, tr("progressLabel", { n: index + 1, total })));
}

function apiMessage(error) {
  if (!(error instanceof ApiError)) return tr("errGeneric");
  if (error.code === "rate_limited") return tr("errRateLimited", { time: clock(error.retryAfter || 60) });
  if (error.code === "invalid_email") return tr("errEmail");
  if (error.code === "invalid_name") return tr("errName");
  return tr("errGeneric");
}

const isConnectionError = (error) => error instanceof ApiError && ["offline", "unavailable", "unauthorized"].includes(error.code);

function stateScreen(kind) {
  const config = {
    session: ["sessionTitle", "sessionLead", () => go("start"), "landingStart"],
    offline: ["offlineTitle", "offlineLead", () => route(), "retryNow"],
    unavailable: ["unavailableTitle", "unavailableLead", () => route(), "retryNow"],
    generic: ["errGeneric", null, () => route(), "tryAgain"],
    notFound: ["notFoundTitle", "notFoundLead", () => go(""), "home"],
  }[kind];
  const [title, lead, action, label] = config;
  const node = screen(h("div", { class: `state-screen${kind === "notFound" || kind === "generic" ? "" : " warn"}` },
    h("span", { class: "mark", "aria-hidden": "true" }),
    h("h1", {}, tr(title)),
    lead ? h("p", { class: "lead" }, tr(lead)) : null,
    h("div", { class: "actions" }, h("button", { type: "button", class: "btn", onclick: action }, tr(label))),
    kind === "offline" || kind === "unavailable" ? h("p", { class: "meta-line", "aria-live": "off" }) : null));
  if (kind === "offline" || kind === "unavailable") {
    const line = node.querySelector(".meta-line");
    const delay = app.retryDelay;
    app.retryDelay = Math.min(app.retryDelay * 2, 120);
    const until = Date.now() + delay * 1000;
    every(1, () => {
      const left = (until - Date.now()) / 1000;
      if (left <= 0) { route(); return; }
      line.textContent = tr("retryingIn", { time: clock(left) });
    });
    if (kind === "offline") window.addEventListener("online", () => route(), { once: true });
  }
  return node;
}

// ---- Landing -----------------------------------------------------------------------------------------------------

async function landing() {
  const resume = app.api.hasSession();
  const title = tr("landingTitle");
  const cut = title.trimEnd().lastIndexOf(" ");
  show(tr("brand"), h("section", { class: "screen screen--cover" }, h("div", { class: "landing" },
    h("p", { class: "kicker" }, tr("landingKicker")),
    h("h1", {}, cut > 0 ? [title.slice(0, cut + 1), h("em", {}, title.slice(cut + 1))] : title),
    h("div", { class: "cover-grid" },
      h("div", { class: "cover-lead" },
        h("p", { class: "lead" }, tr("landingLead")),
        h("p", { class: "landing-facts" }, tr("landingFacts"))),
      h("div", { class: "cover-contents" },
        h("h2", {}, tr("landingListLabel")),
        h("ol", { class: "pause-list" }, scenes().map((scene, i) => h("li", {},
          h("span", { class: "num", "aria-hidden": "true" }, numeral(i + 1, { pad: true })), h("span", {}, scene[app.lang].title)))),
        h("p", { class: "landing-how" }, tr("landingHow"))),
      h("div", { class: "cover-start" },
        h("div", { class: "actions" },
          h("a", { class: "btn", href: resume ? `#/${nextRoute(await ensureState().catch(() => null))}` : "#/start" },
            resume ? tr("continue") : tr("landingStart"))),
        h("p", { class: "small" }, tr("landingReturning")),
        h("div", { class: "landing-links" }, h("a", { href: "#/retrieve" }, tr("landingRetrieve"))))))));
}

// ---- Sign-in -----------------------------------------------------------------------------------------------------

async function startScreen() {
  if (app.api.hasSession()) {
    const state = await ensureState().catch(() => null);
    if (state) { go(nextRoute(state), { replace: true }); return; }
  }
  const error = errorLine("email-error");
  const input = h("input", {
    class: "input", id: "email", name: "email", type: "email", inputmode: "email", autocomplete: "email",
    spellcheck: "false", autocapitalize: "off", dir: "ltr", required: true, "aria-describedby": "email-hint email-error",
    value: app.ui.fields.email ?? app.signin.email ?? "", oninput: (e) => { app.ui.fields.email = e.target.value; setError(error, input, ""); },
  });
  const submit = h("button", { type: "submit", class: "btn" }, tr("sendCode"));
  const form = h("form", { novalidate: true, onsubmit: async (event) => {
    event.preventDefault();
    const email = input.value.trim().toLowerCase();
    if (!email) { setError(error, input, tr("errEmailEmpty")); input.focus(); return; }
    if (!EMAIL_RE.test(email)) { setError(error, input, tr("errEmail")); input.focus(); return; }
    await busy(submit, tr("sending"), async () => {
      try {
        await sendCode(email);
        go("code");
      } catch (err) {
        if (isConnectionError(err)) { failed(err); return; }
        setError(error, input, apiMessage(err));
        input.focus();
      }
    });
  } },
  h("div", { class: "field" },
    h("label", { for: "email" }, tr("emailLabel")),
    h("p", { class: "hint", id: "email-hint" }, tr("emailHint")),
    input, error),
  h("div", { class: "actions" }, submit));
  const notice = await emailNotice();
  show(tr("startTitle"), screen(folio(tr("signinStep", { n: 1 }), tr("signinStepEmail")), h("div", { class: "column" },
    h("h1", {}, tr("startTitle")),
    h("p", { class: "lead" }, tr("startLead")),
    notice,
    form,
    h("p", { class: "meta-line" }, tr("startPrivacy")))));
}

// Whether code emails really reach inboxes ("live"), or only a local test mailbox ("sandbox") or nowhere ("off").
// Asked once per page load; when the API cannot say, no notice is shown (the request itself will explain).
let deliveryMode = null;
async function emailNotice() {
  if (deliveryMode === null) {
    deliveryMode = await app.api.config().then((c) => c.email_delivery || "live").catch(() => "live");
  }
  return deliveryMode === "live" ? null
    : h("div", { class: "notice notice--warn", role: "note" }, h("p", { "data-label": tr("noteLabel") }, tr("emailNotLive")));
}

async function sendCode(email) {
  const data = await app.api.requestCode(email, app.lang);
  const now = Date.now();
  app.signin = {
    email, sentAt: now, expiresAt: now + (data.expires_in || 300) * 1000, resendAt: now + (data.resend_after || 60) * 1000,
  };
  saveSignin();
}

async function codeScreen() {
  const signin = app.signin;
  if (!signin.email) { go("start", { replace: true }); return; }
  const error = errorLine("code-error");
  const status = h("p", { class: "meta-line", id: "code-status" });
  const input = h("input", {
    class: "input input--code", id: "code", name: "code", type: "text", inputmode: "numeric", autocomplete: "one-time-code",
    pattern: "[0-9]*", maxlength: "12", spellcheck: "false", dir: "ltr", required: true,
    "aria-describedby": "code-hint code-status code-error", value: app.ui.fields.code || "",
    oninput: (e) => {
      const digits = digitsOnly(e.target.value).slice(0, 6);
      if (e.target.value !== digits) e.target.value = digits;
      app.ui.fields.code = digits;
      setError(error, input, "");
      if (digits.length === 6 && !submit.disabled) form.requestSubmit();
    },
  });
  const submit = h("button", { type: "submit", class: "btn" }, tr("confirm"));
  const resend = h("button", { type: "button", class: "text-link", onclick: async () => {
    await busy(resend, tr("sending"), async () => {
      try {
        await sendCode(signin.email);
        app.ui.fields.code = "";
        input.value = "";
        setError(error, input, "");
        app.ui.notice = tr("resent");
        drawNotice();
        announce(tr("resent"));
        input.focus();
      } catch (err) {
        if (isConnectionError(err)) { failed(err); return; }
        setError(error, input, apiMessage(err));
      }
    });
  } }, tr("resend"));
  const notice = h("div", { "aria-live": "polite" });
  const drawNotice = () => notice.replaceChildren(...(app.ui.notice
    ? [h("div", { class: "notice notice--good" }, icons.check(), h("p", {}, app.ui.notice))] : []));
  drawNotice();

  const form = h("form", { novalidate: true, onsubmit: async (event) => {
    event.preventDefault();
    const code = digitsOnly(input.value);
    if (code.length !== 6) { setError(error, input, tr("errCodeShort")); input.focus(); return; }
    if (Date.now() > app.signin.expiresAt) { setError(error, input, tr("errCodeExpired")); return; }
    await busy(submit, tr("confirming"), async () => {
      try {
        app.state = await app.api.verifyCode(signin.email, code);
        app.ui.fields.code = "";
        app.ui.notice = null;
        app.retryDelay = 15;
        go("welcome");
      } catch (err) {
        if (isConnectionError(err) && err.code !== "unauthorized") { failed(err); return; }
        let message = apiMessage(err);
        if (err instanceof ApiError && err.code === "invalid_code") {
          const left = err.data.attempts_left;
          message = left === 1 ? tr("errCodeWrongOne") : tr("errCodeWrong", { n: left });
        } else if (err instanceof ApiError && err.code === "too_many_attempts") {
          message = tr("errCodeLocked");
          app.signin.resendAt = Math.min(app.signin.resendAt, Date.now());
        }
        input.value = "";
        app.ui.fields.code = "";
        setError(error, input, message);
        input.focus();
      }
    });
  } },
  h("div", { class: "field" },
    h("label", { for: "code" }, tr("codeLabel")),
    h("p", { class: "hint", id: "code-hint" }, tr("codeHint")),
    input, error, status),
  h("div", { class: "actions" }, submit, resend));

  every(1, () => {
    const now = Date.now();
    const left = (app.signin.expiresAt - now) / 1000;
    status.textContent = left > 0 ? tr("codeValid", { time: clock(left) }) : tr("codeExpiredNote");
    const wait = (app.signin.resendAt - now) / 1000;
    resend.disabled = wait > 0;
    resend.textContent = wait > 0 ? tr("resendIn", { time: clock(wait) }) : tr("resend");
  });

  show(tr("codeTitle"), screen(folio(tr("signinStep", { n: 2 }), tr("signinStepCode")), h("div", { class: "column" },
    h("h1", {}, tr("codeTitle")),
    h("p", { class: "lead" }, trNodes("codeLead", { email: signin.email })),
    notice, form,
    h("p", { class: "aside" }, h("a", { href: "#/start", onclick: () => { app.ui.notice = null; } }, tr("changeEmail"))))));
  input.focus();
}

// ---- Welcome and name --------------------------------------------------------------------------------------------

async function welcomeScreen() {
  const state = app.state;
  if (!state.participant.name_needed) {
    show(tr("welcomeBack", { name: state.participant.name }), screen(folio(tr("experience")), h("div", { class: "column" },
      h("h1", {}, trNodes("welcomeBack", { name: state.participant.name })),
      h("p", { class: "lead" }, tr("welcomeBackLead")),
      h("div", { class: "actions" }, h("a", { class: "btn", href: `#/${nextRoute()}` }, tr("continue"))))));
    return;
  }
  const error = errorLine("name-error");
  const input = h("input", {
    class: "input", id: "name", name: "name", type: "text", autocomplete: "name", maxlength: "80", required: true,
    "aria-describedby": "name-hint name-error", value: app.ui.fields.name || "",
    oninput: (e) => { app.ui.fields.name = e.target.value; setError(error, input, ""); },
  });
  const submit = h("button", { type: "submit", class: "btn" }, tr("continue"));
  const form = h("form", { novalidate: true, onsubmit: async (event) => {
    event.preventDefault();
    const name = cleanName(input.value);
    if (!name) { setError(error, input, tr("errName")); input.focus(); return; }
    await busy(submit, tr("loading"), async () => {
      try {
        app.state = await app.api.updateMe({ name, language: app.lang });
        app.ui.fields.name = "";
        go(nextRoute());
      } catch (err) {
        if (isConnectionError(err)) { failed(err); return; }
        setError(error, input, apiMessage(err));
        input.focus();
      }
    });
  } },
  h("div", { class: "field" },
    h("label", { for: "name" }, tr("nameLabel")),
    h("p", { class: "hint", id: "name-hint" }, tr("nameHint")),
    input, error),
  h("div", { class: "actions" }, submit));
  show(tr("welcomeTitle"), screen(folio(tr("signinStep", { n: 3 }), tr("signinStepName")), h("div", { class: "column" },
    h("h1", {}, tr("welcomeTitle")),
    h("p", { class: "lead" }, tr("welcomeNameLead")),
    form)));
}

// ---- Journey intro -----------------------------------------------------------------------------------------------

async function introScreen() {
  const unseen = firstUnseen();
  const label = unseen > 0 ? tr("introResume", { n: unseen + 1 }) : tr("introBegin");
  show(tr("introTitle"), h("section", { class: "screen screen--intro" },
    folio(tr("experience"), tr("introFolio")),
    h("h1", {}, tr("introTitle")),
    h("p", { class: "lead" }, tr("introLead")),
    h("ol", { class: "triptych" },
      ["introStep1", "introStep2", "introStep3"].map((key, i) => h("li", {},
        h("span", { class: "num", "aria-hidden": "true" }, numeral(i + 1)), h("span", {}, tr(key))))),
    h("div", { class: "actions" },
      h("a", { class: "btn", href: `#/pause/${Math.max(unseen, 0) + 1}` }, label))));
}

// ---- A pause (scene) ---------------------------------------------------------------------------------------------

async function sceneScreen(rawNumber) {
  const index = Number(rawNumber) - 1;
  const scene = scenes()[index];
  if (!scene) { show(tr("notFoundTitle"), stateScreen("notFound")); return; }
  if (app.state.stage === "passed") { go("certificate", { replace: true }); return; }
  const block = scene[app.lang];
  const memo = app.ui.scenes[scene.key] || (app.ui.scenes[scene.key] = {});
  const interaction = block.interaction;
  const say = (text) => announce(text);

  const keep = h("section", { class: "keep", hidden: true, "aria-labelledby": `keep-${scene.key}` });
  const onDone = () => {
    revealKeep(true);
    app.api.markScene(scene.key).then((state) => { app.state = state; }).catch((err) => {
      if (err instanceof ApiError && err.code === "unauthorized") failed(err);
    });
  };
  const inline = interaction.type === "spot" && block.situation.type !== "links";
  const controller = interaction.type === "spot"
    ? createSpot(interaction, app.lang, memo, { inline, onDone, say })
    : interaction.type === "order"
      ? createOrder(interaction, app.lang, memo, { onDone, say, shuffle: (items) => shuffled(items, scene.key) })
      : createChoose(interaction, app.lang, memo, { onDone, say });

  const device = situationView(block.situation, app.lang, inline ? controller : null);
  const pressureText = h("span", {}, memo.paused ? tr("pressureStopped") : tr("pressure"));
  const pauseButton = h("button", { type: "button", class: "pause-btn", "aria-describedby": "pause-hint",
    "aria-label": tr("pauseButton"), onclick: () => pause() });
  const stage = h("div", { class: `stage${memo.paused ? " is-paused" : ""}` },
    h("div", { class: "pressure-track", "aria-hidden": "true" }, h("div", { class: "pressure-fill" })),
    h("p", { class: "stage-label" }, block.situation.label),
    device,
    h("div", { class: "pause-control" }, pauseButton,
      h("span", { class: "pause-label", "aria-hidden": "true" }, memo.paused ? tr("pausedLabel") : tr("pauseButton")),
      h("span", { class: "pause-hint", id: "pause-hint", hidden: memo.paused }, tr("pauseHint"))),
    h("div", { class: "pressure" }, pressureText));
  const banner = h("p", { class: "paused-banner", hidden: !memo.paused },
    h("span", { class: "mark", "aria-hidden": "true" }), tr("pausedBanner"));
  const taskHeading = h("h2", { id: `task-${scene.key}` }, interaction.prompt);
  const task = h("section", { class: "task", hidden: !memo.paused, "aria-labelledby": `task-${scene.key}` },
    taskHeading, controller.controls);
  // On wide screens, once time stops the situation stays in view beside the task (see .scene-body in app.css).
  const body = h("div", { class: `scene-body${memo.paused ? " is-paused" : ""}` },
    stage, h("div", { class: "scene-work" }, banner, task, keep));

  function revealKeep(fresh) {
    const last = index === scenes().length - 1;
    const allSeen = scenes().every((s, i) => i === index || app.state.scenes_seen.includes(s.key));
    keep.hidden = false;
    fill(keep,
      h("p", { class: "eyebrow" }, tr("keepTitle")),
      h("h2", { id: `keep-${scene.key}` }, block.headline),
      block.body.map((paragraph) => h("p", {}, bidiText(paragraph))),
      h("p", { class: "habit" }, h("span", { class: "mark", "aria-hidden": "true" }), h("span", {}, bidiText(block.action))),
      h("div", { class: "actions" }, h("button", { type: "button", class: "btn btn--next", onclick: async (event) => {
        await busy(event.currentTarget, tr("loading"), async () => {
          try {
            app.state = await app.api.markScene(scene.key);
            go(last || allSeen ? nextRoute() : `pause/${index + 2}`);
          } catch (err) { failed(err); }
        });
      } }, last || allSeen ? tr("toQuestions") : tr("nextPause"))));
    if (fresh) window.setTimeout(() => keep.scrollIntoView({ behavior: REDUCED_MOTION.matches ? "auto" : "smooth", block: "start" }), 250);
  }

  function pause() {
    if (memo.paused) return;
    memo.paused = true;
    stage.classList.add("is-paused");
    pressureText.textContent = tr("pressureStopped");
    stage.querySelector(".pause-label").textContent = tr("pausedLabel");
    stage.querySelector(".pause-hint").hidden = true;
    pauseButton.disabled = true;
    const reveal = () => {
      body.classList.add("is-paused");
      banner.hidden = false;
      task.hidden = false;
      controller.activate();
      taskHeading.setAttribute("tabindex", "-1");
      taskHeading.focus({ preventScroll: true });
      taskHeading.scrollIntoView({ behavior: REDUCED_MOTION.matches ? "auto" : "smooth", block: "start" });
    };
    announce(tr("pausedBanner"));
    if (REDUCED_MOTION.matches) { reveal(); return; }
    const sweep = h("div", { class: "sweep", "aria-hidden": "true" }, h("span", { class: "mark" }), h("p", {}, tr("pausedBanner")));
    document.body.append(sweep);
    const timer = window.setTimeout(reveal, 520);
    app.timers.push(timer);
    sweep.addEventListener("animationend", () => sweep.remove(), { once: true });
  }

  show(block.title, h("section", { class: "screen screen--scene", dataset: { scene: scene.key, situation: block.situation.type } },
    progress(index),
    h("div", { class: "scene-head" },
      h("span", { class: "chapter-num", "aria-hidden": "true" }, numeral(index + 1)),
      h("div", {}, h("h1", {}, wholeWords(block.title)))),
    body));
  if (memo.paused) {
    pauseButton.disabled = true;
    controller.activate();
    if (memo.complete) revealKeep(false);
  }
}

// ---- Questions ---------------------------------------------------------------------------------------------------

async function questionsIntro() {
  if (app.state.stage === "scenes") { go(nextRoute(), { replace: true }); return; }
  if (app.state.stage === "passed") { go("certificate", { replace: true }); return; }
  show(tr("questionsTitle"), screen(folio(tr("experience"), tr("questionsFolio")), h("div", { class: "column" },
    h("h1", {}, tr("questionsTitle")),
    h("p", { class: "lead" }, tr("questionsLead", { pass: app.state.pass_mark })),
    h("div", { class: "actions" }, h("a", { class: "btn", href: "#/question/1" }, tr("questionsBegin"))))));
}

async function questionScreen(rawNumber) {
  if (app.state.stage === "scenes") { go(nextRoute(), { replace: true }); return; }
  if (app.state.stage === "passed") { go("certificate", { replace: true }); return; }
  const index = Number(rawNumber) - 1;
  const item = questions()[index];
  if (!item) { show(tr("notFoundTitle"), stateScreen("notFound")); return; }
  const block = item[app.lang];
  const total = questions().length;
  const last = index === total - 1;
  const order = shuffled(Object.keys(block.options), `${item.key}:${app.state.attempts}`);
  const feedback = h("div", { class: "feedback", hidden: true, "aria-live": "polite" });
  const next = h("div", { class: "actions", hidden: true });
  const error = errorLine(`q-error-${item.key}`);
  const ltrOptions = Object.values(item.en.options).every((label) => /^[a-z0-9.-]+\.[a-z]+\//i.test(label));

  const buttons = order.map((key, i) => h("button", {
    type: "button", class: `choice${ltrOptions ? " link-choice" : ""}`, dataset: { option: key },
    onclick: (event) => choose(key, event.currentTarget),
  }, ltrOptions ? null : letter(i), h("span", { class: "text", dir: ltrOptions ? "ltr" : null }, bidiText(block.options[key])),
  h("span", { class: "state" })));

  function reveal(result) {
    app.ui.questions[item.key] = result;
    buttons.forEach((button) => {
      const key = button.dataset.option;
      const chosen = key === result.option;
      const right = key === result.correct_option;
      button.disabled = true;
      button.classList.toggle("is-right", Boolean(right));
      button.classList.toggle("is-wrong", Boolean(chosen && !right));
      button.classList.toggle("is-faded", Boolean(!chosen && !right));
      button.setAttribute("aria-pressed", String(chosen));
      fill(button.querySelector(".state"), right || chosen
        ? [right ? icons.check() : icons.cross(), right ? tr("chooseRight") : tr("chooseWrong")] : null);
    });
    feedback.hidden = false;
    feedback.className = `feedback ${result.correct ? "good" : "bad"}`;
    fill(feedback,
      h("strong", {}, result.correct ? tr("answerCorrect") : tr("answerWrong")),
      result.correct ? null : h("p", {}, trNodes("rightAnswerWas", { answer: block.options[result.correct_option] })),
      h("p", {}, bidiText(result.explain[app.lang])));
    next.hidden = false;
    next.replaceChildren(last
      ? h("button", { type: "button", class: "btn btn--next", onclick: (event) => submit(event.currentTarget) }, tr("seeResult"))
      : h("a", { class: "btn", href: `#/question/${index + 2}` }, tr("nextQuestion")));
  }

  async function choose(key, button) {
    setError(error, null, "");
    try {
      buttons.forEach((b) => { b.disabled = true; });
      button.setAttribute("aria-busy", "true");
      const result = await app.api.answer(item.key, key);
      button.removeAttribute("aria-busy");
      reveal(result);
      announce(`${result.correct ? tr("answerCorrect") : tr("answerWrong")}. ${result.explain[app.lang]}`);
      // A closed (submitted) attempt's answers never carry into the next one.
      const attempt = app.state.attempt && app.state.attempt.open ? app.state.attempt : { answered: {}, open: true };
      attempt.answered = { ...attempt.answered, [item.key]: { option: result.option, correct: result.correct } };
      app.state.attempt = attempt;
      next.querySelector(".btn")?.focus();
    } catch (err) {
      button.removeAttribute("aria-busy");
      buttons.forEach((b) => { b.disabled = false; });
      if (isConnectionError(err)) { failed(err); return; }
      setError(error, null, apiMessage(err));
    }
  }

  async function submit(control) {
    await busy(control, tr("issuing"), async () => {
      try {
        const result = await app.api.submit();
        app.result = result;
        app.state = result.state;
        go("result");
      } catch (err) {
        if (err instanceof ApiError && err.code === "name_required") { app.state.participant.name_needed = true; go("welcome"); return; }
        if (isConnectionError(err)) { failed(err); return; }
        setError(error, null, apiMessage(err));
      }
    });
  }

  show(`${tr("questionLabel", { n: index + 1, total })}`, screen(h("div", { class: "question" },
    h("span", { class: "q-num", "aria-hidden": "true" }, numeral(index + 1)),
    h("p", { class: "meta-line" }, tr("questionLabel", { n: index + 1, total })),
    h("h1", {}, bidiText(block.prompt)),
    h("div", { class: "choices", role: "group", "aria-label": block.prompt }, buttons),
    error, feedback, next)));

  const stored = openAnswers()[item.key];
  if (stored) {
    const cached = app.ui.questions[item.key];
    try {
      reveal(cached && cached.option === stored.option ? cached : await app.api.answer(item.key, stored.option));
    } catch (err) { failed(err); }
  }
}

// ---- Result ------------------------------------------------------------------------------------------------------

// "3 of 5. You need 4." -> the score as the big figure, the verdict on its own line under it (read as one sentence).
function figure(text) {
  const at = text.indexOf(". ");
  if (at < 0) return text;
  return [h("span", { class: "result-score" }, text.slice(0, at + 1)), " ", h("span", { class: "result-verdict" }, text.slice(at + 2))];
}

async function resultScreen() {
  const result = app.result || (app.state.last_result && { ...app.state.last_result, pass_mark: app.state.pass_mark });
  if (!result) { go(nextRoute(), { replace: true }); return; }
  const vars = { correct: result.correct, total: result.total, pass: result.pass_mark || app.state.pass_mark };
  if (result.passed) {
    show(tr("passTitle", vars), screen(folio(tr("experience"), tr("resultFolio")), h("div", { class: "column result-pass" },
      h("h1", { class: "result-figure" }, figure(tr("passTitle", vars))),
      h("p", { class: "lead" }, tr("passLead")),
      h("div", { class: "actions" }, h("a", { class: "btn", href: "#/certificate" }, tr("certTitle"))))));
    return;
  }
  const review = (result.review || []).map((key) => sceneIndex(key)).filter((i) => i >= 0);
  show(tr("failTitle", vars), screen(folio(tr("experience"), tr("resultFolio")), h("div", { class: "column result-fail" },
    h("h1", { class: "result-figure" }, figure(tr("failTitle", vars))),
    h("p", { class: "lead" }, tr("failLead")),
    review.length ? h("h2", { class: "review-title" }, tr("failReview")) : null,
    review.length ? h("ul", { class: "review-list" }, review.map((i) => h("li", {},
      h("a", { href: `#/pause/${i + 1}`, onclick: () => { delete app.ui.scenes[scenes()[i].key]; } }, scenes()[i][app.lang].title)))) : null,
    h("div", { class: "actions" }, h("a", { class: "btn", href: "#/question/1", onclick: () => { app.ui.questions = {}; } }, tr("retry"))))));
}

// ---- Certificate -------------------------------------------------------------------------------------------------

async function saveFile(trigger, makeUrl, filename) {
  await busy(trigger, tr("loading"), async () => {
    try {
      const url = await makeUrl();
      app.blobs.push(url);
      const link = h("a", { href: url, download: filename, hidden: true });
      document.body.append(link);
      link.click();
      link.remove();
    } catch (err) {
      if (isConnectionError(err)) { failed(err); return; }
      announce(tr("errGeneric"));
    }
  });
}

function certificateBody(cert, { pdf, image }) {
  const preview = h("figure", { class: "cert-preview" }, h("span", {}, tr("loading")));
  if (image) {
    image(app.lang).then((url) => {
      app.blobs.push(url);
      preview.replaceChildren(h("img", { src: url, width: "1400", height: "990", alt: tr("certPreviewAlt", { name: cert.holder_name }) }));
    }).catch(() => preview.replaceChildren(h("span", {}, tr("certPreviewMissing"))));
  } else {
    preview.hidden = true;
  }
  const copyButton = h("button", { type: "button", class: "btn btn--ghost", onclick: async () => {
    try { await navigator.clipboard.writeText(cert.verify_url); announce(tr("copied")); copyButton.textContent = tr("copied"); }
    catch { /* the link is visible and selectable */ }
  } }, tr("copyLink"));
  return h("div", { class: "cert-layout" },
    preview,
    h("div", { class: "cert-actions" },
      (app.lang === "ar" ? ["ar", "en"] : ["en", "ar"]).map((lang) => h("button", {
        type: "button", class: `btn btn--download${lang === app.lang ? "" : " btn--ghost"}`, dataset: { lang },
        onclick: (e) => saveFile(e.currentTarget, () => pdf(lang), `certificate-${cert.id}-${lang}.pdf`),
      }, tr(lang === "ar" ? "certDownloadAr" : "certDownloadEn"))),
      h("h2", { class: "small" }, tr("certVerifyTitle")),
      h("p", { class: "muted" }, tr("certVerifyLead")),
      h("div", { class: "copy-row" }, h("code", { translate: "no" }, cert.verify_url), copyButton)));
}

async function certificateScreen() {
  if (app.state.stage !== "passed" || !app.state.certificate) { go(nextRoute(), { replace: true }); return; }
  const cert = app.state.certificate;
  show(tr("certTitle"), h("section", { class: "screen screen--cert" },
    folio(tr("experience"), tr("certFolio")),
    h("h1", {}, tr("certTitle")),
    h("p", { class: "lead" }, trNodes("certLead", { name: cert.holder_name, id: cert.id })),
    certificateBody(cert, { pdf: app.api.certificatePdf, image: app.api.certificateImage }),
    h("p", { class: "habit" }, h("span", { class: "mark", "aria-hidden": "true" }), h("span", {}, tr("certHabit"))),
    h("p", { class: "meta-line" }, tr("certEmailNote"))));
}

// ---- Retrieval from another device -------------------------------------------------------------------------------

async function retrieveScreen() {
  const hours = 24;
  const error = errorLine("retrieve-error");
  const done = h("div", { "aria-live": "polite" });
  const input = h("input", {
    class: "input", id: "retrieve-email", type: "email", inputmode: "email", autocomplete: "email", spellcheck: "false",
    autocapitalize: "off", dir: "ltr", required: true, "aria-describedby": "retrieve-error",
    value: app.ui.fields.retrieve || "", oninput: (e) => { app.ui.fields.retrieve = e.target.value; setError(error, input, ""); },
  });
  const submit = h("button", { type: "submit", class: "btn" }, tr("retrieveSend"));
  const form = h("form", { novalidate: true, onsubmit: async (event) => {
    event.preventDefault();
    const email = input.value.trim().toLowerCase();
    if (!EMAIL_RE.test(email)) { setError(error, input, email ? tr("errEmail") : tr("errEmailEmpty")); input.focus(); return; }
    await busy(submit, tr("sending"), async () => {
      try {
        const data = await app.api.certificateLink(email, app.lang);
        done.replaceChildren(h("div", { class: "notice notice--good" }, icons.check(),
          h("p", {}, tr("retrieveSent", { hours: data.valid_hours || hours }))));
      } catch (err) {
        if (isConnectionError(err)) { failed(err); return; }
        setError(error, input, apiMessage(err));
      }
    });
  } },
  h("div", { class: "field" }, h("label", { for: "retrieve-email" }, tr("emailLabel")), input, error),
  h("div", { class: "actions" }, submit));
  const notice = await emailNotice();
  show(tr("retrieveTitle"), screen(folio(tr("experience"), tr("retrieveFolio")), h("div", { class: "column" },
    h("h1", {}, tr("retrieveTitle")),
    h("p", { class: "lead" }, tr("retrieveLead", { hours })),
    notice, form, done,
    h("p", { class: "aside" }, h("a", { href: "#/start" }, tr("retrieveOr"))))));
}

async function downloadScreen(token = "") {
  show(tr("downloadLoading"), screen(h("div", { class: "column" }, h("h1", {}, tr("downloadLoading")))), { focus: false });
  let cert;
  try {
    cert = (await app.api.certificateByLink(token)).certificate;
  } catch (err) {
    if (err instanceof ApiError && ["link_expired", "link_invalid", "certificate_withdrawn"].includes(err.code)) {
      const [title, lead] = {
        link_expired: ["linkExpiredTitle", "linkExpiredLead"],
        link_invalid: ["linkInvalidTitle", "linkInvalidLead"],
        certificate_withdrawn: ["linkWithdrawnTitle", "linkWithdrawnLead"],
      }[err.code];
      show(tr(title), screen(h("div", { class: "state-screen warn" },
        h("span", { class: "mark", "aria-hidden": "true" }),
        h("h1", {}, tr(title)), h("p", { class: "lead" }, tr(lead)),
        h("div", { class: "actions" },
          h("a", { class: "btn", href: "#/retrieve" }, tr("requestNewLink")),
          h("a", { href: "#/start" }, tr("retrieveOr"))))));
      return;
    }
    throw err;
  }
  history.replaceState(null, "", "#/download"); // keep the token out of the address bar and history
  show(tr("downloadTitle"), h("section", { class: "screen screen--cert" },
    h("h1", {}, tr("downloadTitle")),
    h("p", { class: "lead" }, trNodes("certLead", { name: cert.holder_name, id: cert.id })),
    certificateBody(cert, { pdf: (lang) => app.api.certificateByLinkPdf(token, lang), image: null })));
}

// ---- Start -------------------------------------------------------------------------------------------------------

function boot() {
  applyLanguage();
  drawFooter();
  window.addEventListener("hashchange", route);
  route();
}

boot();
