#!/usr/bin/env python3
"""Makes data.json for the animation: the knot 8_5 as a closed string in space, one 4-move, and a motion that unties the string.

usage:  python3 make_data.py        (needs numpy; about 10 seconds; writes data.json next to this file)

The example is ours.  It is not in the published note, and no proof depends on it.  check_example.py checks data.json.

1. The string.  8_5 is the pretzel knot P(3,3,2): three columns, in which two strands are twisted by 3, 2 and 3 half twists.
   The columns are double helices, the arcs between them are parts of (super)ellipses.  x, y are the coordinates in the picture,
   z points to the viewer.
2. The 4-move.  The left column gets four half twists in the other direction: 3 - 4 = -1.  Nothing else changes.
3. The motion.  The new string is treated as an elastic wire: it wants to be straight, and parts that come close repel each other.
   The wire moves downhill in this energy until it is a round circle.  Its size on the screen is adapted to the picture.
"""
import json
import os

import numpy as np

DISTANCE, RADIUS, HEIGHT = 2.35, 0.50, 1.80      # distance of the columns, their half width, their half height
SCALE, DOWN = 0.93, 0.10                         # size of the knot in the picture, shift of its centre
BEFORE, AFTER = (3, 2, 3), (-1, 2, 3)            # half twists of the three columns
POINTS, FRAMES = 200, 120                        # stored points of the string, stored moments of the motion


# ------------------------------------------------------------------------------------------------------------- the string
def strand(column, half_twists, side, n):
    """One strand of a column from top to bottom; it starts on the left (side = -1) or on the right (side = 1)."""
    s = np.linspace(0, 1, n)
    angle = np.pi*half_twists*s
    return np.stack([column*DISTANCE + side*RADIUS*np.cos(angle), HEIGHT*(1-2*s), side*RADIUS*np.sin(angle)], 1)


def arch(x0, x1, up, rise, power, n):
    """An arc from the end (x0, up*HEIGHT) of a column to the end (x1, up*HEIGHT) of another one."""
    a = np.linspace(0, np.pi, n)
    c, s = np.cos(a), np.sin(a)
    return np.stack([(x0+x1)/2 - (x1-x0)/2*np.sign(c)*np.abs(c)**(2/power), up*(HEIGHT + rise*np.abs(s)**(2/power)), 0*a], 1)


def pretzel(turns, n=81):
    """The closed string for the pretzel knot with these half twists (odd, even, odd), as a list of twelve pieces."""
    left, middle, right = turns
    d, r, small = DISTANCE, RADIUS, (DISTANCE-2*RADIUS)/2
    inner = lambda x0, x1, up: arch(x0, x1, up, small, 2.0, n)
    outer = lambda x0, x1, up: arch(x0, x1, up, 1.15, 2.6, 2*n)
    return [strand(-1, left, -1, n), inner(-d+r, -r, -1), strand(0, middle, -1, n)[::-1], inner(-r, -d+r, 1),
            strand(-1, left, 1, n), outer(-d-r, d+r, -1), strand(1, right, -1, n)[::-1], inner(d-r, r, 1),
            strand(0, middle, 1, n), inner(r, d-r, -1), strand(1, right, 1, n)[::-1], outer(d+r, -d-r, 1)]


def join(pieces):
    """Pieces that follow each other -> one list of points without repetitions."""
    for a, b in zip(pieces, pieces[1:]):
        assert np.allclose(a[-1], b[0])
    return np.vstack([p[:-1] for p in pieces[:-1]] + [pieces[-1]])


def to_picture(p):
    return p*SCALE - np.array([0, DOWN, 0])


