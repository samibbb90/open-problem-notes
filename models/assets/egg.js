/* The ellipsoid with its lines of curvature turns on its shelf.  Without this file the page shows the still picture. */
"use strict";
(() => {
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), RAD = Math.PI / 180;
  const once = name => { try { const seen = sessionStorage.getItem(name); sessionStorage.setItem(name, "1"); return !seen; } catch { return true; } };
  const whenSeen = (element, start) => new IntersectionObserver((entries, watch) => {
    if (entries.some(e => e.isIntersecting)) { watch.disconnect(); start(); }
  }, {threshold: .5}).observe(element);

  for (const place of document.querySelectorAll("[data-egg]")) {
    const d = JSON.parse(place.querySelector("script").textContent), [A, B, C] = d.axes, svg = place.querySelector("svg");
    const [ground, fields, rim, spots] = svg.querySelectorAll("path"), {sin, cos, sqrt, PI} = Math, K = d.scale;
    /* lines at equal steps of the conformal parameters: see egg.py */
    const u = s => B * B + (A * A - B * B) * sin(s) ** 2, v = t => C * C + (B * B - C * C) * sin(t) ** 2;
    const lines = (f, top, n) => {
      const m = 1500, h = top / m, sum = [0], out = [];
      for (let i = 0; i < m; i++) sum.push(sum[i] + h / 6 * (f(i * h) + 4 * f((i + .5) * h) + f((i + 1) * h)));
      for (let i = 0, j = 0; i <= n; i++) { const goal = sum[m] * i / n; while (j < m - 1 && sum[j + 1] < goal) j++; out.push(h * (j + (goal - sum[j]) / (sum[j + 1] - sum[j]))); }
      return out;
    };
    const S = lines(s => sqrt(u(s) / (u(s) - C * C)), PI, d.rings), T = lines(t => sqrt(v(t) / (A * A - v(t))), 2 * PI, d.spokes), k = A * A - C * C;
    const point = (s, t) => [A * cos(s) * sqrt((A * A - v(t)) / k), B * sin(s) * cos(t), C * sin(t) * sqrt((u(s) - C * C) / k)];
    const dark = [], n = 5, mix = (a, b, i) => a + (b - a) * i / n;
    for (let i = 0; i < d.rings; i++) for (let j = 0; j < d.spokes; j++) if ((i + j) % 2) {
      const q = [], [a, b, c, e] = [S[i], S[i + 1], T[j], T[j + 1]];
      for (let m = 0; m < n; m++) q.push(point(mix(a, b, m), c));
      for (let m = 0; m < n; m++) q.push(point(b, mix(c, e, m)));
      for (let m = 0; m < n; m++) q.push(point(mix(b, a, m), e));
      for (let m = 0; m < n; m++) q.push(point(a, mix(e, c, m)));
      dark.push(q);
    }
    const umbilics = [point(0, PI / 2), point(0, 3 * PI / 2), point(PI, PI / 2), point(PI, 3 * PI / 2)];
    const [ta, th, tr] = d.view.map(w => w * RAD);
    /* rows of M: right, up, towards the eye */
    const rolled = (x, y) => [x.map((c, i) => c * cos(tr) - y[i] * sin(tr)), x.map((c, i) => c * sin(tr) + y[i] * cos(tr))];
    const [m0, m1] = rolled([cos(ta), -sin(ta), 0], [sin(ta) * sin(th), cos(ta) * sin(th), cos(th)]), m2 = [-sin(ta) * cos(th), -cos(ta) * cos(th), sin(th)];
    let M = [m0, m1, m2];
    const spin = (angle, i, j) => { const c = cos(angle), s = sin(angle), a = M[i], b = M[j]; M = M.slice(); M[i] = a.map((x, w) => x * c + b[w] * s); M[j] = b.map((x, w) => x * c - a[w] * s); };
    const draw = () => {
      const [X, Y, Z] = M, tall = Math.hypot(A * Y[0], B * Y[1], C * Y[2]), cx = 1000, cy = d.base - K * tall;
      const x = p => Math.round(cx + K * (p[0] * X[0] + p[1] * X[1] + p[2] * X[2])), y = p => Math.round(cy - K * (p[0] * Y[0] + p[1] * Y[1] + p[2] * Y[2]));
      const g = [Z[0] / A / A, Z[1] / B / B, Z[2] / C / C], seen = p => p[0] * g[0] + p[1] * g[1] + p[2] * g[2];
      let out = "";
      for (const q of dark) {
        const s = q.map(seen);
        if (Math.max(...s) <= 0) continue;
        let part = "";
        for (let i = 0; i < q.length; i++) {
          const j = (i + 1) % q.length;
          if (s[i] >= 0) part += x(q[i]) + " " + y(q[i]) + " ";
          if (s[i] < 0 !== s[j] < 0) {                        /* the field goes over the horizon */
            const t = s[i] / (s[i] - s[j]), p = q[i].map((c, w) => c + t * (q[j][w] - c)), l = Math.hypot(p[0] / A, p[1] / B, p[2] / C), r = p.map(c => c / l);
            part += x(r) + " " + y(r) + " ";
          }
        }
        out += "M" + part.trim() + "z";
      }
      let edge = "";
      for (let i = 0; i < 90; i++) {
        const a = i * PI / 45, w = X.map((c, j) => c * cos(a) + Y[j] * sin(a)), e = [w[0] * A, w[1] * B, w[2] * C], l = Math.hypot(...e), p = [A * e[0] / l, B * e[1] / l, C * e[2] / l];
        edge += (i ? " " : "M") + x(p) + " " + y(p);
      }
      ground.setAttribute("d", edge + "z"); rim.setAttribute("d", edge + "z"); fields.setAttribute("d", out);
      spots.setAttribute("d", umbilics.filter(p => seen(p) > 0).map(p => `M${x(p) - d.spot} ${y(p)}a${d.spot} ${d.spot} 0 1 0 ${2 * d.spot} 0a${d.spot} ${d.spot} 0 1 0-${2 * d.spot} 0z`).join(""));
    };
    let hold = null, running = 0, speed = [0, 0];
    const glide = () => { spin(speed[0], 2, 0); spin(speed[1], 1, 2); speed = speed.map(w => w * .94); draw(); if (Math.abs(speed[0]) + Math.abs(speed[1]) > 8e-4) running = requestAnimationFrame(glide); };
    place.addEventListener("pointerdown", e => { if (e.button) return; cancelAnimationFrame(running); hold = [e.clientX, e.clientY]; speed = [0, 0]; place.setPointerCapture(e.pointerId); });
    place.addEventListener("pointermove", e => {
      if (!hold) return;
      const f = 1.9 / place.clientWidth, dx = (e.clientX - hold[0]) * f, dy = (e.clientY - hold[1]) * f;
      hold = [e.clientX, e.clientY]; speed = [dx, dy].map(w => Math.max(-.06, Math.min(.06, w))); spin(dx, 2, 0); spin(dy, 1, 2); draw();
    });
    for (const kind of ["pointerup", "pointercancel"]) place.addEventListener(kind, () => { if (hold) { hold = null; if (!calm.matches) running = requestAnimationFrame(glide); } });
    place.addEventListener("keydown", e => {
      const turn = {ArrowLeft: [-.09, 0], ArrowRight: [.09, 0], ArrowUp: [0, -.09], ArrowDown: [0, .09]}[e.key];
      if (turn) { e.preventDefault(); cancelAnimationFrame(running); spin(turn[0], 2, 0); spin(turn[1], 1, 2); draw(); }
    });
    place.tabIndex = 0;
    place.setAttribute("role", "group");
    place.setAttribute("aria-label", "The egg with its lines of curvature. The arrow keys turn it.");
    place.classList.add("alive");
    for (const hint of place.closest("section").querySelectorAll(".hint")) hint.hidden = false;
    if (!calm.matches && once("turned")) {                     /* one quiet turn at the first visit, ending in the still picture */
      const still = M;
      whenSeen(place, () => {
        let begin = 0;
        const next = now => {
          if (hold) return;
          begin ||= now;
          const p = Math.min(1, (now - begin) / 2400), rest = (1 - p) ** 3;
          M = still; spin(-1.1 * rest, 2, 0); draw();
          if (p < 1) running = requestAnimationFrame(next);
        };
        running = requestAnimationFrame(next);
      });
    }
  }
})();
