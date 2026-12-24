"""Two drums with different shapes and the same tones (Manim Community Edition).

render:  animations/render.sh isospectral-drums SameTones 12.4        (from the main folder of the repository)

The drums are the two polygons of the first pair in the note.  Their corners and tiles are read from the published file
../zenodo/certificate.txt; the left drum is turned by a right angle, as in Figure 1 of the note.  At the beginning, both
shapes are built from one gold tile: every new tile grows out of a side of the one before and is its mirror image; the two
shades of gold tell the tile from its mirror image.  The tones and the moving shapes come from tones.py, which computes
them for each drum alone.  Every rung of the ladder is one tone: its left half is drawn at the height of the tone of the
left drum, and its right half at that of the right drum.
Chosen for the picture: how fast and how high the drums move.  Both follow the same clock and get the same energy.
"""
import numpy as np
from style import *

from tones import Drum, corners, inside, rows

# ---- the times, in seconds
GROW, STEP, FULL = 0.4, 0.55, 3.0                           # four steps fill the shapes with gold tiles; then the gold goes
TILT, STARTS = 3.2, [4.6, 7.5, 9.5, 11.5, 13.5]             # the view is tilted; four tones begin, and the fourth one ends
REST, CLAIM = 13.6, 16.9                                    # the other rungs come; the last caption
BACK, LENGTH = 20.7, 22.0                                   # back to the first picture

CAPTIONS = [
    (-1, 3.6, "Two drums with different shapes, each made of 15 copies of one tile"),
    (4.3, 7.1, "Their lowest tone is the same"),
    (7.5, 13.2, "Their next tones are the same, too"),
    (REST, 16.5, "Such pairs have been known since 1992. The note adds new ones."),
    (CLAIM, BACK, "The note claims: all tones agree. Which shapes can do this is still open."),
    (LENGTH - 0.6, 99, "Two drums with different shapes, each made of 15 copies of one tile"),
]

# ---- the picture
TONES, SHOWN = 22, len(STARTS) - 1                          # rungs of the ladder; tones that we see in motion
UNIT = 0.163                                                # the length 1 of the note, on the screen
PLACES = [np.array([-3.88, -0.1, 0]), np.array([3.83, -0.1, 0])]
ANGLE, WALL = 45 * DEGREES, 0.42                            # how much the view is tilted; how high the wall of a drum is
SPEED, ENERGY, TOP = 0.8, 6.0, 0.36                         # tone 1 swings 0.8 times a second; a skin at this height is bright
LOW, HIGH, RUNG = -2.45, 2.0, 0.72                          # the places of the lowest and the highest tone; half of a rung
PX, FINE = config.pixel_height / config.frame_height, 2     # pixels for the length 1; the skin is painted finer and then averaged


def ease(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t - start) / length, 0), 1)))


def shown(t, start, stop):
    """How visible something is that comes at one time and goes at another."""
    return ease(t, start, 0.4) - ease(t, stop, 0.3)


def mix(a, b, share):
    return interpolate_color(ManimColor(a), ManimColor(b), share)


# the colour of the skin: dark where it is low, bright where it is high
COLOURS = np.stack([np.interp(np.linspace(-1, 1, 511), [-1, 0, 1], channel) for channel in zip(
    *(mix(*c).to_rgb() for c in ((BLUE_, BG, 0.92), (BLUE_, BG, 0.6), (BLUE_, INK, 0.35))))], axis=1)
SHADES = [mix(GOLD_, BG, 0.08), mix(GOLD_, BG, 0.3)]        # the gold tile and its mirror image


def unfold(tiles):
    """All tiles, beginning with the first one.  For each: the step in which it appears, its corners, and the places on the
    common side with the tile before, from which the corners start."""
    found, left = [(0, tiles[0], tiles[0])], tiles[1:]
    for step, tile, _ in found:                             # the list grows while we read it
        for other in left[:]:
            same = np.isclose(tile, other).all(axis=1)      # mirror images: corner k of one tile belongs to corner k of the other
            if same.sum() == 2:
                start = [other[k if same[k] else k - 1 if same[k - 1] else (k + 1) % 4] for k in range(4)]
                found.append((step + 1, other, np.array(start)))
                left = [rest for rest in left if rest is not other]
    return found


