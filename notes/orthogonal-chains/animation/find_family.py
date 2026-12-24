#!/usr/bin/env python3
"""The three ways that the film shows: a small search finds them, and then they are checked.

The film shows the 16 subsets of {1, 2, 3, 4}.  Here "124" is the set {1, 2, 4}, and "" is the empty set.  A way splits
the 16 sets into 6 chains; in every chain each set has one element more than the set before.  Two ways are orthogonal if
no two sets are together in a chain of the one and also in a chain of the other.

There are many families of three orthogonal ways.  The film takes one that is easy to see: the first way contains the
chain from the empty set through 1, 12 and 123 to 1234, no chain consists of a single set, and in the drawing (with the
sets of every level in alphabetical order) the lines cross as little as possible.  If several families are left, it takes
the first one in alphabetical order.

    python3 animation/find_family.py          (Python 3.8 or later, nothing to install, less than a second)
"""
import sys
from itertools import combinations, permutations, product

LEVELS = [["".join(c) for c in combinations("1234", size)] for size in range(5)]
SETS = [s for level in LEVELS for s in level]
LINES = [(s, t) for low, high in zip(LEVELS, LEVELS[1:]) for s in low for t in high if set(s) < set(t)]
LONGEST = ["", "1", "12", "123", "1234"]


# ---- the search ------------------------------------------------------------------------------------
def joined(small, big):
    """All ways to join every set of one level to a set of a bigger level, never two sets to the same one."""
    for partners in permutations(big, len(small)):
        steps = [tuple(sorted(step, key=len)) for step in zip(small, partners)]
        if all(step in LINES for step in steps):
            yield steps


def all_ways():
    """The middle level has 6 sets, one for each chain; so every other set must be joined to the next level towards it."""
    nearer = joined(LEVELS[0], LEVELS[1]), joined(LEVELS[1], LEVELS[2]), joined(LEVELS[3], LEVELS[2]), joined(LEVELS[4], LEVELS[3])
    for steps in product(*nearer):
        after = dict(step for part in steps for step in part)
        chains = [[s] for s in SETS if s not in after.values()]
        for chain in chains:
            while chain[-1] in after:
                chain.append(after[chain[-1]])
        yield sorted(chains)


def pairs(way):
    """All pairs of sets that are together in a chain."""
    return {pair for chain in way for pair in combinations(chain, 2)}


def crossings(way):
    """How often do two lines of this way cross in the drawing?"""
    steps = [step for chain in way for step in zip(chain, chain[1:])]
    at = {s: level.index(s) for level in LEVELS for s in level}
    return sum(len(a) == len(b) and (at[a]-at[b])*(at[c]-at[d]) < 0 for (a, c), (b, d) in combinations(steps, 2))


def three_ways():
    ways = [way for way in all_ways() if min(map(len, way)) > 1]
    number = {pair: i for i, pair in enumerate((s, t) for s in SETS for t in SETS if set(s) < set(t))}
    code = [sum(1 << number[pair] for pair in pairs(way)) for way in ways]     # a set of pairs as one number: a & b == 0 means
    cost = [crossings(way) for way in ways]                                    # that no pair is in both
    found = []
    for i, first in enumerate(ways):
        if LONGEST in first:
            free = [j for j in range(len(ways)) if not code[i] & code[j]]
            found += [(cost[i]+cost[j]+cost[k], first, ways[j], ways[k]) for j in free for k in free if not code[j] & code[k]]
    return list(min(found)[1:])


# ---- the check, directly from the definitions --------------------------------------------------------
def problems(ways):
    for number, way in enumerate(ways, 1):
        if len(way) != 6 or sorted(s for chain in way for s in chain) != sorted(SETS):
            yield f"way {number} does not split the 16 sets into 6 chains"
        if any(not set(s) < set(t) or len(t) != len(s)+1 for chain in way for s, t in zip(chain, chain[1:])):
            yield f"way {number} contains a chain that does not grow by one element"
    for a, b in combinations(ways, 2):
        for one, other in product(a, b):
            if len(set(one) & set(other)) > 1:
                yield f"two sets are together twice: in {one} and in {other}"


if __name__ == "__main__":
    ways = three_ways()
    for name, way in zip(("first", "second", "third"), ways):
        print(f"{name + ' way:':12}", "   ".join("-".join(s or "0" for s in chain) for chain in way))
    print("(0 is the empty set)")
    print("lines that cross in the drawing:", ", ".join(str(crossings(way)) for way in ways))
    print("pairs of sets that are together in a chain:", " + ".join(str(len(pairs(way))) for way in ways), "=",
          len(set.union(*map(pairs, ways))), "different pairs")
    found = list(problems(ways))
    print("\n".join(found + ["FAIL"]) if found else "PASS")
    sys.exit(bool(found))
