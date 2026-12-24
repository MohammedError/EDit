// The account pages: a show button for password fields, and the password rules ticked off while they are typed. The
// rules come from the page (apps/accounts/passwords.py through includes/password_field.html), so they are the ones the
// server checks; this only shows them sooner.

const words = document.querySelector(".signin")?.dataset || {};

document.querySelectorAll('.signin input[type="password"]').forEach((input) => {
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

document.querySelectorAll(".field.password").forEach((field) => {
  const input = field.querySelector("input");
  const list = field.querySelector(".rules");
  if (!input || !list) return;
  const min = Number(field.dataset.min || 8);
  const holds = {
    length: (p) => p.length >= min,
    upper: (p) => /[A-Z]/.test(p),
    lower: (p) => /[a-z]/.test(p),
    digit: (p) => /[0-9]/.test(p),
  };
  const items = [...list.querySelectorAll("[data-rule]")];
  // Shown when they matter: while the field is in use, once something is typed, or when the server sent it back.
  const sentBack = items.some((li) => li.hasAttribute("data-miss"));
  const show = () => list.classList.remove("rules--quiet");
  if (!sentBack && !input.value) list.classList.add("rules--quiet");
  const check = () => {
    const value = input.value;
    items.forEach((li) => {
      const met = holds[li.dataset.rule]?.(value) ?? false;
      li.toggleAttribute("data-met", met);
      li.querySelector(".mark")?.setAttribute("data-state", met ? "ready" : "");
      if (met) li.removeAttribute("data-miss");
    });
  };
  input.addEventListener("focus", show);
  input.addEventListener("input", () => { show(); check(); });
  input.form?.addEventListener("submit", (event) => {
    check();
    const missing = items.filter((li) => !li.hasAttribute("data-met"));
    if (!missing.length) return;
    event.preventDefault(); // the server would refuse it for the same reasons: say so here, without a round trip
    show();
    missing.forEach((li) => li.setAttribute("data-miss", ""));
    input.setAttribute("aria-invalid", "true");
    input.focus();
  });
  if (input.value) check();
});

// A form is sent once: a second tap while the page is on its way sends nothing more. On 24 December 2026 a double tap
// sent the sign up form twice, so two codes went out a second apart. Runs after the checks above, which may stop it.
document.querySelectorAll('.signin form[method="post"]').forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (event.defaultPrevented) return;
    if (form.dataset.sending) { event.preventDefault(); return; }
    form.dataset.sending = "1";
    form.setAttribute("aria-busy", "true");
    // Open again after a while, in case the answer never came (a lost connection), so the person can try again.
    setTimeout(() => { delete form.dataset.sending; form.removeAttribute("aria-busy"); }, 8000);
  });
});
// A page brought back with the browser's back button is ready to send again.
window.addEventListener("pageshow", () => {
  document.querySelectorAll(".signin form[data-sending]").forEach((form) => {
    delete form.dataset.sending;
    form.removeAttribute("aria-busy");
  });
});
