// The employee journey on one page: welcome → name → emailed code → scenes → questions → celebration and
// certificate. Hash routes (#/scene/2) work on GitHub Pages without server rewrites.
//
// The API (PostgreSQL) is the source of truth for progress, answers and certificates. The browser keeps only the
// language preference (localStorage) and, for this tab only, the sign-in in progress and the short-lived session
// token (sessionStorage).

import { ApiError, createApi } from "./api.js";
import { renderSituation } from "./artefacts.js";
import { CONFIG } from "./config.js";
import { CONTENT } from "./content.js";
import { announce, bidiText, busy, focusHeading, h, icons, s } from "./dom.js";
import { applyLanguage, formatDate, initialLanguage, rememberLanguage, renderFrame, setTitle, wireSkipLink } from "./frame.js";
import { minutesText, plural, t } from "./strings.js";

const SIGNIN_KEY = "ea.signin";
const SEED_KEY = "ea.seed";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const NAME_PUNCTUATION = new Set([" ", "-", "'", ".", "’"]);
const DEMO = CONFIG.mode === "demo";

const app = {
  lang: "ar",
  api: null,
  remote: null,          // public configuration from the API (open or closed, report contacts)
  state: null,           // the journey state from the API; null when signed out
  signin: readSignin(),  // name and email being confirmed, and the code timings (this tab only)
  notice: null,          // a one-off message for the next screen ("expired")
  ui: freshUi(),         // what the person has typed or chosen on screen; survives a language switch
  keepUi: false,
  keepFocus: false,
  rendered: false,
  timers: [],
  blobs: [],
  onOnline: null,
  lastResync: 0,
};

function freshUi() {
  return { fields: {}, scenes: {}, choices: {}, notice: null };
}

function readSignin() {
  try { return JSON.parse(sessionStorage.getItem(SIGNIN_KEY)) || {}; } catch { return {}; }
}

function saveSignin() {
  try { sessionStorage.setItem(SIGNIN_KEY, JSON.stringify(app.signin)); } catch { /* memory only */ }
}

// ---- Content helpers ----------------------------------------------------------------------------------------

const sceneKeys = () => CONTENT.scenes.map((scene) => scene.key);

function contact(lang = app.lang) {
  const source = (app.remote && app.remote.report_contact) || CONFIG.report_contact || {};
  return source[lang] || "";
}

const fillC = (text) => String(text ?? "").replaceAll("{report_contact}", contact());

// Interface text with each {value} isolated in <bdi>, so a Latin name or address reads correctly in Arabic.
function tNodes(key, vars) {
  const text = t(app.lang, key);
  const nodes = [];
  let last = 0;
  for (const match of text.matchAll(/\{(\w+)\}/g)) {
    if (match.index > last) nodes.push(text.slice(last, match.index));
    nodes.push(match[1] in vars ? h("bdi", {}, String(vars[match[1]])) : match[0]);
    last = match.index + match[0].length;
  }
  if (last < text.length) nodes.push(text.slice(last));
  return nodes;
}

// Mirrors the server's rule (apps/awareness/validators.py); the server still has the final word.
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

