"""Hero — The Ashlar.

Intro (15 s, once). The rough block is cut in three short, decisive passes; the 3 : 5 : 7 proportion lives in
the pauses between them, so each pass is read as a deliberate act. Then, one beat at a time: stillness, the
light arrives, the edges catch it in turn, the compass measures, ∴ closes the name.
Idle (21 s loop, phase-shifted from the focus roll): a glint along the arris, a breath of light, one orbit;
more than half of the cycle is still.
"""
from __future__ import annotations

import math

from lib.anim import draw, fade, keyframes, smil_points
from lib.geometry import Block, View
from lib.motifs import ashlar, compass, light, monogram, pavement, shadow, square, three_dots, true_fills
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

NAME = "Alejandro Hau"
ROLE = "Software Engineering & AI Systems"
INTRO = 15.0
IDLE = 21.0
# passes (start, end); the holds before them grow 3 : 5 : 7 (1.05 s, 1.75 s, 2.45 s)
PASSES = [(2.75, 3.20), (4.95, 5.55), (8.00, 8.80)]
TRUE_AT = PASSES[-1][1]
STAGES = [(0.85, 1.17), (0.60, 1.11), (0.28, 1.05), (0.0, 1.0)]
LIGHT = (9.6, 11.0)
EDGES = 10.8
COMPASS = (12.6, 14.0)
DOTS = 14.1


