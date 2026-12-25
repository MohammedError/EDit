// A lesson's designed experience (docs/academy/experience/system.md): the parts the Creation Center published for this
// lesson, each shown by its own module over the lesson's own blocks. Only the modules this lesson uses are loaded.
// The lesson's activities, answers, progress and assessment are its own: no part changes what is asked or recorded.

const data = JSON.parse(document.getElementById("lesson-experience").textContent);
const modules = { channel: "./channels.js", compare: "./channels.js", rule: "./channels.js", decisions: "./decisions.js", explorer: "./explorer.js",
  card: "./card.js", rewrite: "./rewrite.js" };
const needed = [...new Set(data.parts.map((part) => modules[part.type]).filter(Boolean))];
const loaded = Object.fromEntries(await Promise.all(needed.map(async (path) => [path, await import(path)])));
for (const part of data.parts) {
  const path = modules[part.type];
  if (path) loaded[path].mount(part, data.words);
}
document.querySelector(".learner").classList.add("has-experience");
