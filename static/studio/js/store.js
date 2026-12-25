// The draft in the browser, and how it reaches the server.
//
// Typing calls edit(): the change is kept in memory and in localStorage at once, then sent after a short pause.
// Structure changes call run(): pending typing is sent first, then the operation. Requests go one at a time, in
// order. "Saved" is only ever shown after the server has answered, with the time the server recorded.

import { config, t } from "./dom.js";

const PAUSE = 800;
const RETRIES = [2000, 5000, 10000, 20000, 30000];

const listeners = {};
export const on = (event, fn) => { (listeners[event] ??= []).push(fn); };
const emit = (event, detail) => (listeners[event] ?? []).forEach((fn) => fn(detail));

export const store = { state: null, status: "loading", savedAt: null, recovered: false };
const dirty = new Map(); // "block:<id>" → { kind, id, revision, data, stamp, blocked, message }
let csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;
let tail = Promise.resolve();
let timer = 0;
let retry = 0;
let stamps = 0;

export class Refusal extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

async function request(url, options = {}, again = false) {
  let response;
  try {
    response = await fetch(url, { credentials: "same-origin", ...options, headers: { Accept: "application/json", "X-CSRFToken": csrf, ...options.headers } });
  } catch {
    throw new Refusal(0, "offline", t("save_offline"));
  }
  const json = (response.headers.get("content-type") ?? "").includes("json") ? await response.json().catch(() => null) : null;
  if (response.ok && json) return json;
  if (response.status === 403 && !json && !again && options.method === "POST") {
    await load(); // the token changed, for example after signing in again in another tab
    return request(url, options, true);
  }
  throw new Refusal(response.status, json?.error ?? "generic", json?.message ?? t("error_generic"));
}

// Every request is made in the language being written: the server answers with the course seen through it.
const languageKey = `studio:language:${config.urls.course}`;
store.language = (() => { try { return localStorage.getItem(languageKey); } catch { return null; } })();
const post = (url, body, options) => request(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ language: store.language, ...body }), ...options });

async function load() {
  const fresh = await request(store.language ? `${config.urls.course}?language=${encodeURIComponent(store.language)}` : config.urls.course);
  csrf = fresh.csrf;
  return fresh.state;
}

// ---- Finding things in the draft ----
export const keyOf = (kind, id) => `${kind}:${id ?? ""}`;
export const lessons = () => store.state.modules.flatMap((m) => m.lessons);

export function find(kind, id, state = store.state) {
  if (kind === "course") return state.course;
  for (const module of state.modules) {
    if (kind === "module" && module.id === id) return module;
    for (const lesson of module.lessons) {
      if (kind === "lesson" && lesson.id === id) return lesson;
      if (kind === "block") {
        const block = lesson.blocks.find((b) => b.id === id);
        if (block) return block;
      }
    }
  }
  return null;
}

export const moduleOf = (lessonId) => store.state.modules.find((m) => m.lessons.some((x) => x.id === lessonId));
const revisionOf = (kind, item) => (kind === "course" ? item.details_revision : item.revision);

function overlay(state) {
  for (const entry of dirty.values()) {
    const item = find(entry.kind, entry.id, state);
    if (!item) continue;
    if (entry.kind === "block") item.data = entry.data;
    else Object.assign(item, entry.data);
  }
  return state;
}

// ---- The copy kept on this device until the server has it ----
const storageKey = `studio:${config.user}:${config.urls.course}`;

function remember() {
  try {
    if (dirty.size) localStorage.setItem(storageKey, JSON.stringify([...dirty.values()].map(({ kind, id, revision, data, language }) => ({ kind, id, revision, data, language }))));
    else localStorage.removeItem(storageKey);
  } catch { /* storage full or disabled: the page still warns before it closes */ }
}

function recover(state) {
  let kept = [];
  try { kept = JSON.parse(localStorage.getItem(storageKey) ?? "[]"); } catch { /* unreadable: nothing to recover */ }
  for (const { kind, id, revision, data, language } of Array.isArray(kept) ? kept : []) {
    const item = find(kind, id, state);
    if ((language ?? state.course.language) !== state.course.editing) continue; // kept for another language: left for when it is open
    if (!item || same(kind, item, data)) continue;
    const behind = revision !== revisionOf(kind, item);
    dirty.set(keyOf(kind, id), { kind, id, revision, data, language, stamp: (stamps += 1), blocked: behind ? "conflict" : null });
    store.recovered = true;
  }
  remember();
}

