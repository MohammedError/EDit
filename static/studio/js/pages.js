// Loaded in the head of every page. Remembers the choice of less motion, and lets an artwork travel from a list to the
// page it opens and back (cross-document view transitions; browsers without them simply load the page).
(function () {
  var root = document.documentElement;
  try { if (localStorage.getItem("academy:motion") === "less") root.dataset.motion = "less"; } catch (e) { /* storage disabled */ }
  // The logo's arrival (tokens.css, Signature motion) happens once per visit, never on every page.
  try {
    var still = root.dataset.motion === "less" || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!still && !sessionStorage.getItem("academy:arrived")) { root.dataset.arrive = ""; sessionStorage.setItem("academy:arrived", "1"); }
  } catch (e) { /* storage disabled: no arrival, nothing else changes */ }
  var tag = function (course) {
    document.querySelectorAll("[data-art-of]").forEach(function (el) {
      el.style.viewTransitionName = course && el.dataset.artOf === course ? "artwork" : "";
    });
  };
  var courseIn = function (url) { var m = /[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}/.exec(url || ""); return m ? m[0] : null; };
  // A page without transitions at the other end simply cancels this one: that is not an error.
  var quiet = function () {};
  var settle = function (transition) { [transition.ready, transition.finished, transition.updateCallbackDone].forEach(function (p) { if (p) p.catch(quiet); }); };
  // Moving to the next or previous lesson turns the page in the reading direction (tokens.css, Turn). The old page
  // learns the direction from the link that was followed; the new page reads it back.
  var turnOf = function (url) {
    if (!url) return null;
    var next = document.querySelector('a[rel="next"]'), prev = document.querySelector('a[rel="prev"]');
    if (next && next.href === url) return "turn-forward";
    if (prev && prev.href === url) return "turn-back";
    return null;
  };
  var addType = function (transition, type) { try { if (type && transition.types) transition.types.add(type); } catch (e) { /* older engines */ } };
  window.addEventListener("pageswap", function (e) {
    if (!e.viewTransition) return;
    settle(e.viewTransition);
    if (root.dataset.motion === "less") { e.viewTransition.skipTransition(); return; }
    var turn = turnOf(e.activation && e.activation.entry && e.activation.entry.url);
    addType(e.viewTransition, turn);
    try { if (turn) sessionStorage.setItem("academy:turn", turn); else sessionStorage.removeItem("academy:turn"); } catch (err) { /* storage disabled */ }
    tag(courseIn(location.href) || courseIn(e.activation && e.activation.entry && e.activation.entry.url));
  });
  window.addEventListener("pagereveal", function (e) {
    if (!e.viewTransition) return;
    settle(e.viewTransition);
    if (root.dataset.motion === "less") { e.viewTransition.skipTransition(); return; }
    try { addType(e.viewTransition, sessionStorage.getItem("academy:turn")); sessionStorage.removeItem("academy:turn"); } catch (err) { /* storage disabled */ }
    var from = window.navigation && navigation.activation && navigation.activation.from;
    tag(courseIn(location.href) || courseIn(from && from.url));
    e.viewTransition.finished.catch(quiet).then(function () { tag(null); });
  });
})();
