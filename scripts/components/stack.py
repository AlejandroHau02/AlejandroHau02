"""Technology stack as a wall of cut stone, foundation first.

Once per loop the courses lift apart and settle back from the foundation up; each one lands with a little dust,
its category mark answers and light runs along it. Labels stay readable in every frame."""
from __future__ import annotations

from lib.anim import keyframes
from lib.motifs import three_dots
from lib.plate import Puff, Stone, heading, text_w
from lib.svgkit import Svg, fmt, pts
from lib.tokens import c

DUR = 8.0
COURSES = [  # bottom -> top
    ("Languages", "lang", ["TypeScript", "JavaScript", "Python", "Rust", "SQL"]),
    ("Infrastructure", "infra", ["Docker", "Linux", "Git", "GitHub Actions", "Coolify", "Nginx"]),
    ("Backend & Data", "data", ["Laravel", "Node.js", "PostgreSQL", "REST APIs"]),
    ("Frontend", "front", ["React", "Next.js", "HTML5", "CSS3"]),
    ("AI & Automation", "ai", ["n8n", "OpenAI API", "Gemini API"]),
    ("AI-assisted Dev", "assist", ["Claude", "Codex"]),
]
OPEN = .5       # the wall starts to open
SETTLE = 1.7    # the foundation comes back down
STEP = .3


def glyph(svg, kind, x, y, s, k):
    """Category mark centred on (x, y); it reacts when its course lands."""
    st = f'fill="none" stroke="{c("iceBlue")}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"'
    svg.add(f'<g transform="translate({fmt(x)} {fmt(y)}) scale({s})"><g class="{k}">')
    if kind == "infra":
        for j in range(3):
            yy = 7 - j * 7
            svg.add(f'<polygon points="{pts([(-11, yy), (0, yy - 5), (11, yy), (0, yy + 5)])}" {st}/>')
    elif kind == "lang":
        svg.add(f'<path d="M-5 -9L-12 0L-5 9M5 -9L12 0L5 9M2 -10L-2 10" {st}/>')
    elif kind == "data":
        svg.add(f'<ellipse cx="0" cy="-8" rx="10" ry="4" {st}/><path d="M-10 -8V8a10 4 0 0 0 20 0V-8M-10 0a10 4 0 0 0 20 0" {st}/>')
    elif kind == "front":
        svg.add(f'<rect x="-12" y="-10" width="24" height="20" rx="2" {st}/><path d="M-12 -4H12M-8 -7h.1M-4 -7h.1" {st}/>')
    elif kind == "ai":
        svg.add(f'<g {st}><circle cx="-8" cy="7" r="3.2"/><circle cx="8" cy="7" r="3.2"/><circle cx="0" cy="-8" r="3.2"/><path d="M-6.5 4L-1.5 -5M6.5 4L1.5 -5M-4.5 7H4.5"/></g>')
    else:
        three_dots(svg, 0, 7, r=3.6, gap=15)
    svg.add("</g></g>")


