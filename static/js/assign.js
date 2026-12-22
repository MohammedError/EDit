// Assigning a course: build who it is for from the company's own units, see who that reaches before anything is
// stored, then assign. Every change asks the server again; nothing here decides who is reached.
const config = JSON.parse(document.getElementById("assign-config").textContent);
const t = (key) => config.strings[key] ?? key;
const AND = document.documentElement.lang === "ar" ? " و" : " and "; // lists read as words, never with commas
const csrf = () => document.querySelector("#assign [name=csrfmiddlewaretoken]").value;
const plural = (forms, n) => {
  const last = n % 100;
  const form = n === 1 ? forms[0] : n === 2 ? forms[1] : last >= 3 && last <= 10 ? forms[2] : forms[3];
  return form.replace("{n}", n);
};
const h = (tag, attrs = {}, ...children) => {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === false || value == null) continue;
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) if (child != null && child !== false) node.append(child);
  return node;
};

const form = document.getElementById("assign");
const KINDS = ["departments", "roles", "branches", "groups"];
const rule = { everyone: false, departments: [], branches: [], roles: [], groups: [], joined_within: null, people: [], except: [] };
for (const kind of KINDS) rule[kind] = [...(config.intended[kind] ?? [])];
rule.everyone = !!config.intended.everyone;
rule.joined_within = config.intended.joined_within ?? null;
const named = new Map(); // id -> name, for the chips of people added by name
const excepted = new Map();
let last = null;

// ---- Who ----------------------------------------------------------------------------------------------------------
form.querySelector("[data-staff]").textContent = " " + plural(t("count_people"), config.options.staff);
const reachInputs = form.querySelectorAll("input[name=reach]");
reachInputs.forEach((input) => {
  input.checked = (input.value === "everyone") === rule.everyone;
  input.addEventListener("change", () => { rule.everyone = input.value === "everyone" && input.checked; drawUnits(); ask(); });
});

function chip(kind, unit) {
  const on = () => rule[kind].includes(unit.id);
  const button = h("button", { type: "button", class: "chip", "aria-pressed": String(on()), onclick: () => {
    rule[kind] = on() ? rule[kind].filter((x) => x !== unit.id) : [...rule[kind], unit.id];
    button.setAttribute("aria-pressed", String(on()));
    ask();
  } }, h("bdi", {}, unit.name), h("span", { class: "chip__n" }, String(unit.people)));
  return button;
}

function drawUnits() {
  const box = document.getElementById("units");
  box.replaceChildren();
  box.hidden = rule.everyone;
  if (rule.everyone) return;
  for (const kind of KINDS) {
    const units = config.options[kind] ?? [];
    if (!units.length) continue;
    const list = h("div", { class: "chips", role: "group", "aria-labelledby": `units-${kind}` }, units.map((u) => chip(kind, u)));
    const filter = units.length > 12 ? h("input", { class: "input chips__filter", type: "search", "aria-label": t(`as_filter_${kind}`), placeholder: t(`as_filter_${kind}`),
      oninput: (e) => { const q = e.target.value.trim().toLowerCase(); list.querySelectorAll(".chip").forEach((c) => { c.hidden = q && !c.textContent.toLowerCase().includes(q); }); } }) : null;
    box.append(h("div", { class: "units__kind" }, h("h3", { id: `units-${kind}` }, t(`as_by_${kind}`)), filter, list));
  }
  if (config.options.dated) {
    const select = h("select", { class: "input narrow", id: "joined", onchange: (e) => { rule.joined_within = e.target.value ? Number(e.target.value) : null; ask(); } },
      h("option", { value: "" }, t("as_joined_any")), [30, 90, 180, 365].map((d) => h("option", { value: d, selected: rule.joined_within === d }, plural(t("count_days"), d))));
    box.append(h("div", { class: "units__kind" }, h("label", { for: "joined" }, t("as_joined")), select));
  }
  if (!KINDS.some((k) => (config.options[k] ?? []).length)) box.append(h("p", { class: "muted" }, t("as_no_units")));
}

// ---- People by name ---------------------------------------------------------------------------------------------
const search = document.getElementById("person-search");
const results = document.getElementById("person-results");
let timer = 0;
search.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(async () => {
    const q = search.value.trim();
    if (q.length < 2) { results.hidden = true; search.setAttribute("aria-expanded", "false"); return; }
    const reply = await fetch(`${config.urls.people}?q=${encodeURIComponent(q)}`, { headers: { Accept: "application/json" } }).then((r) => r.json());
    results.replaceChildren(...reply.people.map((p, i) => h("li", { role: "option", id: `person-${p.id}`, tabindex: "-1", "aria-selected": String(i === 0), onclick: () => addPerson(p) },
      h("bdi", {}, p.name), p.unit ? h("span", { class: "muted" }, " ", p.unit) : null)));
    if (!reply.people.length) results.append(h("li", { class: "muted", role: "option", "aria-disabled": "true" }, t("as_named_none")));
    results.hidden = false;
    search.setAttribute("aria-expanded", "true");
  }, 200);
});
search.addEventListener("keydown", (e) => {
  const options = [...results.querySelectorAll("[role=option]:not([aria-disabled])")];
  const at = options.findIndex((o) => o.getAttribute("aria-selected") === "true");
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    const next = options[(at + (e.key === "ArrowDown" ? 1 : -1) + options.length) % options.length];
    options.forEach((o) => o.setAttribute("aria-selected", String(o === next)));
    if (next) search.setAttribute("aria-activedescendant", next.id);
  } else if (e.key === "Enter" && !results.hidden && options[at]) {
    e.preventDefault();
    options[at].click();
  } else if (e.key === "Escape") {
    results.hidden = true;
    search.setAttribute("aria-expanded", "false");
  }
});
function addPerson(person) {
  named.set(person.id, person.name);
  rule.people = [...named.keys()];
  excepted.delete(person.id);
  rule.except = [...excepted.keys()];
  search.value = "";
  results.hidden = true;
  search.setAttribute("aria-expanded", "false");
  drawTokens();
  ask();
}
function drawTokens() {
  document.getElementById("named").replaceChildren(...[...named].map(([id, name]) => h("li", {}, h("bdi", {}, name),
    h("button", { type: "button", class: "token__remove", "aria-label": `${t("as_remove")} ${name}`, onclick: () => {
      named.delete(id); rule.people = [...named.keys()]; drawTokens(); ask();
    } }, t("as_remove")))));
}

