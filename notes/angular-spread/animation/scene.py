"""An arrow walks over a cube to the opposite side.  The faces of the cube are bent, and it walks back.  (Manim Community Edition)

Every place and every angle on the screen is computed.  The body is the construction of the note in dimension 3,
    |x_i| + e*max(|x_j|, |x_k|) <= 1,
where e grows from 0 (the cube) to 1/10.  The arrow is the normal vector of its face.  A piece of a bar is the angle by which it turns
between two neighbouring faces on a shortest way from one side to the opposite side: two large angles (blue) and the small ones of the
zigzag (gold).  The angles for the dimensions 3 to 6 are read from data.json, which paths.py computes.  Render it with

    animations/render.sh angular-spread BentCube 13.2          (in the main folder)
"""
import json
from pathlib import Path

import numpy as np
from style import *

DATA = json.loads((Path(__file__).resolve().parent / "data.json").read_text(encoding="utf-8"))
ANGLES = {int(n): sorted(row["degrees"], reverse=True) for n, row in DATA.items()}      # the two large angles come first
E = 0.1                                             # how much the faces are bent at the end
LARGE = 45                                          # degrees; an angle is either much larger (blue) or much smaller (gold)
assert DATA["6"]["faces"] == 22584 and 0.0068 < np.radians(sum(ANGLES[6])) - np.pi < 0.0069     # as the last footnote says


# ---- the times, in seconds ------------------------------------------------------------------------------
WALK_1, LINE, BEND, WALK_2 = 0.8, 4.1, 7.0, 9.1     # the first walk, the line at 180 degrees, the bending, the way back
ZOOM, ROWS, CLAIM, END = 14.0, {4: 15.1, 5: 15.85, 6: 16.6}, 17.9, 21.1
DARK, LENGTH = END + 0.45, END + 0.9                # a dark moment, then the first picture comes back

CAPTIONS = [
    (-1, 3.8, "How far must the arrow turn on its way to the opposite side?"),
    (4.1, 6.7, "Gromov conjectured: no convex shape beats 180°, in any dimension"),
    (BEND, 13.2, "Bend the faces: the two big turns shrink, but a zigzag adds small ones"),
    (13.5, 17.6, "In 3D the zigzag falls short. Each new dimension closes more of the gap"),
    (CLAIM, 99, "The note claims: from dimension 6 on, some shapes beat 180°. Open: 3, 4, 5"),
]
FOOTNOTES = [
    (-1, 13.8, "Shown in 3D; the note’s claim is about dimension 6 and higher. An illustration, not a proof."),
    (14.1, 99, "Bars cut at the left. Dimension 6: the note’s example with 22,584 faces, π + 0.0068."),
]


def ease(t, start, length):
    """From 0 to 1, softly."""
    return float(EASE(min(max((t - start) / length, 0), 1)))


def shown(t, start, stop):
    """How visible something is that comes at one time and goes at another."""
    return ease(t, start, 0.4) - ease(t, stop, 0.3)


def mix(a, b, share):
    return a * (1 - share) + b * share


def bend(t):
    """0: the cube, 1: the bent cube."""
    return ease(t, BEND, 1.7)


# ---- the body, and a shortest way over it ---------------------------------------------------------------
def unit(v):
    return np.array(v, dtype=float) / np.linalg.norm(v)


def angle(a, b):
    """The angle between two vectors, in degrees."""
    return float(np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b)))


def faces(e):
    """The 24 faces of the body: three corners, normal vector, side (+-e_i), and the direction +-e_j in which the face is tilted."""
    axes = np.eye(3)
    for i, j in ((0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)):
        for side in (axes[i], -axes[i]):
            for tilt in (axes[j], -axes[j]):
                along = axes[3-i-j]
                corners = np.array([side, (side + tilt + along)/(1 + e), (side + tilt - along)/(1 + e)])
                yield corners, unit(side + e*tilt), side, tilt


