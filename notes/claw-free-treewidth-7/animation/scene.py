"""A network without claws, and a round trip through all its points (Manim Community Edition).

The network, the round trip and all facts about them come from network.py, which checks them.  Which links are drawn, which
two neighbours are linked, in which order the light runs through the network, and what is counted: all this is computed
from there.  Chosen for the picture: the places of the points, the two places of the claw, the three points that are taken
away, and the speed.  At the end the network is drawn again with the round trip as a circle; no link is changed.  The last
frame is the first one, so that the GIF loops without a jump.
"""
from itertools import combinations

import numpy as np
from style import *

from network import HALF, TRIP, network, opposite, steps_from

NEAR = network()
LINKS = [(x, y) for x in NEAR for y in NEAR[x] if x < y]
N = len(NEAR)

MIDDLE, PANEL = np.array([3.45, -0.07, 0]), np.array([-3.3, 0.0, 0])        # of the network and of the left side
R_POINT, R_CIRCLE = 0.125, 2.8                                              # of a point and of the round trip as a circle
LINK = 0.51                                                                 # brightness of a link, compared with a point

# The places of one half of the points: angle in degrees, clockwise from the top, and distance from the middle.
PLACES = {("spoke", 5): (-90, 1.98), ("outer", 5): (-66, 2.9), ("outer", 0, 0): (-15, 2.9), ("outer", 0, 1): (-13.5, 2.13),
          ("spoke", 0): (-43, 1.78), ("inner", 5): (-63, 1.12), ("inner", 0): (0, 1.12), ("inner", 1): (63, 1.12),
          ("spoke", 1): (43, 1.78), ("outer", 0, 3): (13.5, 2.13), ("outer", 0, 2): (15, 2.9), ("outer", 1): (66, 2.9)}

# Two points, each with three of its neighbours (in the order of the toes of the claw: top, left, right).
EXAMPLES = [(("outer", 0, 0), (("outer", 0, 2), ("outer", 5), ("spoke", 0))),
            (("spoke", 2), (("outer", 1), ("inner", 1), ("outer", 2)))]
# Three points to take away: three of the four neighbours of the leftmost point.  The light starts there.
LEFTMOST, REMOVED = ("spoke", 5), [("outer", 4), ("outer", 5), ("inner", 5)]
STEPS = steps_from(LEFTMOST, NEAR, REMOVED)
assert len(STEPS) == N - 3 and len(NEAR[LEFTMOST]) == 4 and NEAR[LEFTMOST] > set(REMOVED)
assert all(toe in NEAR[x] for x, toes in EXAMPLES for toe in toes)


def polar(angle, distance):
    return distance*np.array([np.sin(angle*DEGREES), np.cos(angle*DEGREES), 0])


DRAWN = {**{x: polar(*PLACES[x]) for x in HALF}, **{opposite(x): -polar(*PLACES[x]) for x in HALF}}
ROUND = {x: polar(360*k/N - 90, R_CIRCLE) for k, x in enumerate(TRIP)}


def mix(color, share, other=BG):
    """This share of the colour, the rest is the other colour."""
    return interpolate_color(ManimColor(other), ManimColor(color), float(share))


def clip(t):
    return min(1.0, max(0.0, t))


def first(t):
    return smooth(clip(2.2*t))                              # done in the first half of the time


def last(t):
    return smooth(clip(1.8*t-0.8))                          # done in the second half


def block(size, top, spacing, *lines):
    """Lines of text on the left side.  Most letters stand on the baseline, so the median of their lower ends gives its height."""
    text = VGroup(*[label(line, size) for line in lines])
    for k, line in enumerate(text):
        baseline = np.median([letter.get_bottom()[1] for letter in line])
        line.shift([PANEL[0]-line.get_center()[0], top-k*spacing-baseline, 0])
    return text


def claw(centre, toes, radius, width):
    """One point with three neighbours; dashed: the links that are missing between them."""
    gaps = VGroup(*[DashedVMobject(Line(a, b), num_dashes=9).set_stroke(CORAL, 0.55*width, 0.75) for a, b in combinations(toes, 2)])
    legs = VGroup(*[Line(centre, toe, color=CORAL, stroke_width=width) for toe in toes])
    dots = VGroup(*[Dot(p, radius=radius, color=CORAL) for p in (centre, *toes)])
    return VGroup(gaps, legs, dots).set_z_index(5)