def build(mobile: bool, animated: bool) -> Svg:
    W = 720 if mobile else 1280
    size, bh, gap = (28, 66, 9) if mobile else (24, 58, 8)
    x0, x1 = (48, W - 60) if mobile else (338, W - 68)
    lift = 9 if mobile else 14
    rows, y = [], (222 if mobile else 212)
    for lv in range(len(COURSES) - 1, -1, -1):
        name, kind, items = COURSES[lv]
        lines = [items]
        if mobile:
            y += 46
            need = sum(text_w(i, size) + 44 for i in items)
            if need > x1 - x0:
                cut = (len(items) + 1) // 2
                lines = [items[:cut], items[cut:]]
        for j, line in enumerate(lines):
            rows.append((lv, j, name, kind, line, y))
            y += bh + gap
        y += 12 if mobile else 0
    base = y - gap - (12 if mobile else 0)
    H = int(base + 56)
    svg = Svg(W, H, "Technology stack", "Technologies laid as courses of stone, foundation first: " + "; ".join(f"{n}: {', '.join(i)}" for n, _, i in COURSES) + ".", animated=animated)
    svg.plate()
    heading(svg, 48 if mobile else 56, 88, "Technology stack", 46 if mobile else 42, DUR)
    stone, puff = Stone(svg), Puff(svg, DUR)
    svg.add(f'<path d="M{x0 - 16} {fmt(base + 1)}H{x1 + 24}" stroke="{c("edge")}" stroke-width="2"/>')
    g = svg.radial([(0, c("electricBlue"), .28), (1, c("electricBlue"), 0)])
    svg.add(f'<ellipse cx="{fmt((x0 + x1) / 2)}" cy="{fmt(base + 4)}" rx="{fmt((x1 - x0) * .52)}" ry="26" fill="url(#{g})"/>')
    landings = []
    for lv, j, name, kind, items, yy in sorted(rows, key=lambda r: (r[0], -r[1])):  # foundation first: upper stones overlap lower tops
        t = SETTLE + lv * STEP
        up = (lv + 1) * lift
        react = keyframes(svg, [(0, "transform:scale(1) rotate(0deg)", None), (t, "transform:scale(1) rotate(0deg)", "out"), (t + .18, "transform:scale(1.35) rotate(-12deg)", "drift"),
                                (t + .42, "transform:scale(.94) rotate(5deg)", "drift"), (t + .65, "transform:scale(1) rotate(0deg)", None), (DUR, "transform:scale(1) rotate(0deg)", None)], DUR)
        if j == 0:
            ly = yy - 24 if mobile else yy + bh / 2
            ride = keyframes(svg, [(0, 'transform:translateY(0)', None), (OPEN + (5 - lv) * .05, 'transform:translateY(0)', 'settle'), (OPEN + .75, f'transform:translateY({-up}px)', None),
                                   (t - .22, f'transform:translateY({-up}px)', 'in'), (t, 'transform:translateY(0)', None), (DUR, 'transform:translateY(0)', None)], DUR) if mobile else ''
            svg.add(f'<g class="{ride}">')
            glyph(svg, kind, x0 + 14 if mobile else 72, ly, 1.15 if mobile else 1.1, react)
            svg.text(x0 + 40 if mobile else 100, ly + (9 if mobile else 7), name, role="mono", weight=500, size=26 if mobile else 20, fill=c("silver"))
            svg.add("</g>")
        pad = (x1 - x0 - gap * (len(items) - 1) - sum(text_w(i, size) for i in items)) / len(items)
        x = x0
        for n, it in enumerate(items):
            w = text_w(it, size) + pad
            tb = t + n * .05
            tilt = (-1.3, 1.1, -.8, 1.4, -1, .9)[(n + lv) % 6]
            rest = "transform:translate(0,0) rotate(0deg)"
            k = keyframes(svg, [(0, rest, None), (OPEN + (5 - lv) * .05 + n * .03, rest, "settle"), (OPEN + .75, f"transform:translate(0,{-up}px) rotate({tilt if lv or n % 2 else 0}deg)", "drift"),
                                (tb - .22, f"transform:translate(0,{-up - 3}px) rotate({tilt / 2}deg)", "in"), (tb, rest, "out"), (tb + .08, "transform:translate(0,-3px) rotate(0deg)", "in"),
                                (tb + .16, rest, None), (DUR, rest, None)], DUR, origin="center", box="fill-box")
            gl = keyframes(svg, [(0, "opacity:0", None), (tb - .01, "opacity:0", None), (tb, "opacity:.38", "out"), (tb + .55, "opacity:0", None), (4.6 + lv * .1 + n * .1, "opacity:0", "drift"),
                                 (4.8 + lv * .1 + n * .1, "opacity:.2", "drift"), (5.3 + lv * .1 + n * .1, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
            stone.block(x, yy, w, bh, it, size, cls=k, glint=gl)
            landings.append((tb, x + w / 2, yy + bh, w * .8))
            x += w + gap
    for a in landings:
        puff.at(*a)
    return svg