def way(b, back=False):
    """A shortest way from the left side to the right side, or back: the places where it starts, crosses an edge or ends, and the normal
    vectors of the five faces between these places.  On the cube the three faces on the top are one face."""
    e, q, h = E*b, 0.42*b, 0.45
    u = 1/(1 + e)
    places = np.array([(e*h - 1, h, 0), (-u, u, 0), (-q, 1 - e*q, q), (q, 1 - e*q, q), (u, u, 0), (1 - e*h, h, 0)])
    normals = [unit(v) for v in ((-1, e, 0), (-e, 1, 0), (0, 1, e), (e, 1, 0), (1, e, 0))]
    return (places[::-1], normals[::-1]) if back else (places, normals)


def turns(b):
    """The four angles on this way, in degrees; the first and the last one are large."""
    normals = way(b)[1]
    return [angle(v, w) for v, w in zip(normals, normals[1:])]


assert np.allclose(sorted(turns(1), reverse=True), ANGLES[3], atol=1e-6)         # the picture agrees with data.json


def turned(normals, k, part):
    """The arrow during the turn number k."""
    a, b = normals[k], normals[k+1]
    size = np.radians(angle(a, b))
    return (np.sin((1 - part)*size)*a + np.sin(part*size)*b)/np.sin(size)


class Walk:
    """The times of a walk: the arrow goes over a face, turns at the edge, goes over the next face, and so on."""

    def __init__(self, start, b, pace, back=False):
        steps = np.linalg.norm(np.diff(way(b, back)[0], axis=0), axis=1)
        self.back, self.marks = back, np.concatenate([[0], np.cumsum(steps)])
        self.plan, now, here = [], start, 0.0
        for k, size in enumerate(turns(b) + [None]):
            if size == 0:
                continue                                                        # no edge here
            there = self.marks[k+1]
            self.plan.append((now, 0.15 + pace*(there - here), "go", (here, there)))
            now, here = now + self.plan[-1][1], there
            if size:
                self.plan.append((now, 0.75 if size > LARGE else 0.42, "turn", k))
                now += self.plan[-1][1]
        self.start, self.end = start, now

    def at(self, t):
        """How far the arrow has gone, and how much of each of the four turns it has made."""
        gone, made = 0.0, [0.0]*4
        for start, length, what, value in self.plan:
            part = ease(t, start, length)
            if part > 0 and what == "go":
                gone = mix(*value, part)
            elif part > 0:
                made[value] = part
        return gone, made


FIRST, SECOND = Walk(WALK_1, 0, 0.42), Walk(WALK_2, 1, 0.3, back=True)


def made(t):
    """How much of each turn is made at the time t: in the first walk up to the bending, then in the second walk."""
    return (FIRST if t < BEND else SECOND).at(t)[1]


def waiting(t):
    """1 during the second walk: the angles are dim until the arrow turns there."""
    return ease(t, WALK_2 - 0.4, 0.4) - ease(t, SECOND.end, 0.3)


# ---- the view -------------------------------------------------------------------------------------------
CENTRE, SIZE, DISTANCE = np.array([0, 0.36]), 1.43, 9.0                         # place and size of the body, distance of the eye
ELEVATION, SWING = np.radians(31), np.radians(32)


class View:
    """The body swings with the arrow, forth and back, so that the arrow is always on a side that we can see."""

    def __init__(self, t):
        a = SWING*(1 - 2*ease(t, WALK_1, FIRST.end - WALK_1) + 2*ease(t, WALK_2, SECOND.end - WALK_2))
        c = ELEVATION
        swing = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        self.turn = np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]]) @ swing
        self.eye = self.turn.T @ [0, 0, DISTANCE]

    def __call__(self, points):
        p = np.asarray(points) @ self.turn.T
        return CENTRE + SIZE*p[:, :2]*(DISTANCE/(DISTANCE - p[:, 2]))[:, None]

    def sees(self, place, normal):
        return (self.eye - place) @ normal > 0