// The same order for a question throughout an attempt (and after a reload), a new order on the next attempt.
function shuffled(items, salt) {
  let seed = null;
  try { seed = sessionStorage.getItem(SEED_KEY); } catch { seed = null; }
  if (!seed) {
    seed = Math.random().toString(36).slice(2);
    try { sessionStorage.setItem(SEED_KEY, seed); } catch { /* memory only */ }
  }
  let hash = 2166136261;
  for (const ch of `${seed}:${salt}`) {
    hash ^= ch.codePointAt(0);
    hash = Math.imul(hash, 16777619);
  }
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

// ---- Journey state ------------------------------------------------------------------------------------------

function firstUnseen(state = app.state) {
  const index = sceneKeys().findIndex((key) => !state.scenes_seen.includes(key));
  return index === -1 ? CONTENT.scenes.length : index;
}

function openAttempt(state = app.state) {
  return state && state.attempt && state.attempt.open ? state.attempt : null;
}

function firstUnanswered(state = app.state) {
  const answered = (openAttempt(state) || {}).answered || {};
  const index = CONTENT.questions.findIndex((question) => !(question.key in answered));
  return index === -1 ? CONTENT.questions.length : index;
}

// Where a signed-in person should be.
function nextRoute(state = app.state) {
  if (!state) return "";
  if (state.stage === "passed") return "done";
  if (state.stage === "scenes") return `scene/${firstUnseen(state) + 1}`;
  if (openAttempt(state)) return `question/${Math.min(firstUnanswered(state) + 1, CONTENT.questions.length)}`;
  if (state.last_result && !state.last_result.passed) return "result";
  return "question/1";
}

function rememberName(name) {
  if (name && app.signin.name !== name) {
    app.signin.name = name;
    saveSignin();
  }
}

function expireSession() {
  app.api.forget();
  app.state = null;
  app.notice = "expired";
}

async function ensureLoaded() {
  if (!app.remote) app.remote = await app.api.config();
  if (!app.state && app.api.hasSession()) {
    try {
      app.state = await app.api.me();
    } catch (error) {
      if (error.code !== "unauthorized") throw error;
      expireSession();
    }
  }
  if (app.state) rememberName(app.state.participant.name);
}

// ---- Router -------------------------------------------------------------------------------------------------

const SCREENS = {
  "": welcome,
  name: nameScreen,
  email: emailScreen,
  code: codeScreen,
  scene: sceneScreen,
  question: questionScreen,
  result: resultScreen,
  done: doneScreen,
};

let routing = 0;

function currentRoute() {
  const hash = window.location.hash;
  if (!hash.startsWith("#/")) return { name: "", params: [] };
  const [name = "", ...params] = hash.slice(2).split("/").filter(Boolean);
  return { name, params };
}

function go(path, { replace = false } = {}) {
  const target = `#/${path}`;
  if (replace || window.location.hash === target) {
    history.replaceState(null, "", target);
    route();
  } else {
    window.location.hash = target;
  }
}

// Draw the current screen again (language switch, retry) without forgetting what was typed or chosen.
function rerender({ keepFocus = false } = {}) {
  app.keepUi = true;
  app.keepFocus = keepFocus;
  route();
}

function clearScreenResources() {
  app.timers.splice(0).forEach((id) => window.clearInterval(id));
  app.blobs.splice(0).forEach((url) => URL.revokeObjectURL(url));
  if (app.onOnline) {
    window.removeEventListener("online", app.onOnline);
    app.onOnline = null;
  }
}

async function route() {
  const ticket = ++routing;
  clearScreenResources();
  if (!app.keepUi) app.ui = freshUi();
  app.keepUi = false;
  const { name, params } = currentRoute();
  const screen = SCREENS[name];
  if (!screen) {
    go("", { replace: true });
    return;
  }
  try {
    await ensureLoaded();
    if (ticket !== routing) return; // a newer navigation started meanwhile
    await screen(ticket, ...params);
  } catch (error) {
    if (ticket === routing) failed(error);
  }
}

function show(label, node) {
  const main = document.getElementById("main");
  main.replaceChildren(node);
  setTitle(app.lang, label);
  if (app.keepFocus) {
    const toggle = document.querySelector(".lang-switch");
    if (toggle) toggle.focus();
  } else if (app.rendered) {
    window.scrollTo(0, 0);
    focusHeading(main);
  }
  app.keepFocus = false;
  app.rendered = true;
}

function signedOut() {
  go(app.notice === "expired" ? "email" : "", { replace: true });
}

// ---- Errors -------------------------------------------------------------------------------------------------

const RESYNC_CODES = ["already_completed", "scenes_incomplete", "no_open_attempt", "assessment_incomplete", "no_certificate"];

function failed(error) {
  const code = error instanceof ApiError ? error.code : "unavailable";
  if (!(error instanceof ApiError)) console.error(error); // eslint-disable-line no-console
  if (code === "unauthorized") {
    expireSession();
    go("email", { replace: true });
  } else if (code === "experience_closed") {
    if (app.remote && app.remote.experience) app.remote.experience.open = false;
    statusScreen("closed");
  } else if (RESYNC_CODES.includes(code)) {
    resync();
  } else {
    statusScreen(code === "offline" ? "offline" : "unavailable");
  }
}

// The server disagrees with what this tab believed: fetch the real state and go where it says.
async function resync() {
  if (Date.now() - app.lastResync < 3000) {
    statusScreen("unavailable");
    return;
  }
  app.lastResync = Date.now();
  try {
    app.state = await app.api.me();
    go(nextRoute(), { replace: true });
  } catch (error) {
    if (error.code === "unauthorized") {
      expireSession();
      go("email", { replace: true });
    } else {
      statusScreen(error.code === "offline" ? "offline" : "unavailable");
    }
  }
}

// Inline messages for form submissions; anything else goes to failed().
function formFailed(error, ui) {
  const code = error instanceof ApiError ? error.code : "unavailable";
  if (code === "rate_limited") {
    ui.notice(t(app.lang, "rateLimited", { minutes: minutesText(app.lang, error.retryAfter || 60) }));
  } else if (code === "offline" || code === "unavailable") {
    ui.notice(t(app.lang, "notReachable"));
  } else {
    throw error;
  }
}

async function act(control, work) {
  try {
    await busy(control, t(app.lang, "busy"), work);
  } catch (error) {
    failed(error);
  }
}

const STATUS = {
  unavailable: { icon: icons.alert, heading: "unavailableHeading", text: "unavailableText", retry: true },
  offline: { icon: icons.alert, heading: "offlineHeading", text: "offlineText", retry: true },
  closed: { icon: icons.pause, heading: "closedHeading", text: "closedText", retry: false },
};

function statusScreen(kind) {
  const L = app.lang;
  const spec = STATUS[kind];
  const retry = () => rerender();
  if (kind === "offline") {
    app.onOnline = retry;
    window.addEventListener("online", retry, { once: true });
  }
  const action = spec.retry
    ? h("button", { type: "button", class: "button", onclick: retry }, t(L, "retry"))
    : h("a", { class: "button button--secondary", href: "#/" }, t(L, "back"));
  show(t(L, spec.heading), h("section", { class: "page screen status" },
    h("div", { class: "status__mark" }, spec.icon()),
    h("h1", {}, t(L, spec.heading)),
    h("p", { class: "lead" }, t(L, spec.text)),
    h("div", { class: "actions" }, action)));
}

// ---- Building blocks ----------------------------------------------------------------------------------------

const page = (...children) => h("section", { class: "page screen" }, ...children);

const backLink = (path) => h("a", { class: "back", href: `#/${path}` }, icons.back(), t(app.lang, "back"));

const primaryButton = (label, onclick) => h("button", { type: "button", class: "button", onclick }, label);

const linkButton = (label, onclick) => h("button", { type: "button", class: "link-button", onclick }, label);

function progress(total, current, label) {
  return h("div", { class: "progress" },
    h("div", { class: "progress__line", "aria-hidden": "true" },
      ...Array.from({ length: total }, (_, i) => {
        const state = i < current - 1 ? " is-done" : i === current - 1 ? " is-current" : "";
        return h("span", { class: `progress__seg${state}` });
      })),
    h("p", { class: "progress__label" }, label));
}

// A one-question form: the question is the label (inside the h1), with its hint, error and an optional notice.
function textForm({ id, heading, hint, input, after = null, submitLabel, onSubmit }) {
  const L = app.lang;
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;
  const { value: initial = "", ...attrs } = input;
  const noticeSlot = h("div", {});
  const error = h("p", { class: "field__error", id: errorId, hidden: true });
  const field = h("input", { class: "input", id, name: id, "aria-describedby": hintId, ...attrs });
  field.value = app.ui.fields[id] ?? initial;
  field.addEventListener("input", () => { app.ui.fields[id] = field.value; });
  const wrapper = h("div", { class: "field" }, error, field);
  const submit = h("button", { type: "submit", class: "button" }, submitLabel);

  const ui = {
    field,
    submit,
    error(message) {
      error.replaceChildren(icons.alert(),
        h("span", {}, h("span", { class: "visually-hidden" }, `${t(L, "errorPrefix")} `), ...bidiText(message)));
      error.hidden = false;
      wrapper.classList.add("field--error");
      field.setAttribute("aria-invalid", "true");
      field.setAttribute("aria-describedby", `${hintId} ${errorId}`);
      field.focus();
    },
    notice(message, tone = "error") {
      noticeSlot.replaceChildren(h("p", { class: `notice notice--${tone}`, role: tone === "error" ? "alert" : "status" },
        ...bidiText(message)));
    },
    clear() {
      error.hidden = true;
      error.replaceChildren();
      wrapper.classList.remove("field--error");
      field.removeAttribute("aria-invalid");
      field.setAttribute("aria-describedby", hintId);
      noticeSlot.replaceChildren();
    },
  };

  const form = h("form", { novalidate: true },
    noticeSlot,
    h("h1", {}, h("label", { for: id }, heading)),
    h("p", { class: "field__hint", id: hintId }, ...[hint].flat()),
    wrapper,
    after,
    h("div", { class: "actions" }, submit));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    ui.clear();
    act(submit, () => onSubmit(field.value, ui));
  });
  return { form, ui };
}

