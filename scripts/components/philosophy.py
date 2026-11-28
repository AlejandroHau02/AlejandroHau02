"""Philosophy — Knowledge into action. A point of light climbs the stone steps; each tread catches the light
as it passes, each group (Design, Build, Refine) is named when it is complete, and the point continues to the
light. Long hold, then the steps fall back into dusk and the climb begins again (35 s)."""
from __future__ import annotations

from lib.anim import SPLINE, fade, keyframes, polyline_length
from lib.geometry import Block, View
from lib.motifs import ashlar, light, pavement, true_fills
from lib.svgkit import Svg, fmt
from lib.tokens import c

DUR = 35.0       # design timeline; played at LOOP seconds
LOOP = 10.0
RISE, RUN, WIDTH, LANDING = 0.26, 1.0, 2.4, 2.4


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 860) if mobile else (1280, 660)
    svg = Svg(W, H, "Knowledge into action.", "Stone steps rise from Design through Build to Refine toward a point of light.", animated=animated)
    svg.timescale = LOOP / DUR
    svg.plate()
    if mobile:
        svg.text(44, 796, "Knowledge into action.", role="display", weight=600, size=50, fill=c("platinum"), ls=-1)
        s, view, (lx, ly), label_size = 19, View(200, 640, 19), (600, 130), 26
    else:
        svg.text(52, 612, "Knowledge into action.", role="display", weight=600, size=64, fill=c("platinum"), ls=-1)
        s, view, (lx, ly), label_size = 29, View(300, 512, 29), (1130, 140), 22
    pavement(svg, view, span=5, tile=1.4, center=(1, -6), fade_r=0.55, opacity=0.3)

    steps, z, lift, groups = [], 0.0, 0.0, []
    for n in (3, 5, 7):
        first = len(steps)
        for _ in range(n):
            lift += RISE
            steps.append((z, lift, RUN, False))
            z -= RUN
        groups.append((first, len(steps) - 1))
        steps.append((z, lift, LANDING, True))
        z -= LANDING
    steps.pop()  # no landing after the last group: the top step leads to the light
    fills = true_fills(svg)
    for zz, hh, dd, _ in reversed(steps):
        ashlar(svg, view, Block(WIDTH, hh, dd, n=0), finish="true", translate=(0, 0, zz - dd + RUN), edge_opacity=.55,
               fills=fills, sheen=False, specular=False)

    # the climber's route: up each riser, along each tread (x = mid-width), then a curve to the light
    xm = WIDTH / 2
    route, arrive = [view((xm, 0, steps[0][0] + RUN + 0.9)), view((xm, 0, steps[0][0] + RUN))], []
    prev_h = 0.0
    for zz, hh, dd, landing in steps:
        front = zz + RUN
        back = front - dd
        if hh > prev_h + 1e-6:
            route.append(view((xm, hh, front)))
        arrive.append(len(route) - 1)
        route.append(view((xm, hh, back)))
        prev_h = hh
    top = route[-1]
    for i in range(1, 13):  # quadratic curve to the light, sampled so the length is exact
        t = i / 12
        cxp, cyp = top[0] + 60, ly + 10
        x = (1 - t) ** 2 * top[0] + 2 * (1 - t) * t * cxp + t * t * (lx - 4)
        y = (1 - t) ** 2 * top[1] + 2 * (1 - t) * t * cyp + t * t * ly
        route.append((x, y))
    acc = polyline_length(route)
    total = acc[-1]

    # timing: each flight gathers pace (0.70 s -> 0.55 s per step); a held breath on every landing
    t, times = 1.2, []
    sched = [(0.0, 0.0, None), (t, 0.0, "linear")]
    step_i, flights = 0, (3, 5, 7)
    for fi, n in enumerate(flights):
        for j in range(n):
            zz, hh, dd, _ = steps[step_i]
            d = 0.70 - 0.15 * (j / max(1, n - 1))
            t += d * 0.45                       # riser: up, settling at the nosing
            sched.append((t, acc[arrive[step_i]] / total, "settle"))
            times.append(t)
            t += d * 0.55                       # tread: walk forward
            sched.append((t, acc[arrive[step_i] + 1] / total, "drift"))
            step_i += 1
        if fi < len(flights) - 1:               # landing: walk across, then pause before the next flight
            times.append(t + 0.35)
            t += 0.7
            sched.append((t, acc[arrive[step_i] + 1] / total, "drift"))
            step_i += 1
            t += 0.9
            sched.append((t, acc[arrive[step_i - 1] + 1] / total, "linear"))
    t_light = t + 1.8
    sched.append((t_light, 1.0, "drift"))

    # tread highlights, lit as the climber passes; dusk at the end of the cycle
    for i, (zz, hh, dd, landing) in enumerate(steps):
        p, q = view((0, hh, zz + RUN)), view((WIDTH, hh, zz + RUN))
        k = fade(svg, [(0, 0, None), (times[i], 0, "out"), (times[i] + .4, 1, None), (30.5 + i * .05, 1, "drift"),
                       (33.0 + i * .05, 0, None), (DUR, 0, None)], DUR)
        svg.add(f'<line class="{k}" x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" stroke="{c("iceBlue")}" stroke-width="1.8" stroke-linecap="round"/>')

    # group names, revealed when the group is complete
    for gi, (a, b) in enumerate(groups):
        za, _, _, _ = steps[a]
        zb, hb, _, _ = steps[b]
        p = view((-0.3, hb + 0.9, (za + zb) / 2))
        done = times[b] + 0.4
        col = c("iceBlue") if gi == 2 else c("silver")
        k = keyframes(svg, [(0, f"opacity:.25;fill:{c('mutedSteel')}", None), (done, f"opacity:.25;fill:{c('mutedSteel')}", "settle"),
                            (done + .8, f"opacity:1;fill:{col}", None), (31.0, f"opacity:1;fill:{col}", "drift"),
                            (33.5, f"opacity:.25;fill:{c('mutedSteel')}", None), (DUR, f"opacity:.25;fill:{c('mutedSteel')}", None)], DUR)
        svg.text(p[0], p[1], ("DESIGN", "BUILD", "REFINE")[gi], role="mono", weight=500, size=label_size, fill=col, anchor="end", ls=3, cls=k or None)

    # trajectory to the light (revealed behind the climber), then the light answers
    d = "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in route[-13:])
    k = keyframes(svg, [(0, "opacity:0", None), (times[-1] + .3, "opacity:0", "out"), (t_light, "opacity:.6", None),
                        (31.0, "opacity:.6", "drift"), (33.5, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
    svg.add(f'<path class="{k}" d="{d}" fill="none" stroke="{c("iceBlue")}" stroke-opacity="1" opacity=".6" stroke-dasharray="2 7" stroke-linecap="round"/>')
    k = keyframes(svg, [(0, "transform:scale(.72);opacity:.55", None), (t_light - .3, "transform:scale(.72);opacity:.55", "out"),
                        (t_light + 1.2, "transform:scale(1);opacity:1", None), (31.0, "transform:scale(1);opacity:1", "drift"),
                        (34.0, "transform:scale(.72);opacity:.55", None), (DUR, "transform:scale(.72);opacity:.55", None)], DUR,
                  origin=f"{lx}px {ly}px", box="view-box")
    svg.add(f'<g class="{k}">')
    light(svg, lx, ly, orbits=(40, 66, 96) if mobile else (48, 80, 116))
    svg.add("</g>")

    if animated:
        kt = [tt / DUR for tt, _, _ in sched] + [1.0]
        kp = [p for _, p, _ in sched] + [1.0]
        splines = [SPLINE[e] for _, _, e in sched[1:]] + [SPLINE["linear"]]
        dpath = "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in route)
        vis = "0;0;1;1;0;0"
        vk = f"0;{1.1 / DUR:.4f};{1.4 / DUR:.4f};{(t_light - .2) / DUR:.4f};{(t_light + .3) / DUR:.4f};1"
        svg.add(f'<g class="smil" opacity="0"><circle r="13" fill="{c("iceBlue")}" opacity=".18"/><circle r="7" fill="{c("iceBlue")}" opacity=".28"/><circle r="4.2" fill="{c("platinum")}"/>'
                f'<animateMotion dur="{fmt(LOOP)}s" repeatCount="indefinite" path="{dpath}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" '
                f'keyPoints="{";".join(f"{k:.4f}" for k in kp)}" calcMode="spline" keySplines="{";".join(splines)}"/>'
                f'<animate attributeName="opacity" dur="{fmt(LOOP)}s" repeatCount="indefinite" values="{vis}" keyTimes="{vk}"/></g>')
    return svg
