#!/usr/bin/env python3
"""The lowest tones of the two drums of pair I, computed for each drum alone.

    python3 animation/tones.py          compares 22 tones (needs numpy and scipy; about 2 seconds)

A drum is a skin that is fixed along the edge of the polygon.  When it sounds with one pure tone, every point goes
up and down like u(x, y) * cos(f * t), where -(u_xx + u_yy) = f * f * u inside and u = 0 on the edge.  The program
solves this equation with finite elements: it fills the polygon with small triangles, and u is a polynomial of
degree 2 on each of them.

From the published file it reads only the 20 corners of a polygon.  The triangles have nothing to do with the 15
tiles, and the program is not told that the two drums belong together.  So the numbers of the two drums agree only
as well as this method is exact.  This is a test and an illustration; the proof is in the note.
The animation (scene.py) takes the tones and the moving shapes from here.
"""
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh
from scipy.spatial import Delaunay, cKDTree

DATA = Path(__file__).resolve().parents[1] / "zenodo" / "certificate.txt"
SCALE = 169                                         # the file gives 169 times the coordinates


def rows(kind, pair, member):
    """The published rows CORNER or TILE of one polygon; every row becomes a list of points."""
    lines = [line.split() for line in DATA.read_text(encoding="ascii").splitlines()]
    return [np.reshape([int(c) / SCALE for c in w[4:]], (-1, 2)) for w in lines if w[:3] == [kind, pair, member]]


def corners(pair, member):
    """The 20 corners of a polygon, counterclockwise."""
    return np.concatenate(rows("CORNER", pair, member))


def cross(u, v):
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def inside(p, polygon):
    """Which of the points p are inside the polygon?  (An odd number of edges lies to the right of them.)"""
    result = np.zeros(len(p), dtype=bool)
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        if a[1] != b[1]:
            result ^= ((a[1] > p[:, 1]) != (b[1] > p[:, 1])) & (p[:, 0] < a[0] + (b[0] - a[0]) * (p[:, 1] - a[1]) / (b[1] - a[1]))
    return result


def distance(p, a, b):
    """The distance of the points p from the segment ab."""
    s = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - s[:, None] * (b - a), axis=1)


def quadratic(l):
    """The six functions of degree 2 on a triangle, at points with the barycentric coordinates l, and their derivatives."""
    a, b, c = np.moveaxis(np.asarray(l), -1, 0)
    zero = 0 * a
    value = [a * (2 * a - 1), b * (2 * b - 1), c * (2 * c - 1), 4 * b * c, 4 * c * a, 4 * a * b]
    change = [[4 * a - 1, zero, zero], [zero, 4 * b - 1, zero], [zero, zero, 4 * c - 1],
              [zero, 4 * c, 4 * b], [4 * c, zero, 4 * a], [4 * b, 4 * a, zero]]
    return np.stack(value, axis=-1), change


