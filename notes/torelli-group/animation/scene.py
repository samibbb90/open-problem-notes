"""One basic move of the Torelli group, and how many such moves are needed (Manim Community Edition).

render:  animations/render.sh torelli-group BasicMove 7.2        (from the main folder of the repository)

The surface is a ring with ears, given by a distance function and drawn pixel by pixel.  A ring with k ears has k+1 holes.  Between the
two gold curves it is a straight tube with one ear.  This piece turns once around the axis of the tube; near the gold curves the tube is
twisted, and everything else stays at rest.  So at the end the surface is the same as before, and every point p of it has gone to F(p),
where F is a full twist along one gold curve and a full twist back along the other: a "bounding pair map of genus 1".  The blue loop is
not drawn by hand: at every moment it is the image of the first loop under this motion.

The numbers are 1^2 + 3^2 + ... + (2g-1)^2 for g = 3, 4, 5 holes.  They are not typed in: the scene counts the cells that it draws, and
every number appears only when all its cells are there.
"""
from functools import lru_cache

import numpy as np
from style import *

# ---- the surface; x to the right, y away from the viewer, z up ----------------------------------------------------
LONG, DEEP, CORNER, TUBE = 3.9, 1.8, 1.25, 0.48     # the ring: half length, half depth, radius of the corners, radius of the tube
AWAY, LOOP, THIN = 1.03, 0.62, 0.25                 # an ear: distance of its centre from the axis of the tube, its radius, its thickness
SOFT = 0.16                                         # the joints between the tube and the ears are rounded
RIGID, COLLAR = 0.88, 1.75                          # the part |x| < RIGID turns like a solid body, with the whole ear; the next part is twisted
CURVE = RIGID + COLLAR / 2                          # the gold curves are the circles x = -CURVE and x = CURVE around the front tube
STRAIGHT = LONG - CORNER                            # the front tube is straight for |x| < STRAIGHT; the twisted part ends before
ROUND = 4 * (STRAIGHT + DEEP - CORNER) + TAU * CORNER                          # the length of the ring

ELEVATION = 48 * DEGREES                            # we look down at this angle, from very far away
VIEW = np.array([[1, 0, 0], [0, np.sin(ELEVATION), np.cos(ELEVATION)], [0, -np.cos(ELEVATION), np.sin(ELEVATION)]])
LIGHT = np.array([-0.40, 0.70, 0.60]) / np.linalg.norm([-0.40, 0.70, 0.60])    # right, up, towards the viewer


