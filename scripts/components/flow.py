"""How I Build — a request travels the synchronous path (pausing inside each node while it is processed),
work branches to the async path: queue → AI orchestrator → retrieval → external model → result written back.
Nodes light while they work; observability ticks record each hop. 12.6 s of activity, 8.4 s of rest (21 s)."""
from __future__ import annotations

from lib.anim import fade, keyframes, polyline_length, travel
from lib.plate import heading
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 21.0       # design timeline; played at LOOP seconds
LOOP = 8.0
NODES = {
    "client": ("Client", "web · mobile", c("electricBlue")),
    "gateway": ("Gateway", "routing · limits", c("electricBlue")),
    "tenancy": ("Tenancy & Auth", "isolation · RBAC", c("electricBlue")),
    "services": ("Services", "domain APIs", c("electricBlue")),
    "postgres": ("PostgreSQL", "tenant-scoped", c("iceBlue")),
    "queue": ("Queue · Workers", "async jobs", c("deepViolet")),
    "ai": ("AI Orchestrator", "retrieval · tools", c("digitalViolet")),
    "vector": ("Vector Index", "embeddings", c("digitalViolet")),
    "models": ("Model APIs", "external LLMs", c("mutedSteel")),
}
# when each node is "working" (start, end) — drives the accent bar and the observability tick
WORK = {
    "client": [(0.4, 0.9)], "gateway": [(1.3, 1.8)], "tenancy": [(2.2, 2.7)], "services": [(3.1, 3.7)],
    "postgres": [(4.1, 4.6), (12.2, 12.9)], "queue": [(4.4, 4.9), (10.9, 11.3)], "ai": [(5.4, 6.1), (7.2, 7.6), (9.9, 10.5)],
    "vector": [(6.6, 7.0)], "models": [(8.3, 9.3)],
}
PACE = 0.9  # activity compressed to ~11.6 s so that > 40 % of the 21 s cycle is still
WORK = {k: [(a * PACE, b * PACE) for a, b in v] for k, v in WORK.items()}