// ---- Screens: welcome and sign-in ---------------------------------------------------------------------------

async function welcome() {
  const L = app.lang;
  const state = app.state;
  const open = !(app.remote && app.remote.experience && app.remote.experience.open === false);
  const passed = Boolean(state && state.stage === "passed");
  const title = CONTENT.title[L];

  let primary = null;
  if (state) primary = primaryButton(t(L, passed ? "viewCertificate" : "resume"), () => go(nextRoute()));
  else if (open) primary = primaryButton(t(L, "start"), () => go("name"));

  const signedIn = state ? h("div", { class: "signed-in" },
    h("p", {}, ...tNodes("signedInAs", { name: state.participant.name })),
    h("p", { class: "signed-in__links" },
      passed ? null : linkButton(t(L, "changeName"), () => go("name")),
      linkButton(t(L, "notYou"), (event) => act(event.currentTarget, signOut)))) : null;

  show(title, h("section", { class: "page welcome screen" },
    h("h1", { class: "display" }, title),
    h("p", { class: "lead" }, t(L, "welcomeLead")),
    h("ul", { class: "facts" },
      h("li", {}, t(L, "factMinutes")),
      h("li", {}, t(L, "factScenes", { n: CONTENT.scenes.length })),
      h("li", {}, t(L, "factQuestions", { n: CONTENT.questions.length })),
      h("li", {}, t(L, "factCertificate"))),
    !open && !passed ? h("p", { class: "notice" }, t(L, "closed")) : null,
    primary ? h("div", { class: "actions" }, primary) : null,
    signedIn));
}