def smooth_step(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def share(x):
    """How much of the turn the front tube makes at the place x: all of it in the middle, nothing outside."""
    return 1 - smooth_step((np.abs(x) - RIGID) / COLLAR)


def side(x, y):
    """Signed distance to the middle line of the ring in the plane of the ring, positive outside."""
    u, v = np.abs(x) - STRAIGHT, np.abs(y) - (DEEP - CORNER)
    return np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - CORNER


def tube(x, y, z):
    return np.hypot(side(x, y), z) - TUBE


def place(s):
    """The point of the middle line after the way s from the middle of the front, and the direction to the outside there."""
    way = [STRAIGHT, CORNER * PI / 2, 2 * (DEEP - CORNER), CORNER * PI / 2, 2 * STRAIGHT, CORNER * PI / 2, 2 * (DEEP - CORNER),
           CORNER * PI / 2, STRAIGHT]
    s, angle = s % ROUND, -PI / 2
    p = np.array([0, -DEEP])
    for k, length in enumerate(way):
        step = min(s, length)
        out, along = np.array([np.cos(angle), np.sin(angle)]), np.array([-np.sin(angle), np.cos(angle)])
        if k % 2:                                                              # a corner: a quarter of a circle
            angle += step / CORNER
            p = p + CORNER * (np.array([np.cos(angle), np.sin(angle)]) - out)
        else:
            p = p + step * along
        s -= step
        if s <= 0:
            break
    return p, np.array([np.cos(angle), np.sin(angle)])


def ear(x, y, z, s, size, turn):
    """An ear at the place s of the ring; turn is its angle around the axis of the tube (0: outside, 90 degrees: up)."""
    (px, py), (nx, ny) = place(s)
    a, b = (x - px) * nx + (y - py) * ny, (y - py) * nx - (x - px) * ny        # outwards and along the tube
    a, c = a * np.cos(turn) + z * np.sin(turn), z * np.cos(turn) - a * np.sin(turn)
    return np.hypot(np.hypot(a - size * AWAY, b) - size * LOOP, c) - size * THIN


def parts(p, ears, turn):
    """Distances of the point p to the tube and to every ear; the first ear is the one that turns."""
    return [tube(*p)] + [ear(*p, s, size, turn * (k == 0)) for k, (s, size, _) in enumerate(ears)]


def body(p, ears, turn):
    """A distance function of the whole body: negative inside, positive outside."""
    first, *others = parts(p, ears, turn)
    for d in others:
        first = np.minimum(first, d) - np.maximum(SOFT - np.abs(first - d), 0) ** 2 / (4 * SOFT)
    return first


def loop(s, turn):
    """The point of the blue loop at the place s of the ring, and the direction from the axis of the tube to it.
    At first the loop lies on the top of the tube; the turn carries it along."""
    (px, py), (nx, ny) = place(s)
    angle = PI / 2 + turn * share(s)                                           # on the front tube s is the coordinate x
    out = np.array([nx * np.cos(angle), ny * np.cos(angle), np.sin(angle)])
    return np.array([px, py, 0]) + TUBE * out, out


# ---- the picture of the surface, pixel by pixel --------------------------------------------------------------------
SAMPLES = 2                                         # 2 x 2 rays for every pixel
ALL_X, ALL_Y, NEAR = LONG + 2.05, 3.3, 3.2          # the body stays between these bounds (right, up, towards the viewer)


def rgb(colour):
    return np.array(ManimColor(colour).to_rgb())


def over(picture, colour, amount):
    return picture + (colour - picture) * np.clip(amount, 0, 1)[:, None]


@lru_cache(maxsize=2)                               # nothing is painted twice while nothing moves
def paint(turn, ears, marks, x, y, zoom):
    """RGBA pixels of the whole frame.  marks: how visible the gold piece and the blue loop are."""
    px, high, wide = config.pixel_height / config.frame_height, config.pixel_height, config.pixel_width
    pixels = np.zeros((high, wide, 4), dtype=np.uint8)
    left, right = [int(np.clip((x + s * ALL_X * zoom + config.frame_width / 2) * px, 0, wide)) for s in (-1, 1)]
    top, bottom = [int(np.clip((config.frame_height / 2 - y - s * ALL_Y * zoom) * px, 0, high)) for s in (1, -1)]
    u = ((np.arange(left * SAMPLES, right * SAMPLES) + 0.5) / (px * SAMPLES) - config.frame_width / 2 - x) / zoom
    v = (config.frame_height / 2 - y - (np.arange(top * SAMPLES, bottom * SAMPLES) + 0.5) / (px * SAMPLES)) / zoom
    u, v = [a.ravel().astype(np.float32) for a in np.meshgrid(u, v)]

    # every ray moves from the viewer to the body, always by its distance to the body
    to_body = VIEW.T.astype(np.float32)
    depth, moving, hit = np.full(len(u), NEAR, np.float32), np.arange(len(u)), np.zeros(len(u), bool)
    point = lambda k: [to_body[i, 0] * u[k] + to_body[i, 1] * v[k] + to_body[i, 2] * depth[k] for i in range(3)]
    for _ in range(90):
        d = body(point(moving), ears, turn)
        depth[moving] -= d
        hit[moving[d < 0.002]] = True
        moving = moving[(d >= 0.002) & (depth[moving] > -NEAR)]
        if len(moving) == 0:
            break
    seen = np.where(hit)[0]
    p = point(seen)

    corners = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], np.float32)
    normal = sum(c[:, None] * body([q + 0.004 * e for q, e in zip(p, c)], ears, turn) for c in corners)
    normal = VIEW @ (normal / np.linalg.norm(normal, axis=0))
    light, facing = np.clip(LIGHT @ normal, 0, 1), np.clip(normal[2], 0, 1)

    # colours: the gold piece, new ears in gold, the gold curves, the blue loop
    distance = np.array(parts(p, ears, turn))
    weight = np.exp(-(distance - distance.min(0)) / 0.04)
    front = p[1] < -(DEEP - CORNER)
    tints = np.array([marks * (front & (np.abs(p[0]) < CURVE))] + [np.full(len(seen), tint) for _, _, tint in ears])
    tint = (weight * tints).sum(0) / weight.sum(0)
    colour = over(np.tile(rgb(FAINT) * 0.55 + rgb(GREY) * 0.45, (len(seen), 1)), rgb(BG) * 0.25 + rgb(GOLD_) * 0.75, tint)
    colour = colour * (0.34 + 0.74 * light)[:, None]
    edge = over(np.tile(rgb(INK), (len(seen), 1)), rgb(GOLD_), tint)
    colour = over(colour, 0.9 * edge, 0.5 * smooth_step(1 - facing / 0.45))    # a light outline
    lit, on_tube = (0.74 + 0.30 * light)[:, None], distance[0] < 0.03
    line = lambda d, half: np.where(on_tube, np.clip((half - d) * px * zoom * SAMPLES + 0.5, 0, 1), 0)
    colour = over(colour, rgb(GOLD_) * lit, marks * front * line(np.abs(np.abs(p[0]) - CURVE), 0.055))
    q = np.clip((np.abs(p[0]) - RIGID) / COLLAR, 0, 1)
    slope = np.where(front, turn * TUBE * 6 * q * (1 - q) / COLLAR, 0)
    angle = np.arctan2(p[2], side(p[0], p[1])) - PI / 2 - np.where(front, turn * share(p[0]), 0)
    away = np.abs((angle + PI) % TAU - PI) * TUBE / np.hypot(1, slope)         # distance to the loop, measured on the tube
    colour = over(colour, rgb(BG) * 0.6, 0.8 * marks * line(away, 0.115))       # a dark border
    colour = over(colour, rgb(BLUE_) * lit, marks * line(away, 0.068))

    # the mean of the rays of every pixel
    rays = np.zeros((len(u), 4))
    rays[seen] = np.column_stack([np.clip(colour, 0, 1), np.ones(len(seen))])
    rays = rays.reshape(bottom - top, SAMPLES, right - left, SAMPLES, 4).mean((1, 3))
    rays[..., :3] /= np.maximum(rays[..., 3:], 1e-6)
    pixels[top:bottom, left:right] = np.round(255 * rays)
    return pixels


