// Activities on the learner's page. Answers are marked by the server; the page never knows the right one beforehand.

const learner = document.querySelector(".learner");
const csrf = learner.querySelector("[name=csrfmiddlewaretoken]").value;

const line = (text, tag = "p") => {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
};

for (const form of document.querySelectorAll("[data-activity=question]")) {
  const button = form.querySelector("button");
  const result = form.querySelector(".result");
  const inputs = [...form.querySelectorAll("input[name=answer]")];
  const limit = Number(form.dataset.attempts) || Infinity;
  const ask = button.textContent;
  let used = 0;
  let marked = false;

  const reset = () => {
    marked = false;
    result.replaceChildren();
    delete result.dataset.passed;
    inputs.forEach((i) => { i.disabled = false; i.checked = false; });
    button.textContent = ask;
    inputs[0].focus();
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (marked) return reset();
    if (button.getAttribute("aria-busy") === "true") return null;
    button.setAttribute("aria-busy", "true");
    let reply = null;
    try {
      const response = await fetch(learner.dataset.answer, {
        method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({ block: form.dataset.block, answer: inputs.filter((i) => i.checked).map((i) => i.value) }),
      });
      reply = await response.json();
      if (!response.ok) throw new Error(reply.message);
    } catch (error) {
      const wrong = line(error.message);
      wrong.className = "wrong";
      result.replaceChildren(wrong);
      return null;
    } finally {
      button.removeAttribute("aria-busy");
    }
    used += 1;
    marked = true;
    inputs.forEach((i) => { i.disabled = true; });
    result.dataset.passed = String(reply.passed);
    const verdict = line("");
    verdict.append(line(reply.passed ? button.dataset.right : button.dataset.wrong, "strong"));
    result.replaceChildren(verdict, ...reply.feedback.map((f) => line(f.text)), ...(reply.explanation ? [line(reply.explanation)] : []));
    if (reply.passed || used >= limit) button.hidden = true;
    else button.textContent = button.dataset.again;
    return null;
  });
}

for (const list of document.querySelectorAll("[data-activity=checklist]")) {
  const boxes = [...list.querySelectorAll("input")];
  const status = list.querySelector("[role=status]");
  const count = () => {
    status.textContent = list.dataset.progress.replace("{n}", boxes.filter((b) => b.checked).length).replace("{total}", boxes.length);
  };
  list.addEventListener("change", count);
  count();
}

for (const form of document.querySelectorAll("[data-activity=acknowledgment]")) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    form.querySelector("button").hidden = true;
    const result = form.querySelector(".result");
    result.append(line(result.dataset.done));
  });
}

// Preview width, remembered while moving between lessons.
const stage = document.getElementById("stage");
const widths = document.getElementById("width");
const apply = (value) => {
  stage.dataset.width = value;
  widths.querySelector(`[value=${value}]`).checked = true;
};
widths.addEventListener("change", (event) => {
  apply(event.target.value);
  sessionStorage.setItem("studio:width", event.target.value);
});
apply(sessionStorage.getItem("studio:width") === "phone" ? "phone" : "wide");