async function nameScreen() {
  const L = app.lang;
  const editing = Boolean(app.state);
  if (editing && app.state.stage === "passed") return go("done", { replace: true });

  const { form } = textForm({
    id: "name",
    heading: t(L, "nameHeading"),
    hint: t(L, "nameHint"),
    input: {
      type: "text", autocomplete: "name", autocapitalize: "words", spellcheck: "false", maxlength: "80", dir: "auto",
      value: editing ? app.state.participant.name : app.signin.name || "",
    },
    after: h("p", { class: "small muted field__note" }, t(L, "nameNote")),
    submitLabel: t(L, editing ? "saveName" : "continue"),
    async onSubmit(value, ui) {
      if (!value.trim()) return ui.error(t(L, "nameEmpty"));
      const name = cleanName(value);
      if (!name) return ui.error(t(L, "nameInvalid"));
      if (!editing) {
        rememberName(name);
        return go("email");
      }
      try {
        app.state = await app.api.updateMe({ name });
      } catch (error) {
        if (error.code === "invalid_name") return ui.error(t(L, "nameInvalid"));
        if (error.code === "name_locked") return ui.error(t(L, "nameLocked", { report_contact: contact() }));
        return formFailed(error, ui);
      }
      rememberName(name);
      announce(t(L, "nameSaved"));
      return go("");
    },
  });
  show(t(L, "nameHeading"), page(backLink(""), form));
}

async function sendCode(email, ui) {
  const L = app.lang;
  try {
    const result = await app.api.requestCode(email, app.signin.name, L);
    const now = Date.now();
    Object.assign(app.signin, {
      email,
      sentAt: now,
      expiresAt: now + (result.expires_in || 300) * 1000,
      resendAt: now + (result.resend_after || 60) * 1000,
      demoCode: result.demo_code || null,
    });
    saveSignin();
    return true;
  } catch (error) {
    if (error.code === "invalid_email") ui.error(t(L, "emailInvalid"));
    else if (error.code === "invalid_name") go("name");
    else formFailed(error, ui);
    return false;
  }
}

async function emailScreen() {
  const L = app.lang;
  if (app.state) return go(nextRoute(), { replace: true });
  if (!app.signin.name) return go("name", { replace: true });
  if (app.notice) {
    app.ui.notice = app.notice;
    app.notice = null;
  }

  const { form, ui } = textForm({
    id: "email",
    heading: t(L, "emailHeading"),
    hint: t(L, "emailHint"),
    input: {
      type: "email", autocomplete: "email", inputmode: "email", autocapitalize: "none", spellcheck: "false",
      dir: "ltr", maxlength: "254", value: app.signin.email || "",
    },
    submitLabel: t(L, "sendCode"),
    async onSubmit(value, ui) {
      const email = value.trim().toLowerCase();
      if (!EMAIL_RE.test(email)) return ui.error(t(L, "emailInvalid"));
      const s = app.signin;
      const now = Date.now();
      // A code for this address is still on its way: don't ask for another one.
      if (s.email === email && s.sentAt && now < s.resendAt && now < s.expiresAt) return go("code");
      if (await sendCode(email, ui)) go("code");
      return undefined;
    },
  });
  if (app.ui.notice === "expired") ui.notice(t(L, "expiredSession"), "info");
  show(t(L, "emailHeading"), page(backLink("name"), form));
}

