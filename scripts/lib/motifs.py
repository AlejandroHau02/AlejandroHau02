"""Brand motifs: the ashlar, pavement, light, instruments and monogram (static layers).

Phase 2 uses them for sketches; Phase 3 animates the same geometry.
"""
from __future__ import annotations

import math

from .geometry import Block, View
from .svgkit import Svg, fmt, pts
from .tokens import c


def true_fills(svg: Svg) -> dict:
    """Shared face gradients for polished stone (objectBoundingBox, so one set serves every block)."""
    return {
        "left": svg.linear([(0, c("deepNavy"), None), (1, c("midnight"), None)], 0, 0, 0.3, 1),
        "right": svg.linear([(0, c("darkSlate"), None), (1, c("deepNavy"), None)], 0, 0, 0.4, 1),
        "top": svg.linear([(0, c("steel"), None), (1, c("darkSlate"), None)], 0, 0, 1, 1),
    }


def ashlar(svg: Svg, view: View, block: Block, *, finish: str = "true", translate=(0, 0, 0),
           grain_id: str | None = None, edge_opacity: float = 0.7, fills: dict | None = None,
           sheen: bool = True, specular: bool = True) -> None:
    """Draw a stone. finish: 'true' (polished), 'rough' (textured), 'wire' (line drawing), 'ghost'."""
    faces = block.faces2d(view, translate)
    if finish == "true":
        fills = fills or true_fills(svg)
        for face in ("left", "right", "top"):
            svg.add(f'<polygon points="{pts(faces[face])}" fill="url(#{fills[face]})" stroke="{c("iceBlue")}" stroke-opacity="{edge_opacity * 0.55}" stroke-width="1.2" stroke-linejoin="round"/>')
        if not sheen and not specular:
            return
        # light falling on the top face from the upper right
        clip = svg.uid("tf")
        svg.defs.append(f'<clipPath id="{clip}"><polygon points="{pts(faces["top"])}"/></clipPath>')
        hot = block.corner2d((1, 1, 0), view, translate)
        sheen = svg.radial([(0, c("iceBlue"), 0.30), (0.55, c("electricBlue"), 0.06), (1, c("electricBlue"), 0)],
                           hot[0], hot[1], view.scale * 1.1, "userSpaceOnUse")
        svg.add(f'<rect clip-path="url(#{clip})" x="{fmt(hot[0] - view.scale * 2)}" y="{fmt(hot[1] - view.scale * 2)}" width="{fmt(view.scale * 4)}" height="{fmt(view.scale * 4)}" fill="url(#{sheen})"/>')
        # specular edge: the arris closest to the light
        a = block.corner2d((1, 1, 0), view, translate)
        b = block.corner2d((1, 1, 1), view, translate)
        g = svg.linear([(0, c("iceBlue"), 0.95), (1, c("digitalViolet"), 0.2)], a[0], a[1], b[0], b[1], "userSpaceOnUse")
        svg.add(f'<line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}" stroke="url(#{g})" stroke-width="2"/>')
    elif finish == "rough":
        shade = {"left": c("deepNavy"), "right": c("darkSlate"), "top": c("steel")}
        for face in ("left", "right", "top"):
            svg.add(f'<polygon points="{pts(faces[face])}" fill="{shade[face]}" stroke="{c("mutedSteel")}" stroke-opacity=".55" stroke-width="1" stroke-linejoin="round"/>')
            if grain_id:
                svg.add(f'<polygon points="{pts(faces[face])}" fill="{c("silver")}" filter="url(#{grain_id})" opacity=".35"/>')
    elif finish == "wire":
        for p, q in block.edges2d(view, hidden=True, translate=translate):
            svg.add(f'<line x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="{c("edge")}" stroke-width="1.2" stroke-dasharray="6 7"/>')
        for p, q in block.edges2d(view, translate=translate):
            svg.add(f'<line x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="{c("iceBlue")}" stroke-opacity="{edge_opacity}" stroke-width="1.4"/>')
    elif finish == "ghost":
        for face in ("left", "right", "top"):
            svg.add(f'<polygon points="{pts(faces[face])}" fill="none" stroke="{c("digitalViolet")}" stroke-opacity=".5" stroke-width="1.1" stroke-dasharray="2 5" stroke-linecap="round"/>')


