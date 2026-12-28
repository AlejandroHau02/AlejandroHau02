"""Featured project: two separate stones, Claude Code and Codex, are set on one base, SYNCODE."""
from __future__ import annotations

from lib.anim import keyframes
from lib.plate import Puff, Stone, heading
from lib.svgkit import Svg, fmt
from lib.tokens import c

DUR = 7.0
LAND = (2.0, 2.45)
LINES = ("One engineering standard for", "Claude Code and Codex, installed", "safely from a desktop app.")
TECH = "Python · Rust · Tauri"


def build(mobile: bool, animated: bool) -> Svg:
    W, H = (720, 640) if mobile else (1280, 340)
    svg = Svg(W, H, "Featured project: SYNCODE", " ".join(LINES) + f" Built with {TECH}.", animated=animated)
    svg.plate()
    if mobile:
        tx, ty, ts, ly, lh, ls = 48, 92, 54, 170, 42, 29
        bx, by, bw, bh, th, size = 60, 500, 580, 84, 76, 30
        svg.text(tx, ly + lh * 3 + 14, TECH, role="mono", weight=500, size=26, fill=c("iceBlue"))
    else:
        tx, ty, ts, ly, lh, ls = 56, 98, 54, 172, 36, 25
        bx, by, bw, bh, th, size = 664, 206, 530, 78, 68, 28
        svg.text(tx, ly + lh * 3 + 14, TECH, role="mono", weight=500, size=21, fill=c("iceBlue"))
    heading(svg, tx, ty, "SYNCODE", ts, DUR)
    for i, line in enumerate(LINES):
        svg.text(tx, ly + i * lh, line, role="body", weight=400, size=ls, fill=c("silver"))

    stone, puff = Stone(svg), Puff(svg, DUR, 34)
    glow = svg.radial([(0, c("electricBlue"), .34), (.6, c("deepViolet"), .1), (1, c("deepViolet"), 0)])
    svg.add(f'<ellipse cx="{fmt(bx + bw / 2)}" cy="{fmt(by + bh)}" rx="{fmt(bw * .62)}" ry="42" fill="url(#{glow})"/>')
    rest = "transform:translate(0,0) rotate(0deg)"
    last = LAND[1]
    # the base answers when both stones are in place
    kb = keyframes(svg, [(0, rest, None), (LAND[0], rest, "out"), (LAND[0] + .07, "transform:translate(0,3px) rotate(0deg)", "drift"), (LAND[0] + .22, rest, None),
                         (last, rest, "out"), (last + .07, "transform:translate(0,3px) rotate(0deg)", "drift"), (last + .22, rest, None), (DUR, rest, None)], DUR)
    gb = keyframes(svg, [(0, "opacity:0", None), (last, "opacity:0", None), (last + .02, "opacity:.42", "out"), (last + 1.1, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
    stone.block(bx, by, bw, bh, "One standard", size, cls=kb, glint=gb, depth=16)
    gap = 14
    w = (bw - gap) / 2
    for i, label in enumerate(("Claude Code", "Codex")):
        x, y, t, s = bx + i * (w + gap), by - th - 1, LAND[i], -1 if i == 0 else 1
        away = f"transform:translate({s * 16}px,-34px) rotate({s * 3}deg)"
        k = keyframes(svg, [(0, rest, None), (.5 + i * .12, rest, "settle"), (1.2 + i * .12, away, "drift"), (t - .26, f"transform:translate({s * 12}px,-38px) rotate({s * 2}deg)", "in"),
                            (t, rest, "out"), (t + .09, "transform:translate(0,-4px) rotate(0deg)", "in"), (t + .18, rest, None), (DUR, rest, None)], DUR, origin="center", box="fill-box")
        g = keyframes(svg, [(0, "opacity:0", None), (t - .01, "opacity:0", None), (t, "opacity:.4", "out"), (t + .6, "opacity:0", None), (4.6 + i * .2, "opacity:0", "drift"),
                            (4.9 + i * .2, "opacity:.2", "drift"), (5.5 + i * .2, "opacity:0", None), (DUR, "opacity:0", None)], DUR)
        stone.block(x, y, w, th, label, size, cls=k, glint=g, depth=16)
        puff.at(t, x + w / 2, by, w * .7)
    if not mobile:
        a = keyframes(svg, [(0, "transform:translate(0,0)", None), (.6, "transform:translate(7px,-7px)", "drift"), (1.4, "transform:translate(0,0)", None)], 1.4)
        svg.add(f'<path class="{a}" d="M1194 78L1220 52M1196 52H1220V76" fill="none" stroke="{c("iceBlue")}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg
