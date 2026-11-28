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
def maker_mark(svg, x, y, scale=0.2):
    """Small AH∴ monogram used as the maker's mark instead of a theme name."""
    monogram(svg, x, y, scale, stroke=max(1.4, 7 * scale))


def name_with_points(svg, x, y, size, *, mobile=False):
    svg.text(x, y, NAME, role="display", weight=600, size=size, fill=c("platinum"), ls=-1.5 if not mobile else -1)
    three_dots(svg, x + size * 0.517 * len(NAME) + size * 0.16, y - size * 0.02, r=size * 0.045, gap=size * 0.15)


def hero_a(mobile=False):
    W, H = (720, 980) if mobile else (1280, 560)
    svg = Svg(W, H, f"{NAME} — {ROLE}",
              "A true stone stands inside the grained outline of the rough block it was cut from, on a faint mosaic floor; a compass measures its top edge and a point of light shines beyond.")
    svg.plate()
    cx, cy, s = ((360, 340, 150) if mobile else (950, 318, 150))
    view = View(cx, cy, s)
    grain = svg.grain(0.65, seed=11)
    pavement(svg, view, span=6, tile=0.5, fade_r=0.42, opacity=0.6)
    shadow(svg, view, toward=(-0.1, 0.85), opacity=0.5)
    for corner in ((0, 0, 1), (1, 0, 1), (1, 0, 0)):
        q = Block(1, 1, 1).corner2d(corner, view)
        svg.add(f'<line x1="{fmt(q[0])}" y1="{fmt(q[1] + 40)}" x2="{fmt(q[0])}" y2="{fmt(q[1] - s - 60)}" stroke="{c("steel")}" stroke-dasharray="1 6" class="nc"/>')
    rough_view = View(cx, cy + 6, s * 1.17)
    rough = Block(1, 1, 1, n=3).roughen(0.85, seed=357)
    svg.add('<g opacity=".32">')
    ashlar(svg, rough_view, rough, finish="rough", grain_id=grain, translate=(-0.07, 0, -0.07))
    svg.add("</g>")
    ashlar(svg, rough_view, rough, finish="ghost", translate=(-0.07, 0, -0.07))
    square(svg, view, (1.22, 1.22), 0.95, 0.07)
    ashlar(svg, view, Block(1, 1, 1, n=3), finish="true")
    # compass measuring the top-left edge; hinge up-left, away from the light
    a = Block(1, 1, 1).corner2d((0, 1, 1), view)
    b = Block(1, 1, 1).corner2d((0, 1, 0), view)
    hinge = ((a[0] + b[0]) / 2 - 130, min(a[1], b[1]) - 95)
    leg = math.hypot(a[0] - hinge[0], a[1] - hinge[1])
    compass(svg, hinge, leg, math.degrees(math.atan2(a[1] - hinge[1], a[0] - hinge[0])),
            math.degrees(math.atan2(b[1] - hinge[1], b[0] - hinge[0])), opacity=.6)
    lx, ly = ((610, 104) if mobile else (1176, 98))
    light(svg, lx, ly)
    if mobile:
        tx, y0 = 48, 650
        maker_mark(svg, tx, y0 - 26, 0.26)
        name_with_points(svg, tx - 3, y0 + 84, 82, mobile=True)
        svg.text(tx, y0 + 142, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="{y0 + 186}" x2="{W - 48}" y2="{y0 + 186}" stroke="{c("steel")}"/>')
        svg.spans(tx, y0 + 244, MOTTO, role="mono", weight=500, size=30, ls=2)
    else:
        tx = 72
        maker_mark(svg, tx, 104, 0.2)
        name_with_points(svg, tx - 4, 250, 90)
        svg.text(tx, 308, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.add(f'<line x1="{tx}" y1="362" x2="560" y2="362" stroke="{c("steel")}"/>')
        svg.spans(tx, 420, MOTTO, role="mono", weight=500, size=26, ls=2)
    save(svg, "hero-a-mobile" if mobile else "hero-a")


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
    for k, (rough, slab, label) in enumerate([(.8, .3, "ROUGH"), (.3, .5, "HEWN"), (0.0, .7, "TRUE")]):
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
    return tops


def hero_b(mobile=False):
    W, H = (720, 1000) if mobile else (1280, 460)
    svg = Svg(W, H, f"{NAME} — {ROLE}", "A technical drawing sheet: three stones on rising plinths progress from rough to hewn to true, toward a point of light.")
    svg.plate()
    sheet_frame(svg, W, H, 4 if mobile else 8, 4 if mobile else 3)
    grain = svg.grain(0.55)
    lx, ly = ((590, 140) if mobile else (1150, 108))
    if mobile:
        tops = stepped_stones(svg, (150, 520), 84, grain, label_size=26)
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
    svg.text(bx + bw - 16, by + 34, "SHEET 01", role="mono", weight=400, size=22 if mobile else 20, fill=c("mutedSteel"), anchor="end")
    maker_mark(svg, 60, 70 if not mobile else 84, 0.2 if not mobile else 0.26)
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
    if mobile:
        svg.text(44, 360, "Alejandro", role="display", weight=600, size=124, fill=c("platinum"), ls=-3)
        svg.text(44, 490, "Hau", role="display", weight=600, size=124, fill=c("platinum"), ls=-3)
        three_dots(svg, 290, 488, r=6, gap=20)
        svg.text(48, 560, ROLE, role="body", weight=400, size=32, fill=c("silver"))
        svg.spans(48, 616, MOTTO, role="mono", weight=500, size=28, ls=2)
        maker_mark(svg, 48, 190, 0.26)
    else:
        maker_mark(svg, 60, 84, 0.2)
        svg.text(52, 282, "Alejandro", role="display", weight=600, size=150, fill=c("platinum"), ls=-4)
        svg.text(52, 430, "Hau", role="display", weight=600, size=150, fill=c("platinum"), ls=-4)
        three_dots(svg, 352, 427, r=7, gap=24)
        svg.text(60, 498, ROLE, role="body", weight=400, size=34, fill=c("silver"))
        svg.spans(60, 552, MOTTO, role="mono", weight=500, size=24, ls=2)
    save(svg, "hero-c-mobile" if mobile else "hero-c")


# ----------------------------------------------------------------------------------------------
# README components
# ----------------------------------------------------------------------------------------------
def identity_strip(mobile=False):
    W, H = (720, 250) if mobile else (1280, 210)
    svg = Svg(W, H, "Engineering focus", "Kinetic list of specialties: " + ", ".join(FOCUS) + ".")
    svg.plate()
    if mobile:
        svg.text(48, 62, "FOCUS", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=3)
        svg.add(f'<line x1="48" y1="146" x2="48" y2="176" stroke="{c("iceBlue")}" stroke-width="4"/>')
        svg.text(70, 172, FOCUS[1], role="display", weight=500, size=44, fill=c("platinum"), ls=-0.5)
        svg.text(70, 222, FOCUS[2], role="display", weight=500, size=28, fill=c("mutedSteel"), opacity=.6)
        save(svg, "identity-strip-mobile")
        return
    svg.text(56, 113, "FOCUS", role="mono", weight=500, size=20, fill=c("iceBlue"), ls=3, cls="nc")
    svg.add(f'<line x1="160" y1="36" x2="160" y2="{H - 36}" stroke="{c("steel")}" class="nc"/>')
    svg.add(f'<line x1="186" y1="96" x2="186" y2="122" stroke="{c("iceBlue")}" stroke-width="3"/>')
    svg.text(204, 62, FOCUS[0], role="display", weight=500, size=28, fill=c("mutedSteel"), opacity=.55)
    svg.text(204, 128, FOCUS[1], role="display", weight=500, size=52, fill=c("platinum"), ls=-1)
    svg.text(204, 178, FOCUS[2], role="display", weight=500, size=28, fill=c("mutedSteel"), opacity=.55)
    save(svg, "identity-strip")


def divider():
    W, H = 1280, 48
    svg = Svg(W, H, "Section divider", "")
    g = svg.linear([(0, c("edge"), 0), (.5, c("edge"), 1), (1, c("edge"), 0)], 0, 0, 1, 0)
    svg.add(f'<rect x="80" y="23.5" width="{W - 160}" height="1.2" fill="url(#{g})"/>')
    svg.add(f'<circle cx="420" cy="24" r="2.6" fill="{c("iceBlue")}"/>')
    three_dots(svg, W / 2, 30, r=3.2, gap=11)
    save(svg, "divider")


def blueprint(mobile=False):
    W, H = (720, 820) if mobile else (1280, 600)
    svg = Svg(W, H, "Design — blueprint of a 3:5:7 prism", "Isometric construction drawing of a prism with proportions 7 by 5 by 3, with dimension lines, hidden edges, a compass arc and a right-angle mark.")
    svg.plate()
    grid = "".join(f'<line x1="{x}" y1="30" x2="{x}" y2="{H - 30}"/>' for x in range(80, W - 40, 40)) + \
           "".join(f'<line x1="30" y1="{y}" x2="{W - 30}" y2="{y}"/>' for y in range(40, H - 30, 40))
    svg.add(f'<g stroke="{c("deepNavy")}" stroke-width="1">{grid}</g>')
    if mobile:
        eyebrow(svg, 48, 76, "CONSTRUCTION DRAWING", size=26)
        svg.text(48, 130, "Model the structure", role="body", weight=400, size=34, fill=c("silver"))
        svg.text(48, 174, "before writing the code.", role="body", weight=400, size=34, fill=c("silver"))
        s = 34
        view = View(390, 520, s)
    else:
        eyebrow(svg, 56, 76, "CONSTRUCTION DRAWING")
        svg.text(56, 122, "Model the structure before writing the code.", role="body", weight=400, size=28, fill=c("silver"))
        s = 40
        view = View(760, 330, s)
    prism = Block(7, 5, 3, n=1)
    faces = prism.faces2d(view)
    for f, col in (("left", c("deepNavy")), ("right", c("darkSlate")), ("top", c("steel"))):
        svg.add(f'<polygon points="{pts(faces[f])}" fill="{col}" opacity=".45"/>')
    ashlar(svg, view, prism, finish="wire", edge_opacity=.9)
    ds = 30 if mobile else 24
    dim(svg, prism.corner2d((0, 0, 1), view), prism.corner2d((1, 0, 1), view), "7", off=30, size=ds)
    dim(svg, prism.corner2d((1, 0, 1), view), prism.corner2d((1, 0, 0), view), "3", off=30, size=ds)
    dim(svg, prism.corner2d((1, 0, 0), view), prism.corner2d((1, 1, 0), view), "5", off=-34, size=ds)
    tl = prism.corner2d((0, 1, 1), view)
    tr = prism.corner2d((1, 1, 0), view)
    hinge = ((tl[0] + tr[0]) / 2 + 40, min(tl[1], tr[1]) - 150)
    compass(svg, hinge, math.hypot(tl[0] - hinge[0], tl[1] - hinge[1]), math.degrees(math.atan2(tl[1] - hinge[1], tl[0] - hinge[0])),
            math.degrees(math.atan2(tr[1] - hinge[1], tr[0] - hinge[0])), opacity=.55)
    fc = prism.corner2d((1, 0, 1), view)
    svg.add(f'<polyline points="{pts([(fc[0] - 22, fc[1] - 12.7), (fc[0] - 22, fc[1] - 34.7), (fc[0], fc[1] - 22)])}" fill="none" stroke="{c("digitalViolet")}" stroke-width="1.2"/>')
    if mobile:
        save(svg, "blueprint-mobile")
        return
    ox, oy = 120, 500
    for (dx, dy, lab) in ((COS := math.cos(math.pi / 6)) * 48, 24, "x"), (-COS * 48, 24, "z"), (0, -48, "y"):
        svg.add(f'<line x1="{ox}" y1="{oy}" x2="{fmt(ox + dx)}" y2="{fmt(oy + dy)}" stroke="{c("mutedSteel")}" stroke-width="1.2"/>')
        svg.text(ox + dx * 1.35, oy + dy * 1.35 + 7, lab, role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="middle", cls="nc")
    for k, line in enumerate(["PROPORTION  3 : 5 : 7", "PROJECTION  ISO 30°", "VIEW        HIDDEN EDGES DASHED"]):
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


def arrow_marker(svg):
    mid = svg.uid("ar")
    svg.defs.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                    f'<path d="M0 1 L9 5 L0 9" fill="none" stroke="{c("mutedSteel")}" stroke-width="1.6"/></marker>')
    return mid


def system_flow(mobile=False):
    W, H = (720, 1500) if mobile else (1280, 610)
    svg = Svg(W, H, "Reference system flow",
              "Request path: client, gateway, tenancy and auth, services, PostgreSQL. Async and AI path: services hand jobs to a queue and workers, "
              "which call an AI orchestrator that uses a vector index and external model APIs. Observability spans both paths.")
    svg.plate()
    mk = arrow_marker(svg)

    def link(points, color=None, pulse=None, dashed=False):
        dash = ' stroke-dasharray="4 6"' if dashed else ""
        svg.add(f'<polyline points="{pts(points)}" fill="none" stroke="{c("steel")}" stroke-width="2" stroke-linejoin="round" marker-end="url(#{mk})"{dash}/>')
        if pulse is not None:
            (x1, y1), (x2, y2) = points[pulse[0]], points[pulse[0] + 1]
            px, py = x1 + (x2 - x1) * pulse[1], y1 + (y2 - y1) * pulse[1]
            svg.add(f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="5" fill="{color}"/><circle cx="{fmt(px)}" cy="{fmt(py)}" r="11" fill="{color}" opacity=".18"/>')

    if mobile:
        eyebrow(svg, 48, 76, "REFERENCE ARCHITECTURE", size=26)
        w, h = 292, 92
        L, R = 196, 524
        svg.text(L - w / 2, 196, "REQUEST PATH", role="mono", weight=500, size=24, fill=c("iceBlue"), ls=2)
        svg.text(R - w / 2, 196 + 480, "ASYNC · AI PATH", role="mono", weight=500, size=24, fill=c("digitalViolet"), ls=2)
        ys = [270, 430, 590, 750, 910]
        for k, key in enumerate(["client", "gateway", "tenancy", "services", "postgres"]):
            node(svg, key, L, ys[k], w, h, title=28, sub=24)
        ry = [750, 910, 1070, 1230]
        for key, y in zip(["queue", "ai", "vector", "models"], ry):
            node(svg, key, R, y, w, h, title=28, sub=24, dashed=key == "models")
        for k in range(4):
            link([(L, ys[k] + h / 2), (L, ys[k + 1] - h / 2 - 4)], c("iceBlue"), pulse=(0, .45) if k in (1, 3) else None)
        link([(L + w / 2, 750), (R - w / 2 - 4, 750)], c("deepViolet"), pulse=(0, .5))
        for k in range(3):
            link([(R, ry[k] + h / 2), (R, ry[k + 1] - h / 2 - 4)], c("digitalViolet"), pulse=(0, .5) if k == 0 else None, dashed=k == 2)
        obs = 1370
        svg.add(f'<line x1="48" y1="{obs}" x2="{W - 48}" y2="{obs}" stroke="{c("edge")}" stroke-width="2"/>')
        svg.text(48, obs + 46, "Observability", role="body", weight=500, size=28, fill=c("platinum"))
        svg.text(48, obs + 84, "traces · metrics · logs", role="mono", weight=400, size=24, fill=c("mutedSteel"))
    else:
        eyebrow(svg, 56, 72, "REFERENCE ARCHITECTURE")
        w, h = 222, 84
        xs = [150, 390, 630, 870, 1110]
        top, bot = 210, 390
        for y0, lab, col in ((top, "REQUEST PATH", c("iceBlue")), (bot, "ASYNC · AI PATH", c("digitalViolet"))):
            svg.add(f'<rect x="28" y="{y0 - 62}" width="{W - 56}" height="124" fill="{c("deepNavy")}" opacity=".55"/>')
            svg.text(40, y0 - 72, lab, role="mono", weight=500, size=18, fill=col, ls=2)
        for k, key in enumerate(["client", "gateway", "tenancy", "services", "postgres"]):
            node(svg, key, xs[k], top, w, h)
        node(svg, "models", xs[0], bot, w, h, dashed=True)
        node(svg, "vector", xs[1], bot, w, h)
        node(svg, "ai", xs[2], bot, w, h)
        node(svg, "queue", xs[3], bot, w, h)
        for k in range(4):
            link([(xs[k] + w / 2, top), (xs[k + 1] - w / 2 - 4, top)], c("iceBlue"), pulse=(0, .5) if k in (0, 2) else None)
        link([(xs[3], top + h / 2), (xs[3], bot - h / 2 - 4)], c("deepViolet"), pulse=(0, .45))
        link([(xs[3] - w / 2, bot), (xs[2] + w / 2 + 4, bot)], c("digitalViolet"), pulse=(0, .5))
        link([(xs[2] - w / 2, bot), (xs[1] + w / 2 + 4, bot)], c("digitalViolet"))
        link([(xs[2], bot + h / 2), (xs[2], bot + 70), (xs[0], bot + 70), (xs[0], bot + h / 2 + 4)], c("digitalViolet"), pulse=(1, .35), dashed=True)
        link([(xs[3] + w / 2, bot), (xs[4], bot), (xs[4], top + h / 2 + 4)], c("iceBlue"))
        obs = 540
        svg.add(f'<line x1="56" y1="{obs}" x2="{W - 56}" y2="{obs}" stroke="{c("edge")}" stroke-width="2"/>')
        for x in xs:
            y_from = top + h / 2 if x == xs[4] else bot + h / 2
            if x in (xs[0], xs[2]):
                y_from = bot + 74
            svg.add(f'<line x1="{x}" y1="{y_from}" x2="{x}" y2="{obs}" stroke="{c("steel")}" stroke-dasharray="2 6" opacity=".7"/>')
        svg.text(56, obs + 40, "Observability", role="body", weight=500, size=22, fill=c("platinum"))
        svg.text(W - 56, obs + 40, "traces · metrics · logs", role="mono", weight=400, size=20, fill=c("mutedSteel"), anchor="end")
    save(svg, "system-flow-mobile" if mobile else "system-flow")


COURSES = [  # bottom -> top; AI-assisted development stands beside the wall as a buttress
    ("Languages", "lang", ["TypeScript", "JavaScript", "Python", "Rust", "SQL"]),
    ("Infrastructure & DevOps", "infra", ["Docker", "Linux", "Git", "GitHub Actions", "Coolify", "Nginx"]),
    ("Backend & Data", "data", ["Node.js", "PostgreSQL", "REST APIs"]),
    ("Frontend", "front", ["React", "Next.js", "HTML5", "CSS3"]),
    ("AI & Automation", "ai", ["n8n", "OpenAI API", "Gemini API"]),
]
BUTTRESS = ("AI-assisted Development", "assist", ["Claude", "Codex"])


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


def stone_block(svg, x, y, w, h, label, size):
    svg.add(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{h}" rx="2" fill="{c("darkSlate")}" stroke="{c("edge")}" stroke-opacity=".75"/>')
    svg.add(f'<line x1="{fmt(x + 2)}" y1="{fmt(y + 1.5)}" x2="{fmt(x + w - 2)}" y2="{fmt(y + 1.5)}" stroke="{c("iceBlue")}" stroke-opacity=".35"/>')
    svg.add(f'<line x1="{fmt(x + 2)}" y1="{fmt(y + h - 1.5)}" x2="{fmt(x + w - 2)}" y2="{fmt(y + h - 1.5)}" stroke="#000000" stroke-opacity=".35"/>')
    svg.text(x + w / 2, y + h / 2 + size * 0.36, label, role="body", weight=500, size=size, fill=c("platinum"), anchor="middle")


def stack(mobile=False):
    W = 720 if mobile else 1280
    item, bh, gap, pad = (28, 66, 8, 40) if mobile else (23, 56, 8, 36)
    label_size = 24 if mobile else 20
    x0 = 48 if mobile else 56
    wall_x1 = W - 48 if mobile else 1000
    plan = []  # (kind, payload, y)
    y = 120
    for idx, (name, g, items) in enumerate(reversed(COURSES)):
        plan.append(("label", (name, g), y + label_size))
        y += label_size + 16
        rows, cur, width = [], [], 0
        for it in items:
            w = text_w(it, item) + pad
            if cur and width + w > wall_x1 - x0 - 40:
                rows.append(cur)
                cur, width = [], 0
            cur.append(it)
            width += w + gap
        rows.append(cur)
        for r_i, row in enumerate(rows):
            plan.append(("row", (row, (idx + r_i) % 2), y))
            y += bh + gap
        y += 14
    wall_bottom = y - 14 + 4
    if mobile:
        y = wall_bottom + 40
        plan.append(("label", BUTTRESS[:2], y + label_size))
        y += label_size + 16
        plan.append(("row", (BUTTRESS[2], 0), y))
        y += bh + 30
    H = int((y if mobile else wall_bottom) + 80)
    svg = Svg(W, H, "Technology stack laid in courses",
              "Technologies laid as courses of stone, foundation first: " +
              "; ".join(f"{n}: {', '.join(i)}" for n, _, i in COURSES) +
              f"; beside the wall, {BUTTRESS[0]}: {', '.join(BUTTRESS[2])}.")
    svg.plate()
    eyebrow(svg, x0, 72, "LAID IN COURSES · FOUNDATION FIRST", size=26 if mobile else 20)
    for kind, payload, yy in plan:
        if kind == "label":
            name, g = payload
            glyph(svg, g, x0, yy - 8)
            svg.text(x0 + 36, yy, name.upper(), role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        else:
            row, offset = payload
            x = x0 + (34 if offset and not mobile else 0)
            for it in row:
                w = text_w(it, item) + pad
                stone_block(svg, x, yy, w, bh, it, item)
                x += w + gap
    svg.add(f'<line x1="{x0}" y1="{fmt(wall_bottom)}" x2="{wall_x1 if not mobile else W - 48}" y2="{fmt(wall_bottom)}" stroke="{c("edge")}" stroke-width="2"/>')
    hatch = "".join(f'<line x1="{fmt(x + 10)}" y1="{fmt(wall_bottom + 2)}" x2="{fmt(x)}" y2="{fmt(wall_bottom + 14)}"/>'
                    for x in range(x0, (wall_x1 if not mobile else W - 48) - 10, 14))
    svg.add(f'<g stroke="{c("steel")}" stroke-width="1">{hatch}</g>')
    if not mobile:
        bx0, bx1 = 1050, W - 56
        name, g, items = BUTTRESS
        svg.add(f'<line x1="{bx0 - 25}" y1="110" x2="{bx0 - 25}" y2="{fmt(wall_bottom)}" stroke="{c("steel")}" stroke-dasharray="2 6"/>')
        glyph(svg, g, bx0, 140)
        svg.text(bx0, 186, "AI-ASSISTED", role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        svg.text(bx0, 212, "DEVELOPMENT", role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        yy = 236
        for it in items:
            stone_block(svg, bx0, yy, bx1 - bx0, bh, it, item)
            yy += bh + gap
    save(svg, "stack-mobile" if mobile else "stack")


def activity(snapshot, mobile=False):
    import datetime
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
    bounds = {}
    for d in days:
        lv = level[d["contributionLevel"]]
        lo, hi = bounds.get(lv, (10 ** 9, 0))
        bounds[lv] = (min(lo, d["contributionCount"]), max(hi, d["contributionCount"]))
    months: dict[str, int] = {}
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    first = datetime.date.fromisoformat(days[0]["date"])
    last = datetime.date.fromisoformat(days[-1]["date"])
    span = f"{first.day} {names[first.month - 1]} {first.year} – {last.day} {names[last.month - 1]} {last.year}"
    peak_key = max(months, key=months.get)
    shown = weeks[-26:] if mobile else weeks
    W = 720 if mobile else 1280
    cell, g = (20, 5) if mobile else (15, 4)
    grid_w = len(shown) * (cell + g) - g
    gx = (W - grid_w) / 2
    head = 330 if mobile else 220
    gy = head + 40
    H = gy + 7 * (cell + g) + (390 if mobile else 330)
    svg = Svg(W, H, "GitHub activity",
              f"{total:,} contributions from {span}: {active_days} active days, {active_weeks} of {len(weeks)} weeks active, longest streak {best} days. "
              f"Busiest month {names[int(peak_key[5:7]) - 1]} {peak_key[:4]} with {months[peak_key]} contributions.")
    svg.plate()
    eyebrow(svg, 56, 72, "CONTRIBUTIONS · " + span.upper(), size=24 if mobile else 20)
    num, word = c("platinum"), c("silver")
    lines = ([[(f"{total:,}", num), (" contributions", word)], [(f"{active_days}", num), (" active days", word)],
              [(f"{active_weeks}", num), (f" of {len(weeks)} weeks active", word)], [(f"{best}", num), ("-day longest streak", word)]]
             if mobile else
             [[(f"{total:,}", num), (" contributions  ·  ", word), (f"{active_days}", num), (" active days", word)],
              [(f"{active_weeks}", num), (f" of {len(weeks)} weeks active  ·  longest streak ", word), (f"{best}", num), (" days", word)]])
    for k, parts in enumerate(lines):
        svg.spans(56, (140 if mobile else 136) + k * (46 if mobile else 48), parts, role="display", weight=500, size=36 if mobile else 36)
    last_month = None
    for wi, w in enumerate(shown):
        d0 = w["contributionDays"][0]["date"]
        if d0[:7] != last_month and int(d0[8:]) <= 7:
            svg.text(gx + wi * (cell + g), gy - 14, names[int(d0[5:7]) - 1], role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))
            last_month = d0[:7]
        for d in w["contributionDays"]:
            col, op = CONTRIB_SCALE[level[d["contributionLevel"]]]
            svg.add(f'<rect x="{fmt(gx + wi * (cell + g))}" y="{fmt(gy + _weekday(d["date"]) * (cell + g))}" width="{cell}" height="{cell}" rx="3" fill="{col}"' + (f' fill-opacity="{op}"' if op < 1 else "") + "/>")
    ly = gy + 7 * (cell + g) + 22
    lsize = 22 if mobile else 18
    if mobile:
        svg.text(gx, ly + cell - 2, "LAST 26 WEEKS", role="mono", weight=400, size=lsize, fill=c("mutedSteel"))
    step = 96 if mobile else 84
    lx = gx + grid_w - 5 * step + 12
    for k, (col, op) in enumerate(CONTRIB_SCALE):
        lo, hi = bounds.get(k, (0, 0))
        lab = "0" if k == 0 else (f"{lo}" if lo == hi else (f"{lo}+" if k == 4 else f"{lo}–{hi}"))
        svg.add(f'<rect x="{fmt(lx + k * step)}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{col}"' + (f' fill-opacity="{op}"' if op < 1 else "") + "/>")
        svg.text(lx + k * step + cell + 6, ly + cell - 2, lab, role="mono", weight=400, size=lsize, fill=c("mutedSteel"))
    keys = list(months)[-6:] if mobile else list(months)
    by = ly + (100 if mobile else 84)
    slot = grid_w / len(keys)
    peak = max(months[k] for k in keys) or 1
    for k, key in enumerate(keys):
        v = months[key]
        hgt = 4 + 96 * v / peak
        x = gx + k * slot + slot * .2
        lvl = 4 if v == peak else 3 if v >= peak * .4 else 2 if v >= peak * .1 else 1
        col, op = CONTRIB_SCALE[lvl]
        svg.add(f'<rect x="{fmt(x)}" y="{fmt(by + 100 - hgt)}" width="{fmt(slot * .6)}" height="{fmt(hgt)}" fill="{col}"' + (f' fill-opacity="{op}"' if op < 1 else "") + "/>")
        svg.text(x + slot * .3, by + 100 - hgt - 10, f"{v}", role="mono", weight=500, size=22 if mobile else 20, fill=c("silver"), anchor="middle")
        lab = names[int(key[5:7]) - 1] + (f" \u2019{key[2:4]}" if k in (0, len(keys) - 1) and not mobile else "")
        svg.text(x + slot * .3, by + 132, lab, role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"), anchor="middle")
    svg.text(56, H - 30, "Monthly totals · public contribution calendar", role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))
    save(svg, "activity-mobile" if mobile else "activity")


def _weekday(date: str) -> int:
    import datetime
    return (datetime.date.fromisoformat(date).weekday() + 1) % 7  # Sunday = 0


def philosophy(mobile=False):
    W, H = (720, 860) if mobile else (1280, 660)
    svg = Svg(W, H, "Knowledge into action.",
              "Stone steps rise from Design through Build to Refine toward a point of light.")
    svg.plate()
    if mobile:
        svg.text(44, 796, "Knowledge into action.", role="display", weight=600, size=50, fill=c("platinum"), ls=-1)
        s = 19
        view = View(200, 640, s)
    else:
        svg.text(52, 612, "Knowledge into action.", role="display", weight=600, size=64, fill=c("platinum"), ls=-1)
        s = 26
        view = View(330, 500, s)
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
        steps.append((z, lift, 2.4))  # landing
        z -= 2.4
    for zz, hh, dd in reversed(steps):
        ashlar(svg, view, Block(width, hh, dd, n=0), finish="true", translate=(0, 0, zz - dd + run), edge_opacity=.55)
    for gi, (a, b) in enumerate(groups):
        za, ha, _ = steps[a]
        zb, hb, _ = steps[b]
        p = view((-0.3, hb + 0.9, (za + zb) / 2))
        svg.text(p[0], p[1], ("DESIGN", "BUILD", "REFINE")[gi], role="mono", weight=500, size=26 if mobile else 22,
                 fill=c("iceBlue") if gi == 2 else c("silver"), anchor="end", ls=3)
    top = view((width / 2, lift, steps[-1][0] + run - 0.8))
    lx, ly = (600, 130) if mobile else (1120, 150)
    svg.add(f'<path d="M{fmt(top[0])} {fmt(top[1])} Q {fmt(top[0] + 60)} {fmt(ly + 10)} {fmt(lx - 18)} {fmt(ly + 8)}" fill="none" stroke="{c("iceBlue")}" stroke-opacity=".5" stroke-dasharray="2 7" stroke-linecap="round"/>')
    light(svg, lx, ly, orbits=(40, 66, 96) if mobile else (48, 80, 116))
    save(svg, "philosophy-mobile" if mobile else "philosophy")


def signature(mobile=False):
    W, H = (720, 300) if mobile else (1280, 260)
    svg = Svg(W, H, "AH monogram", "AH monogram drawn with a compass and a square, followed by three points.")
    svg.plate()
    cx, cy = (W / 2, H / 2)
    sc = 1.25 if mobile else 1.0
    svg.add(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(108 * sc)}" fill="none" stroke="{c("steel")}" stroke-dasharray="1 6"/>')
    svg.add(f'<line x1="{fmt(cx - 190 * sc)}" y1="{fmt(cy)}" x2="{fmt(cx + 190 * sc)}" y2="{fmt(cy)}" stroke="{c("steel")}" stroke-width=".8" class="nc"/>')
    monogram(svg, cx - 122 * sc, cy - 56 * sc, sc, stroke=3.2 * sc)
    save(svg, "signature-mobile" if mobile else "signature")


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
        identity_strip(mobile)
        blueprint(mobile)
        philosophy(mobile)
        signature(mobile)
    divider()
    for k, v in sorted(sizes.items()):
        print(f"{k:22s} {v / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
