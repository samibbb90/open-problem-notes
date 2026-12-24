"""Animation: a league of 18 teams, trip by trip, until all 416 trips are made (Manim Community Edition).

Read from the published file ../zenodo/CON18.xml: who plays where in every round, and so every trip and every number.
Chosen for the picture: the places of the cities on the circle, the speed, and the order of the trips within a round.
This order matters at the end: after the last round nine teams have to go home. The film first shows the seven teams for
which this is the 23rd trip; then all columns are full, at 414 trips. The two teams for which it is the 24th trip follow,
one after the other. The last frame is the first one, so that the GIF loops without a jump.
"""
from bisect import bisect_right
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from style import *

SCHEDULE = Path(__file__).resolve().parents[1] / "zenodo" / "CON18.xml"
IN_A_ROW = 3                                                             # the rule: at most 3 away games in a row
ORDER = [0, 11, 3, 9, 4, 10, 2, 16, 7, 14, 5, 17, 6, 13, 1, 12, 8, 15]   # cities clockwise from the top; columns from left to right
FOLLOWED = 11                                                            # the team that we follow, in gold

CENTRE = np.array([-3.35, -0.15, 0])
R_HOME, R_GUEST = 2.72, 2.36                                             # a city has two places: outside its own team, inside a guest
GRID, DX, DY = np.array([1.1, -2.98, 0]), 0.3, 0.193                     # the bricks: one column for each team
POINTS = 60                                                              # points on each route

# All times are in seconds. A step is one round together with the trips before it; the last step is the way home.
SECONDS = [1.15, 1.1, 1.1, 1.15, .75, .6, .46] + 23*[.24] + [.34, .44, .56, .7, 1.0]
ENDS = np.concatenate([[0], np.cumsum(SECONDS)])                         # ENDS[k] is the end of step k
LAST_TWO = [ENDS[-1]+0.55, ENDS[-1]+1.2]                                 # when the two trips beyond 414 begin
FLIGHT = 0.45                                                            # time of a brick on its way from a city to its column


# ---------------------------------------------------------------- the schedule
def read_schedule(path=SCHEDULE):
    """where[k][team] = city of the team after step k; 0 is the start, 1 to R are the rounds, R+1 is the way home"""
    games = [[int(g.get(key)) for key in ("home", "away", "slot")] for g in ET.parse(path).iter("ScheduledMatch")]
    n = 1 + max(home for home, away, slot in games)
    where = [list(range(n)) for _ in range(2*(n-1) + 2)]
    for home, away, slot in games:
        where[slot+1][away] = home
    return where


class Trip:
    """A team goes from city a to city b. Its brick has the number row (counted from 0) in the column of the team."""

    def __init__(self, step, team, a, b, row, least):
        self.team, self.a, self.b, self.row = team, a, b, row
        self.home, self.extra = b == team, row >= least
        end = np.interp(SECONDS[step-1], [0.3, 1.1], [0.85, 0.62])       # in a slow round the teams stay in the city for a while
        if self.home:   leave, arrive = 0.00, end - 0.06                 # hosts come home before their guests arrive
        elif a == team: leave, arrive = 0.12, end                        # hosts leave after their guests have left
        else:           leave, arrive = 0.04, end
        late = 0.08*ORDER.index(team)/17                                 # a small delay, so that the teams do not move like one block
        self.leave, self.arrive = (ENDS[step-1] + SECONDS[step-1]*(x+late) for x in (leave, arrive))
        self.flies = self.extra or (team == FOLLOWED and row <= IN_A_ROW)          # do we see its brick fly to the column?
        self.route, self.place = route(team, a, b), GRID + np.array([ORDER.index(team)*DX, (row+0.5)*DY + 0.05*self.extra, 0])

    @property
    def laid(self):                                                      # from this time on, its brick lies in the column
        return self.arrive + FLIGHT*self.flies

    def part(self, now, delay=0):                                        # how much of the way is done, from 0 to 1
        return EASE(min(1, max(0, (now-self.leave)/(self.arrive-self.leave) - delay)))


