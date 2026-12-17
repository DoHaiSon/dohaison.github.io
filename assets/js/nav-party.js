// Party popper for nav items marked nav_new: at random intervals the word wiggles and a burst of
// confetti and curly streamers shoots out of .nav-party, then falls. Pieces are small absolutely
// positioned elements animated with the Web Animations API and removed when done.
(function () {
  var spots = document.querySelectorAll(".nav-party");
  if (!spots.length || !Element.prototype.animate) return;

  var calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  var COLORS = ["#0060df", "#4da3ff", "#c25f00", "#ffa31a", "#ff4d6d", "#2ec4b6", "#ffd23f", "#9b5de5"];
  var pick = function (a) {
    return a[(Math.random() * a.length) | 0];
  };
  var rand = function (a, b) {
    return a + Math.random() * (b - a);
  };

  function streamer(color) {
    var w = 7,
      h = rand(16, 24),
      d = "M3.5 0";
    for (var y = 4, s = 1; y <= h; y += 4, s = -s) d += " Q" + (3.5 + 3 * s) + " " + (y - 2) + " 3.5 " + y;
    var el = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    el.setAttribute("viewBox", "0 0 " + w + " " + h);
    el.setAttribute("width", w);
    el.setAttribute("height", h);
    el.innerHTML = '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="1.6" stroke-linecap="round"/>';
    return el;
  }

  function burst(spot) {
    if (document.hidden || !spot.offsetParent) return;
    var soft = calm.matches;
    var n = soft ? 7 : 18;
    for (var i = 0; i < n; i++) {
      var color = pick(COLORS),
        el;
      if (i % 3 === 0) {
        el = streamer(color);
      } else {
        el = document.createElement("i");
        el.style.background = color;
        el.style.width = rand(3, 6) + "px";
        el.style.height = rand(2, 4) + "px";
        if (Math.random() < 0.3) el.style.borderRadius = "50%";
      }
      el.setAttribute("class", "nav-party-piece");
      spot.appendChild(el);

      // shoot up and outwards in a cone, then fall with a little drift
      var ang = rand(-150, -30) * (Math.PI / 180);
      var v = soft ? rand(14, 26) : rand(26, 50);
      var x1 = Math.cos(ang) * v,
        y1 = Math.sin(ang) * v;
      var x2 = x1 * 1.5 + rand(-8, 8),
        y2 = y1 + (soft ? rand(26, 40) : rand(45, 75));
      var r = rand(-540, 540),
        t = soft ? rand(1600, 2200) : rand(1100, 1600);
      el.animate(
        [
          { transform: "translate(0,0) rotate(0) scale(.4)", opacity: 1 },
          { transform: "translate(" + x1 + "px," + y1 + "px) rotate(" + r / 2 + "deg) scale(1)", opacity: 1, offset: 0.35 },
          { transform: "translate(" + x2 + "px," + y2 + "px) rotate(" + r + "deg) scale(.9)", opacity: 0 },
        ],
        { duration: t, easing: "cubic-bezier(.2,.7,.4,1)", fill: "forwards" }
      ).onfinish = function () {
        this.effect.target.remove();
      };
    }
  }

  function wiggle(spot) {
    var host = spot.closest(".navbar-toggler") || spot.parentNode.querySelector(".nav-new-word");
    if (!host) return;
    host.classList.remove("nav-wiggle");
    void host.offsetWidth; // restart the CSS animation
    host.classList.add("nav-wiggle");
  }

  spots.forEach(function (spot) {
    (function loop(first) {
      setTimeout(
        function () {
          wiggle(spot);
          burst(spot);
          loop(false);
        },
        first ? rand(500, 1200) : calm.matches ? rand(2500, 5000) : rand(1500, 3500)
      );
    })(true);
  });
})();