def on_screen(p, x, y, zoom):
    """The place of a point of the body in the frame."""
    a, b, _ = VIEW @ p
    return np.array([x + zoom * a, y + zoom * b, 0])


# ---- the clock: everything on the screen is a function of the time t in seconds ------------------------------------
TURN, TURNED = 0.5, 4.3                             # the gold piece turns
FOLLOW, FOLLOWED = 4.8, 7.6                         # a white dot follows the loop
MOVE, MOVED = 8.1, 9.5                              # the surface becomes small
FIRST = 11.8                                        # the squares for 3 holes
NEXT = [14.7, 17.0]                                 # one more hole, one more square
GROWN, FULL = 0.9, 1.5                              # so much later the new hole and the new square are complete
END, LENGTH = 20.9, 22.0                            # the first picture comes back

PLACE = (0, 0.05, 1), (-3.75, 1.05, 0.5)            # the large and the small picture of the surface: centre and size

CAPTIONS = [
    (-1, 4.3, "A surface with 3 holes. One move: the gold piece turns once"),
    (4.6, 7.8, "The blue loop now winds once forward, once back: 0 in total"),
    (8.1, 11.5, "There are infinitely many such moves. How few build them all?"),
    (FIRST, 14.3, "35 moves are enough, fewer are not (Johnson, 1983)"),
    (NEXT[0] - 0.1, 99, "The note claims: the next holes add 7 × 7, 9 × 9, 11 × 11, … moves"),
]


def ease(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t - start) / length, 0), 1)))


def shown(t, start, stop):
    """How visible something is that comes at one time and goes at another."""
    return ease(t, start, 0.4) - ease(t, stop, 0.3)


def turn_at(t):
    return TAU * ease(t, TURN, TURNED - TURN)


def plain(t):
    """How visible the gold piece and the blue loop are."""
    return 1 - ease(t, MOVE, 1.0)


def ears_at(t):
    """Place, size and gold share of every ear.  The first two stay where they are, and the new ones grow at the left and right end."""
    ears = [(0, 1, plain(t)), (ROUND / 2, 1, 0)]
    smallest = TUBE / (AWAY + LOOP + THIN)                                     # an ear of this size is still inside the tube
    for start, spot in zip(NEXT, (ROUND * 3 / 4, ROUND / 4)):
        if t > start:
            ears.append((spot, smallest + (1 - smallest) * ease(t, start, GROWN), 1))
    return tuple(ears)


# ---- the squares: one cell for every move --------------------------------------------------------------------------
SIDES = [1, 3, 5, 7, 9]
PITCH, GAP, FLOOR = 0.35, 0.4, -2.95                # distance of the cells, free space between the squares, bottom line
CELL = 0.285
STARTS = [FIRST + 0.1, FIRST + 0.3, FIRST + 0.6] + [start + GROWN - 0.1 for start in NEXT]
FILL = [0.1, 0.2, 0.4, 0.5, 0.5]                    # seconds that it takes to fill a square


def list_cells():
    """Place, time and number of the square of every cell; every square is filled from the bottom to the top."""
    cells, left = [], -(sum(SIDES) * PITCH + (len(SIDES) - 1) * GAP) / 2
    for k, n in enumerate(SIDES):
        for i in range(n * n):
            row, column = divmod(i, n)
            cells.append((np.array([left + (column + 0.5) * PITCH, FLOOR + (row + 0.5) * PITCH, 0]), STARTS[k] + FILL[k] * i / (n * n), k))
        left += n * PITCH + GAP
    return cells