// Compare by value: key order may differ between the server's JSON and the editor's.
const stable = (v) => JSON.stringify(v, (_k, x) => (x && typeof x === "object" && !Array.isArray(x) ? Object.fromEntries(Object.entries(x).sort(([a], [b]) => (a < b ? -1 : 1))) : x));
function same(kind, item, data) {
  if (kind === "block") return stable(item.data) === stable(data);
  return Object.entries(data).every(([name, value]) => item[name] === value);
}

// ---- Status ----
function setStatus(status) {
  store.status = status;
  emit("status", status);
}

const settle = () => setStatus(dirty.size ? "unsaved" : "saved");
export const pending = () => dirty.size > 0;
export const conflicts = () => [...dirty.values()].filter((e) => e.blocked === "conflict");
export const refusalFor = (kind, id) => { const e = dirty.get(keyOf(kind, id)); return e?.blocked && e.blocked !== "conflict" ? e.message : ""; };

function accept(state) {
  store.savedAt = state.saved_at;
  store.state = overlay(state);
}

// ---- Saving ----
export function edit(kind, id, data) {
  const key = keyOf(kind, id);
  const item = find(kind, id);
  if (!item) return;
  const entry = dirty.get(key) ?? { kind, id, revision: revisionOf(kind, item), blocked: null, language: store.state.course.editing };
  entry.data = structuredClone(data);
  entry.stamp = stamps += 1;
  if (entry.blocked !== "conflict") entry.blocked = null;
  dirty.set(key, entry);
  if (kind === "block") item.data = entry.data;
  else Object.assign(item, entry.data);
  remember();
  if (!["offline", "failed", "signed_out"].includes(store.status)) setStatus("unsaved");
  emit("edited", { kind, id });
  clearTimeout(timer);
  timer = setTimeout(flush, PAUSE);
}

// An edit is saved in the language it was written in, even if the author has switched since.
function body(entry) {
  const language = entry.language ?? store.state.course.editing;
  if (entry.kind === "course") return { op: "course.update", revision: entry.revision, data: entry.data, language };
  if (entry.kind === "block") return { op: "block.update", id: entry.id, revision: entry.revision, data: entry.data, language };
  return { op: `${entry.kind}.update`, id: entry.id, revision: entry.revision, title: entry.data.title, language };
}

async function saveAll() {
  clearTimeout(timer);
  for (;;) {
    const entry = [...dirty.values()].find((e) => !e.blocked);
    if (!entry) return dirty.size === 0;
    const key = keyOf(entry.kind, entry.id);
    const sent = entry.stamp;
    setStatus("saving");
    try {
      const result = await post(config.urls.course, body(entry));
      retry = 0;
      if (entry.stamp === sent) dirty.delete(key);
      else entry.revision = result.revision;
      remember();
      accept(result.state);
      emit("saved");
    } catch (error) {
      if (!(error instanceof Refusal)) throw error;
      if (!(await refused(entry, key, error))) return false;
    }
  }
}

// True when saving can go on with the next change, false when it has to wait.
async function refused(entry, key, error) {
  if (error.status === 401) {
    setStatus("signed_out");
    return false;
  }
  if (error.status === 0 || error.status === 429 || error.status >= 500) {
    setStatus(error.status === 0 ? "offline" : "failed");
    timer = setTimeout(flush, RETRIES[Math.min(retry, RETRIES.length - 1)]);
    retry += 1;
    return false;
  }
  if (error.code === "conflict") {
    const fresh = await load().catch(() => null);
    if (!fresh) { setStatus("failed"); timer = setTimeout(flush, RETRIES[0]); return false; }
    const item = find(entry.kind, entry.id, fresh);
    if (!item || same(entry.kind, item, entry.data)) dirty.delete(key);
    else entry.blocked = "conflict";
    remember();
    accept(fresh);
    emit("conflict");
    emit("saved");
    return true;
  }
  if (error.status === 404) {
    dirty.delete(key);
    remember();
    emit("message", error.message);
    const fresh = await load().catch(() => null);
    if (fresh) { accept(fresh); emit("structure", {}); }
    return true;
  }
  entry.blocked = error.code;
  entry.message = error.message;
  emit("refused", entry);
  return true;
}

