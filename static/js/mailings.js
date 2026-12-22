// Writing a message: every change is saved as a draft, and the number of people, the names and the email itself are the
// server's answer to that draft. Nothing here decides who receives anything.

const letter = document.getElementById("letter");
const draft = document.getElementById("draft");
const send = document.getElementById("send");
const frame = document.getElementById("look");
const saved = document.getElementById("saved");
const $ = (id) => document.getElementById(id);
let language = document.querySelector("[data-language][aria-pressed=true]").dataset.language;
let timer = 0;
let turn = 0;
let saving = null; // the save under way, if any
let kept = null; // what the last save held

const item = (text) => { const li = document.createElement("li"); li.textContent = text; return li; };

function show(state) {
  $("concerns").textContent = state.concerns;
  if ($("count-line").textContent !== state.line) $("count-line").textContent = state.line;
  $("left").replaceChildren(...state.left.map(item));
  $("problems").replaceChildren(...state.problems.map(item));
  $("names").hidden = !state.count;
  $("names").querySelector("ul").replaceChildren(...state.names.map((p) => {
    const li = document.createElement("li");
    const name = document.createElement("bdi");
    const unit = document.createElement("span");
    name.textContent = p.name;
    unit.textContent = p.unit;
    li.append(name, " ", unit);
    return li;
  }));
  $("names").querySelector("p").textContent = state.more;
  $("look-note").textContent = state.look_note;
  send.hidden = !state.ready;
  send.elements.count.value = state.count;
  $("typed").hidden = !state.type_number;
  $("typed").querySelector("label").textContent = state.type_number;
  const button = send.querySelector("button");
  button.dataset.now = state.send_now;
  button.dataset.later = state.send_later;
  drawButton();
}

function drawButton() {
  const later = send.elements.when.value === "later";
  send.elements.at.hidden = !later;
  send.elements.at.required = later;
  send.querySelector("button").textContent = later ? send.querySelector("button").dataset.later : send.querySelector("button").dataset.now;
}

const look = () => { frame.contentWindow.location.replace(letter.dataset.look.replace(/ar\/$/, `${language}/`)); };

async function post(url, extra = {}) {
  const body = new FormData(draft);
  Object.entries(extra).forEach(([k, v]) => body.set(k, v));
  const reply = await fetch(url, { method: "POST", body, credentials: "same-origin", headers: { "X-Requested-With": "fetch" } });
  if (!reply.ok || !reply.headers.get("content-type")?.includes("json")) throw new Error("save");
  return reply.json();
}

const written = () => JSON.stringify([...new FormData(draft)]);

function save() {
  clearTimeout(timer);
  if (written() === kept) return saving ?? Promise.resolve(true);
  const now = run();
  saving = now;
  now.finally(() => { if (saving === now) saving = null; });
  return now;
}

async function run() {
  const mine = ++turn;
  kept = written();
  saved.textContent = letter.dataset.saving;
  try {
    const state = await post(letter.dataset.save);
    if (mine !== turn) return saving ?? true; // a newer save is on its way: its answer is the one that counts
    show(state);
    saved.textContent = letter.dataset.saved;
    look();
    return true;
  } catch {
    if (mine === turn) { saved.textContent = letter.dataset.failed; kept = null; }
    return false;
  }
}

function arrange() {
  const notice = draft.elements.kind.value === "notice";
  draft.querySelectorAll("[data-course]").forEach((el) => { el.hidden = notice; });
  draft.querySelectorAll("[data-subject]").forEach((el) => { el.hidden = !notice; });
  draft.querySelectorAll("[data-units]").forEach((el) => { el.hidden = el.dataset.units !== draft.elements.scope.value; });
  const summary = $("words").querySelector("summary");
  summary.textContent = notice ? summary.dataset.needed : summary.dataset.optional;
  if (notice) $("words").open = true;
}

draft.addEventListener("change", () => { arrange(); save(); });
draft.addEventListener("input", (e) => {
  if (!e.target.matches("textarea, input[type=text]")) return;
  clearTimeout(timer);
  timer = setTimeout(save, 700);
});
draft.addEventListener("submit", (e) => { e.preventDefault(); save(); });
send.addEventListener("change", drawButton);
send.addEventListener("submit", async (e) => {
  // Our own flag: the shared script (academy.js) marks every pressed button as loading before this runs.
  const button = send.querySelector("button");
  if (send.dataset.sending) { e.preventDefault(); return; }
  send.dataset.sending = "1";
  if (!saving && written() === kept) return;
  // Words typed a moment ago are saved first. If that changes who receives it, the new number is shown and nothing is sent.
  e.preventDefault();
  const agreed = send.elements.count.value;
  const ok = await save();
  if (ok && !send.hidden && send.elements.count.value === agreed) { HTMLFormElement.prototype.submit.call(send); return; }
  delete send.dataset.sending;
  button.classList.remove("is-loading");
});
window.addEventListener("pageshow", () => { delete send.dataset.sending; send.querySelector("button").classList.remove("is-loading"); });

const press = (name, value) => document.querySelectorAll(`[data-${name}]`).forEach((b) => b.setAttribute("aria-pressed", String(b.dataset[name] === value)));
document.querySelectorAll("[data-language]").forEach((b) => b.addEventListener("click", () => { language = b.dataset.language; press("language", language); look(); }));
document.querySelectorAll("[data-width]").forEach((b) => b.addEventListener("click", () => { press("width", b.dataset.width); frame.classList.toggle("is-phone", b.dataset.width === "phone"); }));

const test = $("test");
test.hidden = false;
test.addEventListener("click", async () => {
  test.disabled = true;
  $("tested").textContent = "";
  try {
    const { ok, text } = await post(letter.dataset.test, { look: language });
    $("tested").textContent = text;
    $("tested").className = ok ? "" : "needs";
  } catch {
    $("tested").textContent = letter.dataset.failed;
  }
  test.disabled = false;
});

arrange();
drawButton();
kept = written();
