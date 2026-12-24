"""A 3-bridge knot that one 4-move unties (Manim Community Edition).

render:  animations/render.sh four-move-3-bridge-knots FourMove 2        (from the main folder of the repository)

All curves are curves in space: x, y are the coordinates on the screen, z points to the viewer.  The string gets a gap exactly where
another part of it passes in front, so over and under are never drawn by hand.  The knot and its motion come from data.json, which is
made by make_data.py and checked by check_example.py.  The 4-move turns the lower ends of the two strands of the left column by four
half turns; the rest of the knot does not move.
"""
import json
import os

from scipy.interpolate import CubicSpline, PchipInterpolator

from style import *

WIDTH, GAP = 0.155, 0.085                         # thickness of the string, free space on each side of an upper strand
STEP = 0.045                                      # distance of the points at which the string is drawn
CUT = 0.30                                        # width of the cut
TILT = 0.30                                       # the plate that turns the two ends is seen a little from above
DIM = 0.55                                        # share of the background colour in the parts that are not important now
SIZE_CAPTION, SIZE_LABEL, SIZE_DIGIT, SIZE_FOOT = 36, 30, 64, 25


# ------------------------------------------------------------------------------------------------------------- curves
def soft(t):
    """0 for t <= 0, 1 for t >= 1, smooth in between."""
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def spline(points, closed, count=None):
    """Smooth curve through the points (cubic spline by arc length), returned as points at equal distances of about STEP."""
    p = np.vstack([points, points[:1]]) if closed else np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u = np.linspace(0, s[-1], count or max(8, int(round(s[-1]/STEP))), endpoint=not closed)
    return CubicSpline(s, p, bc_type="periodic" if closed else "natural")(u)


def column(axis, half_width, top, bottom, half_twists, side, tilt=0.0):
    """One strand of a column, from top to bottom; it starts on the left (side = -1) or on the right (side = 1).
    With tilt > 0 the lowest fifth is seen a little from above, so that the lower end moves on an ellipse when it is turned."""
    s = np.linspace(0, 1, int(round(2*(top-bottom)/STEP)))
    x, z = [side*half_width*f(np.pi*half_twists*s) for f in (np.cos, np.sin)]
    return np.stack([axis+x, top+(bottom-top)*s-tilt*z*soft((s-0.8)/0.2), z], 1)