def list_trips(where, least):
    """All trips in the order of arrival. Least is the smallest possible number of trips of one team."""
    trips, row = [], [0]*len(where[0])
    for step in range(1, len(where)):
        for team, (a, b) in enumerate(zip(where[step-1], where[step])):
            if a != b:
                trips.append(Trip(step, team, a, b, row[team], least))
                row[team] += 1
    for trip, start in zip([t for t in reversed(trips) if t.extra], LAST_TWO):     # in this order no brick flies over the other one
        trip.leave, trip.arrive = start, start + 0.5
    return sorted(trips, key=lambda t: t.arrive)


# ---------------------------------------------------------------- the geometry
def direction(city):
    angle = PI/2 - TAU*ORDER.index(city)/len(ORDER)
    return np.array([np.cos(angle), np.sin(angle), 0])


def route(team, a, b):
    """Points at equal steps: out of city a, along a circular arc through the disc, into city b."""
    u, v = direction(a), direction(b)
    s = np.linspace(0, 1, 200)[:, None]
    chord = (1-s)*u + s*v                                                # a straight line, then bent towards the centre (hyperbolic line)
    points = [R_GUEST*chord/(1 + np.sqrt(np.maximum(0, 1 - (chord**2).sum(axis=1, keepdims=True))))]
    if a == team: points.insert(0, [R_HOME*u])
    if b == team: points.append([R_HOME*v])
    points = np.concatenate(points)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    at = np.linspace(0, length[-1], POINTS)
    return CENTRE + np.stack([np.interp(at, length, points[:, i]) for i in range(3)], axis=1)


def throw(p, q, s):
    """Where a brick is that is thrown from p to q, at part s of its way. The curves keep clear of the text."""
    if q[1] < p[1]: aim = [p[0] + 0.6*(q[0]-p[0]), p[1], 0]              # sideways, then down onto the column
    else:           aim = [p[0] - 0.2*(q[0]-p[0]), q[1] + 1.6, 0]        # high up, then down onto the line
    return (1-s)**2*p + 2*s*(1-s)*np.array(aim) + s**2*q


def polyline(points, color, width, opacity):
    return VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity).set_points_as_corners(points)


def mix(a, b, s):
    return interpolate_color(ManimColor(a), ManimColor(b), s)


