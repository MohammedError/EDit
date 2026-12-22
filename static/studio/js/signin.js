// The first thing anyone meets: an unpainted artwork that fills as the form does. It shows the idea of the whole
// Academy before a word of it is explained, and doubles as a quiet sign that a field looks right.

import { paint } from "./artwork.js";

const art = document.querySelector("#signin-art svg");
const fields = [...document.querySelectorAll(".signin__form input:not([type=hidden])")];
const steps = fields.length + 1;
const good = (el) => el.value !== "" && el.validity.valid;
let shown = 0;

function follow() {
  const now = fields.filter(good).length / steps;
  if (now === shown) return;
  shown = now;
  paint(art, now);
}

if (art) {
  fields.forEach((el) => { el.addEventListener("input", follow); el.addEventListener("change", follow); });
  follow(); // a password manager may have filled the form already
  document.querySelector(".signin__form form[method=post]")?.addEventListener("submit", () => paint(art, 1));
  if (!fields.length) paint(art, 1);
}

// Show or hide what was typed in a password field. The words come from the page, so they follow its language.
const words = document.querySelector(".signin")?.dataset || {};
document.querySelectorAll('.signin__form input[type="password"]').forEach((input) => {
  if (!words.showPassword) return;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "reveal";
  button.setAttribute("aria-controls", input.id);
  button.setAttribute("aria-pressed", "false");
  button.textContent = words.showPassword;
  button.addEventListener("click", () => {
    const hidden = input.type === "password";
    input.type = hidden ? "text" : "password";
    button.textContent = hidden ? words.hidePassword : words.showPassword;
    button.setAttribute("aria-pressed", String(hidden));
    input.focus();
  });
  const wrap = document.createElement("div");
  wrap.className = "secret";
  input.replaceWith(wrap);
  wrap.append(input, button);
});
