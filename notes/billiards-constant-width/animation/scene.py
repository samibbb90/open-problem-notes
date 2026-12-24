"""A ball runs on closed billiard paths in a shape of constant width, and in a solid that has this shape as a slice.

paths.py computes the shape, the solid and every bounce, and tests the law of reflection.  While the ball runs, its path is
laid out as a straight bar, one side after the other, on the scale of the small picture beside it.  At every bounce a thin
disc shows the plane that touches the wall there; in the flat pictures it is seen from the edge and looks like a short line.

Render it from the main folder with:  animations/render.sh billiards-constant-width ConstantWidth 18
"""
import numpy as np
from style import *

from paths import FOUR, THREE, TWO, across, flat, follow, touch

# ---- the motion: everything on the screen is a function of the time t in seconds ------------------
ASIDE, LINE, SOLID = 2.9, 6.0, 10.0                 # the shape moves to the left; a line marks 2 widths; the solid turns up
RUNS = [(3.9, 2.0), (7.1, 2.35), (12.0, 2.6)]       # the ball on the three paths: start, and one second for each width
CLAIM, AGAIN, END = 15.1, 20.7, 22.0                # the claim of the note; back to the first picture

FIRST = "This shape has the same width in every direction"
CAPTIONS = [
    (-1, 2.8, FIRST),
    (3.1, 6.4, "A billiard ball goes back and forth: a closed path, 2 widths long"),
    (6.8, 9.7, "Another closed path, with 3 bounces, is longer"),
    (10.1, 14.7, "In space: a solid of constant width and a path with 4 bounces"),
    (CLAIM, AGAIN, "The note claims: in any dimension, shapes of constant width have\n"
                   "no closed path shorter than 2 widths. (In the plane this was known.)"),
    (AGAIN + 0.7, 99, FIRST),
]
EXAMPLES = "Computed examples. An illustration, not a proof."
FOOTNOTES = [
    (-1, CLAIM - 0.4, EXAMPLES),
    (CLAIM, AGAIN, "Which other shapes have this property is still open. An illustration, not a proof."),
    (AGAIN + 0.3, 99, EXAMPLES),
]


def ease(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t - start) / length, 0), 1)))


def shown(t, start, stop):
    """How visible something is that comes at one time and goes at another."""
    return ease(t, start, 0.4) - ease(t, stop, 0.3)


def travelled(t, k):
    """How far the ball has run on path k: at constant speed, but with a soft start and a soft stop."""
    start, seconds = RUNS[k]
    x, soft = min(max((t - start) / seconds, 0), 1), 0.07
    way = x * x / 2 / soft if x < soft else x - soft / 2 if x < 1 - soft else 1 - soft - (1 - x) ** 2 / 2 / soft
    return way / (1 - soft) * LENGTHS[k][-1]


# ---- the solid, seen from any side ------------------------------------------------------------------
# A view is a matrix with three rows: right, up, and towards the viewer.  In the first view the outline of the solid is the
# flat shape, with one corner up.
FRONT = np.array([flat(-90), flat(0), [3**-0.5] * 3])
YAW, TILT = -72, -10                                # the last view, in degrees


def view(t):
    share = 0.62 * ease(t, SOLID, 2.2) + 0.38 * ease(t, SOLID + 1, 6) - ease(t, AGAIN, 1.2)
    a, b = np.radians(YAW * share), np.radians(TILT * share)
    around = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    down = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return down @ around @ FRONT


def arc(a, b, start, stop, c=0):
    """The points of the solid with the directions cos(s) a + sin(s) b + c, where s runs from start to stop."""
    s = np.linspace(start, stop, 121)
    return np.stack(touch((np.outer(np.cos(s), a) + np.outer(np.sin(s), b) + c).T), axis=1)


# Four slices of the solid are copies of the flat shape.  The first one is the shape itself.
SLICES = [np.array([flat(0), flat(90)]) * signs for signs in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]

# The paths: the points of the bounces (the first one again at the end), and how far the ball has run at each of them.
WALLS = [TWO, THREE, FOUR]
PATHS = [np.array([touch(u) for u in path + path[:1]]) for path in WALLS]
LENGTHS = [np.concatenate([[0], np.cumsum(follow(path)[0])]) for path in WALLS]


# ---- drawing: every picture is a list of lines and areas -------------------------------------------
WIDTH, MIDDLE, LEFT_SIDE = 4.6, np.array([0, -0.25, 0]), np.array([-3.85, -0.25, 0])     # the large picture
SCALE, ROWS = 1.55, (1.55, -0.25, -2.05)                                                 # the small pictures and the bars
ICONS, BARS, NUMBERS = 0.35, 1.45, 6.08                                                  # three columns
DISC = 0.08                                                                              # radius of a disc, in widths