class OnScreen:
    """One drum.  In the plan, x goes to the right and y goes away from the viewer; z goes up."""

    def __init__(self, member, place, turned, first_tile):
        self.place, drum = place, Drum(corners("I", member))
        self.tones, shapes = drum.solve(TONES)
        turn = np.array([[0, 1], [-1, 0]]) if turned else np.eye(2)         # points are rows; p @ turn is p, turned to the left
        middle = (np.min(drum.polygon @ turn, axis=0) + np.max(drum.polygon @ turn, axis=0)) / 2

        def plan(p):
            return (p @ turn - middle) * UNIT

        def heights(p):                                                     # of the shapes for the shown tones
            return drum.at((p / UNIT + middle) @ turn.T, shapes[:, :SHOWN]) * UNIT

        self.rim = plan(drum.polygon)
        tiles = [plan(tile) for tile in rows("TILE", "I", member)]
        tiles.insert(0, tiles.pop(first_tile - 1))
        self.tiles = unfold(tiles)

        # the lines between two tiles
        sides = [tuple(sorted(map(tuple, np.round([tile[i - 1], tile[i]], 6)))) for tile in tiles for i in range(4)]
        self.seams = [np.linspace(*map(np.array, side), 30) for side in sorted(set(sides)) if sides.count(side) == 2]
        self.on_seams = [heights(seam) for seam in self.seams]

        # the walls that face the viewer, from the back to the front
        walls = [(p, q) for p, q in zip(self.rim, np.roll(self.rim, -1, axis=0)) if q[0] > p[0] + 1e-6]
        self.walls = []
        while walls:
            free = next(k for k, wall in enumerate(walls) if not any(hides(wall, other) for other in walls if other is not wall))
            self.walls.append(walls.pop(free))

        # the spots of the skin that are painted, from the back to the front: where two spots meet on the screen, the front one stays
        (x0, y0), (x1, y1) = np.floor(self.rim.min(axis=0) * PX), np.ceil(self.rim.max(axis=0) * PX)
        x, y = np.meshgrid((np.arange(x0 * FINE, x1 * FINE) + 0.5) / FINE / PX, np.arange(y1, y0, -0.45 / FINE) / PX)
        spots = np.column_stack([x.ravel(), y.ravel()])
        self.spots = spots[inside(spots, self.rim)]
        self.on_spots = heights(self.spots).astype(np.float32)


def hides(a, b):
    """Is the wall a in front of the wall b?"""
    left, right = max(a[0][0], b[0][0]), min(a[1][0], b[1][0])
    depth = [np.interp((left + right) / 2, [p[0], q[0]], [p[1], q[1]]) for p, q in (a, b)]
    return right - left > 1e-6 and depth[0] < depth[1]