async function codeScreen() {
  const L = app.lang;
  if (app.state) return go(nextRoute(), { replace: true });
  const signin = app.signin;
  if (!signin.name) return go("name", { replace: true });
  if (!signin.email || !signin.sentAt) return go("email", { replace: true });

  const demoNote = h("div", { class: "field__note" });
  const drawDemo = () => demoNote.replaceChildren(...(signin.demoCode
    ? [h("p", { class: "notice notice--demo" }, ...tNodes("codeDemo", { code: signin.demoCode }))] : []));

  const { form, ui } = textForm({
    id: "code",
    heading: t(L, "codeHeading"),
    hint: tNodes("codeText", { email: signin.email }),
    input: {
      type: "text", inputmode: "numeric", autocomplete: "one-time-code", dir: "ltr", spellcheck: "false",
      class: "input input--code", value: "",
    },
    after: demoNote,
    submitLabel: t(L, "confirm"),
    async onSubmit(value, ui) {
      const code = digitsOnly(value);
      if (code.length !== 6) return ui.error(t(L, "codeIncomplete"));
      if (Date.now() > signin.expiresAt) return ui.error(t(L, "codeExpired"));
      let state;
      try {
        state = await app.api.verifyCode(signin.email, code);
      } catch (error) {
        if (error.code === "invalid_code") {
          const tries = plural(L, "triesLeft", Number(error.data.attempts_left ?? 0));
          return ui.error(t(L, "codeWrong", { tries }));
        }
        if (error.code === "too_many_attempts") return ui.error(t(L, "codeLocked"));
        if (error.code === "invalid_email") return go("email");
        return formFailed(error, ui);
      }
      app.state = state;
      Object.assign(app.signin, { sentAt: null, expiresAt: null, resendAt: null, demoCode: null });
      saveSignin();
      rememberName(state.participant.name);
      // Replace the code screen in the history, so Back doesn't return to a used code.
      return go(nextRoute(), { replace: true });
    },
  });

  ui.field.addEventListener("input", () => {
    const clean = digitsOnly(ui.field.value).slice(0, 6);
    if (clean !== ui.field.value) ui.field.value = clean;
    app.ui.fields.code = clean;
  });

  const resend = h("button", { type: "button", class: "link-button", hidden: true }, t(L, "resend"));
  const wait = h("span", { class: "small muted" });
  const clock = (seconds) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  let expiredShown = false;
  const tick = () => {
    const now = Date.now();
    const left = Math.ceil((signin.resendAt - now) / 1000);
    resend.hidden = left > 0;
    wait.hidden = left <= 0;
    if (left > 0) wait.replaceChildren(...tNodes("resendIn", { time: clock(left) }));
    if (!expiredShown && now > signin.expiresAt) {
      expiredShown = true;
      ui.notice(t(L, "codeExpired"), "info");
    }
  };
  resend.addEventListener("click", () => act(resend, async () => {
    if (!(await sendCode(signin.email, ui))) return;
    ui.field.value = "";
    app.ui.fields.code = "";
    expiredShown = false;
    ui.clear();
    ui.notice(t(L, "resent"), "info");
    drawDemo();
    tick();
    ui.field.focus();
  }));

  drawDemo();
  tick();
  app.timers.push(window.setInterval(tick, 1000));

  show(t(L, "codeHeading"), page(
    backLink("email"),
    form,
    h("div", { class: "code-help" },
      h("p", {}, resend, wait),
      h("p", {}, linkButton(t(L, "otherEmail"), () => go("email"))),
      h("p", { class: "small muted" }, ...bidiText(t(L, "codeHelp", { report_contact: contact() }))))));
  return undefined;
}

// ---- Screens: scenes ----------------------------------------------------------------------------------------

