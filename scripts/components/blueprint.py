"""Blueprint — a 7 × 5 × 3 prism drawn the way a drafter would: axes, hidden edges, visible edges,
faces, dimensions 7 → 5 → 3, compass, right angle. ~17 s of rest, then the sheet clears and redraws (35 s)."""
from __future__ import annotations

import math

from lib.anim import draw, fade, keyframes
from lib.geometry import Block, View
from lib.motifs import compass, dim, three_dots
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 35.0       # design timeline; played at LOOP seconds
LOOP = 8.0


def eyebrow(svg, x, y, label, size):
    three_dots(svg, x + 6, y - 6, r=2.6, gap=9)
    svg.text(x + 24, y, label, role="mono", weight=500, size=size, fill=c("iceBlue"), ls=3)


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 820) if mobile else (1280, 600)
    svg = Svg(W, H, "Construction drawing",
              "Construction drawing of a prism measuring 7 by 5 by 3, with hidden edges, dimension lines, a compass arc and a right-angle mark.",
              animated=animated)
    svg.timescale = LOOP / DUR
    svg.plate()
    grid = "".join(f'<line x1="{x}" y1="30" x2="{x}" y2="{H - 30}"/>' for x in range(80, W - 40, 40)) + \
           "".join(f'<line x1="30" y1="{y}" x2="{W - 30}" y2="{y}"/>' for y in range(40, H - 30, 40))
    svg.add(f'<g stroke="{c("deepNavy")}" stroke-width="1">{grid}</g>')
    if mobile:
        eyebrow(svg, 48, 76, "CONSTRUCTION DRAWING", 26)
        svg.text(48, 130, "Model the structure", role="body", weight=400, size=34, fill=c("silver"))
        svg.text(48, 174, "before writing the code.", role="body", weight=400, size=34, fill=c("silver"))
        s, view = 34, View(390, 520, 34)
    else:
        eyebrow(svg, 56, 76, "CONSTRUCTION DRAWING", 20)
        svg.text(56, 122, "Model the structure before writing the code.", role="body", weight=400, size=28, fill=c("silver"))
        s, view = 40, View(760, 330, 40)
        for k, line in enumerate(["PROPORTION  3 : 5 : 7", "PROJECTION  ISO 30°"]):
            svg.text(W - 56, 180 + k * 30, line, role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="end", cls="nc")

    prism = Block(7, 5, 3, n=1)
    if animated:  # pencil underdrawing: stays at 15 % so the sheet never goes blank between drawings
        under = "".join(f'<line x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}"/>' for p, q in prism.edges2d(view))
        svg.add(f'<g class="smil" stroke="{c("iceBlue")}" stroke-width="1.2" opacity=".15">{under}</g>')
    sheet = fade(svg, [(0, 1, None), (30.5, 1, "drift"), (33.5, 0, None), (DUR, 0, None)], DUR)
    svg.add(f'<g class="{sheet}">')

    # axes
    if not mobile:
        ox, oy = 120, 500
        for i, (dx, dy, lab) in enumerate(((math.cos(math.pi / 6) * 48, 24, "x"), (-math.cos(math.pi / 6) * 48, 24, "z"), (0, -48, "y"))):
            k = draw(svg, 0.2 + i * 0.25, 1.0 + i * 0.25, DUR)
            svg.add(f'<line class="{k}" pathLength="1" stroke-dasharray="1 1" x1="{ox}" y1="{oy}" x2="{fmt(ox + dx)}" y2="{fmt(oy + dy)}" stroke="{c("mutedSteel")}" stroke-width="1.2"/>')
            k = fade(svg, [(0, 0, None), (1.0 + i * .25, 0, "settle"), (1.6 + i * .25, 1, None), (DUR, 1, None)], DUR)
            svg.text(ox + dx * 1.35, oy + dy * 1.35 + 7, lab, role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="middle", cls=f"nc {k}".strip())

    # faces (fade in after the edges)
    faces = prism.faces2d(view)
    k = fade(svg, [(0, 0, None), (6.6, 0, "settle"), (8.4, .45, None), (DUR, .45, None)], DUR)
    for f, col in (("left", c("deepNavy")), ("right", c("darkSlate")), ("top", c("steel"))):
        svg.add(f'<polygon class="{k}" points="{pts(faces[f])}" fill="{col}" opacity=".45"/>')

    # hidden edges: dashed, revealed through a mask that draws solid copies
    hidden = prism.edges2d(view, hidden=True)
    mask = svg.uid("hm")
    mlines = []
    for i, (p, q) in enumerate(hidden):
        k = draw(svg, 1.0 + i * .5, 2.6 + i * .5, DUR)
        mlines.append(f'<line class="{k}" pathLength="1" stroke-dasharray="1 1" x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="#FFFFFF" stroke-width="6"/>')
    svg.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">{"".join(mlines)}</mask>')
    svg.add(f'<g mask="url(#{mask})">' + "".join(
        f'<line x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="{c("edge")}" stroke-width="1.2" stroke-dasharray="6 7"/>'
        for p, q in hidden) + "</g>")

    # visible edges, one after another
    starts = [3.2, 3.42, 3.64, 3.86, 4.75, 4.97, 5.19, 6.1, 6.32]  # top face, breath, right face, breath, left face
    for i, (p, q) in enumerate(prism.edges2d(view)):
        k = draw(svg, starts[i], starts[i] + .75, DUR, ease="out")
        svg.add(f'<line class="{k}" pathLength="1" stroke-dasharray="1 1" x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="{c("iceBlue")}" stroke-opacity=".9" stroke-width="1.4" stroke-linecap="round"/>')

    # dimensions 7 -> 5 -> 3
    ds = 30 if mobile else 24
    for i, (a, b, lab, off) in enumerate((((0, 0, 1), (1, 0, 1), "7", 30), ((1, 0, 0), (1, 1, 0), "5", -34), ((1, 0, 1), (1, 0, 0), "3", 30))):
        k = keyframes(svg, [(0, "opacity:0;transform:translate(0px,6px)", None), (8.0 + i, "opacity:0;transform:translate(0px,6px)", "settle"),
                            (8.7 + i, "opacity:1;transform:translate(0px,0px)", None), (DUR, "opacity:1;transform:translate(0px,0px)", None)], DUR)
        svg.add(f'<g class="{k}">')
        dim(svg, prism.corner2d(a, view), prism.corner2d(b, view), lab, off=off, size=ds)
        svg.add("</g>")

    # compass measuring the top edge
    tl, tr = prism.corner2d((0, 1, 1), view), prism.corner2d((1, 1, 0), view)
    hinge = ((tl[0] + tr[0]) / 2 + 40, min(tl[1], tr[1]) - 150)
    leg = math.hypot(tl[0] - hinge[0], tl[1] - hinge[1])
    a1 = math.degrees(math.atan2(tl[1] - hinge[1], tl[0] - hinge[0]))
    a2 = math.degrees(math.atan2(tr[1] - hinge[1], tr[0] - hinge[0]))
    k = fade(svg, [(0, 0, None), (10.8, 0, "settle"), (11.4, 1, None), (DUR, 1, None)], DUR)
    swing = keyframes(svg, [(0, f"transform:rotate({fmt(a1 - a2)}deg)", None), (11.2, f"transform:rotate({fmt(a1 - a2)}deg)", "settle"),
                            (12.4, "transform:rotate(0deg)", None), (DUR, "transform:rotate(0deg)", None)], DUR,
                      origin=f"{fmt(hinge[0])}px {fmt(hinge[1])}px", box="view-box")
    svg.add(f'<g class="{k}">')
    compass(svg, hinge, leg, a1, a2, opacity=.55, leg2_cls=swing, arc_draw_cls=draw(svg, 12.2, 13.2, DUR))
    svg.add("</g>")

    # right angle at the front corner
    fc = prism.corner2d((1, 0, 1), view)
    k = draw(svg, 13.0, 13.6, DUR)
    svg.add(f'<polyline class="{k}" pathLength="1" stroke-dasharray="1 1" points="{pts([(fc[0] - 22, fc[1] - 12.7), (fc[0] - 22, fc[1] - 34.7), (fc[0], fc[1] - 22)])}" fill="none" stroke="{c("digitalViolet")}" stroke-width="1.2"/>')
    svg.add("</g>")
    return svg
