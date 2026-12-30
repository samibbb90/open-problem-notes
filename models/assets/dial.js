/* Arrows walk around a point on three rings, and on the ring n they turn n times. */
"use strict";
(() => {
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  for (const place of document.querySelectorAll("[data-dial]")) {
    const d = JSON.parse(place.querySelector("script").textContent), section = place.closest("section"), ruler = section.querySelector(".ruler"), input = ruler.querySelector("input");
    const needles = [...place.querySelectorAll(".needle")], [x, y] = d.centre, turns = (n, a) => String(Math.floor(n * a / 3.6 + 1e-6) / 100);
    const darts = d.rings.map(ring => [...place.querySelectorAll(".dart-" + ring.n)]);
    const draw = a => {
      d.rings.forEach((ring, i) => {
        needles[i].setAttribute("transform", `rotate(${-a} ${x} ${y}) rotate(${-(ring.n - 1) * a} ${x + 10 * ring.r} ${y})`);
        darts[i].forEach((e, k) => { e.style.opacity = (k + .5) / ring.count * 360 <= a + 1e-6 ? "" : 0; });
      });
      ruler.style.setProperty("--done", a / 360);
      input.value = a;
      input.setAttribute("aria-valuetext", `${a >= 360 ? "Once around" : Math.round(a) + " degrees"}. Turns: red ${turns(1, a)}, yellow ${turns(2, a)}, blue ${turns(3, a)}`);
    };
    let running = 0;
    input.hidden = false;
    for (const hint of section.querySelectorAll(".hint")) hint.hidden = false;
    input.addEventListener("input", () => { cancelAnimationFrame(running); running = -1; draw(+input.value); });
    let first = true;
    try { first = !sessionStorage.getItem("walked"); sessionStorage.setItem("walked", "1"); } catch {}
    if (calm.matches || !first) { draw(+input.value); continue; }
    draw(0);
    new IntersectionObserver((entries, watch) => {               /* one walk at the first visit */
      if (!entries.some(e => e.isIntersecting)) return;
      watch.disconnect();
      let begin = 0;
      const next = now => {
        if (running < 0) return;
        begin ||= now;
        const p = Math.min(1, (now - begin) / 7000);
        draw(360 * (p < .5 ? 2 * p * p : 1 - 2 * (1 - p) ** 2));
        if (p < 1) running = requestAnimationFrame(next);
      };
      if (!running) running = requestAnimationFrame(next);
    }, {threshold: .5}).observe(place);
  }
})();