async function sceneScreen(ticket, rawNumber, mode) {
  const L = app.lang;
  if (!app.state) return signedOut();
  const scenes = CONTENT.scenes;
  const n = Number.parseInt(rawNumber, 10);
  const review = mode === "review";
  const passed = app.state.stage === "passed";
  if (!(n >= 1 && n <= scenes.length)) return go(nextRoute(), { replace: true });
  const reachable = Math.min(firstUnseen() + 1, scenes.length);
  if (n > reachable) return go(`scene/${reachable}`, { replace: true });

  const scene = scenes[n - 1];
  const block = scene[L];
  const last = n === scenes.length;
  let label = t(L, "continue");
  let next = `scene/${n + 1}`;
  if (review) {
    label = t(L, "backToResult");
    next = "result";
  } else if (last) {
    label = t(L, passed ? "continue" : "toQuestions");
    next = passed ? "done" : "question/1";
  }

  const proceed = primaryButton(label, () => act(proceed, async () => {
    if (!app.state.scenes_seen.includes(scene.key)) app.state = await app.api.markScene(scene.key);
    go(next);
  }));

  const channel = last && app.remote && app.remote.report_channel
    ? h("p", { class: "action__channel small" }, ...bidiText(t(L, "channelLabel", { channel: app.remote.report_channel })))
    : null;
  const memory = app.ui.scenes[scene.key] || (app.ui.scenes[scene.key] = { found: [], choice: null });
  const caption = t(L, "sceneCaption", { n, total: scenes.length });

  show(`${caption}: ${block.title}`, h("article", { class: "page page--wide screen" },
    review ? null : backLink(n > 1 ? `scene/${n - 1}` : ""),
    progress(scenes.length, n, caption),
    h("div", { class: "scene" },
      h("div", { class: "scene__text" },
        h("p", { class: "eyebrow" }, block.title),
        h("h1", {}, ...bidiText(fillC(block.headline))),
        h("div", { class: "prose" }, ...block.body.map((paragraph) => h("p", {}, ...bidiText(fillC(paragraph)))))),
      h("div", { class: "scene__situation" }, renderSituation(block, L, fillC, memory)),
      h("div", { class: "scene__close" },
        h("div", { class: "action" },
          h("p", { class: "action__label" }, t(L, "actionLabel")),
          h("p", { class: "action__text" }, ...bidiText(fillC(block.action))),
          channel),
        h("div", { class: "actions" }, proceed)))));
  return undefined;
}

// ---- Screens: questions and result --------------------------------------------------------------------------

