"""Signature — the AH monogram is drawn as one mark: the legs of A and the stems of H rise together, then
one construction beat (arc, crossbar, right angle), then ∴ point by point. Long hold; the whole mark,
guide circle included, fades and is signed again (21 s).
Divider — one point walks the hairline in the second half of a 35 s cycle; the ∴ stays still."""
from __future__ import annotations

import math

from lib.anim import draw, keyframes
from lib.motifs import three_dots
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 21.0       # design timeline; played at LOOP seconds
LOOP = 7.0


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 300) if mobile else (1280, 260)
    svg = Svg(W, H, "AH monogram", "AH monogram drawn with a compass and a square, followed by three points.", animated=animated)
    svg.timescale = LOOP / DUR
    svg.plate()
    sc = 1.25 if mobile else 1.0
    cx, cy = W / 2, H / 2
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
    svg.add(f'<line class="nc" x1="{fmt(cx - 190 * sc)}" y1="{fmt(cy)}" x2="{fmt(cx + 190 * sc)}" y2="{fmt(cy)}" stroke="{c("steel")}" stroke-width=".8"/>')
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
    return svg


def divider(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 60) if mobile else (1280, 48)
    dur = 8.0
    svg = Svg(W, H, "Section divider", "", animated=animated)
    m = 40 if mobile else 80
    g = svg.linear([(0, c("edge"), 0), (.5, c("edge"), 1), (1, c("edge"), 0)], 0, 0, 1, 0)
    svg.add(f'<rect x="{m}" y="{H / 2 - (1.2 if mobile else .6)}" width="{W - 2 * m}" height="{2.4 if mobile else 1.2}" fill="url(#{g})"/>')
    r = 4.5 if mobile else 2.6
    span = W - 2 * m
    k = keyframes(svg, [(0, "transform:translateX(0px);opacity:0", None), (1.0, "transform:translateX(0px);opacity:0", "out"),
                        (1.4, f"transform:translateX({fmt(span * .05)}px);opacity:1", "drift"), (4.2, f"transform:translateX({fmt(span * .95)}px);opacity:1", "in"),
                        (4.6, f"transform:translateX({fmt(span)}px);opacity:0", None), (dur, f"transform:translateX({fmt(span)}px);opacity:0", None)], dur)
    if animated:
        svg.add(f'<circle class="smil {k}" cx="{m}" cy="{H / 2}" r="{r}" fill="{c("iceBlue")}" opacity="0"/>')
    three_dots(svg, W / 2, H / 2 + (8 if mobile else 6), r=6 if mobile else 3.2, gap=20 if mobile else 11)
    return svg