class ClawFree(NoteScene):
    footnote_text = "One example, checked by a program. An illustration, not a proof."

    def say(self, text, *more, run_time=0.6):
        """A new line at the top; the old one leaves before it comes.  Other animations may run meanwhile."""
        old, self._caption = self._caption, label(text, 30).to_edge(UP, buff=0.45)
        out = [FadeOut(old, rate_func=first)] if old else []
        self.play(*out, FadeIn(self._caption, rate_func=last), *more, run_time=run_time)

    def construct(self):
        self.footnote()
        self.make_network()
        question = block(38, 0.87, 0.66, "Do two rules", "guarantee a round trip", "through all the points,", "each exactly once?")
        self.add(question)
        self.wait(2.3)
        self.rule_1(question)
        self.rule_2()
        self.trip()
        self.claim(question)

    # ---- the network: everything about it depends on these numbers
    def make_network(self):
        self.light = ValueTracker(1)                         # brightness of the points and links
        self.away = ValueTracker(0)                          # the three removed points: 0 = in their places, 1 = on the left side
        self.wave = ValueTracker(0)                          # after so many steps the light has come
        self.way = ValueTracker(0)                           # how many links of the round trip are done
        self.gold = ValueTracker(1)                          # brightness of the round trip
        self.circle = ValueTracker(0)                        # 0 = first drawing, 1 = the round trip is a circle
        number = {x: k for k, x in enumerate(TRIP)}

        def place(x):
            s = self.circle.get_value()
            p = MIDDLE + (1-s)*DRAWN[x] + s*ROUND[x]
            if x in REMOVED:
                s = EASE(clip(1.25*self.away.get_value()-0.25))
                p = p + s*(PANEL + 1.3*(REMOVED.index(x)-1)*RIGHT - p) + 0.45*np.sin(PI*s)*UP
            return p

        def bright(x):
            """Brightness of a point; when three points are away, only what the light has reached is bright."""
            lit = 1 if x in REMOVED else clip(self.wave.get_value() - STEPS[x])
            return self.light.get_value()*(1 - 0.72*self.away.get_value()*(1-lit))

        def reached(x):
            return self.way.get_value() >= number[x] and self.way.get_value() > 0

        def draw_links(group):
            for (x, y), line in zip(LINKS, group):
                there = 1 - clip(3*self.away.get_value()) if x in REMOVED or y in REMOVED else 1
                line.put_start_and_end_on(place(x), place(y))
                line.set_stroke(mix(BLUE_, LINK*there*min(bright(x), bright(y))), 3.2, opacity=float(there > 0))
        links = VGroup(*[Line(MIDDLE+DRAWN[x], MIDDLE+DRAWN[y]) for x, y in LINKS]).set_z_index(1)
        links.add_updater(draw_links, call_updater=True)

        traveller = Dot(radius=0.13, z_index=4)

        def draw_trip(line):
            done = self.way.get_value()
            points = [place(x) for x in TRIP + TRIP[:1]]
            k = min(int(done), N-1)
            path = points[:k+1] + [points[k] + (done-k)*(points[k+1]-points[k])]
            line.set_points_as_corners(path if done > 0 else [path[0], path[0]])
            gold = self.gold.get_value()
            line.set_stroke(mix(GOLD_, gold, mix(BLUE_, LINK)), 3.2+5.3*gold, opacity=float(done > 0))
            traveller.move_to(path[-1]).set_fill(INK, opacity=float(0 < done < N))
        trip = VMobject(joint_type=LineJointType.ROUND, z_index=2).add_updater(draw_trip, call_updater=True)

        def draw_points(group):
            for x, (rim, dot) in zip(NEAR, group):
                pop = 0.55*clip(1-(self.way.get_value()-number[x])) if reached(x) else 0
                for disc, radius in ((rim, R_POINT+0.055), (dot, R_POINT*(1+pop))):
                    disc.scale_to_fit_width(2*radius).move_to(place(x))
                blue = mix(BLUE_, bright(x))
                if x in REMOVED:
                    blue = mix(CORAL, clip(6*self.away.get_value()), blue)
                dot.set_fill(mix(GOLD_, self.gold.get_value(), blue) if reached(x) else blue)
                rim.set_fill(BG, 1 - self.gold.get_value() if reached(x) else 1)
        points = VGroup(*[VGroup(Dot(), Dot()) for _ in NEAR]).set_z_index(3)
        points.add_updater(draw_points, call_updater=True)
        self.add(self.light, self.away, self.wave, self.way, self.gold, self.circle, links, trip, points, traveller)

    # ---- no claws: wherever the claw is laid on the network, two of its three toes are linked
    def rule_1(self, question):
        big = claw(PANEL, [PANEL + polar(angle, 1.75) for angle in (0, 240, 120)], 0.17, 8)
        gaps, legs, dots = big
        name = label("a claw", 32, CORAL).move_to(PANEL + 1.75*DOWN)
        self.say("Rule 1: no claws. Of any three neighbours of a point, two are linked.",
                 FadeOut(question, rate_func=first), self.light.animate.set_value(0.5))
        self.play(LaggedStart(GrowFromCenter(dots[0]), AnimationGroup(*[Create(leg) for leg in legs]),
                              AnimationGroup(*[GrowFromCenter(dot) for dot in dots[1:]]), FadeIn(gaps), lag_ratio=0.45), FadeIn(name), run_time=1.1)
        self.wait(0.4)
        test, found = big.copy(), []
        for (x, toes), arc in zip(EXAMPLES, (0.35, -0.6)):
            goal = claw(MIDDLE+DRAWN[x], [MIDDLE+DRAWN[y] for y in toes], 0.15, 6)
            self.play(Transform(test, goal, path_arc=arc), *[FadeOut(pair, rate_func=first) for pair in found], run_time=0.8)
            linked = [pair for pair in combinations(toes, 2) if pair[1] in NEAR[pair[0]]]
            found = [VGroup(Line(MIDDLE+DRAWN[a], MIDDLE+DRAWN[b], color=GOLD_, stroke_width=10).set_z_index(6),
                            *[Dot(MIDDLE+DRAWN[p], radius=0.165, color=GOLD_).set_z_index(7) for p in (a, b)]) for a, b in linked]
            self.play(*[FadeIn(pair) for pair in found], test[0].animate.set_stroke(opacity=0), run_time=0.3)
            self.wait(0.6)
        self.rest = [test, big, name, *found]

    # ---- three points are taken away; the light runs through all the others
    def rule_2(self):
        self.say("Rule 2: take away any three points, and the network stays in one piece.",
                 *[FadeOut(m, rate_func=first) for m in self.rest], self.light.animate.set_value(1))
        self.play(self.away.animate(rate_func=linear).set_value(1), run_time=0.9)
        self.play(self.wave.animate(rate_func=linear).set_value(max(STEPS.values())+1), run_time=1.2)
        self.wait(0.3)

    # ---- the round trip, almost at constant speed; then it opens into a circle
    def trip(self):
        numbers = [label(str(k), 88, GOLD_).move_to(PANEL + 0.35*UP) for k in range(N+1)]
        unit = label(f"of {N} points", 34).move_to(PANEL + 0.75*DOWN)
        count = always_redraw(lambda: numbers[min(N, 1+int(self.way.get_value()+1e-6))].copy())
        self.say(f"A round trip through all {N} points", FadeIn(count, rate_func=last), FadeIn(unit, rate_func=last),
                 self.away.animate(rate_func=linear).set_value(0), self.light.animate.set_value(0.8), run_time=0.8)
        corners = [DRAWN[x] for x in TRIP + TRIP[:1]]
        length = np.concatenate([[0], np.cumsum([np.linalg.norm(b-a) for a, b in zip(corners, corners[1:])])])
        pace = lambda t: float(np.interp(length[-1]*rate_functions.ease_in_out_sine(0.12+0.76*t), length, range(N+1)))
        low, high = pace(0), pace(1)
        self.play(self.way.animate(rate_func=lambda t: (pace(t)-low)/(high-low)).set_value(N), run_time=3.6)
        self.wait(0.2)
        self.play(self.circle.animate(rate_func=EASE).set_value(1), run_time=1.1)
        self.count = VGroup(count.clear_updaters(), unit)

    # ---- the claim, and back to the first picture
    def claim(self, question):
        claim = block(36, 1.6, 0.62, "The note claims:", "in narrow networks,", "the two rules guarantee", "a round trip.")
        limits = block(30, -1.5, 0.52, "Narrow: treewidth at most 7.", "In general: open since 1984.")
        self.play(FadeOut(self._caption, rate_func=first), FadeOut(self.count, rate_func=first), FadeIn(claim, rate_func=last), run_time=0.6)
        self.wait(0.2)
        self.play(FadeIn(limits), run_time=0.4)
        self.wait(3.1)
        self.play(FadeOut(claim, rate_func=first), FadeOut(limits, rate_func=first), self.circle.animate(rate_func=EASE).set_value(0),
                  self.gold.animate.set_value(0), self.light.animate.set_value(1), run_time=0.8)
        self.play(FadeIn(question), run_time=0.3)
        self.wait(1/config.frame_rate)
