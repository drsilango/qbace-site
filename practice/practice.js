/* Answering a question reveals the clue highlight and the IDR explanation.
   Questions are already in the HTML; this only handles the interaction. */
(function () {
  "use strict";
  var VERDICT_RIGHT = "Correct.";
  var VERDICT_WRONG = "Not this one.";

  document.querySelectorAll(".q").forEach(function (q) {
    var answer = Number(q.getAttribute("data-answer"));
    var opts = Array.prototype.slice.call(q.querySelectorAll(".opt"));
    var verdict = q.querySelector(".verdict");

    opts.forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (q.classList.contains("answered")) return;
        var picked = Number(btn.getAttribute("data-k"));
        q.classList.add("answered");

        opts.forEach(function (b) {
          var k = Number(b.getAttribute("data-k"));
          b.disabled = true;
          if (k === answer) b.classList.add("right");
          else if (k === picked) b.classList.add("wrong");
        });

        if (verdict) {
          verdict.textContent = picked === answer
            ? VERDICT_RIGHT
            : VERDICT_WRONG + " The answer is " + "ABCD"[answer - 1] + ".";
        }
      });
    });
  });
})();

/* The call to action holds its corner and does not move while the page
   scrolls. Dismissing it puts it away for good on that device. */
(function () {
  "use strict";
  var dock = document.getElementById("trial-cta");
  if (!dock) return;

  var KEY = "qbace-trial-cta-hidden";
  try { if (localStorage.getItem(KEY) === "1") { dock.classList.add("gone"); return; } } catch (e) {}

  var x = dock.querySelector(".cta-x");
  if (x) x.addEventListener("click", function () {
    dock.classList.add("gone");
    try { localStorage.setItem(KEY, "1"); } catch (e) {}
  });
})();
