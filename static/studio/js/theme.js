// Light, dark or the device's own setting (apps/core/theme.py). The server already wrote the choice into the page, so
// this script only makes the switch immediate: it changes the page in place, keeps every switch on the page in step,
// and saves the choice in the background. Without it, the same form posts and the page comes back in the new theme.
(function () {
  // A setting that saves itself (the unveiling's sound on the account page): no save button once the script runs.
  document.querySelectorAll("form.pref").forEach(function (form) {
    form.classList.add("pref--live");
    form.addEventListener("change", function () {
      var body = new FormData(form);
      fetch(form.action, { method: "POST", body: body, headers: { Accept: "application/json" }, credentials: "same-origin" })
        .catch(function () { /* the box keeps its state; the next change tries again */ });
    });
  });
})();
(function () {
  var root = document.documentElement;
  var forms = Array.prototype.slice.call(document.querySelectorAll("form.theme"));
  if (!forms.length) return;
  var meta = document.querySelector('meta[name="color-scheme"]');
  var schemes = { system: "light dark", light: "light", dark: "dark" };
  var still = function () {
    return root.dataset.motion === "less" || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  var apply = function (theme) {
    root.dataset.theme = theme;
    if (meta) meta.setAttribute("content", schemes[theme]);
    forms.forEach(function (form) {
      var box = form.querySelector('input[value="' + theme + '"]');
      if (box) box.checked = true;
    });
  };
  forms.forEach(function (form) {
    form.classList.add("theme--live");
    form.addEventListener("change", function (event) {
      var theme = event.target.value;
      if (!schemes[theme]) return;
      // The whole page changes light at once: a short cross fade where the browser can, an instant change otherwise.
      if (document.startViewTransition && !still()) {
        root.dataset.switching = "";
        var shift = document.startViewTransition(function () { apply(theme); });
        shift.finished.then(function () { delete root.dataset.switching; }, function () { delete root.dataset.switching; });
      } else {
        apply(theme);
      }
      var body = new FormData(form);
      body.set("theme", theme);
      fetch(form.action, { method: "POST", body: body, headers: { Accept: "application/json" }, credentials: "same-origin" })
        .catch(function () { /* kept on this page; the next save or page load tries again */ });
    });
  });
})();