def _stage_faces(cx, cy, s, r, scale):
    w = (scale - 1) / 0.17
    view = View(cx, cy + 6 * w, s * scale)
    block = Block(1, 1, 1, n=3).roughen(r, seed=357) if r else Block(1, 1, 1, n=3)
    return block.faces2d(view, (-0.07 * w, 0, -0.07 * w))


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 980) if mobile else (1280, 560)
    svg = Svg(W, H, f"{NAME} — {ROLE}",
              "A rough block is cut in three passes into a true stone on a faint mosaic floor; light reaches its edges, "
              "a compass measures it, and three points complete the name.", animated=animated)
    svg.plate()
    cx, cy, s = ((360, 340, 150) if mobile else (950, 318, 150))
    view = View(cx, cy, s)
    unit = Block(1, 1, 1)
    grain = svg.grain(0.65, seed=11)          # filter grain: static shell only
    grain_p = svg.grain_pattern(seed=9, size=37, n=70)      # pattern grain: safe on the morphing stone

    k = fade(svg, [(0, 0, "settle"), (1.4, 1, None)], INTRO, once=True)
    svg.add(f'<g class="{k}">')
    pavement(svg, view, span=6, tile=0.5, fade_r=0.42, opacity=0.6)
    svg.add("</g>")
    k = fade(svg, [(0, 0, None), (PASSES[1][1], 0, "settle"), (TRUE_AT + .4, 1, None)], INTRO, once=True)
    svg.add(f'<g class="{k}">')
    shadow(svg, view, toward=(-0.1, 0.85), opacity=0.5)
    svg.add("</g>")
    k = fade(svg, [(0, 0, None), (0.3, 0, "settle"), (1.6, 1, None)], INTRO, once=True)
    for corner in ((0, 0, 1), (1, 0, 1), (1, 0, 0)):
        q = unit.corner2d(corner, view)
        cls = f"nc {k}".strip()
        svg.add(f'<line class="{cls}" x1="{fmt(q[0])}" y1="{fmt(q[1] + 40)}" x2="{fmt(q[0])}" y2="{fmt(q[1] - s - 60)}" stroke="{c("steel")}" stroke-dasharray="1 6"/>')

    # the block it was cut from: a grained shell at constant opacity; a plain veil dims it as material leaves
    rough_view = View(cx, cy + 6, s * 1.17)
    rough = Block(1, 1, 1, n=3).roughen(0.85, seed=357)
    ashlar(svg, rough_view, rough, finish="rough", grain_id=grain, translate=(-0.07, 0, -0.07))
    veil = fade(svg, [(0, 0, None), (PASSES[0][0], 0, "drift"), (TRUE_AT, .68, None)], INTRO, once=True)
    shell = rough.faces2d(rough_view, (-0.07, 0, -0.07))
    svg.add(f'<g class="{veil}" opacity=".68" fill="{c("midnight")}">' + "".join(f'<polygon points="{pts(shell[f])}"/>' for f in ("left", "right", "top")) + "</g>")
    k = fade(svg, [(0, 0, None), (PASSES[0][0], 0, "settle"), (PASSES[0][0] + 1.6, 1, None)], INTRO, once=True)
    svg.add(f'<g class="{k}">')
    ashlar(svg, rough_view, rough, finish="ghost", translate=(-0.07, 0, -0.07))
    svg.add("</g>")
    square(svg, view, (1.22, 1.22), 0.95, 0.07, draw_cls=draw(svg, 0.8, 2.0, INTRO, once=True))

    # the working stone: one shared vertex model, morphed pass by pass -------------------------------
    stages = [_stage_faces(cx, cy, s, r, sc) for r, sc in STAGES]
    final = stages[-1]
    fills = true_fills(svg)
    shade = {"left": c("deepNavy"), "right": c("darkSlate"), "top": c("steel")}
    if animated:
        times, eases, idx = [0.0], [], [0]
        for i, (a, b) in enumerate(PASSES):
            times += [a, b]
            eases += ["linear", "chisel"]
            idx += [i, i + 1]
        frames_for = lambda f: [stages[j][f] for j in idx]  # noqa: E731
        swap_a, swap_b = PASSES[2][0] - .1, TRUE_AT + .35
        rough_k = fade(svg, [(0, 1, None), (swap_a, 1, "drift"), (swap_b, 0, None)], INTRO, once=True)
        true_k = fade(svg, [(0, 0, None), (swap_a, 0, "drift"), (swap_b, 1, None)], INTRO, once=True)
        svg.add(f'<g class="smil {rough_k}" opacity="0">')
        for f in ("left", "right", "top"):
            anim = smil_points(svg, frames_for(f), times, INTRO, eases)
            svg.add(f'<polygon points="{pts(final[f])}" fill="{shade[f]}" stroke="{c("mutedSteel")}" stroke-opacity=".55" stroke-width="1" stroke-linejoin="round">{anim}</polygon>')
            svg.add(f'<polygon points="{pts(final[f])}" fill="url(#{grain_p})" opacity=".55">{anim}</polygon>')
        svg.add("</g>")
        svg.add(f'<g class="smil {true_k}">')
        for f in ("left", "right", "top"):
            anim = smil_points(svg, frames_for(f), times, INTRO, eases)
            svg.add(f'<polygon points="{pts(final[f])}" fill="url(#{fills[f]})" stroke="{c("iceBlue")}" stroke-opacity=".38" stroke-width="1.2" stroke-linejoin="round">{anim}</polygon>')
        svg.add("</g>")
        cut_specs = [((0.05, 0.78, 1.2), (1.1, 0.70, -0.1)), ((1.12, 0.95, 0.4), (1.12, 0.1, 0.45)), ((-0.1, 0.45, 1.12), (0.9, 0.95, 1.12))]
        for i, (a, b) in enumerate(cut_specs):
            p, q = view(a), view(b)
            t0 = PASSES[i][0] - 0.45
            kk = keyframes(svg, [(0, "stroke-dashoffset:1;opacity:1", None), (t0, "stroke-dashoffset:1;opacity:1", "out"),
                                 (t0 + 0.35, "stroke-dashoffset:0;opacity:1", None), (PASSES[i][1], "stroke-dashoffset:0;opacity:1", "drift"),
                                 (PASSES[i][1] + 0.6, "stroke-dashoffset:0;opacity:0", None), (INTRO, "stroke-dashoffset:0;opacity:0", None)], INTRO, once=True)
            svg.add(f'<line class="smil {kk}" x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" pathLength="1" stroke-dasharray="1 1" '
                    f'stroke="{c("digitalViolet")}" stroke-width="{2.6 if mobile else 1.4}" stroke-linecap="round" opacity="0"/>')
        svg.add('<g class="rm">')
        ashlar(svg, view, Block(1, 1, 1, n=3), finish="true", fills=fills, sheen=False, specular=False)
        svg.add("</g>")
    else:
        ashlar(svg, view, Block(1, 1, 1, n=3), finish="true", fills=fills, sheen=False, specular=False)

    # light on the stone: sheen, then the edges catch it one after another ------------------------------
    clip = svg.uid("tf")
    svg.defs.append(f'<clipPath id="{clip}"><polygon points="{pts(final["top"])}"/></clipPath>')
    hot = unit.corner2d((1, 1, 0), view)
    sheen = svg.radial([(0, c("iceBlue"), 0.30), (0.55, c("electricBlue"), 0.06), (1, c("electricBlue"), 0)], hot[0], hot[1], s * 1.1, "userSpaceOnUse")
    k_in = fade(svg, [(0, 0, None), (LIGHT[0] + .6, 0, "settle"), (LIGHT[1] + 1.0, 1, None)], INTRO, once=True)
    k_breathe = fade(svg, [(0, 1, None), (4, 1, "drift"), (6.5, .72, "drift"), (9, 1, None), (IDLE, 1, None)], IDLE, delay=INTRO)
    svg.add(f'<g class="{k_in}"><rect class="{k_breathe}" clip-path="url(#{clip})" x="{fmt(hot[0] - s * 2)}" y="{fmt(hot[1] - s * 2)}" width="{fmt(s * 4)}" height="{fmt(s * 4)}" fill="url(#{sheen})"/></g>')
    order = [((1, 1, 0), (1, 1, 1)), ((0, 1, 0), (1, 1, 0)), ((1, 1, 0), (1, 0, 0)), ((1, 1, 1), (0, 1, 1)),
             ((1, 1, 1), (1, 0, 1)), ((0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 0, 1)), ((1, 0, 1), (0, 0, 1)), ((0, 0, 1), (0, 1, 1))]
    for i, (a, b) in enumerate(order):
        p, q = unit.corner2d(a, view), unit.corner2d(b, view)
        t0 = EDGES + i * 0.16 + (0.25 if i >= 4 else 0)  # top face first, a breath, then the sides
        if i == 0:
            g = svg.linear([(0, c("iceBlue"), 0.95), (1, c("digitalViolet"), 0.25)], p[0], p[1], q[0], q[1], "userSpaceOnUse")
            col, width, rest = f"url(#{g})", 2, 1
        else:
            col, width, rest = c("iceBlue"), 1.3, 0.5
        kk = keyframes(svg, [(0, "stroke-dashoffset:1;opacity:1", None), (t0, "stroke-dashoffset:1;opacity:1", "out"),
                             (t0 + 0.6, "stroke-dashoffset:0;opacity:1", None), (t0 + 1.1, "stroke-dashoffset:0;opacity:1", "drift"),
                             (t0 + 2.6, f"stroke-dashoffset:0;opacity:{rest}", None)], INTRO, once=True)
        svg.add(f'<line class="{kk}" x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" pathLength="1" stroke-dasharray="1 1" stroke="{col}" stroke-width="{width}" opacity="{rest}" stroke-linecap="round"/>')
    if animated:
        a, b = unit.corner2d((1, 1, 0), view), unit.corner2d((1, 1, 1), view)
        glint = keyframes(svg, [(0, "stroke-dashoffset:.16;opacity:0", None), (2.0, "stroke-dashoffset:.16;opacity:0", None),
                                (2.2, "stroke-dashoffset:.16;opacity:1", "drift"), (4.2, "stroke-dashoffset:-1;opacity:1", None),
                                (4.4, "stroke-dashoffset:-1;opacity:0", None), (IDLE, "stroke-dashoffset:-1;opacity:0", None)], IDLE, delay=INTRO)
        svg.add(f'<line class="smil {glint}" x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}" pathLength="1" stroke-dasharray=".16 1.2" stroke="{c("platinum")}" stroke-width="2.6" stroke-linecap="round" opacity="0"/>')

    # compass: one leg on the far corner, the other opens to measure the edge ---------------------------
    ea, eb = unit.corner2d((0, 1, 1), view), unit.corner2d((0, 1, 0), view)
    hinge = ((ea[0] + eb[0]) / 2 - 130, min(ea[1], eb[1]) - 95)
    leg = math.hypot(ea[0] - hinge[0], ea[1] - hinge[1])
    a1 = math.degrees(math.atan2(ea[1] - hinge[1], ea[0] - hinge[0]))
    a2 = math.degrees(math.atan2(eb[1] - hinge[1], eb[0] - hinge[0]))
    k_in = fade(svg, [(0, 0, None), (COMPASS[0], 0, "settle"), (COMPASS[0] + .5, 1, None)], INTRO, once=True)
    swing = keyframes(svg, [(0, f"transform:rotate({fmt(a1 - a2)}deg)", None), (COMPASS[0] + .3, f"transform:rotate({fmt(a1 - a2)}deg)", "settle"),
                            (COMPASS[0] + 1.3, "transform:rotate(0deg)", None)], INTRO, once=True,
                      origin=f"{fmt(hinge[0])}px {fmt(hinge[1])}px", box="view-box")
    arc_k = draw(svg, COMPASS[0] + 1.0, COMPASS[1], INTRO, once=True)
    svg.add(f'<g class="{k_in}">')
    compass(svg, hinge, leg, a1, a2, opacity=.6, leg2_cls=swing, arc_draw_cls=arc_k)
    svg.add("</g>")

    # the light ------------------------------------------------------------------------------------
    lx, ly = ((610, 104) if mobile else (1176, 98))
    k_in = keyframes(svg, [(0, "opacity:0;transform:scale(.4)", None), (LIGHT[0], "opacity:0;transform:scale(.4)", "out"),
                           (LIGHT[1], "opacity:1;transform:scale(1)", None)], INTRO, once=True, origin=f"{lx}px {ly}px", box="view-box")
    svg.add(f'<g class="{k_in}">')
    light(svg, lx, ly)
    if animated:  # one satellite: rests on the orbit's start, circles once at 10–17 s of the idle cycle
        rx, ry, tilt = 38, 38 * 0.36, -18
        d = f"M0 0 A{rx} {fmt(ry)} 0 1 1 {fmt(-2 * rx)} 0 A{rx} {fmt(ry)} 0 1 1 0 0"
        svg.add(f'<g class="smil" transform="rotate({tilt} {lx} {ly})"><circle cx="{fmt(lx + rx)}" cy="{fmt(ly)}" r="2.6" fill="{c("iceBlue")}">'
                f'<animateMotion begin="{fmt(INTRO)}s" dur="{fmt(IDLE)}s" repeatCount="indefinite" path="{d}" keyTimes="0;{10 / IDLE:.4f};{17 / IDLE:.4f};1" '
                f'keyPoints="0;0;1;1" calcMode="spline" keySplines="0 0 1 1;.45 0 .55 1;0 0 1 1"/></circle></g>')
    svg.add("</g>")

    # typography: complete at rest; the motto's points light as each pass lands ----------------------
    if mobile:
        tx, y0 = 48, 650
        monogram(svg, tx, y0 - 26, 0.26, stroke=1.8)
        name_y, name_size = y0 + 84, 82
        svg.text(tx, y0 + 142, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="{y0 + 186}" x2="{W - 48}" y2="{y0 + 186}" stroke="{c("steel")}"/>')
        motto_y, motto_size, nx = y0 + 244, 30, tx - 3
    else:
        tx = 72
        monogram(svg, tx, 104, 0.2, stroke=1.4)
        name_y, name_size = 250, 90
        svg.text(tx, 308, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="362" x2="560" y2="362" stroke="{c("steel")}"/>')
        motto_y, motto_size, nx = 420, 26, tx - 4
    svg.text(nx, name_y, NAME, role="display", weight=600, size=name_size, fill=c("platinum"), ls=-1 if mobile else -1.5)
    pops = tuple(keyframes(svg, [(0, "opacity:0;transform:scale(.2)", None), (DOTS + i * .2, "opacity:0;transform:scale(.2)", "out"),
                                 (DOTS + .5 + i * .2, "opacity:1;transform:scale(1)", None)], INTRO + 1, once=True, box="fill-box", origin="center")
                 for i in range(3))
    three_dots(svg, nx + name_size * 0.5 * len(NAME) + name_size * 0.1, name_y - name_size * 0.02,
               r=name_size * 0.045, gap=name_size * 0.15, classes=pops)
    spans = []
    for text, i in (("Design", None), (". ", 0), ("Build", None), (". ", 1), ("Refine", None), (".", 2)):
        if i is None:
            spans.append(f'<tspan fill="{c("platinum")}">{text}</tspan>')
        else:
            land = PASSES[i][1]
            kk = keyframes(svg, [(0, f"fill:{c('steel')}", None), (land - .1, f"fill:{c('steel')}", "settle"),
                                 (land + .5, f"fill:{c('digitalViolet')}", None)], INTRO, once=True)
            cls = f' class="{kk}"' if kk else ""
            spans.append(f'<tspan{cls} fill="{c("digitalViolet")}">{text}</tspan>')
    svg.text(tx, motto_y, "Design. Build. Refine.", role="mono", weight=500, size=motto_size, ls=2)
    last = svg.body[-1]
    svg.body[-1] = last[: last.index(">") + 1] + "".join(spans) + "</text>"
    return svg
