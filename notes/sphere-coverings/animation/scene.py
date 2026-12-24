"""Equal caps grow around the 62 published points until the last gaps close, all at the same moment.

gaps.py reads the published files; every place and every angle on the screen is computed from them.  The
pictures follow the definition of the covering radius: a pixel of the ball is coral if its nearest point
is farther away than the cap radius, and blue if it is not.

The ball is drawn in orthographic projection (a view from very far away); its back half is hidden.  The
round lens shows the middle of the same picture, 4.5 times larger.  The small rings mark the last gaps.
Render it from the main folder with:  animations/render.sh sphere-coverings SphereCovering 4.4
"""
from functools import lru_cache

import numpy as np
from style import *

from gaps import depth, gaps, listed_before, points

POINTS = np.array(points(62), dtype=float)
GAPS = gaps(62)                                     # the deepest gap comes first
FINAL = depth(GAPS[0][0])                           # the covering radius: 16.4848347680... degrees
SPOTS = np.array([spot for _, spot, _ in GAPS], dtype=float)
SPOTS /= np.linalg.norm(SPOTS, axis=1)[:, None]
LAST = SPOTS[[FINAL - depth(gap[0]) < 1e-12 for gap in GAPS]]       # the last gaps: 94 are equally deep
SPOT, NEAREST = SPOTS[0], GAPS[0][2]                # one of them, and the three points around it
TWIN = max(LAST[1:], key=lambda spot: spot @ SPOT)  # the last gap next to it


# ---- the motion: everything on the screen is a function of the time t in seconds ------------------
LOOK, OPEN, SLOW = 5.4, 5.7, 6.6                    # the caps wait while the lens opens, then they grow slowly
MARK, CLOSED = 9.6, 11.2                            # rings mark the last gaps; all of them close
LINES, COMPARE, END = 13.6, 16.6, 20.8              # three equal lines, the old value, the end
DARK, LENGTH = END + 0.7, END + 1.3                 # a dark moment, then the opening picture comes back
TURN = 64                                           # how far the ball turns, in degrees


def glide(times, speeds, total):
    """A motion without jumps: the integral of a piecewise linear speed, scaled to end exactly at total."""
    t = np.linspace(times[0], times[-1], 4001)
    v = np.interp(t, times, speeds)
    way = np.concatenate([[0], np.cumsum(v[1:] + v[:-1])])
    return lambda x: float(np.interp(x, t, way / way[-1] * total))


def ease(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t - start) / length, 0), 1)))


def shown(t, start, stop):
    """How visible something is that comes at one time and goes at another."""
    return ease(t, start, 0.4) - ease(t, stop, 0.3)


cap_radius = glide([0, 0.6, 3.9, LOOK, SLOW, 7.1, CLOSED], [1.2, 3.25, 3.25, 0, 0, 0.43, 0.43], FINAL)      # in degrees
turned = glide([0, 0.5, 4.0, LOOK], [0, 1, 1, 0], TURN)                                                     # in degrees

CAPTIONS = [
    (-1, 3.1, "How big must equal caps around these 62 points be to cover the ball?", INK),
    (3.4, 5.0, "Coral: not covered yet", CORAL),
    (LOOK, 9.3, "A closer look at the last gaps", INK),
    (MARK, 13.2, "All the last gaps close at the same moment", INK),
    (LINES, 16.2, "A last spot has three nearest points, all equally far away", INK),
    (COMPARE, 99, f"{float(listed_before(62)[:-1]) - FINAL:.3f}° less than the best listed before: far too little to see", INK),
]


def ring(t):
    """The rings around the last gaps: size in degrees, strength, colour.  They shrink with the gaps.
    When the gaps have closed, white rings open there."""
    if t < CLOSED:
        return 5 * (FINAL - cap_radius(t)), ease(t, MARK, 0.4), CORAL
    return 1 + 3.5 * ease(t, CLOSED, 0.9), 1 - ease(t, CLOSED, 0.9), INK


# The last view: the two neighbouring gaps lie side by side in the middle of the ball.
_z = (SPOT + TWIN) / np.linalg.norm(SPOT + TWIN)
_x = (SPOT - TWIN) / np.linalg.norm(SPOT - TWIN)
LAST_VIEW = np.array([_x, np.cross(_z, _x), _z])
AXIS = np.array([0.12, 0.95, 0.28]) / np.linalg.norm([0.12, 0.95, 0.28])        # the ball turns around this axis


def view(turn):
    """The matrix that puts the points in their places after a turn of the ball (x: right, y: up, z: to the viewer)."""
    angle = np.radians(turn - TURN)
    k = np.array([[0, -AXIS[2], AXIS[1]], [AXIS[2], 0, -AXIS[0]], [-AXIS[1], AXIS[0], 0]])
    return (np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k) @ LAST_VIEW