# ------------------------------------------------------------------------------------------------------------- the elastic wire
def evenly(p, n):
    """n points at equal distances along the closed polygon p, starting at p[0]."""
    q = np.vstack([p, p[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    u = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(u, s, q[:, k]) for k in range(3)], 1)


def length(p):
    return np.linalg.norm(np.roll(p, -1, 0)-p, axis=1).sum()


def flat_crossings(p):
    """Number of crossings of the closed polygon p in the picture."""
    q = np.roll(p, -1, 0)
    side = lambda a, b, c: (b[..., 0]-a[..., 0])*(c[..., 1]-a[..., 1]) - (b[..., 1]-a[..., 1])*(c[..., 0]-a[..., 0])
    a, b, c, d = p[:, None], q[:, None], p[None], q[None]
    hit = (side(a, b, c) > 0) != (side(a, b, d) > 0)
    hit &= (side(c, d, a) > 0) != (side(c, d, b) > 0)
    k = np.abs(np.arange(len(p))[:, None]-np.arange(len(p))[None])
    return int((hit & (np.minimum(k, len(p)-k) > 1)).sum()//2)


def relax(p, n=240, stiffness=2.0, repulsion=0.05, seed=3):
    """Energy descent of the wire (bending energy + repulsion like 1/distance^4, fixed length).  Returns all moments.
    The gradient is smoothed, so that large and small parts of the wire move at a similar pace, and no step is longer than 1/5 of the
    smallest distance between two strands.  A very small push at the start breaks the symmetry of the pretzel picture.  As soon as the
    picture has no crossings any more, the wire is also drawn into the plane of the picture."""
    p = evenly(p, n)
    total = length(p)
    k = np.abs(np.arange(n)[:, None]-np.arange(n)[None])
    along = np.minimum(k, n-k)*total/n                                     # distance along the wire
    far = np.clip((along-1.0)/0.6, 0, 1)
    far = far*far*(3-2*far)                                                # neighbours do not repel each other
    q = 2*np.pi*np.fft.fftfreq(n, 1/n)/total
    smoothing = 1/(1+(q/q[1])**2)
    t = 2*np.pi*np.arange(n)/n
    v = np.random.default_rng(seed).normal(size=(3, 3, 2))
    push = sum(np.outer(np.cos((m+1)*t), v[m, :, 0]) + np.outer(np.sin((m+1)*t), v[m, :, 1]) for m in range(3))
    push *= 0.02/np.abs(push).max()
    moments, plane, free = [p], 0.0, 0
    for step in range(4000):
        diff = p[:, None]-p[None]
        square = (diff**2).sum(2)+np.eye(n)
        force = 4*repulsion*total/n*(diff*(far*square**-3)[:, :, None]).sum(1)
        if step < 40:
            force += push*np.sin(np.pi*(step+0.5)/40)
        if free:
            plane = min(0.02, plane+0.00007)
            force[:, 2] -= plane*p[:, 2]
        limit, h = min(0.2*np.sqrt(square[along > 1.0].min()), 0.15), 1.0
        while True:                                                        # implicit step for the bending energy
            f = (np.fft.fft(p, axis=0)+h*smoothing[:, None]*np.fft.fft(force, axis=0))/(1+h*stiffness*smoothing*q**4)[:, None]
            new = np.fft.ifft(f, axis=0).real
            if np.linalg.norm(new-p, axis=1).max() < limit:
                break
            h /= 2
        new = evenly(new, n)
        new -= new.mean(0)
        p = new*total/length(new)
        moments.append(p)
        free = free+1 if flat_crossings(p) == 0 else 0
        if free == 400:
            return round_off(moments, 350)
    raise SystemExit("the wire did not open")


def round_off(moments, m):
    """Blends the last m moments into a round circle in the plane of the picture."""
    p = moments[-1]
    n, q = len(p), np.roll(p, -1, 0)
    turn = np.sign((p[:, 0]*q[:, 1]-p[:, 1]*q[:, 0]).sum())                # does the wire run anticlockwise or clockwise?
    wave = np.exp(1j*turn*2*np.pi*np.arange(n)/n)
    phase = np.sum((p[:, 0]+1j*p[:, 1])*np.conj(wave))
    wave *= length(p)/(2*np.pi)*phase/abs(phase)
    circle = np.stack([wave.real, wave.imag, 0*wave.real], 1)
    for i in range(1, m+1):
        w = (i/m)**2*(3-2*i/m)
        moments[i-m-1] = (1-w)*moments[i-m-1]+w*circle
    return moments


def smooth_in_time(a, width):
    """Gaussian average of a sequence; the first and the last value stay as they are."""
    m = 4*width
    w = np.exp(-0.5*(np.arange(-m, m+1)/width)**2)
    a = np.concatenate([2*a[0]-a[m:0:-1], a, 2*a[-1]-a[-2:-m-2:-1]])
    return np.convolve(a, w/w.sum(), 'valid')


def equal_motion(moments, count, pace):
    """count moments with equal amounts of motion between them; pace(p, q) measures the motion from p to q."""
    clock = np.concatenate([[0], np.cumsum([pace(p, q) for p, q in zip(moments, moments[1:])])])
    result = []
    for t in np.linspace(0, clock[-1], count):
        i = min(int(np.searchsorted(clock, t, 'right'))-1, len(moments)-2)
        u = (t-clock[i])/(clock[i+1]-clock[i])
        result.append((1-u)*moments[i]+u*moments[i+1])
    return result


def film(moments, start, last_height):
    """Chooses size and position on the screen for every moment, and then FRAMES moments with equal amounts of motion between them.
    The first moment gets exactly the size and the position of the curve start in the picture before."""
    move = lambda p, q: np.linalg.norm(q-p, axis=1)
    moments = equal_motion(moments, 600, lambda p, q: move(p, q).mean()/np.ptp(p[:, 1]))
    low, high = np.array([p[:, :2].min(0) for p in moments]), np.array([p[:, :2].max(0) for p in moments])
    low[0], high[0] = start[:, :2].min(0), start[:, :2].max(0)
    heights = np.linspace((high-low)[0, 1]*SCALE, last_height, 600)
    size = np.exp(smooth_in_time(np.log(heights/(high-low)[:, 1]), 12))
    x, y = (smooth_in_time((high+low)[:, k]/2, 12) for k in (0, 1))
    shown = [(p-np.array([a, b, 0]))*s - np.array([0, DOWN, 0]) for p, a, b, s in zip(moments, x, y, size)]
    return equal_motion(shown, FRAMES, lambda p, q: 0.5*move(p, q).mean()+0.5*move(p, q).max())


# ------------------------------------------------------------------------------------------------------------- output
def main():
    before, after = pretzel(BEFORE), pretzel(AFTER)
    fixed = [join(before[1:4]), join(before[5:])]                          # the string without the two strands of the left column
    assert all(np.array_equal(a, b) for a, b in zip(fixed, [join(after[1:4]), join(after[5:])]))
    closed = join(after)[:-1]
    moments = relax(closed)
    frames = film(moments, closed, 4.9)
    whole = lambda p: [[int(round(1000*c)) for c in point] for point in p]
    column = dict(axis=[-DISTANCE*SCALE, 0], half_width=RADIUS*SCALE, top=HEIGHT*SCALE-DOWN, bottom=-HEIGHT*SCALE-DOWN,
                  half_twists_before=BEFORE[0], half_twists_after=AFTER[0])
    data = dict(
        about="Example for the animation, made by make_data.py: the knot 8_5 = P(3,3,2), one 4-move, and the motion of the string to a circle.",
        units="x, y: position in the picture, z: towards the viewer; points are given in thousandths of a unit",
        column={k: ([round(a, 6) for a in v] if isinstance(v, list) else round(v, 6)) for k, v in column.items()},
        fixed=[whole(to_picture(p)[::2]) for p in fixed],
        motion=[whole(evenly(f, POINTS)) for f in frames])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"), "w") as out:
        out.write("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in data.items()) + "\n}\n")
    print("%d moments computed, %d stored" % (len(moments), len(frames)))


if __name__ == "__main__":
    main()