class SameTones(NoteScene):
    footnote_text = "Shapes from the note, tones computed. An illustration, not a proof."

    def construct(self):
        """Every part follows the clock, so the film can end with its first picture."""
        self.drums = [OnScreen("A", PLACES[0], True, 14), OnScreen("B", PLACES[1], False, 15)]
        for drum in self.drums:
            self.add(always_redraw(lambda drum=drum: self.wall(drum)), self.skin(drum), always_redraw(lambda drum=drum: self.lines(drum)))
        self.add(always_redraw(self.ladder))
        for start, stop, text in CAPTIONS:
            caption = label(text).to_edge(UP, buff=0.45)
            self.add(caption.add_updater(lambda m, a=start, b=stop: m.set_opacity(shown(self.now(), a, b)), call_updater=True))
        self.footnote()
        self.wait(LENGTH, frozen_frame=False)

    # -- time and place
    def now(self):
        return round(self.renderer.time * config.frame_rate) / config.frame_rate

    def angle(self):
        return ANGLE * (ease(self.now(), TILT, 1.3) - ease(self.now(), BACK, 1.0))

    def swing(self, drum):
        """How much of the shape of each shown tone the skin has now.  The clock is the same for both drums."""
        t, share, clock = self.now(), np.zeros(SHOWN, dtype=np.float32), SPEED / self.drums[0].tones[0]
        for k, (start, stop) in enumerate(zip(STARTS, STARTS[1:])):
            loud = ease(t, start, 0.4) - ease(t, stop - 0.1, 0.4)
            share[k] = loud * ENERGY / drum.tones[k] * np.sin(TAU * clock * drum.tones[k] * (t - start))
        return share

    def screen(self, drum, p, z=0):
        """Points of the plan at the height z, seen from the front and from above."""
        angle = self.angle()
        return drum.place + np.column_stack([p[:, 0], p[:, 1] * np.cos(angle) + z * np.sin(angle), 0 * p[:, 0]])

    # -- the parts
    def skin(self, drum):
        """The moving skin, painted spot by spot from the back to the front."""
        size, last = (config.pixel_height, config.pixel_width), [None]

        def paint(image):
            moment = self.angle(), *self.swing(drum)
            if last[0] == moment:                                           # nothing has moved
                return
            last[0] = moment
            z = drum.on_spots @ self.swing(drum)
            x, y, _ = (self.screen(drum, drum.spots, z) * [1, -1, 0] + [config.frame_width / 2, config.frame_height / 2, 0]).T * PX * FINE
            fine = np.zeros((size[0] * FINE, size[1] * FINE, 4), dtype=np.float32)
            fine[y.astype(int), x.astype(int), :3] = COLOURS[np.clip(255 + 255 * z / TOP, 0, 510).astype(int)]
            fine[y.astype(int), x.astype(int), 3] = 1
            picture = fine.reshape(size[0], FINE, size[1], FINE, 4).mean(axis=(1, 3))
            picture[:, :, :3] /= np.maximum(picture[:, :, 3:], 1e-6)
            image.pixel_array = np.round(picture * 255).astype(np.uint8)
        image = ImageMobject(np.zeros((*size, 4), dtype=np.uint8), scale_to_resolution=config.pixel_height)
        return image.add_updater(paint, call_updater=True)

    def wall(self, drum):
        """The wall of the drum below the rim; its parts are brighter if they face to the right."""
        parts, down = VGroup(), np.array([0, WALL * np.sin(self.angle()), 0])
        for p, q in drum.walls if down[1] else []:
            colour = mix(BG, BLUE_, 0.24 + 0.14 * (q - p)[1] / np.linalg.norm(q - p))
            a, b = self.screen(drum, np.array([p, q]))
            parts.add(Polygon(a, b, b - down, a - down, color=colour, stroke_width=1, fill_opacity=1))
        return parts

    def gold(self, drum):
        """The gold tiles.  A new one grows out of the side that it has in common with the tile before."""
        parts, t = VGroup(), self.now()
        for step, tile, start in drum.tiles:
            way, there = ease(t, GROW + STEP * (step - 1), STEP) if step else 1, 1 - ease(t, FULL, 0.6)
            if step == 0:                                                   # the film begins and ends with the first tile
                there += ease(t, LENGTH - 0.6, 0.55)
            if way and there:
                corners = self.screen(drum, start + way * (tile - start))
                parts.add(Polygon(*corners, stroke_width=0, fill_color=SHADES[step % 2], fill_opacity=there))
        return parts

    def lines(self, drum):
        """The gold tiles, the edges of all tiles, and the rim."""
        parts, swing = self.gold(drum), self.swing(drum)
        for seam, heights in zip(drum.seams, drum.on_seams):
            line = VMobject(stroke_color=mix(BLUE_, INK, 0.3), stroke_width=1.6, stroke_opacity=0.5)
            parts.add(line.set_points_as_corners(self.screen(drum, seam, heights @ swing)))
        return parts.add(Polygon(*self.screen(drum, drum.rim), color=mix(BLUE_, INK, 0.35), stroke_width=3.5))

    def ladder(self):
        """One rung for each tone, from low to high.  Both halves are drawn on their own."""
        t, parts = self.now(), VGroup()
        there = ease(t, TILT + 0.5, 0.7) - ease(t, BACK, 0.5)
        if not there:
            return parts
        parts.add(Line([0, LOW - 0.2, 0], [0, HIGH + 0.2, 0], color=GREY, stroke_width=2))
        parts.add(Polygon([-0.07, HIGH + 0.18, 0], [0.07, HIGH + 0.18, 0], [0, HIGH + 0.33, 0], color=GREY, fill_opacity=1, stroke_width=0))
        parts.add(label("high", 24, GREY).move_to([0, HIGH + 0.57, 0]), label("low", 24, GREY).move_to([0, LOW - 0.42, 0]))
        lowest, highest = (np.mean([drum.tones[k] for drum in self.drums]) for k in (0, -1))
        for k in range(TONES):
            begin, time = (STARTS[k] + 0.2, 0.6) if k < SHOWN else (REST + 0.3 + 0.12 * (k - SHOWN), 0.35)
            way, wave = ease(t, begin, time), CLAIM + 0.4 + 0.05 * k        # at the end, gold runs once through the ladder
            sounds = 1 - ease(t, STARTS[k + 1] + 0.1, 0.2) if k < SHOWN else 0
            colour = mix(INK, GOLD_, sounds + ease(t, wave, 0.25) - ease(t, wave + 0.35, 0.5))
            for drum, side in zip(self.drums, (-RUNG, RUNG)):
                y = LOW + (HIGH - LOW) * (drum.tones[k] - lowest) / (highest - lowest)
                if way:
                    parts.add(Line([side, y, 0], [side * (1 - way), y, 0], color=colour, stroke_width=3.4 + 2.2 * sounds))
        return parts.set_opacity(there)
