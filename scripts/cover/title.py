"""Name, role and motto of the cover, rendered to transparent frames that are laid over the 3D render."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.anim import keyframes  # noqa: E402
from lib.motifs import monogram, three_dots  # noqa: E402
from lib.svgkit import Svg, fmt  # noqa: E402
from lib.tokens import c  # noqa: E402

NAME = "Alejandro Hau"
ROLE = "Software Engineering & AI Systems"
LOOP = 9.8                                   # must match T_END in render.c
HITS = [.6, 1.06, 1.52, 2.04, 2.34, 2.64, 2.94, 3.24, 3.64, 3.84, 4.04, 4.24, 4.44, 4.64, 4.84]  # and HT
GROUPS = [(.6, 0, 3), (2.04, 0, 5), (3.64, 0, 7)]
RESET = (8.3, 9.1)


def _type(svg, mobile):
    W = svg.w
    if mobile:
        tx, name_y, size, role_y, rule_y, motto_y, motto_size, x2 = 48, 736, 84, 794, 838, 896, 31, W - 48
        monogram(svg, tx, 616, 0.28, stroke=1.9)
    else:
        tx, name_y, size, role_y, rule_y, motto_y, motto_size, x2 = 72, 262, 96, 322, 376, 436, 28, 600
        monogram(svg, tx, 104, 0.26, stroke=1.8)
    nx = tx - 4
    svg.text(nx, name_y, NAME, role="display", weight=600, size=size, fill=c("platinum"), ls=-1.5)
    three_dots(svg, nx + size * .5 * len(NAME) + size * .1, name_y - size * .02, r=size * .045, gap=size * .15)
    svg.text(tx, role_y, ROLE, role="body", weight=400, size=32, fill=c("silver"))
    svg.add(f'<line x1="{tx}" y1="{rule_y}" x2="{x2}" y2="{rule_y}" stroke="{c("steel")}"/>')
    g = svg.linear([(0, c("digitalViolet"), None), (1, c("iceBlue"), None)], tx, 0, x2, 0, "userSpaceOnUse")
    bar = lambda v, o=1: f"opacity:{o};transform:scaleX({fmt(v)})"  # noqa: E731
    st = [(0, bar(0), None)]
    for i, t in enumerate(HITS):
        st += [(t, bar(i / len(HITS)), "out"), (t + .16, bar((i + 1) / len(HITS)), None)]
    k = keyframes(svg, st + [(RESET[0], bar(1), "drift"), (RESET[1], bar(1, 0), None), (LOOP, bar(0, 0), None)], LOOP, origin=f"{tx}px {rule_y}px", box="view-box")
    svg.add(f'<rect class="{k}" x="{tx}" y="{rule_y - 1.5}" width="{x2 - tx}" height="3" rx="1.5" fill="url(#{g})"/>')
    spans = []
    for word, t in (("Design", GROUPS[0][0]), ("Build", GROUPS[1][0]), ("Refine", GROUPS[2][0])):
        k1 = kd = ""
        if svg.animated:
            def stops(on, off):
                return [(0, off, None), (t - .1, off, "settle"), (t + .3, on, None), (RESET[0], on, "drift"), (RESET[1], off, None), (LOOP, off, None)]
            k1 = keyframes(svg, stops(f"fill:{c('platinum')}", f"fill:{c('mutedSteel')}"), LOOP)
            kd = keyframes(svg, stops(f"fill:{c('digitalViolet')}", f"fill:{c('steel')}"), LOOP)
        spans.append(f'<tspan class="{k1}" fill="{c("platinum")}">{word}</tspan><tspan class="{kd}" fill="{c("digitalViolet")}">.{"" if word == "Refine" else " "}</tspan>')
    svg.text(tx, motto_y, "Design. Build. Refine.", role="mono", weight=500, size=motto_size, ls=2)
    last = svg.body[-1]
    svg.body[-1] = last[: last.index(">") + 1] + "".join(spans) + "</text>"


def frames(mobile: bool, fps: int, out: pathlib.Path) -> None:
    """Needs Playwright with Chromium."""
    from playwright.sync_api import sync_playwright
    w, h = (720, 960) if mobile else (1280, 520)
    svg = Svg(w, h, NAME, ROLE, animated=True)
    _type(svg, mobile)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        page = p.chromium.launch().new_page(viewport={"width": w, "height": h})
        page.set_content("<style>body{margin:0;background:transparent}svg{display:block}</style>" + svg.render())
        page.wait_for_timeout(500)
        for f in range(round(LOOP * fps)):
            page.evaluate("t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})", f * 1000 / fps)
            page.screenshot(path=str(out / f"{f:04d}.png"), omit_background=True)
