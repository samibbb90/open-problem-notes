/* The polytope with 12 triangles rolls over its edges.  At every edge it turns by the angle between the two faces, and it leaves a print.
   The reader can pull it in any direction; it rolls over the edge that lies there.  Without this file the page shows the complete still picture. */
"use strict";
(() => {
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), {sin, cos, abs, min, max, hypot, atan2, acos, PI} = Math, RAD = PI / 180;
  const minus = (a, b) => a.map((x, i) => x - b[i]), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const once = name => { try { const seen = sessionStorage.getItem(name); sessionStorage.setItem(name, "1"); return !seen; } catch { return true; } };
  const NAMES = {r: "red", y: "yellow", b: "blue"};

  /* all points turned about the axis from q[v] to q[w] */
  const turned = (q, v, w, angle) => {
    const o = q[v], n = minus(q[w], o), l = hypot(...n), [x, y, z] = n.map(c => c / l), c = cos(angle), s = sin(angle);
    return q.map(p => {
      const [a, b, e] = minus(p, o), t = (a * x + b * y + e * z) * (1 - c);
      return [o[0] + a * c + (y * e - z * b) * s + x * t, o[1] + b * c + (z * a - x * e) * s + y * t, o[2] + e * c + (x * b - y * a) * s + z * t];
    });
  };
  const hull = q => {
    q = q.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const half = r => { const h = []; for (const p of r) { while (h.length > 1 && (h.at(-1)[0] - h.at(-2)[0]) * (p[1] - h.at(-2)[1]) <= (h.at(-1)[1] - h.at(-2)[1]) * (p[0] - h.at(-2)[0])) h.pop(); h.push(p); } h.pop(); return h; };
    return half(q).concat(half(q.reverse()));
  };
  const path = q => "M" + q.map(p => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L") + "z";

  for (const table of document.querySelectorAll("[data-roll]")) {
    const d = JSON.parse(table.querySelector("script").textContent), svg = table.querySelector("svg"), stage = table.closest(".stage"), scope = stage.closest("section");
    const prints = [...svg.querySelectorAll(".print")], faces = [...svg.querySelectorAll(".face")], shade = svg.querySelector(".shade"), rim = svg.querySelector(".rim");
    const ruler = stage.querySelector(".ruler"), input = ruler.querySelector("input"), button = stage.querySelector(".hand"), words = scope.querySelector(".tells");
    const sh = sin(d.height * RAD), ch = cos(d.height * RAD), tone = f => d.tones[f].toLowerCase();

    /* the edges of every face: over the edge from a to b (the face on the left hand, seen from outside) lies the face `to` */
    const normal = d.faces.map(([a, b, c]) => { const n = cross(minus(d.start[b], d.start[a]), minus(d.start[c], d.start[a])), l = hypot(...n); return n.map(x => x / l); });
    const edges = d.faces.map((f, i) => f.map((a, k) => {
      const b = f[(k + 1) % 3], to = d.faces.findIndex((g, j) => j !== i && g.includes(a) && g.includes(b));
      return {a, b, to, angle: acos(dot(normal[i], normal[to]))};
    }));

    /* the way so far: the faces that have been on the table, each with the position of the model */
    let way = [{f: d.order[0], q: d.start}], edge = null, part = 0, running = 0, hold = null;
    const between = (f, g) => edges[f].find(e => e.to === g);
    const here = () => way.at(-1), returns = () => way.length > 1 && edge.to === way.at(-2).f;
    const total = () => {
      let sum = 0;
      for (let i = 1; i < way.length; i++) sum += between(way[i - 1].f, way[i].f).angle;
      return (sum + (edge ? (returns() ? -part : part) * edge.angle : 0)) / RAD;
    };
    const over = (q, e, p) => turned(q, e.b, e.a, e.angle * p);
    const land = () => {
      if (returns()) way.pop(); else way.push({f: edge.to, q: over(here().q, edge, 1).map(([x, y, z]) => [x, y, abs(z) < 1e-9 ? 0 : z])});
      edge = null; part = 0;
    };
    const standard = t => {                                      /* the way of the text, up to t edges */
      way = [{f: d.order[0], q: d.start}]; edge = null; part = 0;
      for (let i = 1; i <= t + 1e-6; i++) { edge = between(d.order[i - 1], d.order[i]); land(); }
      const rest = t - way.length + 1;
      if (rest > 1e-6) { edge = between(here().f, d.order[way.length]); part = rest; }
    };

    /* the eye goes along with the model and turns with it */
    const place = q => {
      const m = [0, 1].map(i => q.reduce((s, p) => s + p[i], 0) / 8), a = d.turn * RAD - atan2(q[0][1] - q[4][1], q[0][0] - q[4][0]), ca = cos(a), sa = sin(a);
      return {ca, sa, level: ([x, y, z]) => [(x - m[0]) * ca - (y - m[1]) * sa, (x - m[0]) * sa + (y - m[1]) * ca, z]};
    };
    const look = ([x, y, z]) => [d.x + d.scale * x, d.y - d.scale * (y * sh + z * ch)];
    const floor = x => (Math.floor(x * 100 + 1e-6) / 100).toFixed(2);
    const draw = () => {
      const q = edge ? over(here().q, edge, part) : here().q, {level} = place(q), flat = q.map(level), seen = flat.map(look);
      const old = way.slice(-prints.length), lifted = edge && part && returns();
      prints.forEach((e, i) => {
        const w = old[i], show = w && !(lifted && i === old.length - 1);
        e.setAttribute("class", "print" + (show ? " p" + tone(w.f) : ""));
        e.setAttribute("d", show ? path(d.faces[w.f].map(v => look(level(w.q[v])))) : "");
        e.style.opacity = show ? min(1, 1.8 - .27 * (old.length - i)) : "";                     /* old prints fade */
      });
      shade.setAttribute("d", path(hull(flat.map(([x, y, z]) => look([x - z * d.light[0] / d.light[2], y - z * d.light[1] / d.light[2], 0])))));
      faces.forEach((e, i) => {
        const [a, b, c] = d.faces[i].map(v => seen[v]);
        e.setAttribute("d", (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0 ? path([a, b, c]) : "");
      });
      rim.setAttribute("d", path(hull(seen)));
      const sum = total(), top = max(d.least, sum);
      ruler.style.setProperty("--done", sum / top);
      ruler.style.setProperty("--span", top / d.least);
      input.max = top; input.value = sum;
      input.setAttribute("aria-valuetext", `${floor(sum)} degrees, on ${side(edge && part > .5 ? edge.to : here().f)}`);
    };
    const side = f => d.goal.includes(f) ? "the red side opposite" : f === d.order[0] || tone(f) === "r" ? "the first red side" : "a " + NAMES[tone(f)] + " side";

    /* after every move: what the button would do next, and where the model lies, in words */
    const settle = () => {
      const f = here().f, next = d.onward[f], sum = total(), there = next < 0;
      const last = !there && d.goal.includes(next);
      button.firstChild.data = there ? "Start again " : last ? "Roll it over the last edge " : "Roll it over the next edge ";
      button.querySelector(".dart").className = "dart " + tone(there ? d.order[0] : next) + (way.length % 2 ? "" : " back");
      if (words) words.textContent = there
        ? sum < d.least + .01 ? `It lies on the red side opposite and has turned by ${floor(sum)}°. A cube is there after 180°.` : `It lies on the red side opposite and has turned by ${floor(sum)}°. A shortest way takes ${floor(d.least)}°.`
        : `It lies on ${side(f)} and has turned by ${floor(sum)}° so far. Pull it in any direction, or move the mark on the scale.`;
    };

    /* over the edge: first against the weight, then it falls */
    const ease = p => p < .56 ? .5 * sin(p / .56 * PI / 2) : .5 + .5 * ((p - .56) / .44) ** 2;
    const stop = () => { cancelAnimationFrame(running); running = 0; };
    const finish = (goal, then, slow = 1) => {                   /* brings the present roll to its end (1) or back (0) */
      const from = part, whole = goal === 1 && from === 0, time = calm.matches ? 0 : slow * (180 + 680 * abs(goal - from) * Math.sqrt(edge.angle));
      let begin = 0;
      const next = now => {
        begin ||= now;
        const p = time ? min(1, (now - begin) / time) : 1;
        part = from + (goal - from) * (whole ? ease(p) : p * p);
        if (p === 1) { running = 0; if (goal === 1) land(); else { edge = null; part = 0; } draw(); return then && then(); }
        draw();
        running = requestAnimationFrame(next);
      };
      stop();
      running = requestAnimationFrame(next);
    };
    const go = (f, then, slow) => { edge = between(here().f, f); part = 0; finish(1, then, slow); };
    const interrupted = act => () => { if (running) { stop(); if (edge) { if (part > .5) land(); else { edge = null; part = 0; } } } act(); };
    const onward = interrupted(() => {
      const next = d.onward[here().f];
      if (next < 0) { standard(0); draw(); settle(); } else go(next, settle, d.goal.includes(next) ? 1.5 : 1);
    });
    const backward = interrupted(() => { if (way.length > 1) go(way.at(-2).f, settle); });

    button.addEventListener("click", onward);
    input.addEventListener("input", () => { stop(); standard(min(3, input.value / d.least * 3)); draw(); });
    input.addEventListener("change", () => { if (edge) finish(part > .5 ? 1 : 0, settle); else settle(); });
    input.addEventListener("keydown", e => {
      const act = {ArrowRight: () => d.onward[here().f] < 0 || onward(), ArrowUp: () => d.onward[here().f] < 0 || onward(), ArrowLeft: backward, ArrowDown: backward,
        Home: interrupted(() => { standard(0); draw(); settle(); }), End: interrupted(() => { standard(3); draw(); settle(); })}[e.key];
      if (act) { e.preventDefault(); act(); }
    });

    /* pulling: the movement of the hand is carried to the table, and the model rolls over the edge that lies in this direction */
    const choose = (x, y) => {
      const q = here().q, f = here().f, middle = [0, 1].map(i => d.faces[f].reduce((s, v) => s + q[v][i], 0) / 3);
      let best = null;
      for (const e of edges[f]) {
        const a = q[e.a], b = q[e.b], l = hypot(b[0] - a[0], b[1] - a[1]);
        let n = [(b[1] - a[1]) / l, (a[0] - b[0]) / l];
        if ((a[0] - middle[0]) * n[0] + (a[1] - middle[1]) * n[1] < 0) n = n.map(c => -c);
        const pull = x * n[0] + y * n[1];
        if (!best || pull > best.pull) best = {edge: e, n, pull};
      }
      return best;
    };
    table.addEventListener("pointerdown", e => {
      if (e.button) return;
      stop();
      hold = {x: e.clientX, y: e.clientY, from: part, way: null, touch: e.pointerType === "touch"};
      table.setPointerCapture(e.pointerId);
    });
    table.addEventListener("pointermove", e => {
      if (!hold) return;
      const size = svg.getScreenCTM().a * d.scale, dx = e.clientX - hold.x, dy = hold.touch ? 0 : e.clientY - hold.y;
      /* a finger can only move sideways here, because up and down scrolls the page: to the right means away from the reader, one edge for 95 px */
      const [u, v] = hold.touch ? [0, dx / 95 * 1.7] : [dx / size, -dy / size / sh], {ca, sa} = place(here().q), x = u * ca + v * sa, y = v * ca - u * sa;
      if (edge && hold.from) {                                   /* caught in the middle of a roll */
        const o = hold.way ||= choose(...[0, 1].map(i => over(here().q, edge, 1).reduce((s, p) => s + p[i], 0) - here().q.reduce((s, p) => s + p[i], 0)));
        part = hold.from + (x * o.n[0] + y * o.n[1]) / 1.7;
      } else if (hypot(dx, dy) > 3) {
        const o = !hold.way || part < .12 ? choose(x, y) : hold.way;
        hold.way = o; edge = o.edge;
        part = max(0, (x * o.n[0] + y * o.n[1])) / (edge.angle < .3 ? .7 : 1.7);
      }
      if (!edge) return;
      if (part >= 1 || part < 0) {
        if (part >= 1) land(); else { edge = null; part = 0; }
        hold = {...hold, x: e.clientX, y: e.clientY, from: 0, way: null};
        settle();
      }
      draw();
    });
    for (const kind of ["pointerup", "pointercancel"]) table.addEventListener(kind, () => {
      if (!hold) return;
      hold = null;
      if (edge) finish(part > .4 ? 1 : 0, settle); else settle();
    });

    /* the opening: two edges, and then the model rests before its last edge */
    table.classList.add("alive");
    for (const e of [input, button, words]) if (e) e.hidden = false;
    if (!calm.matches && once("rolled")) {
      standard(0); draw(); settle();
      button.style.visibility = "hidden";
      new IntersectionObserver((entries, watch) => {
        if (!entries.some(e => e.isIntersecting)) return;
        watch.disconnect();
        const free = () => { button.style.visibility = ""; settle(); };
        setTimeout(() => hold || way.length > 1 || edge ? free() : go(d.order[1], () => setTimeout(() => hold || way.length !== 2 || edge ? free() : go(d.order[2], free, 1.15), 130), 1.15), 650);
      }, {threshold: .4}).observe(table);
    } else { standard(2); draw(); settle(); }
  }
})();