class Drum:
    """A polygon filled with triangles.  They are smaller near the corners that point into the drum: u is not smooth there."""

    def __init__(self, polygon, largest=0.6, smallest=0.01, growth=0.3):
        self.polygon = polygon
        edges = list(zip(polygon, np.roll(polygon, -1, axis=0)))
        ways = np.roll(polygon, -1, axis=0) - polygon
        sharp = polygon[cross(np.roll(ways, 1, axis=0), ways) < 0]          # the corners that point into the drum
        nearest = cKDTree(sharp).query

        def size(p):                                # the wanted size of the triangles near the points p
            return np.clip(growth * nearest(p)[0], smallest, largest)

        # points on the edges
        found = []
        for a, b in edges:
            s = np.linspace(0, 1, 2001)
            steps = np.linalg.norm(b - a) / 2000 / size(a + (s[1:, None] - 1 / 4000) * (b - a))
            count = np.concatenate([[0], np.cumsum(steps)])
            n = int(np.ceil(count[-1]))
            found.append(a + np.interp(np.arange(n) * count[-1] / n, count, s)[:, None] * (b - a))
        # points inside: a triangular grid, and finer grids near the sharp corners, each half as wide as the one before
        width = largest
        while width > smallest / 2:
            whole = width == largest
            reach = np.ptp(polygon, axis=0).max() if whole else 2 * width / growth
            i, j = (k.ravel() for k in np.meshgrid(*2 * [np.arange(-np.ceil(reach / width), np.ceil(reach / width) + 1)]))
            for k, centre in enumerate(polygon.mean(axis=0)[None] if whole else sharp):
                row = np.round(centre[1] / (width * 0.75 ** 0.5)) + j
                grid = np.column_stack([np.round(centre[0] / width) + i + row % 2 / 2, row * 0.75 ** 0.5]) * width
                fits = (size(grid) >= width) & (size(grid) < 2 * width) & inside(grid, polygon)
                grid = grid[fits & (whole | (nearest(grid)[1] == k))]
                for a, b in edges:
                    grid = grid[distance(grid, a, b) > 0.6 * size(grid)]
                if len(grid):
                    found.append(grid[cKDTree(np.concatenate(found)).query(grid)[0] > 0.6 * width])
            width /= 2
        self.points = np.concatenate(found)

        self.net = Delaunay(self.points)
        self.kept = inside(self.points[self.net.simplices].mean(axis=1), polygon)
        self.triangles = self.net.simplices[self.kept]
        a, b, c = np.moveaxis(self.points[self.triangles], 1, 0)
        self.double = cross(b - a, c - a)           # twice the area of each triangle, with a sign
        area = cross(polygon, np.roll(polygon, -1, axis=0)).sum() / 2
        if abs(np.abs(self.double).sum() / 2 - area) > 1e-9 * area:
            raise SystemExit("the triangles do not fill the polygon")

        # every triangle has six nodes: its corners and the middles of its sides
        sides = np.sort(np.concatenate([self.triangles[:, k] for k in ([1, 2], [2, 0], [0, 1])]), axis=1)
        sides, number, times = np.unique(sides, axis=0, return_inverse=True, return_counts=True)
        self.nodes = np.column_stack([self.triangles, len(self.points) + number.reshape(3, -1).T])
        self.free = np.ones(len(self.points) + len(sides), dtype=bool)      # is the skin free to move at this node?
        self.free[sides[times == 1].ravel()] = False                        # a side of only one triangle is on the edge
        self.free[len(self.points):][times == 1] = False

    def solve(self, count):
        """The lowest tones f, and the shapes u of the skin, one column for each tone (values at the nodes)."""
        a, b, c = np.moveaxis(self.points[self.triangles], 1, 0)
        slopes = np.stack([c - b, a - c, b - a], axis=1)[:, :, ::-1] * [-1, 1] / self.double[:, None, None]
        mass, stiffness = 0, 0
        # integrals over a triangle, with six points; this is exact for polynomials of degree 4
        for weight, s in ((0.223381589678011, 0.445948490915965), (0.109951743655322, 0.091576213509771)):
            for l in np.eye(3) * (1 - 3 * s) + s:
                value, change = quadratic(l)
                slope = np.einsum("nk,tkx->tnx", change, slopes)
                mass = mass + weight * np.outer(value, value)
                stiffness = stiffness + weight * slope @ slope.transpose(0, 2, 1)
        areas, free = np.abs(self.double)[:, None, None] / 2, np.flatnonzero(self.free)
        where = np.repeat(self.nodes, 6, axis=1).ravel(), np.tile(self.nodes, 6).ravel()
        K, M = (coo_matrix(((areas * m).ravel(), where)).tocsc()[free][:, free] for m in (stiffness, mass))
        squares, u = eigsh(K, count, M, sigma=0, v0=np.ones(len(free)))
        shapes = np.zeros((len(self.free), count))
        shapes[free] = u[:, np.argsort(squares)]
        shapes *= np.sign(shapes[np.abs(shapes).argmax(axis=0), range(count)])      # the highest place is up and not down
        return np.sqrt(np.sort(squares)), shapes

    def at(self, p, shapes):
        """The values of the shapes at any points p; 0 outside the drum."""
        number = np.append(np.where(self.kept, np.cumsum(self.kept) - 1, -1), -1)
        found = self.net.find_simplex(p)
        hit = np.flatnonzero(number[found] >= 0)
        frame = self.net.transform[found[hit]]
        l = np.einsum("nij,nj->ni", frame[:, :2], p[hit] - frame[:, 2])
        value, _ = quadratic(np.column_stack([l, 1 - l.sum(axis=1)]))
        result = np.zeros((len(p), shapes.shape[1]))
        result[hit] = np.einsum("nk,nkm->nm", value, shapes[self.nodes[number[found[hit]]]])
        return result


def main(count=22):
    left, right = (Drum(corners("I", member)).solve(count)[0] for member in "AB")
    print("tone   drum A     drum B     A / lowest tone")
    for k, (a, b) in enumerate(zip(left, right), 1):
        print(f"{k:3}   {a:.6f}   {b:.6f}   {a / left[0]:.4f}")
    print(f"largest difference of the two drums: {100 * np.abs(left / right - 1).max():.4f} %")


if __name__ == "__main__":
    main()
