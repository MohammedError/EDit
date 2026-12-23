// The Academy runs on the company's own computer, reached through tunnels whose public addresses can change when the
// computer restarts. This page never moves. It reads the current addresses, asks each one whether the Academy answers
// (its health check reaches the database), and opens the first that does. If none answers it keeps trying quietly.
(function () {
  "use strict";
  var body = document.body;
  var known = (body.getAttribute("data-addresses") || "").split(" ").filter(Boolean);
  var base = location.pathname.replace(/^(\/[^/]+\/academy)(\/.*)?$/, "$1");
  var allowed = /^https:\/\/[a-z0-9-]+(\.[a-z0-9-]+)+$/;
  var stateAr = document.getElementById("state");
  var stateEn = document.getElementById("state-en");
  var go = document.getElementById("go");
  var tries = 0;
  // A link meant to last (a certificate's check link, the course page in an email) carries its path in ?to=.
  var wanted = new URLSearchParams(location.search).get("to") || "/";
  if (!/^\/[A-Za-z0-9\/_-]*$/.test(wanted) || wanted.indexOf("//") !== -1) wanted = "/";

  function get(url, timeout, done) {
    var request = new XMLHttpRequest();
    request.open("GET", url, true);
    request.timeout = timeout;
    request.onload = function () { done(request.status === 200 ? request.responseText : null); };
    request.onerror = request.ontimeout = function () { done(null); };
    request.send();
  }

  function first(addresses, index) {
    if (index >= addresses.length) return wait();
    var address = addresses[index];
    if (!allowed.test(address)) return first(addresses, index + 1);
    get(address + "/healthz?t=" + Date.now(), 6000, function (text) {
      if (text && text.indexOf("ok") !== -1) {
        go.setAttribute("href", address + wanted);
        location.replace(address + wanted + location.hash);
      } else {
        first(addresses, index + 1);
      }
    });
  }

  function wait() {
    tries += 1;
    stateAr.textContent = "الأكاديمية لا تستجيب الآن\nنحاول مرة أخرى تلقائيا";
    stateEn.textContent = "The Academy is not answering right now\nTrying again automatically";
    setTimeout(start, Math.min(15000 * tries, 60000));
  }

  function start() {
    get(base + "/address.json?t=" + Date.now(), 6000, function (text) {
      var listed = [];
      try {
        var data = JSON.parse(text);
        listed = data.addresses || (data.address ? [data.address] : []);
      } catch (e) { listed = []; }
      var all = listed.concat(known.filter(function (a) { return listed.indexOf(a) === -1; }));
      first(all, 0);
    });
  }

  start();
})();