class Picture(VGroup):
    """Shows the lines and areas that paint() returns.  The number of drawn objects is fixed, because Manim makes its list of
    moving objects only once."""

    def __init__(self, paint, slots=110):
        super().__init__(*[VMobject().set_cap_style(CapStyleType.ROUND) for _ in range(slots)])
        self.paint = paint
        self.add_updater(lambda picture: picture.look(), call_updater=True)

    def look(self):
        parts = self.paint()
        assert len(parts) <= len(self.submobjects)
        for slot, (points, color, width, opacity) in zip(self.submobjects, parts):
            slot.set_points_as_corners(points)
            slot.set_stroke(color, width or 0, opacity if width else 0).set_fill(color, 0 if width else opacity)
        for slot in self.submobjects[len(parts):]:
            slot.clear_points()


def line(points, color, width, opacity=1.0):
    return points, color, width, opacity


def area(points, color, opacity=1.0):
    return points, color, None, opacity


def place(points, matrix, centre, width):
    """From the solid to the frame."""
    points = np.atleast_2d(points)
    return np.column_stack([points @ matrix[0], points @ matrix[1], np.zeros(len(points))]) * width + centre


def mix(a, b, share):
    return interpolate_color(ManimColor(a), ManimColor(b), float(np.clip(share, 0, 1)))


def body(matrix, centre, width, solid, inside, thin=1.0, opacity=1.0):
    """The solid (or, for solid = 0, only the flat shape) with something inside.  All of it is transparent."""
    right, up, near = matrix
    parts, front = [], []
    for height in np.radians(range(0, 90, 6) if solid > 0 else [0]):     # lighter where the wall faces the viewer
        shade = mix(mix(BG, BLUE_, 0.17), mix(BG, BLUE_, 0.08 + 0.26 * np.sin(height)), solid)
        level = arc(np.cos(height) * right, np.cos(height) * up, 0, TAU, np.sin(height) * near)
        parts.append(area(place(level, matrix, centre, width), shade, opacity))
    for number, (a, b) in enumerate(SLICES if solid > 0 else []):
        strength, middle = opacity * solid * (0.36 if number else 0.85), np.arctan2(b @ near, a @ near)
        front.append(line(place(arc(a, b, middle - PI / 2, middle + PI / 2), matrix, centre, width), BLUE_, 2.5 * thin, strength))
        parts.append(line(place(arc(a, b, middle + PI / 2, middle + 3 * PI / 2), matrix, centre, width), BLUE_, 2 * thin, 0.45 * strength))
    front.append(line(place(arc(right, up, 0, TAU), matrix, centre, width), BLUE_, 4 * thin, opacity))
    return parts + inside + front