def _hull(points):
    pts_sorted = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts_sorted:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts_sorted):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def shadow(svg: Svg, view: View, size=(1, 1, 1), *, toward=(-0.9, -0.15), opacity: float = 0.75) -> None:
    """Soft cast shadow on the floor, thrown away from the light (static, blurred once)."""
    w, h, d = size
    dx, dz = toward
    base = [(0, 0), (w, 0), (w, d), (0, d)]
    far = [(x + dx * h, z + dz * h) for x, z in base]
    poly = _hull([view((x, 0, z)) for x, z in base + far])
    fid = svg.uid("sh")
    svg.defs.append(f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{fmt(view.scale * 0.06)}"/></filter>')
    svg.add(f'<polygon points="{pts(poly)}" fill="#000000" opacity="{opacity}" filter="url(#{fid})"/>')


def chips(svg: Svg, view: View, *, seed: int = 21, count: int = 7, around=(1.15, 0.9)) -> None:
    """A few stone fragments left on the floor by the chisel."""
    import random
    rnd = random.Random(seed)
    for _ in range(count):
        x = around[0] + rnd.uniform(-0.25, 0.35)
        z = around[1] + rnd.uniform(-0.1, 0.45)
        r = rnd.uniform(0.025, 0.055)
        poly = [view((x + r * math.cos(a), 0.0, z + r * math.sin(a))) for a in (0.3, 1.9, 3.4, 4.9)]
        top = view((x, r * 1.2, z))
        svg.add(f'<polygon points="{pts([poly[0], top, poly[1], poly[2], poly[3]])}" fill="{c("steel")}" stroke="{c("mutedSteel")}" stroke-opacity=".5" stroke-width=".6"/>')


def pavement(svg: Svg, view: View, *, span: int = 5, tile: float = 0.5, center=(0.5, 0.5), fade_r: float = 0.5,
             opacity: float = 0.55, cls: str | None = None) -> None:
    """Isometric mosaic floor on the y=0 plane, faded radially (static, low intensity)."""
    cx, cz = center
    tiles = []
    for i in range(-span, span):
        for j in range(-span, span):
            x0, z0 = cx + i * tile, cz + j * tile
            quad = [view((x0, 0, z0)), view((x0 + tile, 0, z0)), view((x0 + tile, 0, z0 + tile)), view((x0, 0, z0 + tile))]
            tiles.append((quad, (i + j) % 2))
    xs = [p[0] for q, _ in tiles for p in q]
    ys = [p[1] for q, _ in tiles for p in q]
    mid = view((cx, 0, cz))
    mask = svg.uid("pv")
    grad = svg.radial([(0, "#FFFFFF", 0.9), (0.55, "#FFFFFF", 0.35), (1, "#FFFFFF", 0)], mid[0], mid[1],
                      (max(xs) - min(xs)) * fade_r, "userSpaceOnUse")
    svg.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="{fmt(min(xs))}" y="{fmt(min(ys))}" width="{fmt(max(xs) - min(xs))}" height="{fmt(max(ys) - min(ys))}">'
                    f'<rect x="{fmt(min(xs))}" y="{fmt(min(ys))}" width="{fmt(max(xs) - min(xs))}" height="{fmt(max(ys) - min(ys))}" fill="url(#{grad})"/></mask>')
    body = "".join(f'<polygon points="{pts(q)}" fill="{c("darkSlate") if odd else c("deepNavy")}"/>' for q, odd in tiles)
    lines = "".join(f'<polygon points="{pts(q)}" fill="none" stroke="{c("steel")}" stroke-width=".6"/>' for q, _ in tiles)
    cls_attr = f' class="{cls}"' if cls else ""
    svg.add(f'<g mask="url(#{mask})" opacity="{opacity}"{cls_attr}>{body}{lines}</g>')


