/* Small things for every page.  Nothing here is needed to read the site. */
"use strict";
(() => {
  /* ---- light and dark: the choice of the system, or the choice of the reader.  Both designs of the site keep it under the same name ---- */
  const root = document.documentElement, dark = matchMedia("(prefers-color-scheme: dark)"), lamp = document.querySelector(".lamp");
  const night = () => root.dataset.colours ? root.dataset.colours === "dark" : dark.matches;
  if (lamp) {
    const bars = [...document.querySelectorAll('meta[name="theme-color"]')];     /* the frame of the browser follows, too */
    const show = () => {
      lamp.setAttribute("aria-pressed", night());
      bars.forEach((bar, i) => { bar.content = root.dataset.colours ? (night() ? "#18191A" : "#F2F2F0") : ["#F2F2F0", "#18191A"][i]; });
    };
    lamp.addEventListener("click", () => {
      const wish = night() ? "light" : "dark";
      if ((wish === "dark") === dark.matches) delete root.dataset.colours; else root.dataset.colours = wish;
      try { root.dataset.colours ? localStorage.setItem("sheet", wish === "dark" ? "plate" : "print") : localStorage.removeItem("sheet"); } catch {}
      show();
    });
    dark.addEventListener("change", show);
    lamp.hidden = false;
    show();
  }

  /* ---- the model that is chosen on a shelf moves to the page of its note (only where the browser can do this by itself) ---- */
  addEventListener("click", e => {
    const model = e.target.closest?.("a[href]")?.closest("li")?.querySelector("svg.m");
    if (model) for (const m of document.querySelectorAll("svg.m")) m.style.viewTransitionName = m === model ? "model" : "none";
  }, true);
})();
