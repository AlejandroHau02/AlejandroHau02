"""Writes planes.h for render.c: the facets of the rough stone and the fifteen cuts (3, 5 and 7)."""
from __future__ import annotations

import math
import pathlib
import random


def norm(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def reach(n):
    return sum(abs(x) for x in n)


X, Y, Z, NX, NZ = (1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1)
# (direction, clearance over the finished cube)
CUTS = [(norm((.8, .75, .12)), .10), (norm((-.3, .8, .8)), .08), (norm((.75, .1, .8)), .08),
        (norm((.15, 1, -.3)), .06), (norm((1, -.3, -.15)), .06), (norm((-.35, -.15, 1)), .06), (norm((-1, .3, .1)), .05), (norm((.1, .35, -1)), .05),
        (norm((.3, 1, .35)), .04), (norm((1, .3, .3)), .04), (NX, 0), (NZ, 0), (Y, 0), (Z, 0), (X, 0)]


def write(path: pathlib.Path) -> None:
    rnd, facets = random.Random(41), []
    for i in range(58):
        y = 1 - 2 * (i + .5) / 58
        r, a = math.sqrt(1 - y * y), i * 2.39996 + rnd.uniform(-.35, .35)
        n = norm((r * math.cos(a) + rnd.uniform(-.16, .16), y + rnd.uniform(-.16, .16), r * math.sin(a) + rnd.uniform(-.16, .16)))
        if n[1] >= -.75:
            facets.append((*n, max(reach(n) * 1.09, 1.60 + rnd.uniform(-.13, .24))))
    row = lambda q: "{%f,%f,%f,%f}" % q  # noqa: E731
    path.write_text(f"#define NP {len(facets)}\nstatic const float PL[NP][4]={{{','.join(map(row, facets))}}};\n#define NC 15\n"
                    f"static const float CU[NC][4]={{{','.join(row((*n, reach(n) + (g or .055))) for n, g in CUTS)}}};\n")
