// Liquid Glass background: a live "multi-object tracking" scene in the empty
// space on both sides of the content (desktop only).
//
// Targets drift across the page and leave fading tracks. The mouse is a sensor:
// targets inside its field are detected (orange boxes, track IDs), get a velocity
// vector and an uncertainty ellipse, and steer gently away; false alarms
// (clutter) flicker inside the field. New targets are born at the edges and old
// ones die out, as in a multi-target filter.
//
// Performance: two small canvases, one per side, so nothing animates under the
// frosted glass sheet in the middle (its blur never has to be redrawn). At most
// 30 frames per second, 12 when the mouse is still, none when the tab is hidden.
// With "reduced motion" the drift is slower. Turn it off with
// `liquid_glass.background: false` in _config.yml.
(function () {
  "use strict";
  var body = document.body;
  if (!body || !body.hasAttribute("data-lg-scene") || !window.matchMedia) return;
  if (!matchMedia("(any-hover: hover) and (any-pointer: fine)").matches) return;
  var probe = document.createElement("canvas");
  if (!probe.getContext || !probe.getContext("2d")) return;

  // Targets always drift on their own. People who ask their system for less
  // motion get a slower, calmer drift instead of a frozen scene.
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0.5 : 1;
  var reduce = false;
  var DPR = Math.min(window.devicePixelRatio || 1, 1.5);
  var MIN_GUTTER = 40; // below this width per side there is no room, so the scene stays off
  var SENSOR = 140; // sensor radius in px
  var nextId = 1;

  var sides = ["left", "right"].map(function (name) {
    var c = document.createElement("canvas");
    c.className = "lg-scene lg-scene--" + name;
    c.setAttribute("aria-hidden", "true");
    body.appendChild(c);
    return { canvas: c, ctx: c.getContext("2d"), x: 0, w: 0, h: 0, want: 0, targets: [], clutter: [] };
  });

  // Colours come from the theme's CSS variables, so light and dark both follow along
  var col = {};
  function readColours() {
    var cs = getComputedStyle(body);
    function v(name, fallback) {
      var s = cs.getPropertyValue(name).trim();
      return s || fallback;
    }
    col.ink = v("--lg-scene-ink", "rgba(15,23,42,0.45)");
    col.trail = v("--lg-scene-trail", "rgba(15,23,42,0.22)");
    col.accent = v("--lg-accent", "#0060df");
    col.warm = v("--lg-warm", "#d17500");
    col.field = v("--lg-scene-field", "rgba(0,96,223,0.08)");
  }

  // --- Targets ---------------------------------------------------------------------
  var SHAPES = 6;
  // one marker outline per shape, centred on (x, y), about 8px across
  function marker(g, shape, x, y) {
    var r = 4,
      i,
      a;
    g.beginPath();
    if (shape === 0) {
      g.moveTo(x, y - r - 0.5);
      g.lineTo(x + r + 0.5, y);
      g.lineTo(x, y + r + 0.5);
      g.lineTo(x - r - 0.5, y);
      g.closePath();
    } else if (shape === 1) {
      g.rect(x - r + 0.5, y - r + 0.5, 2 * r - 1, 2 * r - 1);
    } else if (shape === 2) {
      g.moveTo(x, y - r - 0.5);
      g.lineTo(x + r + 0.5, y + r - 0.5);
      g.lineTo(x - r - 0.5, y + r - 0.5);
      g.closePath();
    } else if (shape === 3) {
      g.arc(x, y, r - 0.5, 0, Math.PI * 2);
    } else if (shape === 4) {
      for (i = 0; i < 6; i++) {
        a = (i * Math.PI) / 3;
        g[i ? "lineTo" : "moveTo"](x + Math.cos(a) * r, y + Math.sin(a) * r);
      }
      g.closePath();
    } else {
      for (i = 0; i < 10; i++) {
        a = -Math.PI / 2 + (i * Math.PI) / 5;
        var rr = i % 2 ? r * 0.45 : r + 1;
        g[i ? "lineTo" : "moveTo"](x + Math.cos(a) * rr, y + Math.sin(a) * rr);
      }
      g.closePath();
    }
  }

  function spawn(side, atEdge, fadeIn) {
    var t = {
      id: nextId++,
      x: Math.random() * side.w,
      y: Math.random() * side.h,
      vx: 0,
      vy: 0,
      trail: [],
      lastDrop: -1e9,
      life: atEdge || fadeIn ? 0 : 1,
      dying: false,
      seen: 0, // detection weight 0..1, smooths boxes in and out
      ttl: 40 + Math.random() * 80, // seconds until it dies out
      shape: (Math.random() * SHAPES) | 0, // marker: diamond, square, triangle, ring, hexagon, star
    };
    var speed = (14 + Math.random() * 18) * calm;
    var a = Math.random() * Math.PI * 2;
    if (atEdge) {
      // born at the top or bottom edge, heading inwards
      var top = Math.random() < 0.5;
      t.y = top ? -8 : side.h + 8;
      a = (top ? 0.5 : 1.5) * Math.PI + (Math.random() - 0.5) * 1.2;
    }
    t.vx = Math.cos(a) * speed;
    t.vy = Math.sin(a) * speed;
    side.targets.push(t);
    return t;
  }

  // one target splits into 2 or 3 that drift apart from the same spot
  function split(side, parent) {
    var n = Math.random() < 0.6 ? 1 : 2;
    var sp = Math.sqrt(parent.vx * parent.vx + parent.vy * parent.vy);
    var base = Math.atan2(parent.vy, parent.vx);
    for (var j = 0; j < n; j++) {
      var child = spawn(side, false, true);
      var a = base + (j === 0 ? 1 : -1) * (0.45 + Math.random() * 0.4);
      child.x = parent.x;
      child.y = parent.y;
      child.vx = Math.cos(a) * sp;
      child.vy = Math.sin(a) * sp;
      child.shape = parent.shape;
      child.life = 0.35;
    }
    // the parent bends the other way so the pieces separate
    var pa = base + (n === 1 ? -1 : 0) * (0.45 + Math.random() * 0.4);
    parent.vx = Math.cos(pa) * sp;
    parent.vy = Math.sin(pa) * sp;
  }

  function pick(ts) {
    var live = ts.filter(function (t) {
      return !t.dying && t.life > 0.9;
    });
    return live.length ? live[(Math.random() * live.length) | 0] : null;
  }

  function populate(side) {
    side.want = Math.max(8, Math.min(30, Math.round((side.w * side.h) / 16000)));
    side.targets = side.targets.filter(function (t) {
      return t.x <= side.w && t.y <= side.h + 40;
    });
    while (side.targets.length < side.want) spawn(side, false);
    if (side.targets.length > side.want) side.targets.length = side.want;
  }

  // --- Layout ----------------------------------------------------------------------
  var active = false;
  function layout() {
    var main = document.querySelector('div[role="main"]') || document.querySelector(".container");
    if (!main) return;
    var r = main.getBoundingClientRect();
    var vw = document.documentElement.clientWidth;
    var vh = window.innerHeight;
    var left = Math.floor(r.left) - 16;
    var right = Math.floor(vw - r.right) - 16;
    active = Math.min(left, right) >= MIN_GUTTER;
    body.classList.toggle("lg-scene-on", active);
    if (!active) return;
    sides[0].x = 0;
    sides[0].w = left;
    sides[1].x = vw - right;
    sides[1].w = right;
    sides.forEach(function (s) {
      s.h = vh;
      s.canvas.style.left = s.x + "px";
      s.canvas.style.width = s.w + "px";
      s.canvas.style.height = vh + "px";
      s.canvas.width = Math.round(s.w * DPR);
      s.canvas.height = Math.round(vh * DPR);
      s.ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
      populate(s);
    });
  }

  // --- Pointer (the sensor) --------------------------------------------------------
  var mx = -9999,
    my = -9999,
    lastMove = 0;
  window.addEventListener(
    "pointermove",
    function (e) {
      mx = e.clientX;
      my = e.clientY;
      lastMove = performance.now();
      if (reduce) redrawStill();
      else wake();
    },
    { passive: true },
  );
  document.documentElement.addEventListener("pointerleave", function () {
    mx = my = -9999;
  });

  // --- Simulation ------------------------------------------------------------------
  function step(side, dt, now) {
    var lx = mx - side.x;
    var ly = my;
    var ts = side.targets;
    for (var i = ts.length - 1; i >= 0; i--) {
      var t = ts[i];
      // near-constant velocity with a small random turn
      var turn = (Math.random() - 0.5) * 0.5 * dt;
      var c = Math.cos(turn),
        s = Math.sin(turn);
      var vx = t.vx * c - t.vy * s;
      t.vy = t.vx * s + t.vy * c;
      t.vx = vx;

      // the sensor field pushes targets away a little, so the mouse stirs the scene
      var dx = t.x - lx,
        dy = t.y - ly;
      var d2 = dx * dx + dy * dy;
      var inField = d2 < SENSOR * SENSOR;
      if (inField && d2 > 1) {
        var d = Math.sqrt(d2);
        var push = (1 - d / SENSOR) * 60 * dt;
        t.vx += (dx / d) * push;
        t.vy += (dy / d) * push;
      }
      // keep speed in a calm range
      var sp = Math.sqrt(t.vx * t.vx + t.vy * t.vy) || 0.1;
      var cap = (inField ? 60 : 32) * calm;
      if (sp > cap) {
        t.vx *= cap / sp;
        t.vy *= cap / sp;
      } else if (sp < 12 * calm) {
        t.vx *= (12 * calm) / sp;
        t.vy *= (12 * calm) / sp;
      }

      t.x += t.vx * dt;
      t.y += t.vy * dt;

      // side walls bounce, top and bottom let targets leave
      if (t.x < 4) {
        t.x = 4;
        t.vx = Math.abs(t.vx);
      } else if (t.x > side.w - 4) {
        t.x = side.w - 4;
        t.vx = -Math.abs(t.vx);
      }

      // past detections ("plots"), sparse so they read as a radar history, not a tail
      if (now - t.lastDrop > 650) {
        t.trail.push(t.x, t.y);
        if (t.trail.length > 10) t.trail.splice(0, 2);
        t.lastDrop = now;
      }

      t.seen += ((inField ? 1 : 0) - t.seen) * Math.min(1, dt * 8);
      t.ttl -= dt;
      if (t.ttl < 0 || t.y < -40 || t.y > side.h + 40) t.dying = true;
      t.life = Math.min(1, t.life + (t.dying ? -1 : 1) * dt * 0.8);
      if (t.dying && t.life <= 0) ts.splice(i, 1);
    }
    // births keep the count steady
    if (ts.length < side.want && Math.random() < dt * 0.8) spawn(side, true);

    // random events, as in a multi-target scene: a target appears out of the background,
    // one vanishes, or one splits into 2 or 3
    var room = side.want + 4 - ts.length;
    if (room > 0 && Math.random() < dt * 0.15) spawn(side, false, true);
    if (Math.random() < dt * (ts.length > side.want ? 0.25 : 0.08)) {
      var gone = pick(ts);
      if (gone) gone.dying = true;
    }
    if (room > 2 && Math.random() < dt * 0.1) {
      var parent = pick(ts);
      if (parent) split(side, parent);
    }

    // clutter: false alarms inside the sensor field
    var cl = side.clutter;
    if (lx > -SENSOR && lx < side.w + SENSOR && Math.random() < dt * 7) {
      var a = Math.random() * Math.PI * 2,
        rr = Math.sqrt(Math.random()) * SENSOR;
      cl.push({ x: lx + Math.cos(a) * rr, y: ly + Math.sin(a) * rr, age: 0 });
    }
    for (var k = cl.length - 1; k >= 0; k--) {
      cl[k].age += dt;
      if (cl[k].age > 0.7) cl.splice(k, 1);
    }
  }

  // --- Drawing ---------------------------------------------------------------------
  var CORNERS = [
    [-1, -1],
    [1, -1],
    [1, 1],
    [-1, 1],
  ];
  function draw(side, now) {
    var g = side.ctx;
    g.clearRect(0, 0, side.w, side.h);
    var lx = mx - side.x,
      ly = my;

    // sensor field: a faint disc, a dashed rim and a slow radar sweep
    if (lx > -SENSOR && lx < side.w + SENSOR) {
      g.fillStyle = col.field;
      g.beginPath();
      g.arc(lx, ly, SENSOR, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = col.accent;
      g.lineWidth = 1;
      g.globalAlpha = 0.45;
      g.setLineDash([3, 5]);
      g.stroke();
      g.setLineDash([]);
      var sweep = (now / 1400) % (Math.PI * 2);
      g.globalAlpha = 0.35;
      g.beginPath();
      g.moveTo(lx, ly);
      g.lineTo(lx + Math.cos(sweep) * SENSOR, ly + Math.sin(sweep) * SENSOR);
      g.stroke();
      g.globalAlpha = 1;
    }

    // clutter (false alarms): small orange crosses that fade out
    g.strokeStyle = col.warm;
    g.lineWidth = 1;
    side.clutter.forEach(function (c) {
      g.globalAlpha = Math.max(0, 0.8 - c.age);
      g.beginPath();
      g.moveTo(c.x - 2.5, c.y - 2.5);
      g.lineTo(c.x + 2.5, c.y + 2.5);
      g.moveTo(c.x + 2.5, c.y - 2.5);
      g.lineTo(c.x - 2.5, c.y + 2.5);
      g.stroke();
    });
    g.globalAlpha = 1;

    side.targets.forEach(function (t) {
      var life = Math.max(0, t.life);
      var det = t.seen > 0.5;
      // past detections: small "+" plots, spaced apart and fading, with no line joining them
      var n = t.trail.length / 2;
      g.strokeStyle = det ? col.accent : col.trail;
      g.lineWidth = 1;
      g.beginPath();
      for (var i = 0; i < n; i++) {
        var px = t.trail[2 * i],
          py = t.trail[2 * i + 1];
        g.moveTo(px - 2, py);
        g.lineTo(px + 2, py);
        g.moveTo(px, py - 2);
        g.lineTo(px, py + 2);
      }
      g.globalAlpha = life * 0.55;
      g.stroke();
      // the target itself: a small hollow marker of its own shape (filled when tracked)
      g.globalAlpha = life;
      g.strokeStyle = det ? col.accent : col.ink;
      g.lineWidth = 1.2;
      marker(g, t.shape, t.x, t.y);
      if (det) {
        g.fillStyle = col.accent;
        g.fill();
      }
      g.stroke();

      if (t.seen > 0.05) {
        var a = life * t.seen;
        // gate: a dashed circle around the target
        g.globalAlpha = a * 0.6;
        g.strokeStyle = col.accent;
        g.lineWidth = 1;
        g.setLineDash([2, 3]);
        g.beginPath();
        g.arc(t.x, t.y, 14, 0, Math.PI * 2);
        g.stroke();
        // predicted position one second ahead: a dashed line to a small ring
        var ex = t.x + t.vx,
          ey = t.y + t.vy;
        g.globalAlpha = a * 0.8;
        g.beginPath();
        g.moveTo(t.x, t.y);
        g.lineTo(ex, ey);
        g.stroke();
        g.setLineDash([]);
        g.beginPath();
        g.arc(ex, ey, 2.5, 0, Math.PI * 2);
        g.stroke();
        // detection box: orange corner brackets
        g.globalAlpha = a;
        var b = 9,
          k = 4;
        g.strokeStyle = col.warm;
        g.lineWidth = 1.4;
        g.beginPath();
        CORNERS.forEach(function (q) {
          var cx = t.x + q[0] * b,
            cy = t.y + q[1] * b;
          g.moveTo(cx, cy - q[1] * k);
          g.lineTo(cx, cy);
          g.lineTo(cx - q[0] * k, cy);
        });
        g.stroke();
        // track label
        g.fillStyle = col.warm;
        g.font = "600 10px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
        g.fillText("T" + t.id, t.x + b + 3, t.y - b + 2);
      }
    });
    g.globalAlpha = 1;
  }

  // --- Loop ------------------------------------------------------------------------
  var running = false,
    last = 0,
    lastScroll = -1e9;
  window.addEventListener(
    "scroll",
    function () {
      lastScroll = performance.now();
    },
    { passive: true }
  );
  function frame(now) {
    if (document.hidden || !active) {
      running = false;
      return;
    }
    var moving = now - lastMove < 2500;
    var interval = moving ? 1000 / 30 : 1000 / 12;
    // while the page scrolls, give the frames to the scroll and redraw after it
    if (now - lastScroll < 200) interval = 1000 / 4;
    if (!last || now - last >= interval) {
      var dt = last ? Math.min(0.1, (now - last) / 1000) : 1 / 30;
      last = now;
      for (var i = 0; i < sides.length; i++) {
        step(sides[i], dt, now);
        draw(sides[i], now);
      }
    }
    requestAnimationFrame(frame);
  }
  function wake() {
    if (reduce || running || !active || document.hidden) return;
    running = true;
    last = 0;
    requestAnimationFrame(frame);
  }

  function warmUp(seconds) {
    // simulate a little history, so tracks are visible from the first frame
    var now = performance.now() - seconds * 1000;
    sides.forEach(function (s) {
      for (var i = 0; i < seconds * 10; i++) step(s, 0.1, now + i * 100);
    });
  }
  // Reduced motion: nothing drifts, but the sensor still marks the targets
  // under the mouse, redrawn at most once per frame while it moves
  var stillQueued = false;
  function redrawStill() {
    if (stillQueued || !active) return;
    stillQueued = true;
    requestAnimationFrame(function () {
      stillQueued = false;
      sides.forEach(function (s) {
        var lx = mx - s.x;
        s.targets.forEach(function (t) {
          var dx = t.x - lx,
            dy = t.y - my;
          t.seen = dx * dx + dy * dy < SENSOR * SENSOR ? 1 : 0;
        });
        s.clutter.length = 0;
        draw(s, 0);
      });
    });
  }

  function staticFrame() {
    if (!active) return;
    var now = performance.now();
    sides.forEach(function (s) {
      draw(s, now);
    });
  }

  var resizeTimer = 0;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      layout();
      if (reduce) staticFrame();
      else wake();
    }, 150);
  });
  document.addEventListener("visibilitychange", wake);

  // Light/dark switches change the colours
  new MutationObserver(function () {
    readColours();
    if (reduce) staticFrame();
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  readColours();
  layout();
  warmUp(4);
  if (reduce) staticFrame();
  else {
    lastMove = performance.now();
    wake();
  }
})();

