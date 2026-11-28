"""Professional identity — kinetic focus terms. A vertical roll on a cyclic track: each term rises to the
reading line, holds 4.3 s at full size and steps back as the next arrives (7 × 5 s = 35 s). Positions are
cyclic distances, so the loop has no seam. It starts when the hero intro ends (15 s)."""
from __future__ import annotations

from lib.anim import keyframes
from lib.svgkit import Svg, fmt
from lib.tokens import c

FOCUS = ["Backend Development", "System Architecture", "Conversational AI", "Multitenant SaaS",
         "Infrastructure & Automation", "Developer Tooling", "AI-assisted Development"]
STEP = 5.0
HOLD = 4.3
DELAY = 15.0


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 250) if mobile else (1280, 210)
    svg = Svg(W, H, "Engineering focus", "Focus areas: " + ", ".join(FOCUS) + ".", animated=animated)
    svg.plate()
    if mobile:
        x0, base, size, gap = 70, 160, 40, 58
        svg.text(48, 62, "FOCUS", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=3)
        bar = (48, base - 30, 48, base + 2)
    else:
        x0, base, size, gap = 204, 128, 52, 60
        svg.text(56, 113, "FOCUS", role="mono", weight=500, size=20, fill=c("iceBlue"), ls=3, cls="nc")
        svg.add(f'<line x1="160" y1="36" x2="160" y2="{H - 36}" stroke="{c("steel")}" class="nc"/>')
        bar = (186, base - 32, 186, base - 6)
    n = len(FOCUS)
    dur = n * STEP
    grad = svg.linear([(0, "#FFFFFF", 0), (.24, "#FFFFFF", 1), (.76, "#FFFFFF", 1), (1, "#FFFFFF", 0)], 0, 0, 0, 1)
    mask = svg.uid("fm")
    svg.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="0" y="6" width="{W}" height="{H - 12}">'
                    f'<rect x="0" y="6" width="{W}" height="{H - 12}" fill="url(#{grad})"/></mask>')

    def cyc(d):
        return ((d + 3) % n) - 3

    def pose(d):
        if d == 0:
            return 0.0, 1.0, 1.0
        return d * gap * (1 if abs(d) == 1 else 1.2), 0.54, (0.6 if abs(d) == 1 else 0.0)

    # resting composition = the first frame of the roll (term 1 on the line, neighbours quiet)
    svg.add(f'<g mask="url(#{mask})"' + (' class="rm"' if animated else "") + ">")
    for i, term in enumerate(FOCUS):
        y, sc, op = pose(cyc(i))
        if op == 0:
            continue
        svg.add(f'<g transform="translate({fmt(x0)} {fmt(base + y)}) scale({sc}) translate({fmt(-x0)} {fmt(-base)})" opacity="{op}">')
        svg.text(x0, base, term, role="display", weight=500, size=size, fill=c("platinum"), ls=-0.5)
        svg.add("</g>")
    svg.add("</g>")

    if animated:
        svg.add(f'<g class="smil" mask="url(#{mask})">')
        for i, term in enumerate(FOCUS):
            stops = []
            for k in range(n + 1):
                y, sc, op = pose(cyc(i - k))
                decl = f"transform:translate(0px,{fmt(y)}px) scale({sc});opacity:{op}"
                stops.append((k * STEP, decl, "settle" if k < n else None))
                if k < n:
                    nxt = pose(cyc(i - k - 1))
                    if abs(cyc(i - k)) == 3 and abs(cyc(i - k - 1)) == 3:  # wrap-around while invisible
                        stops.append((k * STEP + HOLD, decl, None))
                        stops.append((k * STEP + HOLD + .01, f"transform:translate(0px,{fmt(nxt[0])}px) scale({nxt[1]});opacity:0", None))
                    else:
                        stops.append((k * STEP + HOLD, decl, "settle"))
            kk = keyframes(svg, stops, dur, delay=DELAY, origin=f"{x0}px {base}px", box="view-box")
            svg.add(f'<g class="{kk}">')
            svg.text(x0, base, term, role="display", weight=500, size=size, fill=c("platinum"), ls=-0.5)
            svg.add("</g>")
        svg.add("</g>")
    # the reading mark breathes with each change instead of blinking
    k = keyframes(svg, [(0, "transform:scaleY(1)", None), (HOLD, "transform:scaleY(1)", "drift"), (HOLD + .35, "transform:scaleY(.35)", "settle"),
                        (STEP, "transform:scaleY(1)", None)], STEP, delay=DELAY, origin=f"{bar[2]}px {bar[3]}px", box="view-box")
    svg.add(f'<line class="{k}" x1="{bar[0]}" y1="{bar[1]}" x2="{bar[2]}" y2="{bar[3]}" stroke="{c("iceBlue")}" stroke-width="{4 if mobile else 3}"/>')
    return svg
