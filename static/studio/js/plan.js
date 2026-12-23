// Turns a pasted list into modules and lessons. Reads what people already have: numbered lists, bullets from Word,
// indented outlines, "Module 1: ..." headings. Nothing is added to the course until the author has seen the result.

const BULLET = /^(?:[-*•–—▪◦·]+|\(?[0-9٠-٩]{1,3}(?:[.)\-–][0-9٠-٩]{0,3})*[.)\-–]?|[a-zA-Zأ-ي][.)])\s+/;
const HEADING = /^(?:#{1,6}\s+|(?:الوحدة|الباب|المحور|القسم|الجزء|module|unit|part|section|chapter)(?=[\s:0-9]))/i;

export function readPlan(text) {
  const lines = text.replace(/\r/g, "").split("\n").map((raw) => {
    const lead = /^[\t \u00a0]*/.exec(raw)[0].replace(/\t/g, "    ").length;
    const body = raw.trim().replace(BULLET, "").trim();
    return { lead, body, heading: HEADING.test(raw.trim()) || HEADING.test(body) || /[:：]$/.test(body) };
  }).filter((x) => x.body);
  const outer = Math.min(...lines.map((x) => x.lead));
  const nested = lines.some((x) => x.lead > outer + 1);
  const marked = lines.some((x) => x.heading);
  const modules = [];
  lines.forEach((x, n) => {
    const opens = marked ? x.heading : nested && x.lead <= outer + 1 && (lines[n + 1]?.lead ?? 0) > outer + 1;
    const title = x.body.replace(/^#{1,6}\s+/, "").replace(/\s*[:：]$/, "").slice(0, 200);
    if (opens) modules.push({ title, lessons: [] });
    else {
      if (!modules.length) modules.push({ title: "", lessons: [] });
      modules.at(-1).lessons.push(title);
    }
  });
  return modules;
}
