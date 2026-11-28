"""Signature — the AH monogram is drawn like a mark on a finished drawing: compass legs (A), the measured
arc, the stems of H, its crossbar and right angle, then ∴ one point at a time. Long hold, gentle fade,
re-signed (21 s). Divider: one point walks the hairline and the centre points answer (35 s)."""
from __future__ import annotations

import math

from lib.anim import draw, keyframes
from lib.motifs import three_dots
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 21.0


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 300) if mobile else (1280, 260)
    svg = Svg(W, H, "AH monogram", "AH monogram drawn with a compass and a square, followed by three points.", animated=animated)
    svg.plate()
    sc = 1.25 if mobile else 1.0
    cx, cy = W / 2, H / 2
    x, y = cx - 122 * sc, cy - 56 * sc
    hold = keyframes(svg, [(0, "opacity:1", None), (19.4, "opacity:1", "drift"), (20.6, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
    k = draw(svg, 0.0, 1.6, DUR)
    svg.add(f'<circle class="{k}" pathLength="1" stroke-dasharray="1 1" cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(108 * sc)}" fill="none" stroke="{c("steel")}" transform="rotate(-90 {fmt(cx)} {fmt(cy)})"/>')
    svg.add(f'<line class="nc" x1="{fmt(cx - 190 * sc)}" y1="{fmt(cy)}" x2="{fmt(cx + 190 * sc)}" y2="{fmt(cy)}" stroke="{c("steel")}" stroke-width=".8"/>')
    st = 3.2 * sc
    ax, ay = x + 50 * sc, y
    l, r = (x, y + 110 * sc), (x + 100 * sc, y + 110 * sc)
    arc_r = 68 * sc
    al, ar = math.atan2(l[1] - ay, l[0] - ax), math.atan2(r[1] - ay, r[0] - ax)
    pl = (ax + arc_r * math.cos(al), ay + arc_r * math.sin(al))
    pr = (ax + arc_r * math.cos(ar), ay + arc_r * math.sin(ar))
    hx0, hx1 = x + 128 * sc, x + 196 * sc

    def stroke(markup_start, t0, t1, ease="settle"):
        kk = draw(svg, t0, t1, DUR, ease=ease)
        return f'{markup_start} pathLength="1" stroke-dasharray="1 1" class="{kk}"'

    svg.add(f'<g class="{hold}" fill="none" stroke-linecap="square" stroke-width="{fmt(st)}">')
    svg.add(stroke("<line", 0.6, 1.2) + f' x1="{fmt(ax)}" y1="{fmt(ay)}" x2="{fmt(l[0])}" y2="{fmt(l[1])}" stroke="{c("platinum")}"/>')
    svg.add(stroke("<line", 0.9, 1.5) + f' x1="{fmt(ax)}" y1="{fmt(ay)}" x2="{fmt(r[0])}" y2="{fmt(r[1])}" stroke="{c("platinum")}"/>')
    k = keyframes(svg, [(0, "opacity:0", None), (0.5, "opacity:0", "out"), (0.8, "opacity:1", None), (DUR, "opacity:1", None)], DUR)
    svg.add(f'<circle class="{k}" cx="{fmt(ax)}" cy="{fmt(ay)}" r="{fmt(5 * sc)}" stroke="{c("platinum")}" stroke-width="{fmt(st * .6)}" fill="{c("midnight")}"/>')
    svg.add(stroke("<path", 1.5, 2.1) + f' d="M{fmt(pl[0])} {fmt(pl[1])} A{fmt(arc_r)} {fmt(arc_r)} 0 0 0 {fmt(pr[0])} {fmt(pr[1])}" stroke="{c("iceBlue")}"/>')
    svg.add(stroke("<line", 2.1, 2.6) + f' x1="{fmt(hx0)}" y1="{fmt(y)}" x2="{fmt(hx0)}" y2="{fmt(y + 110 * sc)}" stroke="{c("platinum")}"/>')
    svg.add(stroke("<line", 2.3, 2.8) + f' x1="{fmt(hx1)}" y1="{fmt(y)}" x2="{fmt(hx1)}" y2="{fmt(y + 110 * sc)}" stroke="{c("platinum")}"/>')
    svg.add(stroke("<line", 2.8, 3.2) + f' x1="{fmt(hx0)}" y1="{fmt(y + 58 * sc)}" x2="{fmt(hx1)}" y2="{fmt(y + 58 * sc)}" stroke="{c("iceBlue")}"/>')
    svg.add(stroke("<polyline", 3.2, 3.5) + f' points="{pts([(hx0 + 12 * sc, y + 58 * sc), (hx0 + 12 * sc, y + 70 * sc), (hx0, y + 70 * sc)])}" stroke="{c("digitalViolet")}" stroke-width="{fmt(st * .5)}"/>')
    svg.add("</g>")
    mark = len(svg.body)
    three_dots(svg, x + 228 * sc, y + 104 * sc, r=4.2 * sc, gap=14 * sc)
    for i, idx in enumerate(range(mark, mark + 3)):
        t = 3.7 + i * .3
        kk = keyframes(svg, [(0, "opacity:0;transform:scale(.2)", None), (t, "opacity:0;transform:scale(.2)", "out"), (t + .45, "opacity:1;transform:scale(1)", None),
                             (19.4, "opacity:1;transform:scale(1)", "drift"), (20.6, "opacity:0;transform:scale(1)", None), (DUR, "opacity:0;transform:scale(.2)", None)],
                       DUR, box="fill-box", origin="center")
        if kk:
            svg.body[idx] = svg.body[idx].replace("<circle ", f'<circle class="{kk}" ')
    return svg


def divider(animated: bool) -> Svg:
    W, H = 1280, 48
    dur = 35.0
    svg = Svg(W, H, "Section divider", "", animated=animated)
    g = svg.linear([(0, c("edge"), 0), (.5, c("edge"), 1), (1, c("edge"), 0)], 0, 0, 1, 0)
    svg.add(f'<rect x="80" y="23.5" width="{W - 160}" height="1.2" fill="url(#{g})"/>')
    k = keyframes(svg, [(0, "transform:translateX(0px);opacity:0", None), (1, "transform:translateX(0px);opacity:0", "out"),
                        (1.6, "transform:translateX(60px);opacity:1", "drift"), (7.4, "transform:translateX(1060px);opacity:1", "in"),
                        (8.0, "transform:translateX(1120px);opacity:0", None), (dur, "transform:translateX(1120px);opacity:0", None)], dur)
    if animated:
        svg.add(f'<circle class="smil {k}" cx="80" cy="24" r="2.6" fill="{c("iceBlue")}" opacity="0"/>')
    else:
        svg.add(f'<circle cx="420" cy="24" r="2.6" fill="{c("iceBlue")}"/>')
    mark = len(svg.body)
    three_dots(svg, W / 2, 30, r=3.2, gap=11)
    for i, idx in enumerate(range(mark, mark + 3)):
        t = 4.2 + i * .12
        kk = keyframes(svg, [(0, f"fill:{c('digitalViolet')}", None), (t, f"fill:{c('digitalViolet')}", "out"), (t + .25, f"fill:{c('iceBlue')}", "drift"),
                             (t + 1.4, f"fill:{c('digitalViolet')}", None), (dur, f"fill:{c('digitalViolet')}", None)], dur)
        if kk:
            svg.body[idx] = svg.body[idx].replace("<circle ", f'<circle class="{kk}" ')
    return svg
