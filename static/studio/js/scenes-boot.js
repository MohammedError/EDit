// Scenes, before the first frame (docs/academy/visual/README.md). A classic script in the head, because pagereveal is
// only heard by a listener that exists before the page is first shown. It says whether this lesson arrived by a turn
// (a cross-document view transition, already animated by tokens.css) or was opened directly, so the lesson title rises
// only in the second case and never moves twice.
(function () {
  var root = document.documentElement;
  root.dataset.reveal = "load";
  window.addEventListener("pagereveal", function (e) {
    root.dataset.reveal = e.viewTransition ? "turn" : "load";
  });
})();