class Tournament(NoteScene):
    footnote_text = "A real schedule from the note. An illustration, not a proof."

    def caption(self, text, *more):
        """Like the shared caption, but the old line is gone before the new one appears. More animations may run meanwhile."""
        old, self._caption = self._caption, label(text).to_edge(UP, buff=0.45)
        self.play(Succession(FadeOut(old, run_time=0.25), FadeIn(self._caption, shift=0.12*DOWN, run_time=0.45)), *more)

    def construct(self):
        where = read_schedule()
        n = len(where[0])
        visits, tours = n-1, -(-(n-1)//IN_A_ROW)             # 17 away games, at most 3 in a row: at least 6 tours
        least = visits + tours                               # every tour ends with one more trip, the way home
        trips = list_trips(where, least)
        by_team = [[t for t in trips if t.team == team] for team in range(n)]
        last_two = [t.team for t in trips if t.extra]
        assert (n, visits, tours, least, len(trips), len(last_two)) == (18, 17, 6, 23, 416, 2)

        # ---- what changes: the time, the gold of three teams, and the brightness of the other teams (with the counter),
        #      of the left side, and of the bricks below the line
        clock, gold, gold_at_end = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        others, left, below = ValueTracker(1), ValueTracker(1), ValueTracker(1)
        def golden(team):                                    # 0 = blue, 1 = gold
            if team == FOLLOWED: return gold.get_value()
            return gold_at_end.get_value() if team in last_two else 0
        def bright(team):
            return 1 if team == FOLLOWED else others.get_value()

        # ---- the cities, the teams, and a second dot for every team under its column
        cities = VGroup()
        for c in range(n):
            u = direction(c)
            capsule = RoundedRectangle(width=0.72, height=0.36, corner_radius=0.18)
            cities.add(capsule.rotate(np.arctan2(u[1], u[0])).move_to(CENTRE + (R_HOME+R_GUEST)/2*u))
        teams = VGroup(*[Dot(CENTRE + R_HOME*direction(t), radius=0.12) for t in range(n)])
        teams[FOLLOWED].set_z_index(1)                       # never hidden by another team
        feet = VGroup(*[Dot(GRID + np.array([ORDER.index(t)*DX, -0.15, 0]), radius=0.055) for t in range(n)])
        def draw_teams(group):
            for team in range(n):
                here, gone = CENTRE + R_HOME*direction(team), [t for t in by_team[team] if t.leave <= clock.get_value()]
                if gone:
                    p = gone[-1].part(clock.get_value())*(POINTS-1); k = min(POINTS-2, int(p))
                    here = gone[-1].route[k] + (p-k)*(gone[-1].route[k+1]-gone[-1].route[k])
                group[team].move_to(here).set_fill(mix(BLUE_, GOLD_, golden(team)), bright(team)*left.get_value())
        def draw_feet(group):
            for team in range(n): group[team].set_fill(mix(BLUE_, GOLD_, golden(team)))
        def draw_cities(group):                              # a city lights up while a guest is there
            for c in range(n):
                spot = CENTRE + R_GUEST*direction(c)
                near = min(np.linalg.norm(teams[t].get_center()-spot) for t in range(n) if t != c)
                group[c].set_stroke(mix(GREY, GOLD_, golden(c)), 2 + golden(c)/2).set_fill(FAINT, 0.55 + 0.45*max(0, 1 - near/0.5))

        # ---- a trail behind every travelling team; in gold, the whole way stays until the team is home again
        def draw_trails():
            blue, golds, now = VGroup(), VGroup(), clock.get_value()
            for t in trips:
                back = next(later.arrive for later in by_team[t.team] if later.home and later.arrive >= t.arrive)
                if not t.leave < now < back + 0.4: continue
                first, last = int(t.part(now, delay=0.4)*(POINTS-1)), int(np.ceil(t.part(now)*(POINTS-1)))
                if t.team == FOLLOWED or t.extra:
                    golds.add(polyline(t.route[:max(2, last+1)], GOLD_, 3.5, 0.9*left.get_value()*(1 - max(0, now-back)/0.4)))
                    continue
                for j in range(4):                           # four pieces, brighter towards the team
                    a, b = (first + (last-first)*(j+h)//4 for h in (0, 1))
                    if a < b: blue.add(polyline(t.route[a:b+1], BLUE_, 2.8, 0.2*(j+1)*others.get_value()*left.get_value()))
            return VGroup(blue, golds)

        # ---- the bricks: one for each trip, bright for a visit and dark for a trip home
        bricks = VGroup(*[RoundedRectangle(width=0.22, height=0.135, corner_radius=0.03, stroke_width=0, fill_opacity=0).move_to(t.place)
                          for t in trips])
        def draw_bricks(group):
            for t, brick in zip(trips, group):
                if t.arrive > clock.get_value(): break
                color = GOLD_ if t.extra else mix(BLUE_, GOLD_, gold.get_value() if t.team == FOLLOWED else 0)
                tone = 1 if t.extra else (0.4 if t.home else 0.95)*bright(t.team)*below.get_value()
                if t.flies:
                    s = EASE(min(1, (clock.get_value()-t.arrive)/FLIGHT))
                    brick.move_to(throw(t.route[-1], t.place, s)).scale_to_fit_width(0.22*((1-s)*1.6 + s*(1.3 if t.extra else 1)))
                    tone = 1 + s**3*(tone-1)                 # it takes its tone only when it lands
                brick.set_fill(color, tone)
        def level(row, more, **kw):
            return Line(GRID + np.array([-more, row*DY, 0]), GRID + np.array([(n-1)*DX + more, row*DY, 0]), **kw)
        ground, line = level(0, 0.2, stroke_width=2, color=GREY), level(least, 0.3, stroke_width=3, color=INK)
        tick = label(str(least)).next_to(line, LEFT, buff=0.12)

        # ---- the counter: the number of bricks that lie in the columns
        landings = sorted(t.laid for t in trips)
        glyphs, gap = label("0123456789trips", size=54), 0.36
        glyphs.shift(UP*(GRID[1] + (least+1)*DY + 0.5 - glyphs[0].get_bottom()[1]))
        units = GRID[0] + (n-1)/2*DX + gap - (0.25 + glyphs[10:].width)/2      # place of the last digit
        glyphs[10:].shift(RIGHT*(units + gap/2 + 0.25 - glyphs[10:].get_left()[0]))
        def draw_counter():
            count = bisect_right(landings, clock.get_value())
            digits = [glyphs[int(d)].copy().set_x(units - j*gap) for j, d in enumerate(reversed(str(count)))]
            return VGroup(*digits, (glyphs[10:14] if count == 1 else glyphs[10:]).copy()).set_opacity(others.get_value())

        # ---- the film
        def until(t): self.wait(max(1/config.frame_rate, t - clock.get_value()))
        self.footnote()
        self._caption = label(f"{n} teams, {n} cities. Each team visits every other city once.").to_edge(UP, buff=0.45)
        for group, update in ((teams, draw_teams), (feet, draw_feet), (cities, draw_cities), (bricks, draw_bricks)):
            group.add_updater(update, call_updater=True)
        trails, counter = always_redraw(draw_trails), always_redraw(draw_counter)
        first_frame = VGroup(self._caption, counter).copy().clear_updaters()
        self.add(clock, gold, gold_at_end, others, left, below, cities, trails, teams, feet, ground, bricks, counter, self._caption)
        self.wait(1.2)
        self.play(gold.animate(run_time=0.3).set_value(1),
                  *[group[FOLLOWED].animate(rate_func=there_and_back, run_time=0.8).scale(1.6) for group in (teams, feet)])
        self.wait(0.3)

        self.caption(f"Each trip adds one brick: {IN_A_ROW} visits, then the trip home.", others.animate(run_time=0.7).set_value(0.3))
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        until(ENDS[4] + 0.05)
        self.caption(f"At most {IN_A_ROW} visits in a row, so {visits} visits need {tours} trips home.", others.animate(run_time=0.5).set_value(1))
        until(ENDS[16])
        self.caption(f"{visits} + {tours} = {least}: each team needs at least {least} trips.")
        self.play(Create(line), FadeIn(tick), left.animate.set_value(0.4), run_time=0.7)
        self.wait(0.6)
        self.play(left.animate.set_value(1), run_time=0.4)
        until(ENDS[33])
        self.caption(f"If {least} were enough for all: {n} × {least} = {n*least} trips.")
        self.play(gold.animate.set_value(0), run_time=0.3)   # the followed team has been home for good since step 32
        until(ENDS[-1] + 0.1)
        self.play(gold_at_end.animate.set_value(1), run_time=0.3)
        until(trips[-1].laid + 0.1)
        self.caption(f"Two more trips: {len(trips)}. The note’s claim: fewer is impossible.", below.animate(run_time=0.7).set_value(0.5))
        self.wait(2.7)
        for m in (bricks, counter): m.clear_updaters()       # otherwise they are painted again while they fade out
        self.play(*[FadeOut(m) for m in (self._caption, counter, bricks, line, tick)], gold_at_end.animate.set_value(0), run_time=0.5)
        self.play(FadeIn(first_frame), run_time=0.4)
        self.wait(1/config.frame_rate)
