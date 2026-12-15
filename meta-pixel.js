/* Meta Pixel for qbace.co.in (dataset "QBace website", QBace business portfolio).
   Counts page views, and a Lead each time a visitor taps a Google Play or
   App Store button. Linked from the <head> of every page. */
(function (f, b, e, v, n, t, s) {
  if (f.fbq) return;
  n = f.fbq = function () {
    n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
  };
  if (!f._fbq) f._fbq = n;
  n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = [];
  t = b.createElement(e); t.async = !0; t.src = v;
  s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
})(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");

fbq("init", "2285593585717711");
fbq("track", "PageView");

document.addEventListener("click", function (ev) {
  var a = ev.target.closest && ev.target.closest("a[href]");
  if (!a) return;
  var href = a.getAttribute("href") || "";
  var store = href.indexOf("play.google.com/store/apps/details?id=com.prod.qbace") !== -1 ? "google_play"
            : href.indexOf("apps.apple.com/app/qbace") !== -1 ? "app_store" : "";
  if (store) fbq("track", "Lead", { content_name: store });
}, true);
