/* Progressive enhancement only: every page works without JavaScript. */
(function () {
  "use strict";

  // Mobile navigation toggle
  document.querySelectorAll("[data-nav-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var shell = document.querySelector(".shell");
      var open = shell.classList.toggle("nav-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  // Loading state on submit + prevent double submission
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      var submitter = event.submitter;
      if (form.dataset.submitting === "1") { event.preventDefault(); return; }
      form.dataset.submitting = "1";
      if (submitter && submitter.classList.contains("btn")) { submitter.classList.add("is-loading"); }
    });
  });

  // Confirm dialogs for destructive / important actions
  document.querySelectorAll("[data-confirm]").forEach(function (el) {
    el.addEventListener("click", function (event) {
      if (!window.confirm(el.getAttribute("data-confirm"))) { event.preventDefault(); event.stopImmediatePropagation(); }
    });
  });

  // Campaign form: show only the audience selector that applies
  var audience = document.querySelector("[name=audience]");
  if (audience) {
    var sync = function () {
      document.querySelectorAll("[data-audience]").forEach(function (box) {
        box.hidden = box.getAttribute("data-audience") !== audience.value;
      });
    };
    audience.addEventListener("change", sync);
    sync();
  }

  // Launch form: schedule field only when "later" is chosen
  var whenInputs = document.querySelectorAll("[name=when]");
  if (whenInputs.length) {
    var schedule = document.querySelector("[data-schedule]");
    var syncWhen = function () {
      var later = document.querySelector("[name=when]:checked");
      if (schedule) { schedule.hidden = !(later && later.value === "later"); }
    };
    whenInputs.forEach(function (i) { i.addEventListener("change", syncWhen); });
    syncWhen();
  }

  // Email preview tabs (Arabic / English, desktop / mobile)
  document.querySelectorAll("[data-preview]").forEach(function (root) {
    var frame = root.querySelector("iframe");
    root.querySelectorAll("[data-src]").forEach(function (tab) {
      tab.addEventListener("click", function () {
        root.querySelectorAll("[data-src]").forEach(function (t) { t.setAttribute("aria-selected", "false"); });
        tab.setAttribute("aria-selected", "true");
        frame.src = tab.getAttribute("data-src");
      });
    });
    var mobile = root.querySelector("[data-mobile-toggle]");
    if (mobile) {
      mobile.addEventListener("change", function () { frame.classList.toggle("preview-frame--mobile", mobile.checked); });
    }
  });
})();

// Tables wider than the screen scroll sideways: make those, and only those, reachable from the keyboard.
(function () {
  function update() {
    document.querySelectorAll(".table-wrap").forEach(function (box) {
      var wide = box.scrollWidth > box.clientWidth;
      var heading = document.querySelector("h1");
      if (wide) {
        box.tabIndex = 0;
        box.setAttribute("role", "region");
        box.setAttribute("aria-label", heading ? heading.textContent.trim() : document.title);
      } else {
        box.removeAttribute("tabindex");
        box.removeAttribute("role");
        box.removeAttribute("aria-label");
      }
    });
  }
  window.addEventListener("resize", update);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", update);
  else update();
})();