def light(svg: Svg, x: float, y: float, *, r: float = 5, orbits=(38, 62), tilt: float = -18, glow_std: float = 9) -> None:
    gid = svg.glow(glow_std)
    halo = svg.radial([(0, c("iceBlue"), 0.22), (0.4, c("electricBlue"), 0.07), (1, c("midnight"), 0)])
    svg.add(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r * 16)}" fill="url(#{halo})"/>')
    for k, rad in enumerate(orbits):
        dash = "" if k == 0 else ' stroke-dasharray="2 7"'
        col = c("iceBlue") if k == 0 else c("digitalViolet")
        svg.add(f'<ellipse cx="{fmt(x)}" cy="{fmt(y)}" rx="{fmt(rad)}" ry="{fmt(rad * 0.36)}" transform="rotate({tilt} {fmt(x)} {fmt(y)})" fill="none" stroke="{col}" stroke-opacity="{0.45 - k * 0.12}" stroke-width="1"{dash}/>')
    svg.add(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{c("platinum")}" filter="url(#{gid})"/>')


def compass(svg: Svg, hinge, leg: float, a1: float, a2: float, *, opacity: float = 0.5, arc: bool = True,
            leg2_cls: str = "", arc_draw_cls: str = "") -> tuple:
    """Deconstructed compass: two legs from a hinge (angles in degrees, 90 = straight down) + measured arc.

    leg2_cls animates the second leg (e.g. a swing about the hinge); arc_draw_cls draws the dotted arc on
    through a mask, so the arc keeps its dotted pattern in every state."""
    hx, hy = hinge
    p1 = (hx + leg * math.cos(math.radians(a1)), hy + leg * math.sin(math.radians(a1)))
    p2 = (hx + leg * math.cos(math.radians(a2)), hy + leg * math.sin(math.radians(a2)))
    col = c("digitalViolet")
    arc_d = f"M{fmt(p1[0])} {fmt(p1[1])} A{fmt(leg)} {fmt(leg)} 0 0 {1 if a2 > a1 else 0} {fmt(p2[0])} {fmt(p2[1])}"
    mask_attr = ""
    if arc and arc_draw_cls:
        mid = svg.uid("am")
        svg.defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="{svg.w}" height="{svg.h}">'
                        f'<path class="{arc_draw_cls}" d="{arc_d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="#FFFFFF" stroke-width="8"/></mask>')
        mask_attr = f' mask="url(#{mid})"'
    leg2 = f' class="{leg2_cls}"' if leg2_cls else ""
    svg.add(f'<g stroke="{col}" stroke-opacity="{opacity}" fill="none" stroke-width="1.1">'
            f'<line x1="{fmt(hx)}" y1="{fmt(hy)}" x2="{fmt(p1[0])}" y2="{fmt(p1[1])}"/>'
            f'<line{leg2} x1="{fmt(hx)}" y1="{fmt(hy)}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}"/>'
            f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="4"/>' +
            (f'<path{mask_attr} d="{arc_d}" stroke-dasharray="1 5" stroke-linecap="round" stroke-width="1.6"/>' if arc else "") +
            "</g>")
    return p1, p2


def square(svg: Svg, view: View, corner, arm: float, width: float, *, opacity: float = 0.55, draw_cls: str = "") -> None:
    """Deconstructed square lying on the floor (y=0), hugging a corner along -x and -z."""
    x, z = corner
    outer = [view((x - arm, 0, z)), view((x, 0, z)), view((x, 0, z - arm))]
    inner = [view((x - arm, 0, z - width)), view((x - width, 0, z - width)), view((x - width, 0, z - arm))]
    col = c("digitalViolet")
    dr = f' pathLength="1" stroke-dasharray="1 1" class="{draw_cls}"' if draw_cls else ""
    svg.add(f'<g fill="none" stroke="{col}" stroke-opacity="{opacity}" stroke-width="1.1"><polyline{dr} points="{pts(outer)}"/><polyline{dr} points="{pts(inner)}"/>'
            f'<line x1="{fmt(outer[0][0])}" y1="{fmt(outer[0][1])}" x2="{fmt(inner[0][0])}" y2="{fmt(inner[0][1])}"/>'
            f'<line x1="{fmt(outer[2][0])}" y1="{fmt(outer[2][1])}" x2="{fmt(inner[2][0])}" y2="{fmt(inner[2][1])}"/></g>')


def three_dots(svg: Svg, x: float, y: float, *, r: float = 3.2, gap: float = 11, fill: str | None = None,
               classes=("", "", "")) -> None:
    """∴ — three points in a triangle (apex up). classes: optional animation class per point (apex, left, right)."""
    fill = fill or c("digitalViolet")
    h = gap * math.sqrt(3) / 2
    for (px, py), cls in zip(((x, y - h), (x - gap / 2, y), (x + gap / 2, y)), classes):
        ca = f' class="{cls}"' if cls else ""
        svg.add(f'<circle{ca} cx="{fmt(px)}" cy="{fmt(py)}" r="{fmt(r)}" fill="{fill}"/>')


def ruler(svg: Svg, x0: float, x1: float, y: float, *, marks=(3, 5, 7), cls: str = "nc") -> None:
    """Proportion ruler split 3:5:7 with minor ticks; a quiet structural signature."""
    total = sum(marks)
    unit = (x1 - x0) / total
    out = [f'<g class="{cls}" stroke="{c("steel")}" stroke-width="1">',
           f'<line x1="{fmt(x0)}" y1="{fmt(y)}" x2="{fmt(x1)}" y2="{fmt(y)}"/>']
    for k in range(total + 1):
        hgt = 5 if k not in (0, marks[0], marks[0] + marks[1], total) else 12
        out.append(f'<line x1="{fmt(x0 + k * unit)}" y1="{fmt(y)}" x2="{fmt(x0 + k * unit)}" y2="{fmt(y + hgt)}"/>')
    out.append("</g>")
    svg.add("".join(out))
    acc = 0
    for m in marks:
        svg.text(x0 + (acc + m / 2) * unit, y + 30, f"{m:02d}", role="mono", weight=500, size=20, fill=c("mutedSteel"), anchor="middle", cls=cls)
        acc += m


def dim(svg: Svg, p, q, label: str, *, off: float = 18, size: int = 20, cls: str | None = None) -> None:
    """Technical dimension line with end ticks and a centred mono label."""
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * off, dx / ln * off
    a, b = (x1 + nx, y1 + ny), (x2 + nx, y2 + ny)
    tx, ty = -dy / ln * 6, dx / ln * 6
    cls_attr = f' class="{cls}"' if cls else ""
    svg.add(f'<g stroke="{c("mutedSteel")}" stroke-width="1"{cls_attr}>'
            f'<line x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(a[0] + nx * .2)}" y2="{fmt(a[1] + ny * .2)}" stroke-opacity=".5"/>'
            f'<line x1="{fmt(x2)}" y1="{fmt(y2)}" x2="{fmt(b[0] + nx * .2)}" y2="{fmt(b[1] + ny * .2)}" stroke-opacity=".5"/>'
            f'<line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}"/>'
            f'<line x1="{fmt(a[0] - tx)}" y1="{fmt(a[1] - ty)}" x2="{fmt(a[0] + tx)}" y2="{fmt(a[1] + ty)}"/>'
            f'<line x1="{fmt(b[0] - tx)}" y1="{fmt(b[1] - ty)}" x2="{fmt(b[0] + tx)}" y2="{fmt(b[1] + ty)}"/></g>')
    mx, my = (a[0] + b[0]) / 2 + nx * 1.1, (a[1] + b[1]) / 2 + ny * 1.1 + size * 0.35
    svg.text(mx, my, label, role="mono", weight=500, size=size, fill=c("iceBlue"), anchor="middle", cls=cls)


def monogram(svg: Svg, x: float, y: float, s: float = 1.0, *, stroke: float = 3.0) -> None:
    """AH monogram: A as an opened compass with an arc crossbar, H with a squared crossbar, then ∴."""
    col_a, col_h = c("platinum"), c("platinum")
    ax, ay = x + 50 * s, y  # A apex (hinge)
    l, r = (x, y + 110 * s), (x + 100 * s, y + 110 * s)
    arc_r = 68 * s
    ang_l, ang_r = math.atan2(l[1] - ay, l[0] - ax), math.atan2(r[1] - ay, r[0] - ax)
    pl = (ax + arc_r * math.cos(ang_l), ay + arc_r * math.sin(ang_l))
    pr = (ax + arc_r * math.cos(ang_r), ay + arc_r * math.sin(ang_r))
    hx0, hx1 = x + 128 * s, x + 196 * s
    svg.add(f'<g fill="none" stroke-linecap="square" stroke-width="{fmt(stroke)}">'
            f'<polyline points="{pts([l, (ax, ay), r])}" stroke="{col_a}"/>'
            f'<circle cx="{fmt(ax)}" cy="{fmt(ay)}" r="{fmt(5 * s)}" stroke="{col_a}" stroke-width="{fmt(stroke * .6)}" fill="{c("midnight")}"/>'
            f'<path d="M{fmt(pl[0])} {fmt(pl[1])} A{fmt(arc_r)} {fmt(arc_r)} 0 0 0 {fmt(pr[0])} {fmt(pr[1])}" stroke="{c("iceBlue")}"/>'
            f'<line x1="{fmt(hx0)}" y1="{fmt(y)}" x2="{fmt(hx0)}" y2="{fmt(y + 110 * s)}" stroke="{col_h}"/>'
            f'<line x1="{fmt(hx1)}" y1="{fmt(y)}" x2="{fmt(hx1)}" y2="{fmt(y + 110 * s)}" stroke="{col_h}"/>'
            f'<line x1="{fmt(hx0)}" y1="{fmt(y + 58 * s)}" x2="{fmt(hx1)}" y2="{fmt(y + 58 * s)}" stroke="{c("iceBlue")}"/>'
            f'<polyline points="{pts([(hx0 + 12 * s, y + 58 * s), (hx0 + 12 * s, y + 70 * s), (hx0, y + 70 * s)])}" stroke="{c("digitalViolet")}" stroke-width="{fmt(stroke * .5)}"/>'
            "</g>")
    three_dots(svg, x + 228 * s, y + 104 * s, r=4.2 * s, gap=14 * s)
