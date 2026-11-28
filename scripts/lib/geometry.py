"""Shared 3D geometry for the ashlar (rough -> true stone) and the 3:5:7 blueprint prism.

One vertex model per block: corners plus subdivision points on every edge. Every visible face
references the *same* vertex keys, so displacing a vertex moves all faces that share it.
This is what removes the seams observed in the Phase-1 morph probe (T02), and it gives the
Phase-3 morph a stable vertex order to interpolate (rough -> hewn -> true).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

COS30 = math.cos(math.pi / 6)
SIN30 = 0.5

# Visible faces for a camera looking from +x, +y, +z (isometric). Corner = (i, j, k) in {0,1}^3
# along (x, y, z). Loops are wound consistently (clockwise on screen).
FACES = {
    "top": [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)],
    "right": [(1, 1, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1)],
    "left": [(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)],
}
HIDDEN_EDGES = [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 0, 1)), ((0, 0, 0), (0, 1, 0))]
VISIBLE_EDGES = [
    ((0, 1, 0), (1, 1, 0)), ((1, 1, 0), (1, 1, 1)), ((1, 1, 1), (0, 1, 1)), ((0, 1, 1), (0, 1, 0)),
    ((1, 1, 0), (1, 0, 0)), ((1, 0, 0), (1, 0, 1)), ((1, 0, 1), (1, 1, 1)),
    ((1, 0, 1), (0, 0, 1)), ((0, 0, 1), (0, 1, 1)),
]


@dataclass(frozen=True)
class View:
    """Isometric projection: x runs to screen lower-right, z to lower-left, y up."""
    ox: float
    oy: float
    scale: float

    def __call__(self, p):
        x, y, z = p
        return (self.ox + (x - z) * COS30 * self.scale, self.oy + (x + z) * SIN30 * self.scale - y * self.scale)


class Block:
    """Box of size (w, h, d) with `n` subdivision points per edge, all shared between faces."""

    def __init__(self, w: float = 1, h: float = 1, d: float = 1, n: int = 3):
        self.size = (w, h, d)
        self.n = n
        self.base: dict[tuple, tuple[float, float, float]] = {}
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    self.base[("c", i, j, k)] = (i * w, j * h, k * d)
        for a, b in self._all_edges():
            pa, pb = self.base[("c", *a)], self.base[("c", *b)]
            for t in range(1, n + 1):
                f = t / (n + 1)
                self.base[("e", a, b, t)] = tuple(pa[q] + (pb[q] - pa[q]) * f for q in range(3))
        self.offset = {k: (0.0, 0.0, 0.0) for k in self.base}

    @staticmethod
    def _all_edges():
        corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        for a in corners:
            for b in corners:
                if a < b and sum(abs(a[q] - b[q]) for q in range(3)) == 1:
                    yield a, b

    def _edge_keys(self, a, b):
        if a < b:
            return [("e", a, b, t) for t in range(1, self.n + 1)]
        return [("e", b, a, t) for t in range(self.n, 0, -1)]

    def roughen(self, amount: float, seed: int = 357) -> "Block":
        """Deterministic chisel noise. Corners break inward, edge points bulge or chip."""
        rnd = random.Random(seed)
        w, h, d = self.size
        cx, cy, cz = w / 2, h / 2, d / 2
        span = min(w, h, d)
        for key, (x, y, z) in self.base.items():
            vx, vy, vz = x - cx, y - cy, z - cz
            norm = math.sqrt(vx * vx + vy * vy + vz * vz) or 1
            if key[0] == "c":
                mag = -rnd.uniform(0.10, 0.22) * span
            else:
                mag = rnd.uniform(-0.06, 0.16) * span
            jitter = [rnd.uniform(-0.05, 0.05) * span for _ in range(3)]
            self.offset[key] = tuple(amount * (v / norm * mag + j) for v, j in zip((vx, vy, vz), jitter))
        return self

    def point(self, key):
        b, o = self.base[key], self.offset[key]
        return (b[0] + o[0], b[1] + o[1], b[2] + o[2])

    def face_loop(self, face: str):
        corners = FACES[face]
        loop = []
        for idx, a in enumerate(corners):
            b = corners[(idx + 1) % 4]
            loop.append(("c", *a))
            loop.extend(self._edge_keys(a, b))
        return loop

    def faces2d(self, view: View, translate=(0.0, 0.0, 0.0)):
        tx, ty, tz = translate
        out = {}
        for face in FACES:
            out[face] = [view((p[0] + tx, p[1] + ty, p[2] + tz)) for p in map(self.point, self.face_loop(face))]
        return out

    def corner2d(self, corner, view: View, translate=(0.0, 0.0, 0.0)):
        x, y, z = self.point(("c", *corner))
        return view((x + translate[0], y + translate[1], z + translate[2]))

    def edges2d(self, view: View, hidden: bool = False, translate=(0.0, 0.0, 0.0)):
        edges = HIDDEN_EDGES if hidden else VISIBLE_EDGES
        return [(self.corner2d(a, view, translate), self.corner2d(b, view, translate)) for a, b in edges]