function enqueue(work) {
  const result = tail.then(work);
  tail = result.catch(() => {});
  return result;
}

// Send everything that is waiting. Resolves to true when nothing is left unsaved.
export const flush = () => enqueue(async () => {
  const clean = await saveAll();
  if (!["offline", "failed", "signed_out"].includes(store.status)) settle();
  return clean;
});

export const run = (op, payload = {}) => enqueue(async () => {
  await saveAll();
  if (store.status === "signed_out") return null;
  setStatus("saving");
  try {
    const result = await post(config.urls.course, { op, ...payload });
    accept(result.state);
    emit("structure", { ...result, op });
    settle();
    return result;
  } catch (error) {
    if (!(error instanceof Refusal)) throw error;
    if (error.status === 401) setStatus("signed_out");
    else settle();
    emit("message", error.message);
    return null;
  }
});

// The same as run(), for a lesson's designed experience: the state comes back, but only the experience editor redraws
// (an "experience" event), so the lesson around it and the cursor of whoever is typing stay where they are.
export const quietly = (op, payload = {}) => enqueue(async () => {
  await saveAll();
  if (store.status === "signed_out") return null;
  setStatus("saving");
  try {
    const result = await post(config.urls.course, { op, ...payload });
    accept(result.state);
    emit("experience", { ...result, op });
    settle();
    return result;
  } catch (error) {
    if (!(error instanceof Refusal)) throw error;
    if (error.status === 401) setStatus("signed_out");
    else settle();
    emit("message", error.message);
    return null;
  }
});

export const publish = (note) => enqueue(async () => {
  if (!(await saveAll())) { settle(); return null; }
  try {
    const result = await post(config.urls.publish, { revision: store.state.course.revision, note });
    accept(result.state);
    settle();
    emit("structure", {});
    return result.number;
  } catch (error) {
    if (!(error instanceof Refusal)) throw error;
    const fresh = await load().catch(() => null);
    if (fresh) { accept(fresh); emit("structure", {}); }
    settle();
    emit("message", error.message);
    return null;
  }
});

// Deleted parts and older versions. `restore` and `undo` replace the whole draft, so typing is sent first.
export const trash = async () => (await request(config.urls.history)).trash;
export const rewind = (action, number) => enqueue(async () => {
  if (!(await saveAll())) { settle(); return false; }
  try {
    accept((await post(config.urls.history, { action, number })).state);
    settle();
    emit("structure", {});
    return true;
  } catch (error) {
    if (!(error instanceof Refusal)) throw error;
    emit("message", error.message);
    return false;
  }
});

// Switch the language being written. What was typed is saved first, in the language it was typed in.
export const write = (code) => enqueue(async () => {
  if (!(await saveAll())) { settle(); return false; }
  store.language = code;
  try { localStorage.setItem(languageKey, code); } catch { /* the choice lasts for this visit only */ }
  accept(await load());
  settle();
  emit("structure", {});
  return true;
});

// Head counts for an audience the author is describing. Numbers only; the server never sends names here.
export const countAudience = async (rule) => (await post(config.urls.intended, { rule })).intended;

export async function resolve(entry, mine) {
  const key = keyOf(entry.kind, entry.id);
  await enqueue(async () => {
    const fresh = await load();
    const item = find(entry.kind, entry.id, fresh);
    if (mine && item) {
      entry.revision = revisionOf(entry.kind, item);
      entry.blocked = null;
    } else dirty.delete(key);
    remember();
    accept(fresh);
    emit("structure", {});
  }).catch((error) => emit("message", error.message));
  return flush();
}

export async function upload(kind, file) {
  const form = new FormData();
  form.append("kind", kind);
  form.append("file", file);
  const { asset } = await request(config.urls.assets, { method: "POST", body: form });
  store.state.assets[asset.id] = asset;
  return asset;
}

export async function start() {
  const state = await load();
  recover(state);
  accept(state);
  settle();
  if (dirty.size) flush();
}

window.addEventListener("online", () => { retry = 0; flush(); });
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden" && dirty.size) flush(); });
window.addEventListener("beforeunload", (event) => {
  if (!dirty.size) return;
  flush();
  event.preventDefault();
});