def node(svg, key, x, y, w, h, *, title, sub, dashed=False):
    label, subl, accent = NODES[key]
    dash = ' stroke-dasharray="5 5"' if dashed else ""
    svg.add(f'<rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2)}" width="{w}" height="{h}" rx="8" fill="{c("deepNavy")}" stroke="{c("edge")}"{dash}/>')
    svg.add(f'<rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2 + 10)}" width="3" height="{h - 20}" fill="{accent}"/>')
    # working glow: the accent widens and the node edge brightens while it processes
    stops = [(0, "opacity:0", None)]
    for a, b in WORK[key]:
        stops += [(a - .05, "opacity:0", "out"), (a + .2, "opacity:1", None), (b, "opacity:1", "drift"), (b + .5, "opacity:0", None)]
    stops.append((DUR, "opacity:0", None))
    k = keyframes(svg, stops, DUR)
    if svg.animated:
        svg.add(f'<g class="smil {k}" opacity="0"><rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2)}" width="{w}" height="{h}" rx="8" fill="none" stroke="{accent}" stroke-width="1.6"/>'
                f'<rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2 + 10)}" width="6" height="{h - 20}" fill="{accent}"/></g>')
    svg.text(x - w / 2 + 20, y - 4, label, role="body", weight=500, size=title, fill=c("platinum"))
    svg.text(x - w / 2 + 20, y + sub + 4, subl, role="mono", weight=400, size=sub, fill=c("mutedSteel"))


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 1500) if mobile else (1280, 610)
    svg = Svg(W, H, "Reference system flow",
              "Request path: client, gateway, tenancy and auth, services, PostgreSQL. Async and AI path: services hand jobs to a queue and workers, "
              "which call an AI orchestrator that uses a vector index and external model APIs; the result is written back to PostgreSQL. "
              "Observability spans both paths.", animated=animated)
    svg.timescale = LOOP / DUR
    svg.plate()
    if animated:
        svg.css.append("@keyframes run{to{stroke-dashoffset:-21.1}}.run{animation:run .8s linear infinite}")
    mid = svg.uid("ar")
    svg.defs.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                    f'<path d="M0 1 L9 5 L0 9" fill="none" stroke="{c("mutedSteel")}" stroke-width="1.6"/></marker>')

    def link(points, dashed=False):
        dash = ' stroke-dasharray="4 6"' if dashed else ""
        svg.add(f'<polyline points="{pts(points)}" fill="none" stroke="{c("steel")}" stroke-width="2" stroke-linejoin="round" marker-end="url(#{mid})"{dash}/>')
        if animated:  # a steady trickle: the system is always running
            svg.add(f'<polyline class="smil run" points="{pts(points)}" fill="none" stroke="{c("digitalViolet") if dashed else c("iceBlue")}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray=".1 21" opacity=".75"/>')

    if mobile:
        heading(svg, 48, 88, "How I build", 46, DUR)
        w, h, title, sub = 292, 92, 28, 24
        L, R = 196, 524
        P = {"client": (L, 270), "gateway": (L, 430), "tenancy": (L, 590), "services": (L, 750), "postgres": (L, 910),
             "queue": (R, 750), "ai": (R, 910), "vector": (R, 1070), "models": (R, 1230)}
        svg.text(L - w / 2, 196, "REQUEST PATH", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=2)
        svg.text(R - w / 2, 676, "ASYNC · AI PATH", role="mono", weight=500, size=24, fill=c("digitalViolet"), ls=2)
        req = [P["client"], P["gateway"], P["tenancy"], P["services"], P["postgres"]]
        for a, b in zip(req, req[1:]):
            link([(a[0], a[1] + h / 2), (b[0], b[1] - h / 2 - 4)])
        link([(L + w / 2, 750), (R - w / 2 - 4, 750)])
        for a, b in (("queue", "ai"), ("ai", "vector")):
            link([(R, P[a][1] + h / 2), (R, P[b][1] - h / 2 - 4)])
        link([(R, P["vector"][1] + h / 2), (R, P["models"][1] - h / 2 - 4)], dashed=True)
        paths = {
            "R": ([P["client"], P["postgres"]], [(0.4, 0.0), (4.1, 1.0)]),
            "A1": ([P["services"], P["queue"], P["ai"]], [(3.6, 0), (4.4, 1), (4.9, 1), (5.4, 2)]),
            "A2": ([P["ai"], P["vector"], P["ai"]], [(6.1, 0), (6.6, 1), (7.0, 1), (7.4, 2)]),
            "A3": ([P["ai"], P["models"], P["ai"]], [(7.6, 0), (8.3, 1), (9.3, 1), (9.9, 2)]),
            "A4": ([P["ai"], P["queue"], P["services"], P["postgres"]], [(10.5, 0), (10.9, 1), (11.3, 1), (11.7, 2), (12.2, 3)]),
        }
        obs_y = 1370
    else:
        heading(svg, 56, 80, "How I build", 42, DUR)
        w, h, title, sub = 222, 84, 22, 19
        top, bot = 210, 390
        P = {"client": (150, top), "gateway": (390, top), "tenancy": (630, top), "services": (870, top), "postgres": (1110, top),
             "models": (150, bot), "vector": (390, bot), "ai": (630, bot), "queue": (870, bot)}
        for y0, lab, col in ((top, "REQUEST PATH", c("iceBlue")), (bot, "ASYNC · AI PATH", c("digitalViolet"))):
            svg.add(f'<rect x="28" y="{y0 - 62}" width="{W - 56}" height="124" fill="{c("deepNavy")}" opacity=".55"/>')
            svg.text(40, y0 - 72, lab, role="mono", weight=500, size=18, fill=col, ls=2)
        xs = [150, 390, 630, 870, 1110]
        for k in range(4):
            link([(xs[k] + w / 2, top), (xs[k + 1] - w / 2 - 4, top)])
        link([(870, top + h / 2), (870, bot - h / 2 - 4)])
        link([(870 - w / 2, bot), (630 + w / 2 + 4, bot)])
        link([(630 - w / 2, bot), (390 + w / 2 + 4, bot)])
        link([(630, bot + h / 2), (630, bot + 70), (150, bot + 70), (150, bot + h / 2 + 4)], dashed=True)
        link([(870 + w / 2, bot), (1110, bot), (1110, top + h / 2 + 4)])
        paths = {
            "R": ([P["client"], P["postgres"]], [(0.4, 0.0), (4.1, 1.0)]),
            "A1": ([P["services"], P["queue"], P["ai"]], [(3.6, 0), (4.4, 1), (4.9, 1), (5.4, 2)]),
            "A2": ([P["ai"], P["vector"], P["ai"]], [(6.1, 0), (6.6, 1), (7.0, 1), (7.4, 2)]),
            "A3": ([P["ai"], (630, bot + 70), (150, bot + 70), P["models"], (150, bot + 70), (630, bot + 70), P["ai"]],
                   [(7.6, 0), (8.3, 3), (9.3, 3), (9.9, 6)]),
            "A4": ([P["ai"], P["queue"], (1110, bot), P["postgres"]], [(10.5, 0), (10.9, 1), (11.3, 1), (12.2, 3)]),
        }
        obs_y = 540

    # pulses travel *under* the nodes, so they disappear inside a node while it works
    colors = {"R": c("iceBlue"), "A1": c("deepViolet"), "A2": c("digitalViolet"), "A3": c("digitalViolet"), "A4": c("iceBlue")}
    for key, (points, sched) in paths.items():
        if key == "R":
            # request: dwell inside each node — express the schedule as path fractions
            xs_or_ys = [P[n] for n in ("client", "gateway", "tenancy", "services", "postgres")]
            total = abs(xs_or_ys[-1][0] - xs_or_ys[0][0]) + abs(xs_or_ys[-1][1] - xs_or_ys[0][1])
            fr = [(abs(p[0] - xs_or_ys[0][0]) + abs(p[1] - xs_or_ys[0][1])) / total for p in xs_or_ys]
            sched = [(0.4, fr[0]), (0.9, fr[0]), (1.3, fr[1]), (1.8, fr[1]), (2.2, fr[2]), (2.7, fr[2]), (3.1, fr[3]), (3.7, fr[3]), (4.1, fr[4])]
        sched = [(t * PACE, w) for t, w in sched]
        # the connector carries the signal: it energises exactly as fast as the pulse travels
        if animated:
            acc = polyline_length(points)
            total = acc[-1] or 1
            stops = [(0, "stroke-dashoffset:1;opacity:0", None), (sched[0][0] - .02, "stroke-dashoffset:1;opacity:0", None)]
            for t, where in sched:
                frac = acc[where] / total if isinstance(where, int) else where
                stops.append((t, f"stroke-dashoffset:{1 - frac:.4f};opacity:.85", "linear"))
            last = sched[-1][0]
            stops += [(last + .5, "stroke-dashoffset:0;opacity:.85", "drift"), (last + 1.6, "stroke-dashoffset:0;opacity:0", None),
                      (DUR, "stroke-dashoffset:0;opacity:0", None)]
            kk = keyframes(svg, stops, DUR)
            svg.add(f'<polyline class="smil {kk}" points="{pts(points)}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="{colors[key]}" stroke-width="2.4" stroke-linejoin="round" opacity="0"/>')
        travel(svg, points, sched, DUR, r=5, color=colors[key])

    # observability rail with a tick under each node per hop
    svg.add(f'<line x1="{48 if mobile else 56}" y1="{obs_y}" x2="{W - (48 if mobile else 56)}" y2="{obs_y}" stroke="{c("edge")}" stroke-width="2"/>')
    for key, (x, y) in P.items():
        tx = x
        svg.add(f'<line x1="{tx}" y1="{y + h / 2}" x2="{tx}" y2="{obs_y}" stroke="{c("steel")}" stroke-dasharray="2 6" opacity=".55"/>')
        stops = [(0, "opacity:0", None)]
        for a, b in WORK[key]:
            stops += [(a, "opacity:0", "out"), (a + .15, "opacity:1", None), (b + .6, "opacity:0", None)]
        stops.append((DUR, "opacity:0", None))
        k = keyframes(svg, stops, DUR)
        if animated:
            off = (key in ("queue", "ai", "vector", "models")) * 8 if mobile else 0
            svg.add(f'<circle class="smil {k}" cx="{tx + off}" cy="{obs_y}" r="4.5" fill="{c("iceBlue")}" opacity="0"/>')
    for key, (x, y) in P.items():
        node(svg, key, x, y, w, h, title=title, sub=sub, dashed=key == "models")
    if mobile:
        svg.text(48, obs_y + 46, "Observability", role="body", weight=500, size=28, fill=c("platinum"))
        svg.text(48, obs_y + 84, "traces · metrics · logs", role="mono", weight=400, size=24, fill=c("mutedSteel"))
    else:
        svg.text(56, obs_y + 40, "Observability", role="body", weight=500, size=22, fill=c("platinum"))
        svg.text(W - 56, obs_y + 40, "traces · metrics · logs", role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="end")
    # resting frame for static / reduced motion: three pulses mid-path
    rest = [((P["gateway"][0] + P["tenancy"][0]) / 2 if not mobile else P["gateway"][0],
             P["gateway"][1] if not mobile else (P["gateway"][1] + P["tenancy"][1]) / 2, c("iceBlue")),
            ((P["queue"][0] + P["ai"][0]) / 2 if not mobile else P["ai"][0], P["ai"][1] if not mobile else (P["queue"][1] + P["ai"][1]) / 2, c("digitalViolet")),
            ((P["ai"][0] + P["vector"][0]) / 2 if not mobile else P["ai"][0], P["ai"][1] if not mobile else (P["ai"][1] + P["vector"][1]) / 2, c("digitalViolet"))]
    grp = ' class="rm"' if animated else ""
    svg.add(f"<g{grp}>" + "".join(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="11" fill="{col}" opacity=".18"/><circle cx="{fmt(x)}" cy="{fmt(y)}" r="5" fill="{col}"/>' for x, y, col in rest) + "</g>")
    return svg
