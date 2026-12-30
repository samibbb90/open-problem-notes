/* The circle that holds the same share of two countries.  The circles for 1 to 99 percent are computed in make-d/globe.py; here they are only drawn. */
"use strict";
(() => {
  const {sin, cos, hypot, atan2, ceil, PI} = Math, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  for (const place of document.querySelectorAll("[data-circle]")) {
    const d = JSON.parse(place.querySelector("script").textContent), section = place.closest("section"), ruler = section.querySelector(".ruler"), input = ruler.querySelector("input");
    const inside = [place.querySelector(".inside"), place.querySelector("clipPath path")], line = place.querySelector(".rim"), sh = sin(d.height * PI / 180), ch = cos(d.height * PI / 180);
    const look = ([x, y, z]) => [x, y * sh + z * ch, z * sh - y * ch], at = p => (1000 + 900 * p[0]).toFixed(1) + " " + (1060 - 900 * p[1]).toFixed(1);
    const draw = share => {
      const [cx, cy, cz, t] = d.caps[share - 1], c = [cx, cy, cz], e = look(c), r = Math.sqrt(1 - t * t), n = 180;
      let u = cross(c, [.31, .57, .76]); const l = hypot(...u); u = u.map(x => x / l); const v = cross(c, u);
      const rim = Array.from({length: n}, (_, k) => look(c.map((x, i) => t * x + r * cos(2 * PI * k / n) * u[i] + r * sin(2 * PI * k / n) * v[i])));
      const first = rim.findIndex((p, k) => p[2] >= 0 && rim[(k + n - 1) % n][2] < 0);
      let region, curve;
      if (first < 0) {                                           /* the whole circle is in front */
        curve = "M" + rim.map(at).join("L") + "z";
        region = curve + (e[0] >= t ? "M100 1060a900 900 0 1 0 1800 0a900 900 0 1 0-1800 0z" : "");
      } else {                                                   /* a part of it is behind the globe: follow the outline there */
        const part = [];
        for (let k = first; rim[k % n][2] >= 0; k++) part.push(rim[k % n]);
        const a = atan2(part.at(-1)[1], part.at(-1)[0]), b = atan2(part[0][1], part[0][0]), back = [];
        for (const way of [1, -1]) {
          const w = ((way * (b - a)) % (2 * PI) + 2 * PI) % (2 * PI), m = a + way * w / 2;
          if (e[0] * cos(m) + e[1] * sin(m) >= t) { const s = ceil(w / .05); for (let i = 1; i < s; i++) back.push([cos(a + way * w * i / s), sin(a + way * w * i / s)]); break; }
        }
        curve = "M" + part.map(at).join("L");
        region = curve + back.map(p => "L" + at(p)).join("") + "z";
      }
      for (const p of inside) p.setAttribute("d", region);
      line.setAttribute("d", curve);
      ruler.style.setProperty("--done", share / 100);
      for (const now of ruler.querySelectorAll(".now")) now.textContent = share + "%";
      input.setAttribute("aria-valuetext", `${share} percent of the red country and ${share} percent of the blue country`);
    };
    input.hidden = false;
    for (const hint of section.querySelectorAll(".hint")) hint.hidden = false;
    const read = () => { input.value = Math.min(99, Math.max(1, +input.value)); draw(+input.value); };
    input.addEventListener("input", read);
    if (+input.value !== 33) read();                             /* the browser remembers the mark when the reader comes back */
  }
})();
