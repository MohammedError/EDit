// "Reduce motion" is a choice for this device. The small artwork beside it moves, or doesn't, as everything else will.

import { paint } from "./artwork.js";

const box = document.getElementById("motion");
const input = box.querySelector("input");
const svg = box.querySelector("svg");
box.hidden = false;
try { input.checked = localStorage.getItem("academy:motion") === "less"; } catch { box.hidden = true; }
input.addEventListener("change", () => {
  if (input.checked) document.documentElement.dataset.motion = "less";
  else delete document.documentElement.dataset.motion;
  try { if (input.checked) localStorage.setItem("academy:motion", "less"); else localStorage.removeItem("academy:motion"); } catch { /* not remembered */ }
  paint(svg, 1, { from: 0 });
});