def list_readouts():
    """What stands to the right of the small surface: (text, size, colour, height, when it comes, when it goes).
    The number for g holes is the number of cells in the first g squares."""
    count = lambda g: sum(square < g for _, _, square in list_cells())
    come, full, go = [MOVED - 0.1, *[t + GROWN for t in NEXT]], [FIRST + 1.2, *[t + FULL for t in NEXT]], [*NEXT, 99]
    lines = [("? moves", 64, INK, 1.4, come[0], full[0] - 0.3)]
    for k, holes in enumerate((3, 4, 5)):
        lines.append((f"{holes} holes", 36, INK, 2.25, come[k], go[k]))
        lines.append((f"{count(holes)} moves", 64, BLUE_ if k == 0 else GOLD_, 1.4, full[k], go[k]))
    return lines


# ---- the scene -----------------------------------------------------------------------------------------------------
class BasicMove(NoteScene):
    footnote_text = "The film shows the question and the numbers, not the proof."
    last_footnote = "If the proof is right, this answers Johnson’s question of 1983 completely."

    def construct(self):
        self.add(self.surface(), always_redraw(self.dot))
        for x, text, start in ((-2.2, "+1", 6.0), (2.2, "−1", 6.8)):
            self.add(self.fading(label(text, 40, BLUE_).move_to([x, -2.3, 0]), start, 7.8))
        self.add(*[self.cell(*c) for c in list_cells()])
        for text, size, colour, height, start, stop in list_readouts():
            self.add(self.fading(label(text, size, colour).move_to([3.4, height, 0]), start, stop))
        for start, stop, text in CAPTIONS:
            self.add(self.fading(label(text, 32).to_edge(UP, buff=0.4), start, stop))
        for start, stop, text in ((-1, NEXT[0] - 0.4, self.footnote_text), (NEXT[0] - 0.1, 99, self.last_footnote)):
            self.add(self.fading(label(text, SIZE_SMALL + 2, GREY).to_edge(DOWN, buff=0.3), start, stop))
        self.wait(LENGTH, frozen_frame=False)

    def now(self):
        """The time in the film; the last moments show the first picture again."""
        t = round(self.renderer.time * config.frame_rate) / config.frame_rate
        return t if t < END + 0.55 else 0

    def curtain(self):
        """How visible everything is: at the end the picture goes, and the first picture comes back."""
        t = self.renderer.time
        return 1 - ease(t, END, 0.5) + ease(t, END + 0.6, 0.45)

    def fading(self, part, start, stop):
        """Something that comes and goes."""
        return part.add_updater(lambda m: m.set_opacity(shown(self.now(), start, stop) * self.curtain()))

    # -- the surface
    def frame(self):
        """Centre and size of the picture of the surface."""
        way = ease(self.now(), MOVE, MOVED - MOVE)
        return tuple(a + (b - a) * way for a, b in zip(*PLACE))

    def surface(self):
        def picture():
            t = self.now()
            pixels = paint(turn_at(t), ears_at(t), plain(t), *self.frame()).copy()
            pixels[..., 3] = np.round(pixels[..., 3] * self.curtain())
            return pixels

        def update(image):
            image.pixel_array = picture()
        return ImageMobject(picture(), scale_to_resolution=config.pixel_height).add_updater(update)

    def dot(self):
        """A white dot runs along the loop; it goes behind the tube and comes back."""
        t = self.now()
        if not FOLLOW - 0.1 <= t <= FOLLOWED + 0.3:
            return VGroup()
        s = np.linspace(-4.2, 4.2, 500)
        points = np.array([loop(a, TAU)[0] for a in s])
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        spot, out = loop(np.interp(ease(t, FOLLOW, FOLLOWED - FOLLOW) * way[-1], way, s), TAU)
        visible = shown(t, FOLLOW - 0.1, FOLLOWED) * np.clip((VIEW @ out)[2] / 0.2, 0, 1)
        return VGroup(Dot(on_screen(spot, *self.frame()), radius=0.13, color=INK, fill_opacity=visible))

    # -- the numbers
    def cell(self, spot, start, square):
        colour = BLUE_ if square < 3 else GOLD_                                # blue: Johnson's theorem; gold: the claim of the note
        box = RoundedRectangle(width=CELL, height=CELL, corner_radius=0.05, stroke_width=0, fill_color=colour).move_to(spot)
        return box.add_updater(lambda m: m.set_fill(opacity=min(max((self.now() - start) / 0.15, 0), 1) * self.curtain()))
