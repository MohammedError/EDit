// One motion system for every page (docs/design-rationale, section 7). Three speeds, two curves, and one rule: movement
// shows where something came from or went. With reduced motion (the system's setting, or the person's own choice on
// their account page) nothing travels; changes are simply there.

const root = document.documentElement;
const asked = window.matchMedia("(prefers-reduced-motion: reduce)");
export const calm = () => asked.matches || root.dataset.motion === "less";

export const QUICK = 140; // an answer to a press
export const MOVE = 280; // something changes place
export const SCENE = 520; // one scene becomes another
export const GLIDE = "cubic-bezier(0.2, 0.7, 0.1, 1)";
// A settled spring (mass 1, stiffness 210, damping 22), sampled. It overshoots by about 2% and stops.
export const SPRING = "linear(0, 0.074, 0.23, 0.406, 0.568, 0.701, 0.804, 0.879, 0.932, 0.967, 0.99, 1.004, 1.012, 1.016, 1.017, 1.015, 1.01, 1.005, 1.002, 1)";

export const play = (el, frames, options = {}) => (calm() ? null : el.animate(frames, { duration: MOVE, easing: GLIDE, fill: "backwards", ...options }));

// Redraw and let everything that stayed glide to its new place; what is new unfolds where it belongs.
export function rearrange(container, selector, keyOf, draw) {
  const boxes = new Map([...container.querySelectorAll(selector)].map((el) => [keyOf(el), el.getBoundingClientRect().top + window.scrollY]));
  draw();
  if (calm() || !boxes.size) return;
  for (const el of container.querySelectorAll(selector)) {
    const before = boxes.get(keyOf(el));
    const now = el.getBoundingClientRect().top + window.scrollY;
    if (before === undefined) play(el, [{ opacity: 0, clipPath: "inset(0 0 100% 0)" }, { opacity: 1, clipPath: "inset(0 0 0 0)" }], { duration: MOVE });
    else if (Math.abs(before - now) > 2 && Math.abs(before - now) < 1600) play(el, [{ transform: `translateY(${before - now}px)` }, { transform: "none" }], { duration: MOVE + 60, easing: SPRING });
  }
}

// Change the page inside a view transition. `kind` names the choreography in tokens.css (html[data-scene]).
export async function scene(kind, change) {
  if (calm() || !document.startViewTransition || document.visibilityState === "hidden") { change(); return; }
  root.dataset.scene = kind;
  const transition = document.startViewTransition(change);
  // A transition the browser cancels (another one starts, the page is hidden) rejects `ready`: the change is still made,
  // so a cancelled animation is not an error and must not reach the console.
  transition.ready.catch(() => {});
  await transition.updateCallbackDone; // a real error in the change itself still surfaces
  transition.finished.catch(() => {}).finally(() => { if (root.dataset.scene === kind) delete root.dataset.scene; });
}
