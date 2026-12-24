"""How often can the subsets be split into chains, if no two of them may be together twice?  The case of four elements.

The film shows three ways to split the 16 subsets of {1, 2, 3, 4} into 6 chains; find_family.py finds them and checks them.
"124" is the set {1, 2, 4}.  Every picture shows the 16 sets in the same places: the empty set at the bottom, the full set at
the top, and a line wherever one element is added.  The thick lines are the chains.  Chosen for the film: the places of the
sets, the order of the three ways, and which chains turn gold.

Everything on the screen is a function of the time t in seconds, and the film ends with its first picture.
Render it from the main folder with:  animations/render.sh orthogonal-chains OrthogonalChains 8.2
"""
from style import *

from find_family import LEVELS, LINES, SETS, problems, three_ways

first, second, third = three_ways()
WAYS = [second, first, third]                       # from left to right; the film starts with the picture in the middle
MIDDLE = 1
assert not list(problems(WAYS))                     # three ways, and no two sets are together twice


def chain_of(k, s):
    """The chain of the set s in picture k."""
    return next(chain for chain in WAYS[k] if s in chain)


TRIPLE = "124"                                      # every way joins it to one of its three subsets with two elements
PARTNERS = [chain_of(k, TRIPLE)[chain_of(k, TRIPLE).index(TRIPLE)-1] for k in range(3)]
assert sorted(PARTNERS) == ["12", "14", "24"]


# ---- the timetable, in seconds -------------------------------------------------------------------------
def ramp(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t-start)/length, 0), 1)))


class Glow:
    """The chain of the set s in picture k turns gold, set by set from below.  In a test its sets turn gold in all pictures."""

    def __init__(self, k, s, start, step, hold):
        self.k, self.chain, self.start, self.step = k, chain_of(k, s), start, step
        self.stop = start + step*(len(self.chain)-1) + hold

    def climbed(self, t, s):                        # which part of the line from the set s to the next one is gold?
        return ramp(t, self.start + self.step*self.chain.index(s), self.step)

    def gone(self, t):
        return ramp(t, self.stop, 0.3)

    def reached(self, t, s):                        # how golden is the set s?
        return ramp(t, self.start + self.step*self.chain.index(s) - 0.1, 0.25) - self.gone(t) if s in self.chain else 0

    def keeps(self, k, chain):                      # does this chain stay bright in the test?  Only if it has a gold set
        return chain == self.chain if k == self.k else any(s in self.chain for s in chain)


SHOW = [Glow(MIDDLE, "12", 0.6, 0.38, 0.35)] + [Glow(MIDDLE, s, 2.55 + 0.35*i, 0.17, 0.25) for i, s in enumerate(LEVELS[2][1:])]
SPLIT = 4.6                                         # two more pictures appear, and their chains grow
TESTS = [Glow(MIDDLE, "34", 7.3, 0.26, 1.15), Glow(2, "24", 9.2, 0.26, 1.05)]
BOUND, CLAIM, BACK, LENGTH = 11.3, 15.1, 21.0, 22.0     # no fourth way; what the note claims; back to one picture; the end

OPENING = "The 16 subsets of {1, 2, 3, 4}, split into 6 growing chains"
CAPTIONS = [                                        # from, to, line, text
    (-1, SPLIT - 0.1, 0, OPENING),
    (SPLIT + 0.2, 6.95, 0, "The same 16 sets, split in two other ways"),
    (7.25, BOUND - 0.35, 0, "Two sets that share a chain once never share a chain again"),
    (BOUND, CLAIM - 0.4, 0, "Every way must join 124 to 12, 14 or 24. So 3 ways is the maximum."),
    (CLAIM, BACK, 0, "For n elements: are there always n/2 + 1 ways (rounded down)?"),
    (CLAIM + 0.4, BACK, 1, "The note claims: yes, for all huge n. Other n from 16 on: open."),
    (LENGTH - 0.6, 99, 0, OPENING),
]


# ---- the places ----------------------------------------------------------------------------------------
BOTTOM, RISE = -2.8, 1.2                            # height of the empty set; from one level to the next
WIDER = [1, 1.36, 1, 1.36, 1]                       # the levels with 4 sets are drawn a little wider than the level with 6 sets
CENTRES = [-4.62, 0, 4.62]                          # the three pictures side by side
BIG, SMALL = 1.55, 0.735                            # distance of neighbours in the middle level: large picture, small picture
SIZE, SMALLER = 30, 0.82                            # size of the text in the sets; how much smaller it is in a small picture


def small(t, k):
    """0: the picture is large; 1: it is small.  Only the picture in the middle changes."""
    return ramp(t, SPLIT, 1.0) - ramp(t, BACK + 0.1, 0.8) if k == MIDDLE else 1


def scale(t, k):
    return 1 + (SMALLER-1)*small(t, k)


def place(t, k, s):
    """The place of the set s in picture k."""
    level = LEVELS[len(s)]
    across = (level.index(s) - (len(level)-1)/2)*WIDER[len(s)]
    return np.array([CENTRES[k] + across*(BIG + (SMALL-BIG)*small(t, k)), BOTTOM + RISE*len(s), 0])


# ---- the light -----------------------------------------------------------------------------------------
def shown(t, k):
    """The picture in the middle is always there; the others come as soon as there is room, and go."""
    return 1 if k == MIDDLE else ramp(t, SPLIT + 0.72, 0.4) - ramp(t, BACK, 0.3)


def grown(t, k, s):
    """Which part of the thick line from s to the next set is there?  In the new pictures the chains grow from below."""
    return 1 if k == MIDDLE else ramp(t, SPLIT + 0.9 + 0.24*len(s), 0.3)


