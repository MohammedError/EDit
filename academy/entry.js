// The Academy runs on the company's own computer. Its public address can change when that computer restarts, so this
// page, which never changes, reads the current address and opens the Academy there. A deep link keeps its path.
(function () {
  "use strict";
  var body = document.body;
  var known = body.getAttribute("data-address");
  var base = location.pathname.replace(/^(\/[^/]+\/academy)(\/.*)?$/, "$1");
  var rest = location.pathname.slice(base.length).replace(/^\/(index|404)\.html$/, "/") || "/";
  var allowed = /^https:\/\/[a-z0-9-]+(\.[a-z0-9-]+)+$/;

  function open(address) {
    if (!allowed.test(address)) return false;
    var target = address + rest + location.search + location.hash;
    document.getElementById("go").setAttribute("href", target);
    location.replace(target);
    return true;
  }

  function offline() {
    document.getElementById("state").textContent = "الأكاديمية لا تستجيب الآن\nجرب بعد دقائق";
    document.getElementById("state-en").textContent = "The Academy is not answering right now\nPlease try again in a few minutes";
  }

  var request = new XMLHttpRequest();
  request.open("GET", base + "/address.json?t=" + Date.now(), true);
  request.timeout = 6000;
  request.onload = function () {
    var address = null;
    try { address = JSON.parse(request.responseText).address; } catch (e) { address = null; }
    if (!open(address) && !open(known)) offline();
  };
  request.onerror = request.ontimeout = function () { if (!open(known)) offline(); };
  request.send();
})();