# ---- the pictures, pixel by pixel -----------------------------------------------------------------
CENTRE, RADIUS = np.array([-3.35, -0.1, 0]), 3.0    # the ball, in units of the frame
LENS, MAGNIFY, EYE = np.array([3.55, -1.12, 0]), 4.5, 0.38      # the lens; the circle on the ball that it shows
PX = config.pixel_height / config.frame_height      # pixels per unit
PIXELS = np.meshgrid((np.arange(config.pixel_width) + 0.5) / PX - config.frame_width / 2,
                     config.frame_height / 2 - (np.arange(config.pixel_height) + 0.5) / PX)


def rgb(colour):
    return np.array(ManimColor(colour).to_rgb())


def mix(a, b, share):
    return a * (1 - share) + b * share


@lru_cache(maxsize=2)                               # one ball, one lens: nothing is painted twice while nothing moves
def paint(cap, turn, ring_size, ring_strength, ring_colour, x, y, zoom, window, opacity):
    """The ball, seen through a round window with the centre (x, y): RGBA pixels for the whole frame."""
    scale = RADIUS * PX * zoom                      # pixels per radius of the ball
    u, v = PIXELS[0] - x, PIXELS[1] - y
    X, Y = u / (RADIUS * zoom), v / (RADIUS * zoom)
    from_edge = (1 - np.hypot(X, Y)) * scale        # in pixels
    alpha = opacity * np.clip(from_edge + 0.5, 0, 1) * np.clip((window - np.hypot(u, v)) * PX + 0.5, 0, 1)
    seen = alpha > 0
    X, Y, from_edge = X[seen], Y[seen], from_edge[seen]
    Z = np.sqrt(np.maximum(1 - X * X - Y * Y, 0))   # the pixel shows the spot (X, Y, Z)

    def inside(centres, angle):
        """How far inside the cap around each centre every pixel is: in pixels, counted from the rim."""
        C, cut = centres @ view(turn).T, np.cos(np.radians(angle))
        C = C[C[:, 2] > -np.sqrt(1 - cut * cut) - 0.01]                         # all other caps are behind the ball
        cosine, Zs = np.stack([X, Y, Z], axis=1) @ C.T, np.maximum(Z, 0.12)     # cosine > cut: the spot is in the cap
        slope = np.hypot(C[:, 0] - np.outer(X / Zs, C[:, 2]), C[:, 1] - np.outer(Y / Zs, C[:, 2]))
        return (cosine - cut) / (slope + 1e-9) * scale

    def over(picture, colour, share):
        return mix(picture, rgb(colour), share[:, None])

    caps = inside(POINTS, cap)
    covered = np.clip(caps.max(axis=1) + 0.5, 0, 1)                 # 0: no cap reaches this spot
    layers = np.maximum(np.clip(caps + 0.5, 0, 1).sum(axis=1), 1)
    blue = over(rgb(BG), BLUE_, np.minimum(0.45 + 0.15 * (layers - 1), 0.86))       # lighter where caps overlap
    picture = mix(rgb(CORAL), blue, covered[:, None])
    # The rim is drawn on the inner side of its cap, so that it never hides a gap.
    rim = np.clip(caps + 0.5, 0, 1) * np.clip(2.1 * PX / 90 + 0.5 - caps, 0, 1)
    picture = over(picture, BLUE_, 0.9 * rim.max(axis=1))
    picture = over(picture, BG, 0.45 * np.clip(1 - Z / 0.7, 0, 1) ** 2)             # a soft shadow towards the edge
    picture = over(picture, INK, 0.3 * np.clip(2.5 * PX / 90 - from_edge, 0, 1))    # the outline of the ball
    if ring_strength > 0:
        rings = np.clip(1.8 * PX / 90 - abs(inside(LAST, ring_size)), 0, 1)
        picture = over(picture, ring_colour, ring_strength * rings.max(axis=1))

    pixels = np.zeros((*seen.shape, 4), dtype=np.uint8)
    pixels[seen] = np.round(np.column_stack([picture, alpha[seen]]) * 255)
    return pixels


def ball(t):
    return paint(cap_radius(t), turned(t), *ring(t), *CENTRE[:2], 1, 2 * RADIUS, 1)


def lens(t):
    """Centre and radius of the lens.  It leaves its circle on the ball and grows on its way."""
    way = ease(t, OPEN, SLOW - OPEN)
    return mix(CENTRE, LENS, way), EYE * mix(1, MAGNIFY, way)


def lens_opacity(t):
    return shown(t, LOOK, LINES - 0.4)


def in_the_lens(t):
    centre, radius = lens(t)
    return paint(cap_radius(t), turned(t), *ring(t), *centre[:2], radius / EYE, radius, lens_opacity(t))


# ---- the scene ------------------------------------------------------------------------------------
COLUMN = 1.35       # left edge of the text beside the ball
DOT = 0.05          # radius of a white point

# One cap shows its radius as a gold line: the cap that stays closest to the middle while the ball turns.
SAMPLE = max(POINTS, key=lambda point: min((view(turn) @ point)[2] for turn in range(TURN + 1)))
ASIDE = view(turned(3)).T @ [0.8, -0.6, 0]