def crossings(p):
    """The crossings of the closed polygon p in the picture, each as a pair of places on the polygon (point number plus fraction)."""
    cross = lambda a, b: a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]
    edge, way = np.roll(p, -1, 0)-p, p[None]-p[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        det = cross(edge[:, None], edge[None])
        s, t = cross(way, edge[None])/det, cross(way, edge[:, None])/det
        found = zip(*np.where((s >= 0) & (s < 1) & (t >= 0) & (t < 1)))
    return [np.array([i+s[i, j], j+t[i, j]]) for i, j in found if 1 < j-i < len(p)-1]


# ------------------------------------------------------------------------------------------------------------- the picture of a string
class Piece:
    """A piece of string: points in space, one colour or a list with one colour for every point.  Only pieces of one group can cross."""

    def __init__(self, points, color=BLUE_, closed=False, group=0):
        self.points, self.color, self.closed, self.group = np.asarray(points), color, closed, group

    def numbers(self, a, b):
        """The point numbers a, ..., b; on a closed piece they may run past its end."""
        k = np.arange(a, b+1)
        return k % len(self.points) if self.closed else k[(k >= 0) & (k < len(self.points))]

    def strokes(self, a, b):
        """The string from point a to point b, as a list of (points, colour, width)."""
        k = self.numbers(a, b)
        if not isinstance(self.color, list):
            return [(self.points[k], self.color, WIDTH)]
        cut = [0]+[i for i in range(1, len(k)) if self.color[k[i]] != self.color[k[i-1]]]+[len(k)]
        return [(self.points[k[i:j+2]], self.color[k[i]], WIDTH) for i, j in zip(cut, cut[1:])]

    def border(self, others):
        """Width of the dark border at every point, as a share of GAP; it is 0 where nothing of the string is behind.
        Where the string turns back, both parts belong to one bend.  There the border begins with 0 at the tip of the bend and hides
        at most half of the lower part, so that one can see that the string goes on."""
        result = np.zeros(len(self.points))
        for other in others:
            distance = np.linalg.norm(self.points[:, None, :2]-other.points[None, :, :2], axis=2)
            depth = self.points[:, None, 2]-other.points[None, :, 2]
            detour = self.detour(distance) if other is self else np.full(distance.shape, 9.0)
            front = (distance < WIDTH+GAP) & (depth > 0) & (detour > 0.01)
            nearest = np.where(front, distance, 9.0).min(1)
            bend, deep = [np.where(front, a, 0.0).max(1) for a in (detour, depth)]
            share = np.minimum(1, nearest/(2*GAP)+soft((bend-0.35)/0.3))*soft(bend/0.15)*soft((deep-0.05)/0.15)
            result = np.maximum(result, share)
        return result

    def detour(self, distance):
        """For all pairs of points: on the way from the first to the second, how much farther away does the string go (in the picture)?"""
        n = len(self.points)
        i, m = np.arange(n)[:, None], np.arange(n)[None]
        forth = np.maximum.accumulate(np.where(self.closed | (i+m < n), distance[i, (i+m) % n], 9.0), 1)
        back = np.maximum.accumulate(np.where(self.closed | (i-m >= 0), distance[i, i-m], 9.0), 1)
        return np.minimum(forth[i, (m-i) % n], back[i, (i-m) % n])-distance


class Plate:
    """The plate that holds and turns the two lower ends of the column; it is behind the string."""

    def __init__(self, axis, half_width, y, shown):
        self.x, self.y, self.radius, self.shown = axis, y, (half_width+0.15)*shown, shown

    def strokes(self):
        a = np.linspace(0, 2*np.pi, 73)
        rim = np.stack([self.x+self.radius*np.cos(a), self.y+TILT*self.radius*np.sin(a)], 1)
        return [(rim, mix(FAINT, 1-self.shown), None), (rim, mix(INK, 1-self.shown), 0.04)] if self.shown > 0.05 else []

    def behind(self, points):
        """For every point: is the plate behind it?"""
        return np.hypot(points[:, 0]-self.x, (points[:, 1]-self.y)/TILT) < self.radius


def ribbon(points, half):
    """The outline of a ribbon along the points; half is half of its width at every point."""
    along = np.gradient(points[:, :2], axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    side = np.stack([-along[:, 1], along[:, 0]], 1)*half[:, None]
    return np.vstack([points[:, :2]+side, (points[:, :2]-side)[::-1]])


def draw(pieces, plate=None):
    """Everything from the back to the front, as a list of (points, colour, width); an area has the width None.  First every piece is
    drawn; then every part that lies in front of another part is drawn again on a dark ribbon, in short parts sorted by depth."""
    result, parts = plate.strokes() if plate else [], []
    for p in pieces:
        result += p.strokes(0, len(p.points)+1)
        border = p.border([q for q in pieces if q.group == p.group])
        front = np.where(border > 0)[0]
        border = np.max([border, np.append(border[1:], border[0]*p.closed), np.append(border[-1]*p.closed, border[:-1])], 0)
        for run in np.split(front, np.where(np.diff(front) > 1)[0]+1):
            for k in range(0, len(run), 5):
                a, b = run[k], run[k:k+5][-1]
                parts.append((p.points[a:b+1, 2].mean(), len(parts), p, a, b, border))
    for _, _, p, a, b, border in sorted(parts, key=lambda part: part[:2]):
        k = p.numbers(a-2, b+2)
        half = WIDTH/2-0.02+(GAP+0.02)*border[k]
        result.append((ribbon(p.points[k], half), BG, None))
        on = plate.behind(p.points[k]) if plate else np.zeros(len(k), bool)
        if on.sum() > 1:                                                       # in front of the plate the ribbon has its colour
            result.append((ribbon(p.points[k[on]], half[on]), FAINT, None))
        result += p.strokes(a-4, b+4)
    return result


def mix(color, share, other=BG):
    """The colour with this share of another colour."""
    return interpolate_color(ManimColor(color), ManimColor(other), float(share)).to_hex()


class String(VGroup):
    """Shows what picture() returns and follows its changes.  The number of drawn objects is fixed, because Manim makes its list of
    moving objects only once for every animation."""

    def __init__(self, picture, slots=150):
        super().__init__(*[VMobject(joint_type=LineJointType.ROUND).set_cap_style(CapStyleType.BUTT) for _ in range(slots)])
        self.picture = picture
        self.add_updater(lambda m: m.look(), call_updater=True)

    def look(self):
        strokes = [s for s in self.picture() if len(s[0]) > 1]
        assert len(strokes) <= len(self.submobjects)
        for slot, (points, color, width) in zip(self.submobjects, strokes):
            area = width is None
            points = np.vstack([points, points[:1]]) if area else points
            slot.set_points_as_corners(np.column_stack([points[:, :2], np.zeros(len(points))]))
            slot.set_stroke(color, 0 if area else 100*width, 1).set_fill(color, float(area))
        for slot in self.submobjects[len(strokes):]:
            slot.clear_points()


def capsule(axis, half_width, top, bottom):
    """The place of the move, drawn behind the string."""
    box = RoundedRectangle(width=2*half_width+0.8, height=top-bottom+0.8, corner_radius=half_width+0.39)
    return DashedVMobject(box.move_to([axis, (top+bottom)/2, 0]), num_dashes=56, dashed_ratio=0.5).set_stroke(GREY, 2.5).set_z_index(-1)


# ------------------------------------------------------------------------------------------------------------- the scene
class FourMove(NoteScene):
    footnote_text = "The film shows one example, not the proof"
    question = "Bending alone cannot turn this knot into a circle"

    def construct(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")) as f:
            data = json.load(f)
        c = data["column"]
        self.place = c["axis"][0], c["half_width"], c["top"], c["bottom"]
        self.before, self.after = c["half_twists_before"], c["half_twists_after"]
        self.fixed = [spline(np.array(p)/1000, False) for p in data["fixed"]]
        self.motion = np.array(data["motion"])/1000
        self.add(label(self.footnote_text, SIZE_FOOT, GREY).to_edge(DOWN, buff=0.28))
        self.show_knot()
        self.show_move()
        self.show_bending()
        self.show_result()

    def line(self, text):
        return label(text, SIZE_CAPTION).to_edge(UP, buff=0.36)

    def say(self, text, *others, run_time=0.7):
        """Like caption(), but the old line leaves before the new one comes, and other animations can run at the same time."""
        old, self._caption = self._caption, self.line(text)
        self.play(FadeOut(old, rate_func=lambda t: smooth(min(1, 2.2*t))),
                  FadeIn(self._caption, rate_func=lambda t: smooth(max(0, 1.8*t-0.8))), *others, run_time=run_time)

    # ---- the knot and its three bridges
    def show_knot(self):
        self.knot = np.vstack([column(*self.place, self.before, -1), self.fixed[0][1:], column(*self.place, self.before, 1)[1:],
                               self.fixed[1][1:-1]])
        high = np.where(self.knot[:, 1] > self.place[2]+0.05)[0]
        arcs = np.split(high, np.where(np.diff(high) > 1)[0]+1)                # the three arcs above the columns
        lights = [ValueTracker(0) for _ in arcs]

        def picture():
            color = [BLUE_]*len(self.knot)
            for arc, light in zip(arcs, lights):                               # each bridge lights up from its middle to its ends
                for i, k in enumerate(arc):
                    if abs(2*i/(len(arc)-1)-1) < light.get_value():
                        color[k] = GOLD_
            return draw([Piece(self.knot, color, closed=True)])

        string, self._caption = String(picture), self.line(self.question)
        name = label("three bridges", SIZE_LABEL, GOLD_).move_to([4.0, 2.4, 0])
        self.add(string, self._caption)
        self.wait(0.4)
        self.play(LaggedStart(*[light.animate.set_value(1.01) for light in lights], lag_ratio=0.45), FadeIn(name), run_time=1.2)
        self.wait(1.2)
        self.play(*[light.animate.set_value(0) for light in lights], FadeOut(name), run_time=0.5)
        self.remove(string)

    # ---- one 4-move on the left column
    def show_move(self):
        axis, half, top, bottom = self.place
        turns, cut, gold = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        over = [np.vstack([p[0]+[0, 0.03, 0], p, p[-1]-[0, 0.03, 0]]) for p in self.fixed]       # they overlap the column a little

        def picture():
            now, open_ = self.before+(self.after-self.before)*turns.get_value()/4, cut.get_value()
            blue = mix(BLUE_, DIM*gold.get_value())
            pieces = [Piece(p[int(round(CUT*open_/STEP)):], blue) for p in over]
            for side in (-1, 1):
                strand = column(*self.place, now, side, TILT*open_)
                color = [GOLD_ if abs(s) < 1.01*gold.get_value() else blue for s in np.linspace(-1, 1, len(strand))]
                pieces.append(Piece(strand, color, group=1))
            return draw(pieces, Plate(axis, half, bottom, open_))

        string, self.box = String(picture), capsule(*self.place)
        self.add(string)
        self.say("One 4-move: cut, four half turns, glue", FadeIn(self.box), gold.animate.set_value(1), run_time=0.9)
        self.wait(0.4)

        spot = np.array([axis-2.4, (top+bottom)/2, 0])
        digits = [label(str(k), SIZE_DIGIT, GOLD_).move_to(spot+0.13*UP) for k in range(5)]
        unit = label("of 4 half turns", 28).move_to(spot+0.62*DOWN)
        self.play(cut.animate.set_value(1), FadeIn(digits[0]), FadeIn(unit), run_time=0.6)
        for k in range(1, 5):
            self.play(turns.animate.set_value(k), run_time=0.72)
            self.remove(digits[k-1])
            self.add(digits[k])
            if k < 4:
                self.wait(0.2)
        self.play(cut.animate.set_value(0), run_time=0.5)
        self.say("Three crossings undone, one new one made", FadeOut(digits[4]), FadeOut(unit))
        self.wait(1.5)
        self.remove(string)

    # ---- after the 4-move the string is only bent
    def show_bending(self):
        motion, last = self.motion, len(self.motion)-1
        time, flow = ValueTracker(0), ValueTracker(0)

        # The motion is stored with 200 points for every moment.  The small difference between its first curve and the curve drawn so far
        # (less than one pixel in the picture) is removed slowly.
        start = spline(motion[0], True)
        so_far = [column(*self.place, self.after, -1), self.fixed[0], column(*self.place, self.after, 1), self.fixed[1]]
        rest = spline(np.vstack([p[:-1] for p in so_far]), True, len(start))-start

        # Gold is first the column and then the loop that begins and ends at the new crossing.  Places are shares of the whole string.
        length = np.cumsum([0]+[np.linalg.norm(np.diff(p, axis=0), axis=1).sum() for p in so_far])
        ends, loop = length[:4]/length[4], self.follow_loop()                  # the ends of the two strands of the column

        def picture():
            moment = time.get_value()*last
            i = min(int(moment), last-1)
            curve = spline(motion[i]+(moment-i)*(motion[i+1]-motion[i]), True)
            n = len(curve)
            curve += rest[np.arange(n)*len(rest)//n]*(1-soft(moment/10))
            a, b = [np.interp(moment, np.arange(len(loop)), side) for side in loop.T]
            now = ends+flow.get_value()*(np.array([a, (a+b)/2, (a+b)/2, b])-ends)
            blue = mix(BLUE_, DIM*(1-flow.get_value()))
            gold = mix(blue, soft((b-a)/0.03), GOLD_)                          # it fades when the loop has gone
            color = [gold if now[0] < k/n <= now[1] or now[2] <= k/n < now[3] else blue for k in range(n)]
            return draw([Piece(curve, color, closed=True)])

        string = String(picture)
        self.add(string)
        self.say("Now bending is enough", FadeOut(self.box), flow.animate.set_value(1), run_time=0.8)
        # seconds -> stored moment: slow until the gold loop has gone (moment 39); one crossing is left from 59 on, none from 110 on
        pace = PchipInterpolator([0, 0.4, 1.6, 3.4, 4.9, 6.1, 6.7], [0, 2, 14, 39, 59, 108, last])
        self.play(time.animate.set_value(1), run_time=6.7, rate_func=lambda t: float(pace(6.7*t))/last)
        self.remove(string)

    def follow_loop(self):
        """The loop that the new crossing cuts off, for every stored moment until this crossing has gone: the two places of the crossing
        on the string, as shares of its length.  At the end they run together."""
        n = self.motion.shape[1]
        pair = min(crossings(self.motion[0]), key=lambda c: abs(self.motion[0][int(c[0]), 0]-self.place[0]))
        loop = [pair]
        for p in self.motion[1:]:
            near = [c for c in crossings(p) if abs(c-pair).sum() < 0.08*n]
            if not near:
                break
            pair = min(near, key=lambda c: abs(c-pair).sum())
            loop.append(pair)
        loop += [pair+(pair.mean()-pair)*min(1, k/3) for k in range(1, 6)]
        average = lambda a: np.convolve(np.pad(a, 2, mode="edge"), np.array([1, 2, 3, 2, 1])/9, "valid")
        return np.stack([average(a) for a in np.array(loop).T], 1)/n

    # ---- the result, and back to the first picture
    def show_result(self):
        circle, light = spline(self.motion[-1], True), ValueTracker(1)
        shown = lambda curve: String(lambda: draw([Piece(curve, mix(BLUE_, 1-light.get_value()), closed=True)]))
        string = shown(circle)
        self.add(string)
        words = VGroup(label("And every knot?", 34), label("Open since 1979.", 34)).arrange(DOWN, buff=0.24)
        words.move_to([0, circle[:, 1].mean(), 0])
        self.say("The note claims: 4-moves untie every 3-bridge knot")
        self.wait(1.2)
        self.play(FadeIn(words), run_time=0.6)
        self.wait(2.4)
        self.play(FadeOut(words), FadeOut(self._caption), light.animate.set_value(0), run_time=0.45)
        self.remove(string)
        self.add(shown(self.knot))
        self.play(FadeIn(self.line(self.question)), light.animate.set_value(1), run_time=0.5)
        self.wait(0.1)
