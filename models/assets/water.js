/* The water rises in a landscape whose height is a polynomial.  The coast is found on a grid (marching squares), the passes are known. */
"use strict";
(() => {
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), WORDS = "no one two three four five six seven eight nine ten eleven twelve".split(" ");
  for (const place of document.querySelectorAll("[data-water]")) {
    const d = JSON.parse(place.querySelector("script").textContent), section = place.closest("section"), ruler = section.querySelector(".ruler"), input = ruler.querySelector("input");
    const land = place.querySelector(".land"), coast = place.querySelector(".coast"), passes = [...place.querySelectorAll(".pass")], words = section.querySelector(".tells");
    const N = 150, M = N + 1, step = 2 * d.size / N, high = new Float64Array(M * M), powers = v => { const p = [1]; for (let k = 1; k < 7; k++) p.push(p[k - 1] * v); return p; };
    const axis = Array.from({length: M}, (_, i) => powers(i * step - d.size));
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { let s = 0; for (const [a, b, c] of d.terms) s += c * axis[i][a] * axis[j][b]; high[j * M + i] = s; }
    const corner = [[0, 0], [1, 0], [1, 1], [0, 1]];
    const shore = level => {                                     /* closed curves with the land on one side: every curve goes from edge to edge of the grid */
      const next = new Map(), name = (a, b) => a < b ? a * 1e5 + b : b * 1e5 + a;
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const c = corner.map(([x, y]) => (j + y) * M + i + x), up = c.map(k => high[k] > level), out = [], into = [];
        for (let k = 0; k < 4; k++) { const l = (k + 1) % 4; if (up[k] !== up[l]) (up[k] ? out : into).push([k, name(c[k], c[l])]); }
        if (out.length === 1) next.set(out[0][1], into[0][1]);
        else if (out.length) {
          const middle = c.reduce((s, k) => s + high[k], 0) / 4 > level;
          for (const [k, e] of out) next.set(e, into.find(([l]) => l === (k + (middle ? 1 : 3)) % 4)[1]);
        }
      }
      const point = e => {
        const a = Math.floor(e / 1e5), b = e % 1e5, t = (level - high[a]) / (high[b] - high[a]), x = a % M + t * (b % M - a % M), y = Math.floor(a / M) + t * (Math.floor(b / M) - Math.floor(a / M));
        return (d.centre[0] + d.scale * (x * step - d.size)).toFixed(1) + " " + (d.centre[1] - d.scale * (y * step - d.size)).toFixed(1);
      };
      let path = "";
      while (next.size) {
        let [e] = next.keys(); const curve = [];
        while (next.has(e)) { curve.push(point(e)); const f = next.get(e); next.delete(e); e = f; }
        path += "M" + curve.join("L") + "z";
      }
      return path;
    };
    let said = 6;
    const draw = v => {
      const level = d.low + v / 1000 * (d.high - d.low), path = shore(level), k = d.heights.filter(h => h < level).length;
      land.setAttribute("d", path); coast.setAttribute("d", path);
      passes.forEach((e, i) => e.classList.replace(i < k ? "fr" : "fw", i < k ? "fw" : "fr"));
      ruler.style.setProperty("--done", v / 1000);
      input.value = v;
      const waters = 7 - Math.min(k, 6), lands = 1 + Math.max(0, k - 6), Count = WORDS[k][0].toUpperCase() + WORDS[k].slice(1);
      const text = `${k ? Count : "None"} of the twelve passes ${k < 2 ? "is" : "are"} under water. There ${waters === 1 ? "is one water" : "are " + WORDS[waters] + " waters, lakes and the sea,"} and ${WORDS[lands]} piece${lands === 1 ? "" : "s"} of land.`;
      input.setAttribute("aria-valuetext", text);
      if (k !== said) { said = k; words.textContent = text; }
    };
    let running = 0;
    const start = +input.value;
    input.hidden = false;
    input.addEventListener("input", () => { cancelAnimationFrame(running); running = -1; draw(+input.value); });
    let first = true;
    try { first = !sessionStorage.getItem("risen"); sessionStorage.setItem("risen", "1"); } catch {}
    if (calm.matches || !first) { draw(start); continue; }
    draw(0);
    new IntersectionObserver((entries, watch) => {               /* at the first visit the water rises once, until all lakes have joined */
      if (!entries.some(e => e.isIntersecting)) return;
      watch.disconnect();
      let begin = 0;
      const next = now => {
        if (running < 0) return;
        begin ||= now;
        const p = Math.min(1, (now - begin) / 5000);
        draw(start * p);
        if (p < 1) running = requestAnimationFrame(next);
      };
      if (!running) running = requestAnimationFrame(next);
    }, {threshold: .5}).observe(place);
  }
})();