def bright(t, k, chain):
    """In a test only the chains with a gold set stay bright; in the last argument none does.
    From one moment to the next every chain goes straight from its old light to the new one."""
    light = 1
    for start, goal in [(test.start - 0.2, test.keeps(k, chain)) for test in TESTS] + [(BOUND - 0.1, 0), (CLAIM - 0.3, 1)]:
        light += (goal-light)*ramp(t, start, 0.35)
    return light


def turn(t, k):
    """The last argument: picture k shows what it joins 124 to."""
    return ramp(t, BOUND + 0.5 + 0.7*k, 0.4) - ramp(t, CLAIM - 0.3, 0.3)


def golden(t, k, s):
    """The sets of the chain that we look at; in the last argument 124 and its partner."""
    last = ramp(t, BOUND, 0.3) - ramp(t, CLAIM - 0.3, 0.3) if s == TRIPLE else turn(t, k) if s == PARTNERS[k] else 0
    return max([last] + [glow.reached(t, s) for glow in SHOW if glow.k == k] + [test.reached(t, s) for test in TESTS])


def used(t, k, s):
    """In the last argument: the partners of 124 in the pictures on the left are used up."""
    return turn(t, k) if s in PARTNERS[:k] else 0


def mix(a, b, share):
    return interpolate_color(ManimColor(a), ManimColor(b), float(share))


# ---- the pictures ----------------------------------------------------------------------------------------
class Picture(VGroup):
    """One way: the 16 sets, the 32 lines between them, and its 6 chains."""

    def __init__(self, k, clock):
        self.k, self.size = k, 1
        self.steps = [(a, b, chain) for chain in WAYS[k] for a, b in zip(chain, chain[1:])]
        self.lines, self.blue, self.red, self.gold = [
            VGroup(*[Line() for _ in some]) for some in (LINES, self.steps, PARTNERS, self.steps)]
        self.sets = VGroup()
        for s in SETS:
            text = label(s or "∅", SIZE)
            box = RoundedRectangle(width=max(0.58, text.width + 0.3), height=0.58, corner_radius=0.29, fill_opacity=1)
            self.sets.add(VGroup(box, text.move_to(box)))
        super().__init__(self.lines, self.blue, self.red, self.gold, self.sets)
        self.layer = 10 if k == MIDDLE else 0       # the picture in the middle lies in front of the others
        for i, part in enumerate(self):
            part.set_z_index(self.layer + 2*i)
        self.add_updater(lambda picture: picture.draw(clock()), call_updater=True)

    def draw(self, t):
        k, size = self.k, scale(t, self.k)
        at = {s: place(t, k, s) for s in SETS}

        def put(line, a, b, part, color, width):
            """The first part of the line from a to b."""
            line.set_points_as_corners([at[a], at[a] + max(part, 0.01)*(at[b]-at[a])])
            line.set_stroke(mix(BG, color, shown(t, k)), width*size if part > 0.01 else 0)

        for line, (a, b) in zip(self.lines, LINES):
            put(line, a, b, 1, mix(FAINT, GREY, 0.2), 2)
        for blue, gold, (a, b, chain) in zip(self.blue, self.gold, self.steps):
            light = bright(t, k, chain)
            color = mix(BG, BLUE_, 0.3 + 0.7*light)
            put(blue, a, b, grown(t, k, a), color, 9)
            blue.set_z_index(self.layer + 2 + light)                 # bright lines pass over dark ones
            glows = [glow for glow in SHOW + TESTS if glow.k == k and glow.chain == chain and glow.start < t < glow.stop + 0.3]
            if glows:
                gone = glows[0].gone(t)
                put(gold, a, b, glows[0].climbed(t, a), mix(GOLD_, color, gone), 10 - gone)
            elif b == TRIPLE:                                        # from 124 down to its partner
                put(gold, b, a, ramp(t, BOUND + 0.5 + 0.7*k, 0.4), mix(color, GOLD_, golden(t, k, b)), 10*(t < CLAIM))
            else:
                put(gold, a, b, 0, GOLD_, 0)
        for line, s in zip(self.red, PARTNERS):
            put(line, TRIPLE, s, 1, CORAL, 4*used(t, k, s))

        for s, (box, text) in zip(SETS, self.sets):
            gold, red = golden(t, k, s), used(t, k, s)
            light = max(gold, red, bright(t, k, chain_of(k, s)))
            VGroup(box, text).scale(size/self.size).move_to(at[s])
            inside, edge = mix(BG, FAINT, 0.4 + 0.6*light), mix(BG, BLUE_, 0.3 + 0.7*light)
            letters = mix(BG, INK, 0.35 + 0.65*light)
            for color, share in ((GOLD_, gold), (CORAL, red)):
                inside, edge, letters = mix(inside, color, share), mix(edge, color, share), BG if share > 0.5 else letters
            box.set_fill(mix(BG, inside, shown(t, k))).set_stroke(mix(BG, edge, shown(t, k)), 2.5)
            text.set_fill(mix(BG, letters, shown(t, k)))
        self.size = size


class OrthogonalChains(NoteScene):
    footnote_text = "The case n = 4. This film shows the question, not the result."

    def construct(self):
        self.add(*[Picture(k, self.now) for k in range(3)])
        for start, stop, line, text in CAPTIONS:
            self.add(label(text).to_edge(UP, buff=0.4 + 0.54*line).add_updater(self.fade(start, stop), call_updater=True))
        self.footnote()
        self.wait(LENGTH, frozen_frame=False)

    def now(self):
        return self.renderer.time

    def fade(self, start, stop):
        return lambda text: text.set_opacity(ramp(self.now(), start, 0.4) - ramp(self.now(), stop, 0.3))
