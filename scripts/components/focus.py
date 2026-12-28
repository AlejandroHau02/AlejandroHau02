"""Focus — a roll of terms; with every change the finished stone beside it makes one true quarter turn, course by course."""
from __future__ import annotations

import math

from lib.anim import keyframes, smil_points
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

FOCUS = ["System Architecture", "Backend Development", "Conversational AI", "Multitenant SaaS",
         "Infrastructure & Automation", "Developer Tooling", "AI-assisted Development"]
STEP = 2.2
HOLD = 1.6


def _cube(svg, cx, cy, u):
    """Three courses, each a box that turns 90° about the vertical axis. A quarter turn maps the stone onto itself."""
    def cam(x, y, z, a):
        ca, sa = math.cos(a), math.sin(a)
        x, z = x * ca - z * sa, x * sa + z * ca
        return cx + (x - z) * .866 * u, cy + ((x + z) / 2 - y) * u
    top = svg.linear([(0, c("deepViolet"), None), (.5, c("electricBlue"), None), (1, c("iceBlue"), None)], fmt(cx - u * 1.8), 0, fmt(cx + u * 1.8), 0, "userSpaceOnUse")
    left = svg.linear([(0, c("steel"), None), (1, c("midnight"), None)], 0, 0, .2, 1)
    right = svg.linear([(0, c("deepViolet"), None), (1, c("deepNavy"), None)], 1, 0, .1, 1)
    glow = svg.radial([(0, c("electricBlue"), .45), (.5, c("deepViolet"), .15), (1, c("deepViolet"), 0)])
    svg.add(f'<ellipse cx="{cx}" cy="{fmt(cy + u * 1.15)}" rx="{fmt(u * 3.6)}" ry="{fmt(u * 1.5)}" fill="url(#{glow})"/>')
    st = f'stroke="{c("iceBlue")}" stroke-opacity=".7" stroke-width="1.3" stroke-linejoin="round"'
    n, h = 9, 2 / 3
    for lv in range(3):
        y0, y1 = -1 + lv * h + .02, -1 + (lv + 1) * h - .02
        sign = 1 if lv % 2 == 0 else -1
        t0, d = HOLD - .12 + lv * .12, .46
        ps = [i / n for i in range(n + 1)]
        angles = [sign * math.pi / 2 * (p * p * (3 - 2 * p)) for p in ps]
        times = [0.0] + [t0 + d * p for p in ps]
        if times[-1] < STEP:
            times.append(STEP)
            angles.append(angles[-1])
        angles = [0.0] + angles

        def poly(quad, fill):
            fr = [[cam(*q, a) for q in quad] for a in angles]
            an = smil_points(svg, fr, times, STEP, ["linear"] * (len(times) - 1), once=False)
            return f'<polygon points="{pts(fr[0])}" fill="{fill}" {st}>{an}</polygon>'

        def side(q):
            ca, sa = round(math.cos(q * math.pi / 2)), round(math.sin(q * math.pi / 2))
            a, b = (ca - (-1) * sa, sa + (-1) * ca), (ca - sa, sa + ca)
            return [(a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), (a[0], y0, a[1])]

        leave, stay, enter = (1, 0, 3) if sign > 0 else (0, 1, 2)
        svg.add('<g class="smil">' if svg.animated else "<g>")
        mid = t0 + d / 2

        def show(a, b):
            return keyframes(svg, [(0, f"opacity:{a}", None), (mid - .001, f"opacity:{a}", None), (mid, f"opacity:{b}", None), (STEP, f"opacity:{b}", None)], STEP)
        if svg.animated:
            svg.add(f'<g class="{show(0, 1)}">{poly(side(enter), f"url(#{right if sign > 0 else left})")}</g>')
        svg.add(f'<g class="{show(1, 0)}">{poly(side(leave), f"url(#{left if sign > 0 else right})")}</g>')
        svg.add(poly(side(stay), f"url(#{left})"))
        a, b = (1, 0) if sign > 0 else (0, 1)
        k = keyframes(svg, [(0, f"opacity:{a}", None), (t0, f"opacity:{a}", "drift"), (t0 + d, f"opacity:{b}", None), (STEP, f"opacity:{b}", None)], STEP)
        if svg.animated or a:
            svg.add(f'<g class="{k}">{poly(side(stay), f"url(#{right})")}</g>')
        svg.add(poly([(-1, y1, -1), (1, y1, -1), (1, y1, 1), (-1, y1, 1)], f"url(#{top})"))
        svg.add("</g>")


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 330) if mobile else (1280, 230)
    svg = Svg(W, H, "Engineering focus", "Focus areas: " + ", ".join(FOCUS) + ".", animated=animated)
    svg.plate()
    if mobile:
        x0, base, size, gap, bar = 72, 262, 42, 56, (48, 230, 48, 264)
        _cube(svg, W - 128, 104, 42)
        svg.text(48, 76, "FOCUS", role="mono", weight=500, size=26, fill=c("iceBlue"), ls=3)
    else:
        x0, base, size, gap, bar = 84, 134, 60, 62, (56, 90, 56, 136)
        _cube(svg, 1096, 110, 45)
    n, dur = len(FOCUS), len(FOCUS) * STEP
    grad = svg.linear([(0, "#FFFFFF", 0), (.26, "#FFFFFF", 1), (.74, "#FFFFFF", 1), (1, "#FFFFFF", 0)], 0, 0, 0, 1)
    mask = svg.uid("fm")
    my, mh = (base - size * 2.3, size * 3.5)
    svg.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="0" y="{fmt(my)}" width="{W}" height="{fmt(mh)}"><rect x="0" y="{fmt(my)}" width="{W}" height="{fmt(mh)}" fill="url(#{grad})"/></mask>')

    def cyc(d):
        return ((d + 3) % n) - 3

    def pose(d):
        return (0.0, 1.0, 1.0) if d == 0 else (d * gap * (1 if abs(d) == 1 else 1.2), .5, .5 if abs(d) == 1 else 0.0)

    def term(t):
        svg.text(x0, base, t, role="display", weight=500, size=size, fill=c("platinum"), ls=-.5)

    svg.add(f'<g mask="url(#{mask})"' + (' class="rm"' if animated else "") + ">")
    for i, t in enumerate(FOCUS):
        y, sc, op = pose(cyc(i))
        if op:
            svg.add(f'<g transform="translate({x0} {fmt(base + y)}) scale({sc}) translate({-x0} {-base})" opacity="{op}">')
            term(t)
            svg.add("</g>")
    svg.add("</g>")
    if animated:
        svg.add(f'<g class="smil" mask="url(#{mask})">')
        for i, t in enumerate(FOCUS):
            stops = []
            for k in range(n + 1):
                y, sc, op = pose(cyc(i - k))
                decl = f"transform:translate(0px,{fmt(y)}px) scale({sc});opacity:{op}"
                stops.append((k * STEP, decl, "settle" if k < n else None))
                if k < n:
                    if abs(cyc(i - k)) == 3 and abs(cyc(i - k - 1)) == 3:
                        nx = pose(cyc(i - k - 1))
                        stops += [(k * STEP + HOLD, decl, None), (k * STEP + HOLD + .01, f"transform:translate(0px,{fmt(nx[0])}px) scale({nx[1]});opacity:0", None)]
                    else:
                        stops.append((k * STEP + HOLD, decl, "settle"))
            svg.add(f'<g class="{keyframes(svg, stops, dur, origin=f"{x0}px {base}px", box="view-box")}">')
            term(t)
            svg.add("</g>")
        svg.add("</g>")
    k = keyframes(svg, [(0, "transform:scaleY(1)", None), (HOLD, "transform:scaleY(1)", "drift"), (HOLD + .25, "transform:scaleY(.3)", "settle"), (STEP, "transform:scaleY(1)", None)],
                  STEP, origin=f"{bar[2]}px {bar[3]}px", box="view-box")
    svg.add(f'<line class="{k}" x1="{bar[0]}" y1="{bar[1]}" x2="{bar[2]}" y2="{bar[3]}" stroke="{c("iceBlue")}" stroke-width="4" stroke-linecap="round"/>')
    return svg