async function questionScreen(ticket, rawNumber) {
  const L = app.lang;
  if (!app.state) return signedOut();
  const state = app.state;
  if (state.stage === "passed") return go("done", { replace: true });
  if (state.stage !== "assessment") return go(nextRoute(), { replace: true });
  if (app.remote && app.remote.experience && app.remote.experience.open === false) return statusScreen("closed");

  const questions = CONTENT.questions;
  const n = Number.parseInt(rawNumber, 10);
  if (!(n >= 1 && n <= questions.length)) return go(nextRoute(), { replace: true });
  const reachable = Math.min(firstUnanswered() + 1, questions.length);
  if (n > reachable) return go(`question/${reachable}`, { replace: true });

  const question = questions[n - 1];
  const block = question[L];
  const attempt = openAttempt();
  const attemptNumber = attempt ? attempt.number : state.attempts + 1;
  const stored = attempt && attempt.answered[question.key];
  // Already answered in this attempt (e.g. after a reload): the server repeats the locked result.
  const replay = stored ? await app.api.answer(question.key, stored.option) : null;
  if (ticket !== routing) return undefined;

  const last = n === questions.length;
  const group = `q-${question.key}`;
  const rows = shuffled(Object.keys(block.options), `${question.key}:${attemptNumber}`).map((key) => {
    const input = h("input", { type: "radio", name: group, value: key });
    const verdict = h("span", { class: "choice__verdict", hidden: true });
    const row = { key, input, verdict };
    row.label = h("label", { class: "choice" }, input,
      h("span", { class: "choice__text" }, ...bidiText(fillC(block.options[key])), verdict));
    input.addEventListener("change", () => {
      app.ui.choices[question.key] = key;
      hideError();
    });
    return row;
  });

  const errorId = `${group}-error`;
  const error = h("p", { class: "field__error", id: errorId, hidden: true });
  const feedback = h("div", { class: "feedback", hidden: true });
  const check = h("button", { type: "submit", class: "button" }, t(L, "check"));
  const next = h("button", { type: "button", class: "button", hidden: true }, t(L, last ? "seeResult" : "nextQuestion"));
  const fieldset = h("fieldset", {},
    h("legend", {}, h("h1", {}, ...bidiText(fillC(block.prompt)))),
    error,
    h("div", { class: "choices" }, ...rows.map((row) => row.label)));
  const form = h("form", { class: "question", novalidate: true }, fieldset, feedback, h("div", { class: "actions" }, check, next));

  function hideError() {
    error.hidden = true;
    fieldset.removeAttribute("aria-describedby");
  }

  function reveal(result, fresh) {
    for (const row of rows) {
      row.input.disabled = true;
      row.input.checked = row.key === result.option;
      const right = row.key === result.correct_option;
      if (right || row.key === result.option) {
        row.label.classList.add(right ? "choice--right" : "choice--wrong");
        row.verdict.hidden = false;
        row.verdict.textContent = t(L, right ? "verdictSafest" : "verdictYours");
      }
    }
    const title = t(L, result.correct ? "correct" : "incorrect");
    const explain = fillC((result.explain || {})[L] || "");
    const safest = result.correct ? "" : t(L, "safest", { option: fillC(block.options[result.correct_option]) });
    feedback.hidden = false;
    feedback.className = `feedback feedback--${result.correct ? "correct" : "incorrect"}`;
    feedback.replaceChildren(
      h("p", { class: "feedback__title" }, result.correct ? icons.check() : icons.cross(), title),
      explain ? h("p", {}, ...bidiText(explain)) : null,
      safest ? h("p", { class: "feedback__safest" }, ...bidiText(safest)) : null);
    check.hidden = true;
    next.hidden = false;
    if (fresh) {
      next.focus();
      announce([title, explain, safest].filter(Boolean).join(" "));
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (check.hidden) return;
    const chosen = rows.find((row) => row.input.checked);
    if (!chosen) {
      error.replaceChildren(icons.alert(),
        h("span", {}, h("span", { class: "visually-hidden" }, `${t(L, "errorPrefix")} `), t(L, "chooseFirst")));
      error.hidden = false;
      fieldset.setAttribute("aria-describedby", errorId);
      rows[0].input.focus();
      announce(t(L, "chooseFirst"));
      return;
    }
    act(check, async () => {
      const result = await app.api.answer(question.key, chosen.key);
      const current = openAttempt() || { number: attemptNumber, answered: {}, total: questions.length };
      app.state.attempt = {
        ...current,
        answered: { ...current.answered, [result.question]: { option: result.option, correct: result.correct } },
        open: true,
      };
      app.state.last_result = null;
      reveal(result, true);
    });
  });

  next.addEventListener("click", () => {
    if (!last) {
      go(`question/${n + 1}`);
      return;
    }
    act(next, async () => {
      const result = await app.api.submit();
      app.state = result.state;
      go(app.state.stage === "passed" ? "done" : "result");
    });
  });

  if (replay) {
    reveal(replay, false);
  } else {
    const remembered = rows.find((row) => row.key === app.ui.choices[question.key]);
    if (remembered) remembered.input.checked = true;
  }

  const caption = t(L, "questionCaption", { n, total: questions.length });
  show(caption, page(
    backLink(n > 1 ? `question/${n - 1}` : `scene/${CONTENT.scenes.length}`),
    progress(questions.length, n, caption),
    form));
  return undefined;
}

async function resultScreen() {
  const L = app.lang;
  if (!app.state) return signedOut();
  const state = app.state;
  if (state.stage === "passed") return go("done", { replace: true });
  const result = state.last_result;
  if (!result || openAttempt()) return go(nextRoute(), { replace: true });

  const review = result.review.map((key) => {
    const index = sceneKeys().indexOf(key);
    if (index === -1) return null;
    return h("li", {}, h("a", { href: `#/scene/${index + 1}/review` },
      h("span", { class: "review__title" }, t(L, "review", { title: CONTENT.scenes[index][L].title })),
      icons.forward()));
  }).filter(Boolean);

  const heading = t(L, "resultHeading", { correct: result.correct, total: result.total });
  show(heading, page(
    h("p", { class: "eyebrow" }, CONTENT.title[L]),
    h("h1", {}, heading),
    h("p", { class: "lead" }, t(L, "resultText", { pass: state.pass_mark })),
    review.length ? h("ul", { class: "review" }, ...review) : null,
    h("div", { class: "actions" }, primaryButton(t(L, "tryAgain"), () => go("question/1")))));
  return undefined;
}

// ---- Screen: celebration and certificate --------------------------------------------------------------------