# ---- the pictures are lists of shapes: points, colour and strength of the area, colour, width and strength of the line --------------
LIGHT = np.array([-0.06, 0.07, 0.09])               # how much a tilt in the direction x, y or z changes the brightness of a face
SHADE = np.array([0.27, 0.47, 0.35])                # brightness of the sides: left and right, top, front


def area(points, colour, strength=1.0, line=None, width=0.0):
    points = np.asarray(points)
    return np.vstack([points, points[:1]]), colour, strength, line or colour, width, strength if width else 0


def line(points, colour, width, strength=1.0):
    return np.asarray(points), BG, 0, colour, width, strength


def tint(brightness):
    return interpolate_color(ManimColor(BG), ManimColor(BLUE_), float(brightness))


def body(t):
    """The body, the way, the angles and the arrow at the time t."""
    here, b, view = 1 - ease(t, ZOOM - 0.3, 0.5), bend(t), View(t)
    if here == 0:
        return []
    seen = [face for face in faces(E*b) if view.sees(face[0][0], face[1])]
    shapes, edges = [], {}
    for corners, normal, side, tilt in seen:                                    # first in one colour, so that no gaps can be seen
        shapes.append(area(view(corners), tint(SHADE @ abs(side)), here, width=1.5))
    for corners, normal, side, tilt in seen:
        shapes.append(area(view(corners), tint(SHADE @ abs(side) + b*LIGHT @ tilt), here if b else 0))
        for x, y in ((1, 2), (0, 1), (0, 2)):
            edges[tuple(np.round(500*(corners[x] + corners[y])))] = corners[[x, y]], x == 0
    for ends, new in edges.values():
        shapes.append(line(view(ends), BLUE_, 1.7 if new else 2.6, here*(0.75*b if new else 0.95)))

    walk = FIRST if t < WALK_2 - 0.2 else SECOND
    (gone, share), (places, normals), marks = walk.at(t), way(b, walk.back), walk.marks
    trail = here*(1 - ease(t, WALK_2 - 0.6, 0.4) + ease(t, WALK_2 - 0.2, 0.1))
    for k in range(5):                                                          # the way is thin before the arrow and bright behind it
        if view.sees(places[k], normals[k]) and np.any(places[k] != places[k+1]):
            shapes.append(line(view(places[k:k+2]), INK, 2.2, 0.4*here))
            if gone > marks[k] and trail > 0:
                part = min(1, (gone - marks[k])/max(marks[k+1] - marks[k], 1e-9))
                shapes.append(line(view([places[k], mix(places[k], places[k+1], part)]), INK, 3.8, trail))
    sizes = turns(b)
    for k in (1, 2, 0, 3):                                                      # the angles
        if sizes[k] > 0:
            radius, colour, grown = (0.62, BLUE_, 1) if sizes[k] > LARGE else (0.8, GOLD_, min(1, 3*b))
            for part, strength in ((1 if t >= BEND else 0, grown*(1 - 0.75*waiting(t))), (made(t)[k], 1)):
                if part > 0:
                    arc = [places[k+1] + radius*turned(normals, k, x) for x in np.linspace(0, part, 24)]
                    fan = view([places[k+1], *arc])
                    shapes += [area(fan, colour, 0.42*here*strength), line(np.vstack([fan, fan[:1]]), colour, 2.2, here*strength)]
    foot = np.array([np.interp(gone, marks, places[:, i]) for i in range(3)])     # the arrow
    last = max((k for k in range(4) if share[k] > 0), default=0)
    a, z = view([foot, foot + 0.88*turned(normals, last, share[last])])
    along = (z - a)/np.linalg.norm(z - a)
    across, neck = np.array([-along[1], along[0]]), z - 0.25*along
    shapes.append(line([a, neck], INK, 5.5, here))
    shapes.append(area([z, neck + 0.125*across, neck - 0.125*across], INK, here))
    shapes.append(area([a + 0.08*np.array([np.cos(x), np.sin(x)]) for x in np.linspace(0, TAU, 24)], INK, here))
    return shapes


