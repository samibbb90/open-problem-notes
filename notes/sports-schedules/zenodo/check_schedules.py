#!/usr/bin/env python3
"""Checks the schedules (RobinX XML format) of the note and counts their legs.

usage: python3 check_schedules.py [files]       default: all CON*.xml in the folder of this program

Checked for each file: every ordered pair of teams meets exactly once; every team plays once in every slot; no more than three
consecutive home or away games; no two teams meet in consecutive slots; for CONn_Mirrored, slot t+n-1 repeats slot t with venues
exchanged. Legs are counted along the route of each team, from its own venue through all venues and back.
"""
import glob, os, re, sys
import xml.etree.ElementTree as ET

LOWER_BOUND = {'CON18': 416, 'CON24': 746, 'CON26_Mirrored': 886, 'CON30': 1173, 'CON32_Mirrored': 1346, 'CON36': 1695, 'CON38_Mirrored': 1903}

def check(path):
    root = ET.parse(path).getroot()
    name = root.findtext('MetaData/InstanceName').strip(); m = re.fullmatch(r'CON(\d+)(_Mirrored)?', name)
    n, mirrored = int(m.group(1)), bool(m.group(2)); slots = 2*(n-1)
    games = [(int(g.get('home')), int(g.get('away')), int(g.get('slot'))) for g in root.iter('ScheduledMatch')]
    assert sorted((h, a) for h, a, t in games) == [(h, a) for h in range(n) for a in range(n) if h != a], 'ordered pairs'
    venue, opponent = {}, {}
    for h, a, t in games:
        assert 0 <= t < slots, 'slot number'
        for team, other in ((h, a), (a, h)):
            assert (team, t) not in venue, 'two games in one slot'
            venue[team, t], opponent[team, t] = h, other
    assert len(venue) == n*slots
    legs, patterns = 0, []
    for team in range(n):
        places = [venue[team, t] for t in range(slots)]; others = [opponent[team, t] for t in range(slots)]
        p = ''.join('H' if v == team else 'A' for v in places); patterns.append(p)
        assert 'HHHH' not in p and 'AAAA' not in p, 'more than three in a row'
        assert all(others[t] != others[t+1] for t in range(slots-1)), 'consecutive games of the same teams'
        if mirrored: assert all(others[t] == others[t+n-1] and p[t] != p[t+n-1] for t in range(n-1)), 'not mirrored'
        route = [team]+places+[team]; legs += sum(x != y for x, y in zip(route, route[1:]))
    Q = (n+1)//3                                                   # least number of home runs and of away runs
    normal = [p[0] for p in patterns if len(re.findall('H+', p)) == len(re.findall('A+', p)) == Q]
    swap = str.maketrans('HA', 'AH'); pairs = sorted(patterns) == sorted(p.translate(swap) for p in patterns)
    assert legs == int(root.find('MetaData/ObjectiveValue').get('objective')) == LOWER_BOUND.get(name, legs), 'number of legs'
    print('%-15s valid, %4d legs%s; normal teams: %d start at home, %d away; patterns in complementary pairs: %s' % (
        name, legs, ' = lower bound of the note' if name in LOWER_BOUND else '', normal.count('H'), normal.count('A'), 'yes' if pairs else 'no'))

files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CON*.xml')))
for path in files: check(path)
print('ALL %d SCHEDULES VALID' % len(files))
