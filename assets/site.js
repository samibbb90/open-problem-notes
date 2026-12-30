/* Everything here is an extra: the pages are complete without it.
   1. Light or dark: the reader may choose what the system setting does not show.
   2. The ellipsoid of note 29 can be turned, and the lamp follows the pointer.
   3. On screens with large pixels the plates are drawn finer than the browser does it.
   4. A small plate in the overview turns over under the pointer. */
(function () {
  "use strict";
  var root = document.documentElement, dark = matchMedia("(prefers-color-scheme: dark)"), still = matchMedia("(prefers-reduced-motion: reduce)");
  var listeners = [];
  /* true if the dark version is shown.  "print" and "plate" are the stored names, also for the other version of the site */
  function night() { var s = root.dataset.sheet; return s ? s === "plate" : dark.matches; }

  /* ---- 1. light or dark ---- */
  function show() {
    var chosen = root.dataset.sheet;
    document.querySelectorAll("source[srcset$='-night.svg']").forEach(function (s) {
      var when = s.dataset.when;                              // a picture that is only for narrow screens
      s.media = chosen ? (chosen === "plate" ? when || "all" : "not all") : (when ? when + " and " : "") + "(prefers-color-scheme: dark)";
    });
    document.querySelectorAll(".lamp button").forEach(function (b) {
      b.setAttribute("aria-pressed", String((b.dataset.sheet === "plate") === night()));
    });
    document.querySelectorAll("meta[name=theme-color]").forEach(function (m) {
      m.dataset.own = m.dataset.own || m.content;
      m.content = chosen ? (night() ? "#15110E" : "#F4F6F5") : m.dataset.own;
    });
    listeners.forEach(function (f) { f(); });
  }
  document.querySelectorAll(".lamp").forEach(function (p) {
    p.hidden = false;
    p.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b || (b.dataset.sheet === "plate") === night()) return;
      var turn = function () {
        if ((b.dataset.sheet === "plate") === dark.matches) delete root.dataset.sheet; else root.dataset.sheet = b.dataset.sheet;
        try { if (root.dataset.sheet) localStorage.setItem("sheet", root.dataset.sheet); else localStorage.removeItem("sheet"); } catch (x) {}
        show();
      };
      if (document.startViewTransition && !still.matches) document.startViewTransition(turn); else turn();
    });
  });
  dark.addEventListener("change", show);
  show();

  /* ---- 2. the ellipsoid: the same formulas as in plates-a/egg.py and plates-a/engrave.py ---- */
  function Egg(rings, samples) {
    var a = 1.62, b = 1.24, c = 1, k = a * a - c * c, A2 = a * a, B2 = b * b, C2 = c * c;
    var u = function (s) { return B2 + (A2 - B2) * Math.pow(Math.sin(s), 2); }, v = function (t) { return C2 + (B2 - C2) * Math.pow(Math.sin(t), 2); };
    var gu = function (s) { return 2 * Math.sqrt(u(s) / (u(s) - C2)); }, gv = function (t) { return 2 * Math.sqrt(v(t) / (A2 - v(t))); };
    function table(f, top) {
      var n = 1500, h = top / n, sum = 0, out = [0];
      for (var i = 0; i < n; i++) { sum += h / 6 * (f(i * h) + 4 * f((i + .5) * h) + f((i + 1) * h)); out.push(sum); }
      return { at: out, h: h };
    }
    function invert(t, x) {
      var lo = 0, hi = t.at.length - 1;
      while (hi - lo > 1) { var m = (lo + hi) >> 1; if (t.at[m] <= x) lo = m; else hi = m; }
      return t.h * (lo + (x - t.at[lo]) / (t.at[hi] - t.at[lo]));
    }
    var S = table(gu, Math.PI), T = table(gv, 2 * Math.PI), top = S.at[S.at.length - 1], round = T.at[T.at.length - 1];
    var du = top / rings, spokes = 4 * Math.max(1, Math.round(round / du / 4)), dv = round / spokes, lines = [];
    function frame(s, t, which) {
      var ss = Math.sin(s), cs = Math.cos(s), st = Math.sin(t), ct = Math.cos(t), p = Math.sqrt((A2 - v(t)) / k), q = Math.sqrt((u(s) - C2) / k);
      var P = [a * cs * p, b * ss * ct, c * st * q], n = [P[0] / A2, P[1] / B2, P[2] / C2], l = Math.hypot(n[0], n[1], n[2]);
      var dq = (A2 - B2) * ss * cs / k / q, dp = -(B2 - C2) * st * ct / k / p, g = 1 / gu(s), h = 1 / gv(t);
      var U = [-a * ss * p * g, b * cs * ct * g, c * st * dq * g], V = [a * cs * dp * h, -b * ss * st * h, c * ct * q * h];
      var along = which ? U : V, across = which ? V : U, gap = which ? dv : du;
      return [P[0], P[1], P[2], n[0] / l, n[1] / l, n[2] / l, along[0], along[1], along[2], across[0] * gap, across[1] * gap, across[2] * gap];
    }
    function line(which, f) {
      var d = new Float32Array((samples + 1) * 12);
      for (var j = 0; j <= samples; j++) d.set(f(j / samples), 12 * j);
      lines.push({ which: which, d: d });
    }
    for (var i = 0; i < rings; i++) (function (s) { line(0, function (x) { return frame(s, 2 * Math.PI * x, 0); }); })(invert(S, (i + .5) * du));
    for (i = 0; i < spokes; i++) (function (t) { line(1, function (x) { return frame(Math.PI * Math.min(1 - 1e-6, Math.max(1e-6, x)), t, 1); }); })(invert(T, (i + .5) * dv));
    this.lines = lines; this.n = samples; this.a = a;
    this.reach = function (R, i) { return Math.hypot(a * R[i], b * R[i + 1], c * R[i + 2]); };        // half the width (i = 0) or height (i = 3) in the picture
    this.outline = function (R, w) {                         // its farthest point in the direction w of the picture
      var x = Math.cos(w), y = Math.sin(w), v = [0, 1, 2].map(function (i) { return [a, b, c][i] * (x * R[i] + y * R[3 + i]); }), l = Math.hypot(v[0], v[1], v[2]);
      return [(a * v[0] * R[0] + b * v[1] * R[1] + c * v[2] * R[2]) / l, (a * v[0] * R[3] + b * v[1] * R[4] + c * v[2] * R[5]) / l];
    };
    this.umbilics = [[0, 1], [0, 3], [1, 1], [1, 3]].map(function (w) { return frame(w[0] ? Math.PI - 1e-5 : 1e-5, w[1] * Math.PI / 2 + 1e-5, 0); });
  }
  function view(turn, tilt, roll) {                          // rows: right, up, towards the eye
    var r = Math.PI / 180, a = turn * r, b = tilt * r, c = roll * r, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
    var X = [ca, -sa, 0], Y = [cb * sa, cb * ca, -sb], Z = [sb * sa, sb * ca, cb], mix = function (p, q, s, t) { return [0, 1, 2].map(function (i) { return p[i] * s + q[i] * t; }); };
    return mix(X, Z, cc, -sc).concat(mix(X, Z, sc, cc), Y.map(function (y) { return -y; }));
  }
  function unit(v) { var l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
  var LAMP = unit([-0.46, 0.62, 0.64]), STEP = 1.13, WIDEST = 9;

  function draw(ctx, egg, R, L, cx, cy, scale, dim, ink) {   // widths are given for a drawing of 720 or 540 units; `dim` holds them
    var classes = [], n = egg.n, d, o, i, j, l;
    for (l = 0; l < egg.lines.length; l++) {
      d = egg.lines[l].d; var which = egg.lines[l].which, last = -1, x0 = 0, y0 = 0, w0 = 0, path = null;
      for (j = 0; j <= n; j++) {
        o = 12 * j;
        var nz = R[6] * d[o + 3] + R[7] * d[o + 4] + R[8] * d[o + 5];
        if (nz <= 0) { last = -1; w0 = 0; continue; }
        var nx = R[0] * d[o + 3] + R[1] * d[o + 4] + R[2] * d[o + 5], ny = R[3] * d[o + 3] + R[4] * d[o + 4] + R[5] * d[o + 5];
        var light = nx * L[0] + ny * L[1] + nz * L[2], s, edge = 1 - Math.min(1, nz), cover;
        if (dim.night) {
          s = .92 * Math.pow(.5 + .5 * light, 3) + .10 * Math.pow(Math.max(0, light), 14);
          i = Math.min(1, Math.max(0, (light - .75) / -1.35));
          s = Math.min(1, s + .16 * Math.pow(edge, 2.2) * i * i * (3 - 2 * i) + .035);
          cover = which ? .42 * Math.pow(Math.max(0, (s - .24) / .76), 1.3) : .50 * s;
        } else {
          s = 1 - Math.pow(.5 + .5 * light, 2.1);
          s += .30 * (1 - s) * edge * edge * edge;
          var e = Math.min(1, Math.max(0, (light - .05) / -1)), f = Math.min(1, Math.max(0, (nz - .75) / -.7));
          s = Math.min(1, Math.max(0, s - .36 * e * e * (3 - 2 * e) * f * f * (3 - 2 * f)));
          cover = which ? .50 * Math.pow(Math.max(0, (s - .36) / .64), 1.35) : .52 * Math.pow(Math.max(0, (s - .006) / .994), 1.12);
        }
        var tx = R[0] * d[o + 6] + R[1] * d[o + 7] + R[2] * d[o + 8], ty = R[3] * d[o + 6] + R[4] * d[o + 7] + R[5] * d[o + 8];
        var ax = R[0] * d[o + 9] + R[1] * d[o + 10] + R[2] * d[o + 11], ay = R[3] * d[o + 9] + R[4] * d[o + 10] + R[5] * d[o + 11];
        var space = scale * Math.abs(ax * ty - ay * tx) / (Math.hypot(tx, ty) || 1e-9), w = cover * space;
        if (w > 0 && w < dim.least) w = Math.min(Math.max(w, .5 * space), dim.least * Math.pow(w / dim.least, .4));
        if (nz < .17) w *= Math.pow(nz / .17, .55);
        var x = cx + scale * (R[0] * d[o] + R[1] * d[o + 1] + R[2] * d[o + 2]), y = cy - scale * (R[3] * d[o] + R[4] * d[o + 1] + R[5] * d[o + 2]);
        if (w > dim.thin && w0 > dim.thin) {
          var c = Math.round(Math.log((w + w0) / 2 / dim.thin) / Math.log(STEP));
          path = classes[c] || (classes[c] = new Path2D());
          if (c !== last) path.moveTo(x0, y0);
          path.lineTo(x, y);
          last = c;
        } else last = -1;
        x0 = x; y0 = y; w0 = w;
      }
    }
    ctx.strokeStyle = ink.line; ctx.lineJoin = "round"; ctx.lineCap = "butt";
    for (i = 0; i < classes.length; i++) if (classes[i]) { ctx.lineWidth = dim.thin * Math.pow(STEP, i); ctx.stroke(classes[i]); }
    ctx.fillStyle = ink.mark;
    egg.umbilics.forEach(function (u) {
      if (R[6] * u[3] + R[7] * u[4] + R[8] * u[5] <= 0) return;
      ctx.beginPath(); ctx.arc(cx + scale * (R[0] * u[0] + R[1] * u[1] + R[2] * u[2]), cy - scale * (R[3] * u[0] + R[4] * u[1] + R[5] * u[2]), dim.dot, 0, 7); ctx.fill();
    });
  }

  /* The still plate stays until the reader comes to it; then the canvas takes its place, line by line the same. */
  function wait(figure) {
    var picture = figure.querySelector("picture");
    if (!picture || !window.Path2D || !window.PointerEvent) return;
    var hint = figure.querySelector(".hint");
    if (hint) { hint.hidden = false; hint.textContent = !matchMedia("(hover: hover)").matches ? "Drag the body sideways to turn it." : still.matches ? "Drag the body to turn it, or use the arrow keys." : "The lamp follows the pointer. Drag the body to turn it."; }
    if (!window.IntersectionObserver) { turning(figure); return; }
    var seen = new IntersectionObserver(function (e) {
      if (e.some(function (x) { return x.isIntersecting; })) { seen.disconnect(); turning(figure); }
    }, { threshold: .3 });
    seen.observe(picture);
  }

  function turning(figure) {
    var picture = figure.querySelector("picture"), img = figure.querySelector("img");
    var q = figure.dataset.egg.split(" ").map(Number), size = q[0], rings = q[1];       // the units of the drawing, the number of lines
    var egg = new Egg(rings, 150), R = view(-62, 3, -32), home = R.slice(), lamp = LAMP.slice(), want = LAMP, moving = false, spin = [0, 0], start = 0;
    var canvas = document.createElement("canvas"), ctx = canvas.getContext("2d"), M = 1.13;         // the canvas is larger than the picture: a turned body needs room
    canvas.tabIndex = 0;
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", img.alt + " The arrow keys turn it.");
    canvas.className = "turning";
    img.setAttribute("aria-hidden", "true");                  // the canvas says the same
    function measure() {
      var box = picture.getBoundingClientRect(), unitsWide = +img.getAttribute("width"), k = box.width / unitsWide;
      if (!box.width) return;
      canvas.side = k * size * M;
      canvas.k = k;
      canvas.style.width = canvas.style.height = canvas.side + "px";
      canvas.style.left = (box.width - canvas.side) / 2 + "px";
      canvas.style.top = (box.height - canvas.side) / 2 + "px";
      canvas.dpr = Math.min(3, Math.max(2, window.devicePixelRatio || 1));
      canvas.width = canvas.height = Math.round(canvas.side * canvas.dpr);
      paint();
    }
    function paint() {
      if (!canvas.k) return;
      var dim = { night: night(), least: size > 600 ? .55 : .75, thin: size > 600 ? .30 : .36, dot: size > 600 ? 4.4 : 4 };
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      var z = canvas.dpr * canvas.k;
      ctx.setTransform(z, 0, 0, z, 0, 0);
      var fit = Math.min(1, 1.06 * egg.reach(home, 0) / egg.reach(R, 0), 1.1 * egg.reach(home, 3) / egg.reach(R, 3));      // the turned body keeps to its place
      var scale = size * .5 / egg.a * fit, mid = size * M / 2, rim = [];
      draw(ctx, egg, R, lamp, mid, mid, scale, dim, dim.night ? { line: "#E0AC88", mark: "#FF6B4A" } : { line: "#13233A", mark: "#B3261E" });
      for (var i = 0; i < 40; i++) {                         // links beside the body stay free: the canvas ends at its outline
        var q = egg.outline(R, i * Math.PI / 20), far = 1 + 5 / scale / Math.hypot(q[0], q[1]);
        rim.push(((mid + scale * far * q[0]) * canvas.k).toFixed(1) + "px " + ((mid - scale * far * q[1]) * canvas.k).toFixed(1) + "px");
      }
      canvas.style.clipPath = "polygon(" + rim.join(",") + ")";
    }
    function rotate(dx, dy) {                                // about the upright and the level axis of the picture
      var cx = Math.cos(dx), sx = Math.sin(dx), cy = Math.cos(dy), sy = Math.sin(dy), i, r, e, u;
      for (i = 0; i < 3; i++) {
        r = R[i] * cx + R[6 + i] * sx; e = R[6 + i] * cx - R[i] * sx;
        u = R[3 + i] * cy - e * sy; e = e * cy + R[3 + i] * sy;
        R[i] = r; R[3 + i] = u; R[6 + i] = e;
      }
    }
    function loop(now) {
      var busy = false, i, gap = 0;
      if (start) {                                           // once, at the beginning, the lamp swings a little
        var t = (now - start) / 2300;
        if (t < 1) { var a = .95 * Math.sin(2 * Math.PI * t) * (1 - t); want = unit([LAMP[0] * Math.cos(a) + LAMP[1] * Math.sin(a) + a * .5, LAMP[1] * Math.cos(a) - LAMP[0] * Math.sin(a), LAMP[2]]); busy = true; }
        else { start = 0; want = LAMP; }
      }
      for (i = 0; i < 3; i++) { gap += Math.abs(want[i] - lamp[i]); lamp[i] += (want[i] - lamp[i]) * (still.matches ? 1 : .16); }
      lamp = unit(lamp);
      if (gap > .004) busy = true;
      if (!held && (Math.abs(spin[0]) > .0004 || Math.abs(spin[1]) > .0004)) { rotate(spin[0], spin[1]); spin = [spin[0] * .9, spin[1] * .9]; busy = true; }
      paint();
      if (busy) requestAnimationFrame(loop); else moving = false;
    }
    function wake() { if (!moving) { moving = true; requestAnimationFrame(loop); } }
    var held = false, x = 0, y = 0;
    canvas.addEventListener("pointerdown", function (e) { held = true; start = 0; x = e.clientX; y = e.clientY; spin = [0, 0]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", function (e) {
      if (!held) return;
      var f = 2.4 / canvas.side, dx = (e.clientX - x) * f, dy = (e.clientY - y) * f;
      x = e.clientX; y = e.clientY;
      if (e.pointerType === "touch") dy = 0;                 // a finger moves the page up and down
      rotate(dx, dy); spin = still.matches ? [0, 0] : [dx, dy]; wake();
    });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(function (n) { canvas.addEventListener(n, function () { if (held) { held = false; wake(); } }); });
    canvas.addEventListener("keydown", function (e) {
      var s = .12, m = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[e.key];
      if (m) { rotate(m[0], m[1]); start = 0; wake(); e.preventDefault(); }
      else if (e.key === "Home") { R = home.slice(); wake(); e.preventDefault(); }
    });
    (figure.closest(".opening") || figure).addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch" || held || still.matches) return;
      var b = canvas.getBoundingClientRect(), u = (e.clientX - b.left) / b.width * 2 - 1, v = 1 - (e.clientY - b.top) / b.height * 2, l = Math.hypot(u, v);
      if (l > 1.6) { u *= 1.6 / l; v *= 1.6 / l; }
      start = 0; want = unit([u * .95, v * .95, .55]); wake();
    });
    (figure.closest(".opening") || figure).addEventListener("pointerleave", function () { want = LAMP; wake(); });
    listeners.push(paint);
    picture.appendChild(canvas);
    measure();
    picture.classList.add("live");
    if (window.ResizeObserver) new ResizeObserver(measure).observe(picture); else window.addEventListener("resize", measure);
    if (!still.matches) { start = performance.now() + 500; setTimeout(wake, 500); }
  }

  /* ---- 3. finer lines on screens with large pixels ---- */
  function finer(img) {
    if ((window.devicePixelRatio || 1) > 1.4 || img.closest("[data-egg]")) return;
    var canvas = document.createElement("canvas"), ctx = canvas.getContext("2d"), parent = img.parentElement;
    canvas.setAttribute("aria-hidden", "true");
    canvas.className = "finer";
    function paint() {
      var b = img.getBoundingClientRect();
      if (!b.width || !img.complete || !img.naturalWidth) return;
      canvas.width = Math.round(b.width * 2); canvas.height = Math.round(b.height * 2);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      parent.appendChild(canvas);
      parent.classList.add("live");
    }
    img.addEventListener("load", paint);
    if (img.complete) paint();
  }

  /* ---- 4. print and copper plate of the small pictures ---- */
  if (matchMedia("(hover: hover)").matches) document.querySelectorAll(".grid a").forEach(function (a) {
    var box = a.querySelector(".small"), front = box && box.querySelector("img"), back;
    if (!front) return;
    a.addEventListener("pointerenter", function () {
      var want = night(), image;                              // by day the plate, at night the print
      if (back && back.night !== want) return;
      if (back) return;
      image = new Image();
      image.src = front.src.replace(/(?:-night)?\.svg$/, want ? ".svg" : "-night.svg");
      image.alt = "";
      image.className = "back";
      image.style.background = want ? "#F4F6F5" : "#15110E";
      back = { night: want };
      image.decode().then(function () { box.appendChild(image); }, function () { back = null; });
    });
    listeners.push(function () { var o = box.querySelector(".back"); if (o) o.remove(); back = null; });
  });

  addEventListener("load", function () {
    document.querySelectorAll("[data-egg]").forEach(wait);
    document.querySelectorAll("picture > img[src$='.svg']").forEach(finer);
  });
})();