# ---- the bars -------------------------------------------------------------------------------------------
X180, NEAR, FAR = 4.75, 0.345, 10.3/180             # the place of 180 degrees; the length of one degree after and before the zoom
Y = {3: 1.4, 4: 0.3, 5: -0.8, 6: -1.9}              # the places of the bars after the zoom
LOW = -2.52                                         # the place of the first bar before the zoom


def zoom(t):
    return ease(t, ZOOM, 1.1)


def filling(n):
    """How long the small angles of the bar number n take to come."""
    return 0.9 if n == 6 else 0.6


def x_of(degrees, t):
    return X180 + (degrees - 180)*FAR*(NEAR/FAR)**zoom(t)


def left_end(t):
    return mix(x_of(0, 0), -4.05, zoom(t))


def y_of(n, t):
    return mix(LOW, Y[3], zoom(t)) if n == 3 else Y[n]


def half(t):
    """Half of the height of a bar."""
    return mix(0.21, 0.32, zoom(t))


def piece(n, t, start, size, colour, strength=1.0):
    """A piece of the bar number n, from start to start + size degrees."""
    x, z, y, h = max(x_of(start, t), left_end(t)), x_of(start + size, t), y_of(n, t), half(t)
    return [area([(x, y-h), (z, y-h), (z, y+h), (x, y+h)], colour, strength)] if z - x > 1e-6 and strength > 0 else []


def bars(t):
    shapes, cuts, rest = [], [], 1 - 0.5*ease(t, CLAIM, 0.5)                     # at the end the first three bars are less bright
    a, b, c, d = turns(bend(t))
    dim, done = 1 - 0.75*waiting(t), made(t)
    if t < BEND:
        shapes += piece(3, t, 0, 180, FAINT, 0.6)
    else:
        shapes += piece(3, t, a + d, 180 - a - d, BG) + piece(3, t, a + d, 180 - a - d, CORAL, 0.9*rest)
    for start, size, k in ((0, a, 0), (a, d, 3), (a + d, b, 1), (a + d + b, c, 2)):
        colour = BLUE_ if size > LARGE else GOLD_
        if t >= BEND:
            shapes += piece(3, t, start, size, BG) + piece(3, t, start, size, colour, dim*rest)
        shapes += piece(3, t, start, size*done[k], BG) + piece(3, t, start, size*done[k], colour, rest)
        cuts.append((3, start + size, size if t >= BEND or done[k] == 1 else 0))
    for n, start in ROWS.items():
        if t < start:
            continue
        come, fill = ease(t, start, 0.35), ease(t, start + 0.3, filling(n))*sum(ANGLES[n][2:])
        strength, place = rest if n < 6 else 1, 0
        shapes += piece(n, t, sum(ANGLES[n][:2]), 180 - sum(ANGLES[n][:2]), CORAL, 0.9*come*strength)
        for size in ANGLES[n]:
            if size > LARGE:
                shapes += piece(n, t, place, size, BG, come) + piece(n, t, place, size, BLUE_, come*strength)
                cuts.append((n, place + size, size))
            elif fill > 0:
                shapes += piece(n, t, place, min(size, fill), BG) + piece(n, t, place, min(size, fill), GOLD_, strength)
                cuts.append((n, place + size, max(0, fill - size + 0.01)))
                fill -= size
            place += size
    for n, place, size in cuts:                                                  # thin gaps between the pieces
        if size > 0 and x_of(place, t) > left_end(t) and place < 180:
            x, y = x_of(place, t), y_of(n, t)
            shapes.append(line([(x, y - half(t) - 0.02), (x, y + half(t) + 0.02)], BG, 2.2, min(1, size)))
    if t > ZOOM:                                                                 # the bars go on to the left
        x, top, bottom = left_end(t), 1.9, -2.9
        shapes.append(area([(x, top), (x + 0.72, top), (x + 0.72, bottom), (x, bottom)], [BG, BG], [zoom(t), 0], BG))
        shapes.append(line([(x, top), (x, bottom)], BG, 3, zoom(t)))
    drawn = ease(t, LINE - 0.3, 0.4)
    if drawn > 0:                                                                # the line at 180 degrees
        top, bottom = y_of(3, t) + half(t) + 0.16, y_of(3, t) - half(t) - 0.16
        bottom = mix(bottom, Y[6] - half(t) - 0.16, ease(t, ZOOM + 0.6, 0.6))
        shapes.append(line([(X180, top), (X180, mix(top, bottom, drawn))], INK, 3.6))
    return shapes