// ---- How -----------------------------------------------------------------------------------------------------------
const required = () => form.querySelector("input[name=required]:checked").value === "1";
const policy = () => form.querySelector("input[name=policy]:checked").value;
form.querySelectorAll("input[name=required]").forEach((i) => i.addEventListener("change", () => {
  form.querySelector("[data-when-required]").hidden = !required();
  drawResult();
}));
form.querySelectorAll("input[name=policy]").forEach((i) => i.addEventListener("change", ask));

// ---- What it reaches ----------------------------------------------------------------------------------------------
let asking = 0;
async function ask() {
  const mine = ++asking;
  const reply = await fetch(config.urls.preview, {
    method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf(), Accept: "application/json" },
    body: JSON.stringify({ rule, language_policy: policy() }),
  }).then((r) => r.json()).catch(() => null);
  if (mine !== asking || !reply) return;
  last = reply;
  drawResult();
}

function drawResult() {
  const box = document.getElementById("result");
  const go = document.getElementById("assign-go");
  const found = last;
  if (!found) return;
  const reached = found.total - found.left_out;
  const parts = [h("p", { class: "result__total" }, h("strong", {}, String(reached)), " ", t(reached === 1 ? "as_person" : "as_people"))];
  if (found.problems.length) parts.push(h("p", { class: "muted" }, found.problems.map((p) => t(`problem_${p}`)).join(" ")));
  if (found.total) {
    parts.push(h("ul", { class: "result__langs" }, found.languages.map((l) => h("li", {},
      `${t(`lang_${l.code}`)} ${l.people}`, " ", h("span", { class: l.ready ? "muted" : "needs" },
        l.ready ? t("as_lang_ready") : l.gets ? t("as_lang_fallback").replace("{lang}", t(`lang_${l.gets}`)) : t("as_lang_left_out"))))));
    const units = [...(found.units.departments ?? []), ...(found.units.roles ?? [])].slice(0, 6);
    if (units.length) parts.push(h("p", { class: "muted" }, units.map((u) => `${u.name} ${u.people}`).join(AND)));
    if (found.completed) parts.push(h("p", { class: "muted" }, plural(t("count_already"), found.completed)));
    const list = h("ul", { class: "result__people" }, found.people.slice(0, 30).map((p) => h("li", { class: p.left_out ? "is-out" : "" },
      h("bdi", {}, p.name), h("span", { class: "muted" }, [p.role, p.department].filter(Boolean).join(AND) || ""),
      p.left_out ? h("span", { class: "needs" }, t("as_lang_left_out")) : null,
      h("button", { type: "button", class: "link-button", "aria-label": `${t("as_except")} ${p.name}`, onclick: () => {
        excepted.set(p.id, p.name); named.delete(p.id); rule.except = [...excepted.keys()]; rule.people = [...named.keys()]; drawTokens(); ask();
      } }, t("as_except")))));
    parts.push(h("details", { class: "result__list" }, h("summary", {}, t("as_who_list")), list,
      found.people.length > 30 ? h("p", { class: "muted" }, plural(t("count_more"), found.people.length - 30)) : null));
  }
  if (excepted.size) parts.push(h("p", { class: "muted" }, t("as_excepted"), " ", [...excepted.values()].join(AND), " ",
    h("button", { type: "button", class: "link-button", onclick: () => { excepted.clear(); rule.except = []; ask(); } }, t("as_except_undo"))));
  box.replaceChildren(...parts);
  const unready = found.languages.filter((l) => !l.ready);
  const policyBox = document.getElementById("policy");
  policyBox.hidden = !unready.length;
  if (unready.length) {
    document.getElementById("policy-why").textContent = t("as_policy_why").replace("{people}", unready.reduce((n, l) => n + l.people, 0))
      .replace("{langs}", unready.map((l) => t(`lang_${l.code}`)).join(AND));
    document.getElementById("policy-fallback").textContent = t("as_policy_fallback").replace("{lang}", t(`lang_${config.first}`));
  }
  go.disabled = reached === 0 || found.problems.length > 0;
  go.textContent = reached ? (required() ? t("as_go_required") : t("as_go_optional")).replace("{people}", plural(t("count_people"), reached)) : t("as_go_none");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const go = document.getElementById("assign-go");
  const error = document.getElementById("assign-error");
  go.disabled = true;
  error.hidden = true;
  const reply = await fetch(config.urls.create, {
    method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf(), Accept: "application/json" },
    body: JSON.stringify({ rule, required: required(), due_on: required() ? document.getElementById("due").value || null : null,
      remind: required() && document.getElementById("remind").checked, language_policy: policy(), note: document.getElementById("note").value,
      keep_adding: document.getElementById("keep-adding").checked }),
  }).then(async (r) => ({ ok: r.ok, body: await r.json() })).catch(() => ({ ok: false, body: { message: t("as_offline") } }));
  if (reply.ok) { window.location.assign(reply.body.url); return; }
  error.textContent = reply.body.message || t("as_offline");
  error.hidden = false;
  go.disabled = false;
});

drawUnits();
ask();