async function doneScreen() {
  const L = app.lang;
  if (!app.state) return signedOut();
  const state = app.state;
  if (state.stage !== "passed") return go(nextRoute(), { replace: true });
  const cert = state.certificate;
  if (!cert) return statusScreen("unavailable");
  const other = L === "ar" ? "en" : "ar";
  const name = cert.holder_name || state.participant.name;

  const celebration = h("div", { class: "celebration screen" },
    h("div", { class: "celebration__inner" },
      s("svg", { class: "celebration__ring", viewBox: "0 0 96 96", "aria-hidden": "true", focusable: "false" },
        s("circle", { cx: "48", cy: "48", r: "44" }),
        s("path", { d: "M32 49 l10 10 l22 -22" })),
      h("h1", {}, ...tNodes("wellDone", { name })),
      h("p", {}, t(L, "completed", { title: CONTENT.title[L] })),
      h("div", { class: "gold-rule", "aria-hidden": "true" })));

  const frame = h("div", { class: "certificate__frame" },
    h("p", { class: "certificate__placeholder" }, t(L, "certificateLoading")));
  const message = h("div", { class: "certificate__message" });
  const download = h("button", { type: "button", class: "button" }, t(L, "download"));
  const downloadOther = h("button", { type: "button", class: "link-button" }, t(L, "downloadOther"));
  const signOutButton = h("button", { type: "button", class: "link-button" }, t(L, "signOut"));
  download.addEventListener("click", () => savePdf(download, L, cert, message));
  downloadOther.addEventListener("click", () => savePdf(downloadOther, other, cert, message));
  signOutButton.addEventListener("click", () => act(signOutButton, signOut));

  show(t(L, "wellDone", { name }), h("div", {},
    celebration,
    h("section", { class: "page certificate", "aria-labelledby": "certificate-heading" },
      h("h2", { id: "certificate-heading" }, t(L, "certificateHeading")),
      DEMO ? h("p", { class: "notice notice--demo certificate__sample" }, t(L, "sampleNote")) : null,
      frame,
      h("dl", { class: "meta" },
        h("dt", {}, t(L, "certificateId")), h("dd", {}, h("bdi", { dir: "ltr", class: "mono" }, cert.id)),
        h("dt", {}, t(L, "completedOn")), h("dd", {}, formatDate(L, cert.completed_on)),
        h("dt", {}, t(L, "verifyAt")), h("dd", {}, h("a", { href: cert.verify_url }, t(L, "verifyLink")))),
      message,
      h("div", { class: "actions" }, download, downloadOther, signOutButton))));
  loadPreview(frame, L, name);
  return undefined;
}

async function loadPreview(frame, lang, name) {
  const unavailable = () => frame.replaceChildren(
    h("p", { class: "certificate__placeholder" }, t(lang, "certificateUnavailable")));
  try {
    const url = await app.api.certificateImage(lang);
    if (url.startsWith("blob:")) app.blobs.push(url);
    const img = h("img", {
      src: url, alt: t(lang, "certificateAlt", { name }), width: "1400", height: "990", decoding: "async",
    });
    img.addEventListener("load", () => { if (frame.isConnected) frame.replaceChildren(img); }, { once: true });
    img.addEventListener("error", unavailable, { once: true });
  } catch (error) {
    if (error.code === "unauthorized") failed(error);
    else unavailable();
  }
}

async function savePdf(trigger, lang, cert, message) {
  message.replaceChildren();
  try {
    await busy(trigger, t(app.lang, "busy"), async () => {
      const url = await app.api.certificatePdf(lang);
      const link = h("a", { href: url, download: `certificate-${cert.id}-${lang}.pdf`, hidden: true });
      document.body.append(link);
      link.click();
      link.remove();
      if (url.startsWith("blob:")) window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
    });
  } catch (error) {
    if (error.code === "unauthorized") {
      failed(error);
      return;
    }
    message.replaceChildren(h("p", { class: "notice notice--error", role: "alert" }, t(app.lang, "notReachable")));
  }
}

async function signOut() {
  await app.api.logout();
  app.state = null;
  app.signin = {};
  saveSignin();
  go("");
}

// ---- Start --------------------------------------------------------------------------------------------------

function switchLanguage() {
  app.lang = app.lang === "ar" ? "en" : "ar";
  rememberLanguage(app.lang);
  applyLanguage(app.lang);
  drawFrame();
  // Emails and the default certificate language follow the choice; the screen doesn't wait for it.
  if (app.state && app.api.hasSession()) app.api.updateMe({ language: app.lang }).catch(() => {});
  rerender({ keepFocus: true });
}

function drawFrame() {
  renderFrame({
    lang: app.lang,
    demo: DEMO,
    home: "#/",
    footer: [
      h("p", {}, t(app.lang, "footerFictitious")),
      h("a", { href: "verify/" }, t(app.lang, "footerVerify")),
    ],
    onSwitch: switchLanguage,
  });
}

function boot() {
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  app.lang = initialLanguage();
  applyLanguage(app.lang);
  app.api = createApi(CONFIG, CONTENT);
  drawFrame();
  wireSkipLink();
  window.addEventListener("hashchange", () => route());
  route();
}

boot();