class Drawing(VGroup):
    """Shows the shapes that belong to the present moment."""

    def __init__(self, picture, now, slots=130):
        super().__init__(*[VMobject(joint_type=LineJointType.ROUND, sheen_direction=RIGHT) for _ in range(slots)])
        self.add_updater(lambda drawing: drawing.look(picture(now())), call_updater=True)

    def look(self, shapes):
        assert len(shapes) <= len(self.submobjects)
        for slot, (points, colour, strength, line_colour, width, line_strength) in zip(self.submobjects, shapes):
            slot.set_points_as_corners(np.column_stack([points, np.zeros(len(points))]))
            slot.fill_rgbas = slot.generate_rgbas_array(colour, strength)       # two strengths: from the left to the right
            slot.set_stroke(line_colour, width, line_strength)
        for slot in self.submobjects[len(shapes):]:
            slot.clear_points()


# ---- the scene ------------------------------------------------------------------------------------------
class BentCube(NoteScene):
    def construct(self):
        """Every part follows the clock, the texts too: so the film can end with its first picture."""
        self.add(Drawing(body, self.now), Drawing(bars, self.now))
        for start, stop, text in CAPTIONS:
            self.add(self.fading(label(text).to_edge(UP, buff=0.45), start, stop))
        for start, stop, text in FOOTNOTES:
            self.add(self.fading(label(text, SIZE_SMALL, GREY).to_edge(DOWN, buff=0.3), start, stop))
        for n in Y:
            name = label(f"dimension {n}" if n == 3 else str(n), 30).move_to([-4.3, Y[n], 0], aligned_edge=RIGHT)
            self.add(self.fading(name, ROWS.get(n, ZOOM + 0.8), 99))
        self.add(always_redraw(self.numbers))
        self.add(FullScreenRectangle(stroke_width=0, fill_color=BG).add_updater(self.darken))
        self.wait(LENGTH, frozen_frame=False)

    def now(self):
        """The time in the film; after the dark moment at the end it is 0 again."""
        t = round(self.renderer.time*config.frame_rate)/config.frame_rate
        return t if t < DARK else 0

    def darken(self, curtain):
        t = self.renderer.time
        curtain.set_fill(opacity=ease(t, END, DARK - END) - ease(t, DARK, LENGTH - DARK))

    def fading(self, part, start, stop):
        """A text that comes and goes."""
        return part.add_updater(lambda text: text.set_opacity(shown(self.now(), start, stop)))

    def numbers(self):
        """The sum of the angles beside every bar, and 180 degrees at the line."""
        t, rest = self.now(), 1 - 0.5*ease(self.now(), CLAIM, 0.5)
        total = abs(sum(size*part for size, part in zip(turns(0), made(t)))) if t < BEND else sum(turns(bend(t)))
        texts = [number(total, 0 if t < BEND else 2, "°", 32).set_opacity(rest)]
        for n, start in ROWS.items():
            text = number(sum(ANGLES[n]), 2, "°", 32, GOLD_ if n == 6 else INK)
            texts.append(text.set_opacity(ease(t, start + filling(n), 0.3)*(rest if n < 6 else 1)))
        texts[3].scale(1 + 0.2*ease(t, CLAIM, 0.5))                              # the result, in dimension 6
        for n, text in zip(Y, texts):
            text.move_to([X180 + 0.32, y_of(n, t), 0], aligned_edge=LEFT)
        goal = label("180°").move_to([X180, y_of(3, t) + half(t) + 0.42, 0]).set_opacity(ease(t, LINE, 0.4))
        return VGroup(*texts, goal)