class SphereCovering(NoteScene):
    footnote_text = "Drawn from the 62 published points. An illustration, not a proof."

    def construct(self):
        """Every part follows the clock, the captions too: so the film can end with its first picture."""
        self.add(self.photo(ball), always_redraw(self.gold_lines), always_redraw(self.dots))
        self.add(self.photo(in_the_lens), always_redraw(self.lens_frame))
        self.add(self.title("cap radius", 2.4), always_redraw(self.readout))
        old = VGroup(self.title("best listed before", 0.4), self.value(listed_before(62)[:-1], -0.55, GREY))
        self.add(self.fading(old, COMPARE, 99))
        for start, stop, text, colour in CAPTIONS:
            self.add(self.fading(label(text, SIZE_TEXT, colour).to_edge(UP, buff=0.45), start, stop))
        self.footnote()
        self.add(FullScreenRectangle(stroke_width=0, fill_color=BG).add_updater(self.darken))
        self.wait(LENGTH, frozen_frame=False)

    # -- time and place
    def now(self):
        """The time in the film; after the dark moment at the end it is 0 again."""
        t = round(self.renderer.time * config.frame_rate) / config.frame_rate
        return t if t < DARK else 0

    def darken(self, curtain):
        t = self.renderer.time
        curtain.set_fill(opacity=ease(t, END, DARK - END) - ease(t, DARK, LENGTH - DARK))

    def on_screen(self, spot):
        """The place of a spot of the ball in the frame, and its height above the plane of the picture."""
        x, y, z = view(turned(self.now())) @ spot
        return CENTRE + RADIUS * np.array([x, y, 0]), z

    # -- the parts
    def photo(self, painter):
        """A picture that is painted anew for every moment."""
        def update(image):
            image.pixel_array = painter(self.now())
        return ImageMobject(painter(0), scale_to_resolution=config.pixel_height).add_updater(update)

    def fading(self, part, start, stop):
        """A text that comes and goes."""
        return part.add_updater(lambda text: text.set_opacity(shown(self.now(), start, stop)))

    def dots(self):
        """The points on the front half; they fade near the edge of the ball, so that none of them jumps."""
        dots = VGroup()
        for place, z in map(self.on_screen, POINTS):
            visible = min((RADIUS - DOT - np.linalg.norm(place - CENTRE)) / 0.06, 1)
            if z > 0 and visible > 0:
                dots.add(Dot(place, radius=DOT, color=INK, fill_opacity=visible))
        return dots

    def gold_line(self, start, towards, angle, opacity=1):
        """A line on the ball from one spot towards another; it is as long as the angle (in degrees)."""
        side = towards - (towards @ start) * start
        side /= np.linalg.norm(side)
        places = [self.on_screen(np.cos(s) * start + np.sin(s) * side)[0] for s in np.radians(np.linspace(0, angle, 14))]
        return VMobject(color=GOLD_, stroke_width=5, stroke_opacity=opacity).set_points_as_corners(places)

    def gold_lines(self):
        """Gold is the cap radius: first in one cap, at the end from a last spot to its three nearest points."""
        t = self.now()
        if t < LINES:
            return VGroup(self.gold_line(SAMPLE, ASIDE, cap_radius(t), shown(t, 0.4, 4.9)))
        lines = [self.gold_line(SPOT, POINTS[i], FINAL * ease(t, LINES + 0.2, 1.4)) for i in NEAREST]
        return VGroup(*lines, Dot(self.on_screen(SPOT)[0], radius=0.07 * ease(t, LINES, 0.3), color=GOLD_))

    def lens_frame(self):
        """The frame of the lens, its circle on the ball, and the two lines that touch both."""
        (centre, radius), opacity, frame = lens(self.now()), lens_opacity(self.now()), VGroup()
        way = np.linalg.norm(centre - CENTRE)
        if way > 0:
            for side in (1, -1):
                out = rotate_vector((centre - CENTRE) / way, side * np.arccos((EYE - radius) / way))
                frame.add(Line(CENTRE + EYE * out, centre + radius * out,
                               color=INK, stroke_width=1.5, stroke_opacity=0.35 * opacity))
        for place, size in ((CENTRE, EYE), (centre, radius)):
            frame.add(Circle(size, color=INK, stroke_width=3, stroke_opacity=opacity).move_to(place))
        return frame

    # -- the numbers
    def title(self, text, y):
        return label(text, SIZE_TEXT, GREY).move_to([COLUMN, y, 0], aligned_edge=LEFT)

    def value(self, text, y, colour):
        """A number of degrees; its decimal point always stands at the same place."""
        value = Text(text + "°", font=FONT, font_size=60, color=colour, disable_ligatures=True)
        return value.shift([COLUMN + 0.83, y, 0] - value[text.index(".")].get_corner(DL))

    def readout(self):
        """The cap radius: two decimals while it grows, then five more, one after the other."""
        t = self.now()
        text = f"{cap_radius(t):.2f}" if t < CLOSED else f"{FINAL:.7f}"[:6 + round((t - CLOSED) * 15)]
        return self.value(text, 1.45, GOLD_)