class ConstantWidth(NoteScene):
    def construct(self):
        self.add(Picture(lambda: self.large_picture(self.now())), Picture(lambda: self.rows(self.now())))
        for k in range(3):
            self.add(always_redraw(lambda k=k: self.number(self.now(), k)))
        self.show(label("2 widths", 24).move_to([BARS + SCALE * LENGTHS[0][-1], ROWS[2] - 0.75, 0]), LINE + 0.4, AGAIN)
        for start, stop, text in CAPTIONS:
            lines = VGroup(*[label(part) for part in text.split("\n")]).arrange(DOWN, buff=0.16)
            self.show(lines.to_edge(UP, buff=0.45 if len(lines) == 1 else 0.28), start, stop)
        for start, stop, text in FOOTNOTES:
            self.show(label(text, SIZE_SMALL, GREY).to_edge(DOWN, buff=0.3), start, stop)
        self.wait(END, frozen_frame=False)

    def show(self, text, start, stop):
        """A text that comes at one time and goes at another."""
        self.add(text.add_updater(lambda m: m.set_opacity(shown(self.now(), start, stop)), call_updater=True))

    def now(self):
        return round(self.renderer.time * config.frame_rate) / config.frame_rate

    # -- the large picture
    def large_picture(self, t):
        matrix, centre = view(t), MIDDLE + (LEFT_SIDE - MIDDLE) * (ease(t, ASIDE, 0.9) - ease(t, AGAIN, 1.2))
        inside, above = self.gauge(t, centre), []
        for k in range(3):
            first, last = self.path(t, k, matrix, centre)
            inside, above = inside + first, above + last
        return body(matrix, centre, WIDTH, ease(t, SOLID, 1.2) - ease(t, AGAIN, 1.1), inside) + above

    def gauge(self, t, centre):
        """Two parallel lines that touch the shape, and the way straight across."""
        visible = 1 - ease(t, ASIDE, 0.4) + ease(t, AGAIN + 0.8, 0.5)
        if visible <= 0:
            return []
        angle, ends, parts = -70 + 180 * ease(t, 0.2, ASIDE - 0.4), [], []
        for side in (angle, angle + 180):
            end, along = place(touch(flat(side)), FRONT, centre, WIDTH)[0], place(flat(side + 90), FRONT, 0, 1.5)[0]
            parts.append(line([end - along, end + along], INK, 4, visible))
            ends.append(end)
        return parts + [line(ends, GOLD_, 5.5, visible)]

    def path(self, t, k, matrix, centre):
        """The way behind the ball, a disc at every bounce so far, and the ball.  Returns what is drawn before the front lines of
        the solid, and what is drawn after them."""
        visible, way = shown(t, RUNS[k][0] - 0.4, (RUNS[1][0] - 0.7, SOLID, AGAIN)[k]), travelled(t, k)
        first, last = [], []
        if visible <= 0:
            return first, last
        near = lambda point: np.clip(0.5 + point @ matrix[2] / 0.75, 0, 1) if k == 2 else 0.6     # 0: far away, 1: near
        for a, u, p in zip(LENGTHS[k], WALLS[k], PATHS[k]):
            if way >= a:
                strength = visible * min(1, (way - a) / 0.12 if a else 1) * (0.45 + 0.55 * near(p))
                if k < 2:                                                # in the flat shape the disc is seen from the edge
                    along = DISC * np.cross(FRONT[2], u)
                    last.append(line(place([p - along, p + along], matrix, centre, WIDTH), INK, 4, visible))
                    continue
                s, (one, two) = np.linspace(0, TAU, 41), across(u)
                disc = place(p + DISC * (np.outer(np.cos(s), one) + np.outer(np.sin(s), two)), matrix, centre, WIDTH)
                (first if np.dot(u, matrix[2]) < 0 else last).extend([area(disc, INK, 0.22 * strength), line(disc, INK, 3, strength)])
        for a, b, p, q in zip(LENGTHS[k], LENGTHS[k][1:], PATHS[k], PATHS[k][1:]):
            if way > a:
                points = p + np.linspace(0, min((way - a) / (b - a), 1), 9)[:, None] * (q - p)
                for piece in zip(points, points[1:]):
                    share = near(piece[0])
                    first.append(line(place(piece, matrix, centre, WIDTH), mix(BG, GOLD_, 0.5 + 0.9 * share), 3.5 + 4 * share, visible))
        ball = place([np.interp(way, LENGTHS[k], x) for x in PATHS[k].T], matrix, centre, WIDTH)[0]
        s = np.linspace(0, TAU, 41)
        return first, last + [area(ball + 0.13 * np.column_stack([np.cos(s), np.sin(s), 0 * s]), INK, visible)]

    # -- the small pictures and the bars
    def rows(self, t):
        parts = []
        for k, y in enumerate(ROWS):
            visible, way = shown(t, RUNS[k][0] - 0.5, AGAIN), travelled(t, k)
            if visible <= 0:
                continue
            matrix, centre = view(CLAIM + 3) if k == 2 else FRONT, np.array([ICONS, y, 0])
            sides = [line(place(side, matrix, centre, SCALE), GOLD_, 3.5, visible) for side in zip(PATHS[k], PATHS[k][1:])]
            parts += body(matrix, centre, SCALE, float(k == 2), sides, 0.6, visible)
            for a, b in zip(LENGTHS[k], LENGTHS[k][1:]):
                left, right = BARS + SCALE * a + 0.02, BARS + SCALE * min(way, b) - 0.02
                if right > left:
                    parts.append(area([[x, y + h, 0] for x, h in ((left, -0.1), (right, -0.1), (right, 0.1), (left, 0.1), (left, -0.1))], GOLD_, visible))
        share, visible = ease(t, LINE, 0.6), 1 - ease(t, AGAIN, 0.3)
        if share > 0 and visible > 0:
            x, top, bottom = BARS + SCALE * LENGTHS[0][-1], ROWS[0] + 0.45, ROWS[2] - 0.45
            parts.append(line([[x, top, 0], [x, top + (bottom - top) * share, 0]], INK, 2.5, visible))
        return parts

    def number(self, t, k):
        way = travelled(t, k)
        text = label(f"{way:.2f}", 32, disable_ligatures=True).set_opacity(shown(t, RUNS[k][0] - 0.2, AGAIN))
        return text.shift([NUMBERS, ROWS[k], 0] - text[1].get_corner(DL) - [0, 0.13, 0])         # the point stays in its place
