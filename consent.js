// Pressie Finder cookie consent, shared by every page.
// Skimlinks (affiliate links for shops other than Amazon) loads only after the visitor taps Accept,
// and only on the live site. The choice is kept in localStorage "pf-cookies" ("yes" or "no"),
// the same key the gift finder uses, so one choice covers the whole site.
(function () {
  var SKIM = "https://s.skimresources.com/js/315506X1804399.skimlinks.js";
  var live = /(^|\.)pressiefinder\.co\.uk$/.test(location.hostname);
  function choice() { try { return localStorage.getItem("pf-cookies") || ""; } catch (e) { return ""; } }
  function loadSkim() {
    if (!live || window.pfSkimLoaded) return;
    window.pfSkimLoaded = true;
    var s = document.createElement("script"); s.async = true; s.src = SKIM; document.body.appendChild(s);
  }
  window.pfLoadSkim = loadSkim;
  if (choice() === "yes") loadSkim();
  // The gift finder has its own banner (id="cookie") and calls pfLoadSkim itself.
  if (document.getElementById("cookie") || !live || choice()) return;
  var box = document.createElement("div");
  box.id = "cookie"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "Cookies");
  box.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;z-index:9;max-width:560px;margin:0 auto;background:#fff;color:#13213a;border:1px solid #d5e0ee;border-radius:18px;box-shadow:0 12px 40px rgba(19,33,58,.3);padding:16px 18px;font-size:15px";
  box.innerHTML = '<p style="margin:0 0 12px">Can we use cookies? Skimlinks lets some shop links earn us a small commission, and Google Analytics shows us which gifts people like. It costs you nothing, and we never sell your data. <a href="/about/#privacy">More about privacy</a></p>' +
    '<div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" data-c="yes" style="flex:1 1 0;font:600 16px Fredoka,sans-serif;min-height:46px;border-radius:12px;cursor:pointer;border:1.5px solid #2f5bd3;background:#2f5bd3;color:#fff">Accept</button>' +
    '<button type="button" data-c="no" style="flex:1 1 0;font:600 16px Fredoka,sans-serif;min-height:46px;border-radius:12px;cursor:pointer;border:1.5px solid #d5e0ee;background:#fff;color:#13213a">Reject</button></div>';
  box.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-c]"); if (!b) return;
    try { localStorage.setItem("pf-cookies", b.dataset.c); } catch (err) {}
    box.remove();
    if (b.dataset.c === "yes") loadSkim();
  });
  document.body.appendChild(box);
})();