// Scroll progress line: keep it on the straight part of the navbar capsule's bottom edge,
// so it never runs past the rounded ends (al-folio draws it across the whole window).
(function () {
  "use strict";
  var bar = document.getElementById("progress");
  var cap = document.querySelector("#navbar.fixed-top > .container");
  if (!bar || !cap || !document.body.classList.contains("liquid-glass")) return;
  var root = document.documentElement.style;
  var queued = false;
  function place() {
    queued = false;
    var r = cap.getBoundingClientRect();
    var radius = parseFloat(getComputedStyle(cap).borderBottomLeftRadius) || 0;
    var inset = Math.min(radius, r.height / 2);
    root.setProperty("--lg-progress-top", Math.round(r.bottom - 4) + "px");
    root.setProperty("--lg-progress-left", Math.round(r.left + inset) + "px");
    root.setProperty("--lg-progress-width", Math.max(0, Math.round(r.width - 2 * inset)) + "px");
    bar.classList.add("lg-progress-placed");
  }
  function queue() {
    if (!queued) {
      queued = true;
      requestAnimationFrame(place);
    }
  }
  place();
  window.addEventListener("resize", queue);
  window.addEventListener("load", queue);
  if (window.ResizeObserver) new ResizeObserver(queue).observe(cap);
})();
