"""Technology stack laid in courses (running bond). Micro-motion: once per 35 s the courses catch the
light from the foundation up, as if being laid; AI-assisted development stands beside the wall."""
from __future__ import annotations

from lib.anim import keyframes
from lib.motifs import three_dots
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 35.0
COURSES = [  # bottom -> top
    ("Languages", "lang", ["TypeScript", "JavaScript", "Python", "Rust", "SQL"]),
    ("Infrastructure & DevOps", "infra", ["Docker", "Linux", "Git", "GitHub Actions", "Coolify", "Nginx"]),
    ("Backend & Data", "data", ["Node.js", "PostgreSQL", "REST APIs"]),
    ("Frontend", "front", ["React", "Next.js", "HTML5", "CSS3"]),
    ("AI & Automation", "ai", ["n8n", "OpenAI API", "Gemini API"]),
]
BUTTRESS = ("AI-assisted Development", "assist", ["Claude", "Codex"])


def text_w(s, size, k=0.56):
    return len(s) * size * k


def glyph(svg, kind, x, y):
    col = c("iceBlue")
    st = f'fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"'
    if kind == "infra":
        for k in range(3):
            yy = y + 8 - k * 7
            svg.add(f'<polygon points="{pts([(x, yy), (x + 11, yy - 5), (x + 22, yy), (x + 11, yy + 5)])}" {st}/>')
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


def stone(svg, x, y, w, h, label, size, glow_cls):
    svg.add(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{h}" rx="2" fill="{c("darkSlate")}" stroke="{c("edge")}" stroke-opacity=".75"/>')
    svg.add(f'<line x1="{fmt(x + 2)}" y1="{fmt(y + 1.5)}" x2="{fmt(x + w - 2)}" y2="{fmt(y + 1.5)}" stroke="{c("iceBlue")}" stroke-opacity=".35"/>')
    if glow_cls:
        svg.add(f'<line class="smil {glow_cls}" x1="{fmt(x + 2)}" y1="{fmt(y + 1.5)}" x2="{fmt(x + w - 2)}" y2="{fmt(y + 1.5)}" stroke="{c("iceBlue")}" stroke-width="2.6" opacity="0"/>')
    svg.add(f'<line x1="{fmt(x + 2)}" y1="{fmt(y + h - 1.5)}" x2="{fmt(x + w - 2)}" y2="{fmt(y + h - 1.5)}" stroke="#000000" stroke-opacity=".35"/>')
    svg.text(x + w / 2, y + h / 2 + size * 0.36, label, role="body", weight=500, size=size, fill=c("platinum"), anchor="middle")


def build(mobile: bool, animated: bool) -> Svg:
    W = 720 if mobile else 1280
    item, bh, gap, pad = (28, 66, 8, 40) if mobile else (23, 56, 8, 36)
    label_size = 24 if mobile else 20
    x0 = 48 if mobile else 56
    wall_x1 = W - 48 if mobile else 1000
    plan, y = [], 120
    courses_top_down = list(reversed(COURSES))
    for idx, (name, g, items) in enumerate(courses_top_down):
        level = len(COURSES) - 1 - idx  # 0 = foundation
        plan.append(("label", (name, g), y + label_size, level))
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
            plan.append(("row", (row, (idx + r_i) % 2), y, level))
            y += bh + gap
        y += 14
    wall_bottom = y - 10
    if mobile:
        y = wall_bottom + 40
        plan.append(("label", BUTTRESS[:2], y + label_size, len(COURSES)))
        y += label_size + 16
        plan.append(("row", (BUTTRESS[2], 0), y, len(COURSES)))
        y += bh + 30
    H = int((y if mobile else wall_bottom) + 80)
    svg = Svg(W, H, "Technology stack laid in courses",
              "Technologies laid as courses of stone, foundation first: " + "; ".join(f"{n}: {', '.join(i)}" for n, _, i in COURSES) +
              f"; beside the wall, {BUTTRESS[0]}: {', '.join(BUTTRESS[2])}.", animated=animated)
    svg.plate()
    three_dots(svg, x0 + 6, 66, r=2.6, gap=9)
    svg.text(x0 + 24, 72, "LAID IN COURSES · FOUNDATION FIRST", role="mono", weight=500, size=26 if mobile else 20, fill=c("iceBlue"), ls=3)

    def glow(level):
        t = 1.0 + level * 0.55
        return keyframes(svg, [(0, "opacity:0", None), (t, "opacity:0", "out"), (t + .35, "opacity:1", None),
                               (t + 1.6, "opacity:0", None), (DUR, "opacity:0", None)], DUR)

    for kind, payload, yy, level in plan:
        if kind == "label":
            name, g = payload
            glyph(svg, g, x0, yy - 8)
            svg.text(x0 + 36, yy, name.upper(), role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        else:
            row, offset = payload
            x = x0 + (34 if offset and not mobile else 0)
            k = glow(level)
            for it in row:
                w = text_w(it, item) + pad
                stone(svg, x, yy, w, bh, it, item, k)
                x += w + gap
    right = wall_x1 if not mobile else W - 48
    svg.add(f'<line x1="{x0}" y1="{fmt(wall_bottom)}" x2="{right}" y2="{fmt(wall_bottom)}" stroke="{c("edge")}" stroke-width="2"/>')
    hatch = "".join(f'<line x1="{fmt(x + 10)}" y1="{fmt(wall_bottom + 2)}" x2="{fmt(x)}" y2="{fmt(wall_bottom + 14)}"/>' for x in range(x0, right - 10, 14))
    svg.add(f'<g stroke="{c("steel")}" stroke-width="1">{hatch}</g>')
    if not mobile:
        bx0, bx1 = 1050, W - 56
        name, g, items = BUTTRESS
        svg.add(f'<line x1="{bx0 - 25}" y1="110" x2="{bx0 - 25}" y2="{fmt(wall_bottom)}" stroke="{c("steel")}" stroke-dasharray="2 6"/>')
        glyph(svg, g, bx0, 140)
        svg.text(bx0, 186, "AI-ASSISTED", role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        svg.text(bx0, 212, "DEVELOPMENT", role="mono", weight=500, size=label_size, fill=c("silver"), ls=1)
        yy, k = 236, glow(len(COURSES))
        for it in items:
            stone(svg, bx0, yy, bx1 - bx0, bh, it, item, k)
            yy += bh + gap
    return svg
