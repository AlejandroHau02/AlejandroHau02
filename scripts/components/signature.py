"""Signature — the AH monogram is drawn as one mark: the legs of A and the stems of H rise together, then
one construction beat (arc, crossbar, right angle), then ∴ point by point. Long hold; the whole mark,
guide circle included, fades and is signed again (21 s).
"""
from __future__ import annotations

import math

from lib.anim import draw, keyframes
from lib.motifs import monogram as pencil, three_dots
from lib.plate import Puff, Stone, heading
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 21.0       # design timeline; played at LOOP seconds
LOOP = 7.0


def monogram(svg: Svg, cx: float, cy: float, sc: float) -> None:
    """Draws the mark centred on (cx, cy) in the LOOP-second cycle."""
    if svg.animated:  # pencil underdrawing: the mark is never absent while it is redrawn
        svg.add('<g opacity=".28">')
        pencil(svg, cx - 122 * sc, cy - 56 * sc, sc, stroke=2)
        svg.add("</g>")
    keep, svg.timescale = svg.timescale, LOOP / DUR
    x, y = cx - 122 * sc, cy - 56 * sc
    hold = keyframes(svg, [(0, "opacity:1", None), (19.4, "opacity:1", "drift"), (20.6, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
    st = 3.2 * sc
    ax, ay = x + 50 * sc, y
    l, r = (x, y + 110 * sc), (x + 100 * sc, y + 110 * sc)
    arc_r = 68 * sc
    al, ar = math.atan2(l[1] - ay, l[0] - ax), math.atan2(r[1] - ay, r[0] - ax)
    pl = (ax + arc_r * math.cos(al), ay + arc_r * math.sin(al))
    pr = (ax + arc_r * math.cos(ar), ay + arc_r * math.sin(ar))
    hx0, hx1 = x + 128 * sc, x + 196 * sc

    def stroke(tag, t0, t1):
        return f'<{tag} pathLength="1" stroke-dasharray="1 1" class="{draw(svg, t0, t1, DUR)}"'

    svg.add(f'<g class="{hold}">')
    svg.add(stroke("circle", 0.0, 1.6) + f' cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(108 * sc)}" fill="none" stroke="{c("steel")}" transform="rotate(-90 {fmt(cx)} {fmt(cy)})"/>')
    svg.add(f'<g fill="none" stroke-linecap="square" stroke-width="{fmt(st)}">')
    # beat 1: A legs and H stems rise together
    svg.add(stroke("line", 0.6, 1.4) + f' x1="{fmt(ax)}" y1="{fmt(ay)}" x2="{fmt(l[0])}" y2="{fmt(l[1])}" stroke="{c("platinum")}"/>')
    svg.add(stroke("line", 0.7, 1.5) + f' x1="{fmt(ax)}" y1="{fmt(ay)}" x2="{fmt(r[0])}" y2="{fmt(r[1])}" stroke="{c("platinum")}"/>')
    svg.add(stroke("line", 0.8, 1.6) + f' x1="{fmt(hx0)}" y1="{fmt(y)}" x2="{fmt(hx0)}" y2="{fmt(y + 110 * sc)}" stroke="{c("platinum")}"/>')
    svg.add(stroke("line", 0.9, 1.7) + f' x1="{fmt(hx1)}" y1="{fmt(y)}" x2="{fmt(hx1)}" y2="{fmt(y + 110 * sc)}" stroke="{c("platinum")}"/>')
    k = keyframes(svg, [(0, "opacity:0", None), (1.3, "opacity:0", "out"), (1.6, "opacity:1", None), (DUR, "opacity:1", None)], DUR)
    svg.add(f'<circle class="{k}" cx="{fmt(ax)}" cy="{fmt(ay)}" r="{fmt(5 * sc)}" stroke="{c("platinum")}" stroke-width="{fmt(st * .6)}" fill="{c("midnight")}"/>')
    # beat 2: one construction gesture — arc, crossbar, right angle
    svg.add(stroke("path", 1.9, 2.6) + f' d="M{fmt(pl[0])} {fmt(pl[1])} A{fmt(arc_r)} {fmt(arc_r)} 0 0 0 {fmt(pr[0])} {fmt(pr[1])}" stroke="{c("iceBlue")}"/>')
    svg.add(stroke("line", 2.0, 2.6) + f' x1="{fmt(hx0)}" y1="{fmt(y + 58 * sc)}" x2="{fmt(hx1)}" y2="{fmt(y + 58 * sc)}" stroke="{c("iceBlue")}"/>')
    svg.add(stroke("polyline", 2.4, 2.8) + f' points="{pts([(hx0 + 12 * sc, y + 58 * sc), (hx0 + 12 * sc, y + 70 * sc), (hx0, y + 70 * sc)])}" stroke="{c("digitalViolet")}" stroke-width="{fmt(st * .5)}"/>')
    svg.add("</g>")
    pops = tuple(keyframes(svg, [(0, "opacity:0;transform:scale(.2)", None), (3.1 + i * .3, "opacity:0;transform:scale(.2)", "out"),
                                 (3.55 + i * .3, "opacity:1;transform:scale(1)", None), (DUR, "opacity:1;transform:scale(1)", None)],
                           DUR, box="fill-box", origin="center") for i in range(3))
    three_dots(svg, x + 228 * sc, y + 104 * sc, r=4.2 * sc, gap=14 * sc, classes=pops)
    svg.add("</g>")
    svg.timescale = keep


EMAIL = "ahcervantes339@gmail.com"


def build(mobile: bool, animated: bool) -> Svg:
    """Closing plate: the mark is signed beside a stone that carries the e-mail address (the whole plate is a link)."""
    W, H = (720, 560) if mobile else (1280, 290)
    svg = Svg(W, H, "Contact", f"Let's build something. {EMAIL}", animated=animated)
    svg.plate()
    if mobile:
        monogram(svg, W / 2, 150, 1.0)
        tx, ty, ts, bx, by, bw, bh, size = 48, 346, 46, 48, 410, W - 108, 84, 32
    else:
        monogram(svg, 196, H / 2, 1.0)
        tx, ty, ts, bx, by, bw, bh, size = 420, 98, 46, 420, 166, 620, 74, 32
    heading(svg, tx, ty, "Let's build something", ts, LOOP)
    rest = "transform:translateY(0)"
    k = keyframes(svg, [(0, rest, None), (1.0, rest, "settle"), (1.7, "transform:translateY(-12px)", "in"), (2.0, rest, "out"), (2.1, "transform:translateY(-3px)", "in"), (2.2, rest, None), (LOOP, rest, None)], LOOP)
    gl = keyframes(svg, [(0, "opacity:0", None), (1.99, "opacity:0", None), (2.0, "opacity:.4", "out"), (2.7, "opacity:0", None), (4.4, "opacity:0", "drift"), (4.8, "opacity:.2", "drift"), (5.5, "opacity:0", None), (LOOP, "opacity:0", None)], LOOP)
    Stone(svg).block(bx, by, bw, bh, EMAIL, size, cls=k, glint=gl, depth=14)
    Puff(svg, LOOP, 40).at(2.0, bx + bw / 2, by + bh, bw * .7)
    if not mobile:
        a = keyframes(svg, [(0, "transform:translate(0,0)", None), (.6, "transform:translate(8px,-8px)", "drift"), (1.4, "transform:translate(0,0)", None)], 1.4)
        svg.add(f'<path class="{a}" d="M1108 220L1146 182M1114 182H1146V214" fill="none" stroke="{c("iceBlue")}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg
