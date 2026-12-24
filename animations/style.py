"""Shared look of all animations in this repository (Manim Community Edition).

One dark background, one light ink, one grey, three accent colours, one font, slow smooth motion.
Every scene ends on a calm final frame and fades out, so that the GIF loops without a jump.
"""
from manim import *

# ---- colours: use nothing else -------------------------------------------------
BG = "#0B1020"      # background
INK = "#EEF1F8"     # main lines and text
GREY = "#7C88A6"    # secondary lines and text (contrast 5:1 on BG)
FAINT = "#26304A"   # grids, back sides, things that must not attract attention
BLUE_ = "#58C4F6"   # the objects of the problem
GOLD_ = "#FFC857"   # the one thing to look at now
CORAL = "#FF6F61"   # what is missing, forbidden or still wrong

FONT = "Palatino"   # falls back to the system serif font if missing
SIZE_TITLE, SIZE_TEXT, SIZE_SMALL = 36, 28, 22   # never smaller than 22: it must be readable in the GIF

config.background_color = BG

EASE = rate_functions.ease_in_out_sine
SLOW, NORMAL, QUICK = 3.0, 1.5, 0.7


def label(text, size=SIZE_TEXT, color=INK, **kw):
    return Text(text, font=FONT, font_size=size, color=color, **kw)


def number(value, places=0, unit="", size=SIZE_TITLE, color=INK, width=None):
    """A readout; pass width (in characters) to stop it from jittering while it changes."""
    s = f"{value:.{places}f}"
    if width:
        s = s.rjust(width, " ")   # figure space
    return Text(s + unit, font=FONT, font_size=size, color=color, disable_ligatures=True)


class NoteScene(Scene):
    """Base class: caption() at the top (one line at a time), footnote() at the bottom, finish() at the end."""

    footnote_text = "Illustration of the result, not a proof"

    def setup(self):
        super().setup()
        self._caption = None

    def caption(self, text, color=INK, run_time=QUICK):
        new = label(text, SIZE_TEXT, color).to_edge(UP, buff=0.45)
        if new.width > config.frame_width - 1:
            new.scale_to_fit_width(config.frame_width - 1)
        anims = [FadeIn(new, shift=0.12 * DOWN)]
        if self._caption is not None:
            anims.append(FadeOut(self._caption, shift=0.12 * DOWN))
        self._caption = new
        self.play(*anims, run_time=run_time)

    def footnote(self, text=None):
        f = label(text or self.footnote_text, SIZE_SMALL, GREY).to_edge(DOWN, buff=0.3)
        self.add(f)
        return f

    def finish(self, hold=2.0):
        self.wait(hold)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
