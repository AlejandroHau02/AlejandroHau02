"""Phase 2 sketches: three hero compositions + every README component (static frames).

Run:  python -I scripts/sketch_phase2.py  [data/snapshot.json]
Writes design/phase-2/*.svg. Sketch data comes from the public contribution calendar snapshot.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from lib.geometry import Block, View  # noqa: E402
from lib.motifs import ashlar, chips, compass, dim, light, monogram, pavement, ruler, shadow, square, three_dots  # noqa: E402
from lib.svgkit import Svg, fmt, pts  # noqa: E402
from lib.tokens import CONTRIB_SCALE, c  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "design" / "phase-2"
NAME = "Alejandro Hau"
ROLE = "Software Engineering & AI Systems"
MOTTO = [("Design", c("platinum")), (". ", c("digitalViolet")), ("Build", c("platinum")), (". ", c("digitalViolet")),
         ("Refine", c("platinum")), (".", c("digitalViolet"))]
FOCUS = ["Backend Development", "System Architecture", "Conversational AI", "Multitenant SaaS",
         "Infrastructure & Automation", "Developer Tooling", "AI-assisted Development"]
sizes: dict[str, int] = {}


def save(svg: Svg, name: str) -> None:
    sizes[name] = svg.save(OUT / f"{name}.svg")


def eyebrow(svg, x, y, label, *, size=20, cls=None):
    three_dots(svg, x + 6, y - 6, r=2.6, gap=9)
    svg.text(x + 24, y, label, role="mono", weight=500, size=size, fill=c("iceBlue"), ls=3, cls=cls)


# ----------------------------------------------------------------------------------------------
# HERO A — "Ashlar & Light": asymmetric split, identity and symbol in balance (1280 x 560)
# ----------------------------------------------------------------------------------------------
def hero_a(mobile=False):
    W, H = (720, 980) if mobile else (1280, 560)
    svg = Svg(W, H, f"{NAME} — {ROLE}", "A polished cube stands on a faint mosaic floor beside the outline of the rough stone it was cut from; a compass opens from a point of light.")
    svg.plate()
    if not mobile:
        ruler(svg, 72, W - 72, 40)
    cx, cy, s = ((360, 330, 150) if mobile else (968, 318, 150))
    view = View(cx, cy, s)
    pavement(svg, View(cx, cy, s), span=6, tile=0.5, center=(0.5, 0.5), fade_r=0.42, opacity=0.6)
    shadow(svg, view, toward=(-0.1, 0.85), opacity=0.5)
    for corner in ((0, 0, 1), (1, 0, 1), (1, 0, 0)):
        p = Block(1, 1, 1).corner2d(corner, view)
        svg.add(f'<line x1="{fmt(p[0])}" y1="{fmt(p[1] + 40)}" x2="{fmt(p[0])}" y2="{fmt(p[1] - s - 70)}" stroke="{c("steel")}" stroke-dasharray="1 6" class="nc"/>')
    ashlar(svg, View(cx, cy + 6, s * 1.16), Block(1, 1, 1, n=3).roughen(1.0), finish="ghost", translate=(-0.07, 0, -0.07))
    square(svg, view, (1.22, 1.22), 0.95, 0.07)
    ashlar(svg, view, Block(1, 1, 1, n=3), finish="true")
    lx, ly = ((600, 96) if mobile else (1168, 96))
    tip = Block(1, 1, 1).corner2d((1, 1, 0), view)
    leg = math.hypot(tip[0] - lx, tip[1] - ly)
    a1 = math.degrees(math.atan2(tip[1] - ly, tip[0] - lx))
    compass(svg, (lx, ly), leg, a1, a1 - 34, opacity=0.55)
    light(svg, lx, ly)
    if mobile:
        tx, y0 = 48, 640
        eyebrow(svg, tx, y0, "MIDNIGHT ENGINEERING", size=24)
        svg.text(tx - 4, y0 + 96, NAME, role="display", weight=600, size=84, fill=c("platinum"), ls=-1)
        svg.text(tx, y0 + 152, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="{y0 + 196}" x2="{W - 48}" y2="{y0 + 196}" stroke="{c("steel")}"/>')
        svg.spans(tx, y0 + 250, MOTTO, role="mono", weight=500, size=28, ls=2)
    else:
        tx = 72
        eyebrow(svg, tx, 150, "MIDNIGHT ENGINEERING")
        svg.text(tx - 4, 262, NAME, role="display", weight=600, size=92, fill=c("platinum"), ls=-1.5)
        svg.text(tx, 318, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="{372}" x2="{560}" y2="{372}" stroke="{c("steel")}"/>')
        three_dots(svg, 580, 378, r=3, gap=10)
        svg.spans(tx, 430, MOTTO, role="mono", weight=500, size=24, ls=2)
    save(svg, "hero-a-mobile" if mobile else "hero-a")


# ----------------------------------------------------------------------------------------------
# HERO B — "Drawing Sheet": narrative evolution on a technical sheet (1280 x 460)
# ----------------------------------------------------------------------------------------------
def sheet_frame(svg, W, H, cols, rows):
    m = 26
    svg.add(f'<rect x="{m}" y="{m}" width="{W - 2 * m}" height="{H - 2 * m}" fill="none" stroke="{c("steel")}" stroke-width="1"/>')
    for k in range(1, cols):
        x = m + k * (W - 2 * m) / cols
        svg.add(f'<line x1="{fmt(x)}" y1="{m}" x2="{fmt(x)}" y2="{m + 10}" stroke="{c("steel")}"/><line x1="{fmt(x)}" y1="{H - m}" x2="{fmt(x)}" y2="{H - m - 10}" stroke="{c("steel")}"/>')
    for k in range(cols):
        x = m + (k + 0.5) * (W - 2 * m) / cols
        svg.text(x, m - 7, str(k + 1), role="mono", weight=400, size=14, fill=c("mutedSteel"), anchor="middle", cls="nc")
    for k in range(rows):
        y = m + (k + 0.5) * (H - 2 * m) / rows
        svg.text(m - 13, y + 5, "ABCD"[k], role="mono", weight=400, size=14, fill=c("mutedSteel"), anchor="middle", cls="nc")


def stepped_stones(svg, origin, s, grain, labels=True, label_size=20):
    """Three stones on slabs of height 3:5:7 — rough, hewn, true — rising toward the light."""
    tops = []
    x0, y0 = origin
    for k, (rough, slab, label) in enumerate([(1.0, .3, "I · ROUGH"), (.28, .5, "II · HEWN"), (0.0, .7, "III · TRUE")]):
        view = View(x0 + k * s * 2.7, y0 - k * s * 0.55, s)
        ashlar(svg, view, Block(1.5, slab, 1.5, n=1), finish="wire", translate=(-0.25, -slab, -0.25), edge_opacity=.35)
        stone = Block(1, 1, 1, n=3).roughen(rough, seed=357 + k) if rough else Block(1, 1, 1, n=3)
        ashlar(svg, view, stone, finish="rough" if rough else "true", grain_id=grain)
        top = stone.corner2d((0, 1, 0), view)
        tops.append(top)
        if labels:
            base = Block(1.5, slab, 1.5).corner2d((1, 0, 1), view, (-0.25, -slab, -0.25))
            svg.text(base[0], base[1] + 40, label, role="mono", weight=500, size=label_size, fill=c("silver"), anchor="middle", ls=2)
            p = Block(1.5, slab, 1.5).corner2d((1, 0, 0), view, (-0.25, -slab, -0.25))
            q = Block(1.5, slab, 1.5).corner2d((1, 1, 0), view, (-0.25, -slab, -0.25))
            dim(svg, p, q, str(int(slab * 10)), off=-22, size=18, cls="nc")
    return tops


def hero_b(mobile=False):
    W, H = (720, 1000) if mobile else (1280, 460)
    svg = Svg(W, H, f"{NAME} — {ROLE}", "A technical drawing sheet: three stones on steps of height 3, 5 and 7 progress from rough to true, rising toward a point of light.")
    svg.plate()
    sheet_frame(svg, W, H, 4 if mobile else 8, 4 if mobile else 3)
    grain = svg.grain(0.55)
    lx, ly = ((590, 140) if mobile else (1150, 108))
    if mobile:
        tops = stepped_stones(svg, (150, 560), 74, grain, label_size=22)
    else:
        tops = stepped_stones(svg, (160, 276), 70, grain)
    path = [tops[0], tops[1], tops[2], (lx, ly)]
    svg.add(f'<polyline points="{pts(path)}" fill="none" stroke="{c("iceBlue")}" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="2 8" stroke-linecap="round"/>')
    light(svg, lx, ly, orbits=(34, 56))
    # title block
    if mobile:
        bx, by, bw, bh = 40, 760, 640, 200
    else:
        bx, by, bw, bh = 742, 250, 512, 184
    svg.add(f'<g fill="none" stroke="{c("edge")}" stroke-width="1"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{c("deepNavy")}"/>'
            f'<line x1="{bx}" y1="{by + bh * .5}" x2="{bx + bw}" y2="{by + bh * .5}"/><line x1="{bx}" y1="{by + bh * .76}" x2="{bx + bw}" y2="{by + bh * .76}"/></g>')
    svg.text(bx + 18, by + bh * .5 - 22, NAME, role="display", weight=600, size=48 if mobile else 44, fill=c("platinum"), ls=-0.5)
    svg.text(bx + 18, by + bh * .5 + 30, ROLE.upper(), role="mono", weight=500, size=22 if mobile else 20, fill=c("silver"), ls=0.5)
    svg.spans(bx + 18, by + bh - 14, MOTTO, role="mono", weight=500, size=22 if mobile else 20, ls=1)
    svg.text(bx + bw - 16, by + 34, "SHEET 01 · 3:5:7", role="mono", weight=400, size=22 if mobile else 20, fill=c("mutedSteel"), anchor="end")
    if not mobile:
        svg.text(60, 96, "MIDNIGHT ENGINEERING", role="mono", weight=500, size=20, fill=c("iceBlue"), ls=3)
    else:
        svg.text(60, 110, "MIDNIGHT ENGINEERING", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=3)
    save(svg, "hero-b-mobile" if mobile else "hero-b")


# ----------------------------------------------------------------------------------------------
# HERO C — "Axis of Light": typographic monument over a line drawing (1280 x 600)
# ----------------------------------------------------------------------------------------------
def hero_c(mobile=False):
    W, H = (720, 1080) if mobile else (1280, 600)
    svg = Svg(W, H, f"{NAME} — {ROLE}", "The name set large over a line drawing of a stone; a vertical axis rises from the stone to a point of light.")
    svg.plate()
    cx, cy, s = ((470, 790, 170) if mobile else (940, 372, 186))
    view = View(cx, cy, s)
    pavement(svg, view, span=6, tile=0.5, fade_r=0.45, opacity=0.5)
    ashlar(svg, View(cx, cy + 8, s * 1.14), Block(1, 1, 1, n=3).roughen(1.0, seed=7), finish="ghost", translate=(-0.06, 0, -0.06))
    ashlar(svg, view, Block(1, 1, 1, n=3), finish="wire", edge_opacity=.75)
    top = Block(1, 1, 1).corner2d((0, 1, 0), view)
    ly = (150 if mobile else 64)
    svg.add(f'<line x1="{fmt(top[0])}" y1="{fmt(ly + 20)}" x2="{fmt(top[0])}" y2="{fmt(top[1])}" stroke="{c("iceBlue")}" stroke-opacity=".55" stroke-dasharray="2 7" stroke-linecap="round"/>')
    light(svg, top[0], ly, orbits=(44, 74))
    a = Block(1, 1, 1).corner2d((0, 1, 1), view)
    b = Block(1, 1, 1).corner2d((1, 1, 0), view)
    compass(svg, (top[0], ly), math.hypot(a[0] - top[0], a[1] - ly), math.degrees(math.atan2(a[1] - ly, a[0] - top[0])),
            math.degrees(math.atan2(b[1] - ly, b[0] - top[0])), opacity=.4)
    if mobile:
        svg.text(44, 360, "Alejandro", role="display", weight=600, size=124, fill=c("platinum"), ls=-3)
        svg.text(44, 490, "Hau", role="display", weight=600, size=124, fill=c("platinum"), ls=-3)
        three_dots(svg, 290, 488, r=6, gap=20)
        svg.text(48, 560, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.spans(48, 616, MOTTO, role="mono", weight=500, size=28, ls=2)
        svg.text(48, 220, "MIDNIGHT ENGINEERING", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=3)
    else:
        svg.text(60, 112, "MIDNIGHT ENGINEERING", role="mono", weight=500, size=20, fill=c("iceBlue"), ls=3)
        svg.text(52, 282, "Alejandro", role="display", weight=600, size=150, fill=c("platinum"), ls=-4)
        svg.text(52, 430, "Hau", role="display", weight=600, size=150, fill=c("platinum"), ls=-4)
        three_dots(svg, 352, 427, r=7, gap=24)
        svg.text(60, 498, ROLE, role="body", weight=400, size=34, fill=c("silver"))
        svg.spans(60, 552, MOTTO, role="mono", weight=500, size=24, ls=2)
    save(svg, "hero-c-mobile" if mobile else "hero-c")


# ----------------------------------------------------------------------------------------------
# README components
# ----------------------------------------------------------------------------------------------
def identity_strip():
    W, H = 1280, 210
    svg = Svg(W, H, "Engineering focus", "Kinetic list of specialties: " + ", ".join(FOCUS) + ".")
    svg.plate()
    svg.text(56, 113, "FOCUS", role="mono", weight=500, size=20, fill=c("iceBlue"), ls=3, cls="nc")
    svg.add(f'<line x1="160" y1="36" x2="160" y2="{H - 36}" stroke="{c("steel")}" class="nc"/>')
    svg.add(f'<line x1="186" y1="96" x2="186" y2="122" stroke="{c("iceBlue")}" stroke-width="3"/>')
    svg.text(204, 62, FOCUS[0], role="display", weight=500, size=28, fill=c("mutedSteel"), opacity=.55)
    svg.text(204, 128, FOCUS[1], role="display", weight=500, size=58, fill=c("platinum"), ls=-1)
    svg.text(204, 178, FOCUS[2], role="display", weight=500, size=28, fill=c("mutedSteel"), opacity=.55)
    svg.text(W - 60, 113, "02 / 07", role="mono", weight=500, size=22, fill=c("silver"), anchor="end", cls="nc")
    svg.add(f'<g class="nc"><line x1="{W - 200}" y1="132" x2="{W - 60}" y2="132" stroke="{c("steel")}"/>'
            f'<line x1="{W - 200}" y1="132" x2="{W - 160}" y2="132" stroke="{c("iceBlue")}" stroke-width="2"/></g>')
    save(svg, "identity-strip")


def divider():
    W, H = 1280, 48
    svg = Svg(W, H, "Section divider", "")
    g = svg.linear([(0, c("edge"), 0), (.5, c("edge"), 1), (1, c("edge"), 0)], 0, 0, 1, 0)
    svg.add(f'<rect x="80" y="23.5" width="{W - 160}" height="1.2" fill="url(#{g})"/>')
    svg.add(f'<circle cx="420" cy="24" r="2.6" fill="{c("iceBlue")}"/>')
    three_dots(svg, W / 2, 30, r=3.2, gap=11)
    save(svg, "divider")


def blueprint():
    W, H = 1280, 600
    svg = Svg(W, H, "Design — blueprint of a 3:5:7 prism", "Isometric construction drawing of a prism with proportions 7 by 5 by 3, with dimension lines, hidden edges, a compass arc and a right-angle mark.")
    svg.plate()
    grid = "".join(f'<line x1="{x}" y1="30" x2="{x}" y2="{H - 30}"/>' for x in range(80, W - 40, 40)) + \
           "".join(f'<line x1="30" y1="{y}" x2="{W - 30}" y2="{y}"/>' for y in range(40, H - 30, 40))
    svg.add(f'<g stroke="{c("deepNavy")}" stroke-width="1">{grid}</g>')
    eyebrow(svg, 56, 76, "01 — DESIGN")
    svg.text(56, 122, "Model the structure before writing the code.", role="body", weight=400, size=28, fill=c("silver"))
    s = 40
    view = View(760, 330, s)
    prism = Block(7, 5, 3, n=1)
    faces = prism.faces2d(view)
    for f, col in (("left", c("deepNavy")), ("right", c("darkSlate")), ("top", c("steel"))):
        svg.add(f'<polygon points="{pts(faces[f])}" fill="{col}" opacity=".45"/>')
    ashlar(svg, view, prism, finish="wire", edge_opacity=.9)
    dim(svg, prism.corner2d((0, 0, 1), view), prism.corner2d((1, 0, 1), view), "7", off=30, size=24)
    dim(svg, prism.corner2d((1, 0, 1), view), prism.corner2d((1, 0, 0), view), "3", off=30, size=24)
    dim(svg, prism.corner2d((1, 0, 0), view), prism.corner2d((1, 1, 0), view), "5", off=-34, size=24)
    tl = prism.corner2d((0, 1, 1), view)
    tr = prism.corner2d((1, 1, 0), view)
    hinge = ((tl[0] + tr[0]) / 2 + 40, min(tl[1], tr[1]) - 150)
    compass(svg, hinge, math.hypot(tl[0] - hinge[0], tl[1] - hinge[1]), math.degrees(math.atan2(tl[1] - hinge[1], tl[0] - hinge[0])),
            math.degrees(math.atan2(tr[1] - hinge[1], tr[0] - hinge[0])), opacity=.55)
    fc = prism.corner2d((1, 0, 1), view)
    svg.add(f'<polyline points="{pts([(fc[0] - 22, fc[1] - 12.7), (fc[0] - 22, fc[1] - 34.7), (fc[0], fc[1] - 22)])}" fill="none" stroke="{c("digitalViolet")}" stroke-width="1.2"/>')
    ox, oy = 120, 500
    for (dx, dy, lab) in ((COS := math.cos(math.pi / 6)) * 48, 24, "x"), (-COS * 48, 24, "z"), (0, -48, "y"):
        svg.add(f'<line x1="{ox}" y1="{oy}" x2="{fmt(ox + dx)}" y2="{fmt(oy + dy)}" stroke="{c("mutedSteel")}" stroke-width="1.2"/>')
        svg.text(ox + dx * 1.35, oy + dy * 1.35 + 7, lab, role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="middle", cls="nc")
    for k, line in enumerate(["PROPORTION  3 : 5 : 7", "PROJECTION  ISO 30°", "SHEET       01 / DESIGN"]):
        svg.text(W - 56, 180 + k * 30, line, role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="end", cls="nc")
    save(svg, "blueprint")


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


def node(svg, key, x, y, w, h, *, title=22, sub=19, dashed=False):
    label, subl, accent = NODES[key]
    dash = ' stroke-dasharray="5 5"' if dashed else ""
    svg.add(f'<rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2)}" width="{w}" height="{h}" rx="8" fill="{c("deepNavy")}" stroke="{c("edge")}"{dash}/>')
    svg.add(f'<rect x="{fmt(x - w / 2)}" y="{fmt(y - h / 2 + 10)}" width="3" height="{h - 20}" fill="{accent}"/>')
    svg.text(x - w / 2 + 20, y - 4, label, role="body", weight=500, size=title, fill=c("platinum"))
    svg.text(x - w / 2 + 20, y + sub + 4, subl, role="mono", weight=400, size=sub, fill=c("mutedSteel"))


def wire(svg, points, color, *, pulse=None, dashed=False):
    dash = ' stroke-dasharray="4 6"' if dashed else ""
    svg.add(f'<polyline points="{pts(points)}" fill="none" stroke="{c("steel")}" stroke-width="2" stroke-linejoin="round"{dash}/>')
    if pulse is not None:
        (x1, y1), (x2, y2) = points[pulse[0]], points[pulse[0] + 1]
        px, py = x1 + (x2 - x1) * pulse[1], y1 + (y2 - y1) * pulse[1]
        svg.add(f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="5" fill="{color}"/><circle cx="{fmt(px)}" cy="{fmt(py)}" r="11" fill="{color}" opacity=".18"/>')


def system_flow(mobile=False):
    if mobile:
        W, H = 720, 1300
    else:
        W, H = 1280, 660
    svg = Svg(W, H, "Build — reference system flow",
              "Requests flow from client through gateway, tenancy and authentication into services and PostgreSQL; async jobs go to workers, an AI orchestrator, a vector index and external model APIs; observability spans everything.")
    svg.plate()
    eyebrow(svg, 56, 76, "02 — BUILD", size=24 if mobile else 20)
    if mobile:
        svg.text(56, 124, "Tenants, services, models", role="body", weight=400, size=30, fill=c("silver"))
        svg.text(56, 162, "and data, working together.", role="body", weight=400, size=30, fill=c("silver"))
        w, h = 292, 92
        L, R = 196, 524
        ys = [260, 420, 580, 740, 900]
        for k, key in enumerate(["client", "gateway", "tenancy", "services", "postgres"]):
            node(svg, key, L, ys[k], w, h, title=28, sub=24)
        for k, (key, y) in enumerate([("queue", 740), ("ai", 580), ("vector", 420), ("models", 260)]):
            node(svg, key, R, y, w, h, title=28, sub=24, dashed=key == "models")
        for k in range(4):
            wire(svg, [(L, ys[k] + h / 2), (L, ys[k + 1] - h / 2)], c("iceBlue"), pulse=(0, .5) if k in (1, 3) else None)
        wire(svg, [(L + w / 2, 740), (R - w / 2, 740)], c("deepViolet"), pulse=(0, .5))
        for y0, y1 in ((740, 580), (580, 420), (420, 260)):
            wire(svg, [(R, y0 - h / 2), (R, y1 + h / 2)], c("digitalViolet"), pulse=(0, .5) if y0 == 580 else None)
        obs_y = 1080
        svg.add(f'<line x1="56" y1="{obs_y}" x2="{W - 56}" y2="{obs_y}" stroke="{c("edge")}" stroke-width="2"/>')
        for x in (L, R):
            svg.add(f'<line x1="{x}" y1="{946}" x2="{x}" y2="{obs_y}" stroke="{c("steel")}" stroke-dasharray="2 6"/>')
        svg.text(56, obs_y + 44, "Observability", role="body", weight=500, size=28, fill=c("platinum"))
        svg.text(56, obs_y + 82, "traces · metrics · logs", role="mono", weight=400, size=24, fill=c("mutedSteel"))
    else:
        svg.text(56, 122, "A reference shape for the systems I build: tenants, services, models and data.", role="body", weight=400, size=26, fill=c("silver"))
        w, h = 222, 84
        xs = [150, 390, 630, 870, 1110]
        top, bot = 250, 420
        for y0, lab in ((top, "REQUEST PATH"), (bot, "ASYNC · AI PATH")):
            svg.add(f'<rect x="28" y="{y0 - 62}" width="{W - 56}" height="124" fill="{c("deepNavy")}" opacity=".55"/>')
            svg.text(40, y0 - 72, lab, role="mono", weight=500, size=18, fill=c("mutedSteel"), ls=2, cls="nc")
        for k, col in enumerate((c("electricBlue"), c("deepViolet"), c("iceBlue"))):
            svg.add(f'<rect x="{xs[2] - w / 2 + 8 + k * 9}" y="{top - h / 2 - 9}" width="6" height="6" fill="{col}"/>')
        for k, key in enumerate(["client", "gateway", "tenancy", "services", "postgres"]):
            node(svg, key, xs[k], top, w, h)
        node(svg, "models", xs[0], bot, w, h, dashed=True)
        node(svg, "vector", xs[1], bot, w, h)
        node(svg, "ai", xs[2], bot, w, h)
        node(svg, "queue", xs[3], bot, w, h)
        for k in range(4):
            wire(svg, [(xs[k] + w / 2, top), (xs[k + 1] - w / 2, top)], c("iceBlue"), pulse=(0, .5) if k in (0, 2) else None)
        wire(svg, [(xs[3], top + h / 2), (xs[3], bot - h / 2)], c("deepViolet"), pulse=(0, .45))
        wire(svg, [(xs[3] - w / 2, bot), (xs[2] + w / 2, bot)], c("digitalViolet"), pulse=(0, .5))
        wire(svg, [(xs[2] - w / 2, bot), (xs[1] + w / 2, bot)], c("digitalViolet"))
        wire(svg, [(xs[2], bot + h / 2), (xs[2], bot + 74), (xs[0], bot + 74), (xs[0], bot + h / 2)], c("digitalViolet"), pulse=(1, .35), dashed=True)
        wire(svg, [(xs[3] + w / 2, bot), (xs[4], bot), (xs[4], top + h / 2)], c("iceBlue"))
        obs_y = 590
        svg.add(f'<line x1="56" y1="{obs_y}" x2="{W - 56}" y2="{obs_y}" stroke="{c("edge")}" stroke-width="2"/>')
        for x in xs[1:]:
            svg.add(f'<line x1="{x}" y1="{bot + h / 2 if x != xs[4] else top + h / 2}" x2="{x}" y2="{obs_y}" stroke="{c("steel")}" stroke-dasharray="2 6" opacity=".7"/>')
        svg.text(W - 56, obs_y - 16, "observability · traces · metrics · logs", role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="end")
    save(svg, "system-flow-mobile" if mobile else "system-flow")


COURSES = [  # bottom -> top
    ("Infrastructure & DevOps", "infra", ["Docker", "Linux", "Git", "GitHub Actions", "Coolify", "Nginx"]),
    ("Languages", "lang", ["TypeScript", "JavaScript", "Python", "Rust", "SQL"]),
    ("Backend & Data", "data", ["Node.js", "PostgreSQL", "REST APIs"]),
    ("Frontend", "front", ["React", "Next.js", "HTML5", "CSS3"]),
    ("AI & Automation", "ai", ["n8n", "OpenAI API", "Gemini API"]),
    ("AI-assisted Development", "assist", ["Claude", "Codex"]),
]


def glyph(svg, kind, x, y, s=1.0):
    col = c("iceBlue")
    st = f'fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"'
    if kind == "infra":
        for k in range(3):
            yy = y + 8 - k * 7
            svg.add(f'<polygon points="{pts([(x, yy), (x + 11 * s, yy - 5), (x + 22 * s, yy), (x + 11 * s, yy + 5)])}" {st}/>')
    elif kind == "lang":
        svg.add(f'<polyline points="{pts([(x + 7, y - 9), (x, y), (x + 7, y + 9)])}" {st}/><polyline points="{pts([(x + 15, y - 9), (x + 22, y), (x + 15, y + 9)])}" {st}/>')
    elif kind == "data":
        svg.add(f'<ellipse cx="{x + 11}" cy="{y - 7}" rx="10" ry="4" {st}/><path d="M{x + 1} {y - 7}v14a10 4 0 0 0 20 0v-14" {st}/>')
    elif kind == "front":
        svg.add(f'<rect x="{x}" y="{y - 10}" width="22" height="18" rx="2" {st}/><line x1="{x}" y1="{y - 4}" x2="{x + 22}" y2="{y - 4}" stroke="{col}" stroke-width="1.6"/>')
    elif kind == "ai":
        svg.add(f'<g {st}><circle cx="{x + 3}" cy="{y + 6}" r="3"/><circle cx="{x + 19}" cy="{y + 6}" r="3"/><circle cx="{x + 11}" cy="{y - 8}" r="3"/>'
                f'<line x1="{x + 5}" y1="{y + 3}" x2="{x + 9}" y2="{y - 5}"/><line x1="{x + 17}" y1="{y + 3}" x2="{x + 13}" y2="{y - 5}"/><line x1="{x + 6}" y1="{y + 6}" x2="{x + 16}" y2="{y + 6}"/></g>')
    elif kind == "assist":
        three_dots(svg, x + 11, y + 6, r=3, gap=12, fill=c("digitalViolet"))


def text_w(s, size, k=0.56):
    return len(s) * size * k


def stack(mobile=False):
    W = 720 if mobile else 1280
    title_size, item_size = (26, 28) if mobile else (20, 23)
    block_h, gap, pad = (66, 10, 44) if mobile else (58, 9, 34)
    left = 56
    area_x0, area_x1 = (56, W - 56) if mobile else (430, W - 56)
    rows = []  # top -> bottom
    for name, g, items in reversed(COURSES):
        lines, cur, width = [], [], 0
        for it in items:
            bw = text_w(it, item_size) + pad
            if cur and width + bw > area_x1 - area_x0:
                lines.append(cur)
                cur, width = [], 0
            cur.append(it)
            width += bw + gap
        lines.append(cur)
        rows.append((name, g, lines))
    svg_parts = []
    y = 150 if mobile else 130
    layout = []
    for name, g, lines in rows:
        if mobile:
            layout.append(("label", name, g, y + 30))
            y += 48
        first = y
        for line in lines:
            layout.append(("line", line, y))
            y += block_h + gap
        if not mobile:
            layout.append(("label", name, g, (first + y - gap) / 2))
        y += 26 if mobile else 14
    base_y = y - (26 if mobile else 14) + 4
    H = int(base_y + 90)
    svg = Svg(W, H, "Technology stack laid in courses",
              "Technologies laid as courses of stone, from the foundation up: " +
              "; ".join(f"{n}: {', '.join(i)}" for n, _, i in COURSES) + ".")
    svg.plate()
    eyebrow(svg, left, 76, "LAID IN COURSES · FOUNDATION FIRST", size=24 if mobile else 20)
    shade = [c("darkSlate"), c("deepNavy")]
    level = len(rows)
    for item in layout:
        if item[0] == "line":
            _, line, yy = item
            widths = [text_w(it, item_size) + pad for it in line]
            total = sum(widths) + gap * (len(widths) - 1)
            x = area_x0 + (area_x1 - area_x0 - total) / 2
            for it, bw in zip(line, widths):
                svg.add(f'<rect x="{fmt(x)}" y="{fmt(yy)}" width="{fmt(bw)}" height="{block_h}" rx="3" fill="{c("darkSlate")}" stroke="{c("edge")}" stroke-opacity=".7"/>')
                svg.add(f'<line x1="{fmt(x + 3)}" y1="{fmt(yy + 1.5)}" x2="{fmt(x + bw - 3)}" y2="{fmt(yy + 1.5)}" stroke="{c("iceBlue")}" stroke-opacity=".35"/>')
                svg.text(x + bw / 2, yy + block_h / 2 + item_size * 0.36, it, role="body", weight=500, size=item_size, fill=c("platinum"), anchor="middle")
                x += bw + gap
        else:
            _, name, g, yy = item
            level -= 1
            if mobile:
                glyph(svg, g, left, yy - 8)
                svg.text(left + 36, yy, name.upper(), role="mono", weight=500, size=title_size, fill=c("silver"), ls=1)
            else:
                glyph(svg, g, left, yy - 4)
                svg.text(left + 38, yy + 3, name.upper(), role="mono", weight=500, size=title_size, fill=c("silver"), ls=1)
                svg.text(left + 38, yy + 30, f"EL +{level:.1f}", role="mono", weight=400, size=18, fill=c("mutedSteel"), cls="nc")
    svg.add(f'<line x1="{area_x0 - 20}" y1="{fmt(base_y)}" x2="{area_x1}" y2="{fmt(base_y)}" stroke="{c("edge")}" stroke-width="2"/>')
    hatch = "".join(f'<line x1="{fmt(x)}" y1="{fmt(base_y + 2)}" x2="{fmt(x - 10)}" y2="{fmt(base_y + 14)}"/>' for x in range(area_x0 - 6, area_x1, 14))
    svg.add(f'<g stroke="{c("steel")}" stroke-width="1">{hatch}</g>')
    svg.text(area_x1, base_y + 50, "±0.0  FOUNDATION", role="mono", weight=400, size=24 if mobile else 20, fill=c("mutedSteel"), anchor="end")
    save(svg, "stack-mobile" if mobile else "stack")


def activity(snapshot, mobile=False):
    weeks = snapshot["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = sum(d["contributionCount"] for d in days)
    active_days = sum(1 for d in days if d["contributionCount"])
    active_weeks = sum(1 for w in weeks if any(d["contributionCount"] for d in w["contributionDays"]))
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    level = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    months: dict[str, int] = {}
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    shown_weeks = weeks[-26:] if mobile else weeks
    W = 720 if mobile else 1280
    cell, g = (20, 5) if mobile else (15, 4)
    grid_w = len(shown_weeks) * (cell + g) - g
    gx = (W - grid_w) / 2
    stats_h = 300 if mobile else 170
    gy = stats_h + 60
    H = gy + 7 * (cell + g) + (360 if mobile else 300)
    svg = Svg(W, H, "Activity — public contribution calendar",
              f"{total:,} contributions in the last 12 months across {active_days} active days and {active_weeks} of {len(weeks)} weeks; longest streak {best} days. Monthly totals below the calendar.")
    svg.plate()
    eyebrow(svg, 56, 72, "03 — REFINE · LAST 12 MONTHS", size=24 if mobile else 20)
    stats = [(f"{total:,}", "contributions"), (str(active_days), "active days"),
             (f"{active_weeks}/{len(weeks)}", "active weeks"), (str(best), "day longest streak")]
    for k, (num, lab) in enumerate(stats):
        if mobile:
            x, y = 56 + (k % 2) * 320, 160 + (k // 2) * 110
        else:
            x, y = 56 + k * 300, 140
        svg.text(x, y, num, role="display", weight=600, size=56 if mobile else 52, fill=c("platinum"), ls=-1)
        svg.text(x, y + (38 if mobile else 34), lab, role="mono", weight=400, size=24 if mobile else 20, fill=c("mutedSteel"))
    last_month = None
    for wi, w in enumerate(shown_weeks):
        first = w["contributionDays"][0]["date"]
        if first[:7] != last_month and int(first[8:]) <= 7:
            svg.text(gx + wi * (cell + g), gy - 14, names[int(first[5:7]) - 1], role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))
            last_month = first[:7]
        for d in w["contributionDays"]:
            wd = (int(_weekday(d["date"])))
            col = CONTRIB_SCALE[level[d["contributionLevel"]]]
            svg.add(f'<rect x="{fmt(gx + wi * (cell + g))}" y="{fmt(gy + wd * (cell + g))}" width="{cell}" height="{cell}" rx="3" fill="{col}"/>')
    band = svg.linear([(0, c("iceBlue"), 0), (.5, c("iceBlue"), .16), (1, c("iceBlue"), 0)], 0, 0, 1, 0)
    svg.add(f'<rect x="{fmt(gx + grid_w * .52)}" y="{gy - 6}" width="{grid_w * .12:.0f}" height="{7 * (cell + g) + 6}" fill="url(#{band})"/>')
    # legend
    ly = gy + 7 * (cell + g) + 20
    svg.text(gx + grid_w - 5 * (cell + 6) - 70, ly + cell - 3, "less", role="mono", weight=400, size=18, fill=c("mutedSteel"), anchor="end")
    for k, col in enumerate(CONTRIB_SCALE):
        svg.add(f'<rect x="{fmt(gx + grid_w - (5 - k) * (cell + 6) - 50)}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{col}"/>')
    svg.text(gx + grid_w, ly + cell - 3, "more", role="mono", weight=400, size=18, fill=c("mutedSteel"), anchor="end")
    # monthly totals
    keys = list(months)[-6:] if mobile else list(months)
    by = ly + (110 if mobile else 90)
    bw_slot = grid_w / len(keys)
    peak = max(months[k] for k in keys) or 1
    for k, key in enumerate(keys):
        v = months[key]
        hgt = 4 + 96 * v / peak
        x = gx + k * bw_slot + bw_slot * .2
        col = c("iceBlue") if v == peak else c("electricBlue") if v >= peak * .4 else c("steel")
        svg.add(f'<rect x="{fmt(x)}" y="{fmt(by + 100 - hgt)}" width="{fmt(bw_slot * .6)}" height="{fmt(hgt)}" fill="{col}"/>')
        svg.text(x + bw_slot * .3, by + 100 - hgt - 10, f"{v}", role="mono", weight=500, size=20 if not mobile else 22, fill=c("silver"), anchor="middle")
        lab = names[int(key[5:7]) - 1] + (f" ’{key[2:4]}" if k in (0, len(keys) - 1) and not mobile else "")
        svg.text(x + bw_slot * .3, by + 130, lab, role="mono", weight=400, size=18 if not mobile else 22, fill=c("mutedSteel"), anchor="middle")
    svg.text(56, H - 34, "Public contribution calendar · snapshot 2026-11-27", role="mono", weight=400, size=18 if not mobile else 22, fill=c("mutedSteel"))
    save(svg, "activity-mobile" if mobile else "activity")


def _weekday(date: str) -> int:
    import datetime
    return (datetime.date.fromisoformat(date).weekday() + 1) % 7  # Sunday = 0


def philosophy():
    W, H = 1280, 660
    svg = Svg(W, H, "Knowledge into action.",
              "Fifteen stone steps in groups of three, five and seven, labelled Design, Build and Refine, rise toward a point of light circled by orbits.")
    svg.plate()
    eyebrow(svg, 56, 76, "PHILOSOPHY")
    svg.text(52, 612, "Knowledge into action.", role="display", weight=600, size=64, fill=c("platinum"), ls=-1)
    s = 29
    view = View(400, 500, s)
    pavement(svg, view, span=7, tile=1, center=(1, -6), fade_r=0.55, opacity=0.3)
    rise, run, width = 0.26, 1.0, 2.4
    steps, z, lift = [], 0.0, 0.0
    groups = []
    for gi, n in enumerate((3, 5, 7)):
        first = len(steps)
        for _ in range(n):
            lift += rise
            steps.append((z, lift, run))
            z -= run
        groups.append((first, len(steps) - 1))
        steps.append((z, lift, 1.6))  # landing
        z -= 1.6
    for zz, hh, dd in reversed(steps):
        ashlar(svg, view, Block(width, hh, dd, n=0), finish="true", translate=(0, 0, zz - dd + run), edge_opacity=.55)
    for gi, (a, b) in enumerate(groups):
        za, ha, _ = steps[a]
        zb, hb, _ = steps[b]
        p = view((-0.3, hb + 0.9, (za + zb) / 2))
        svg.text(p[0], p[1], ("DESIGN", "BUILD", "REFINE")[gi], role="mono", weight=500, size=22,
                 fill=c("iceBlue") if gi == 2 else c("silver"), anchor="end", ls=3)
        svg.text(p[0], p[1] + 26, ("III", "V", "VII")[gi], role="mono", weight=400, size=18, fill=c("mutedSteel"), anchor="end", cls="nc")
    top = view((width / 2, lift, steps[-1][0] + run - 0.8))
    lx, ly = 1120, 150
    svg.add(f'<path d="M{fmt(top[0])} {fmt(top[1])} Q {fmt(top[0] + 60)} {fmt(ly + 10)} {fmt(lx - 18)} {fmt(ly + 8)}" fill="none" stroke="{c("iceBlue")}" stroke-opacity=".5" stroke-dasharray="2 7" stroke-linecap="round"/>')
    light(svg, lx, ly, orbits=(48, 80, 116))
    save(svg, "philosophy")


def signature():
    W, H = 1280, 250
    svg = Svg(W, H, "Signature — AH monogram", "AH monogram built from a compass and a square, followed by three points.")
    svg.plate()
    ruler(svg, 56, 700, H - 70)
    svg.text(56, 100, NAME, role="display", weight=500, size=36, fill=c("platinum"))
    svg.text(56, 140, ROLE, role="mono", weight=400, size=20, fill=c("mutedSteel"))
    svg.add(f'<circle cx="1010" cy="118" r="96" fill="none" stroke="{c("steel")}" stroke-dasharray="1 6"/>')
    svg.add(f'<line x1="890" y1="118" x2="1130" y2="118" stroke="{c("steel")}" stroke-width=".8" class="nc"/>')
    monogram(svg, 900, 66, 0.95)
    save(svg, "signature")


def main():
    snap = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["data"]["user"] if len(sys.argv) > 1 else None
    for mobile in (False, True):
        hero_a(mobile)
        hero_b(mobile)
        hero_c(mobile)
        system_flow(mobile)
        stack(mobile)
        if snap:
            activity(snap, mobile)
    identity_strip()
    divider()
    blueprint()
    philosophy()
    signature()
    for k, v in sorted(sizes.items()):
        print(f"{k:22s} {v / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
