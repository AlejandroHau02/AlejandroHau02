"""Shared plate furniture: animated headings, stone blocks and dust, in the language of the cover."""
from __future__ import annotations

from .anim import keyframes
from .svgkit import Svg, fmt, pts
from .tokens import c


def text_w(s: str, size: float, k: float = 0.56) -> float:
    return sum(.3 if ch in "il.,' ·I" else .62 if ch in "mwMW" else .5 for ch in s) * size * k / .5


def heading(svg: Svg, x: float, y: float, label: str, size: int, loop: float, *, t: float = .2) -> None:
    """Section title cut in stone: a light crosses the letters while the rule below is drawn."""
    keep, svg.timescale, loop = svg.timescale, 1.0, loop * svg.timescale  # always in real seconds
    svg.text(x, y, label, role="display", weight=500, size=size, fill=c("platinum"), ls=-.5)
    w = text_w(label, size)
    ry = y + size * .42
    g = svg.linear([(0, c("digitalViolet"), None), (1, c("iceBlue"), None)])
    svg.defs[-1] = svg.defs[-1].replace('x1="0" y1="0" x2="0" y2="1"', 'x1="0" y1="0" x2="1" y2="0"')
    k = keyframes(svg, [(0, "transform:scaleX(1)", None), (t, "transform:scaleX(1)", "in"), (t + .35, "transform:scaleX(.06)", "chisel"),
                        (t + 1.3, "transform:scaleX(1)", None), (loop, "transform:scaleX(1)", None)], loop, origin=f"{fmt(x)}px 0px", box="view-box")
    svg.add(f'<rect class="{k}" x="{fmt(x)}" y="{fmt(ry)}" width="{fmt(size * 2.2)}" height="3" rx="1.5" fill="url(#{g})"/>')
    if svg.animated:
        band = svg.linear([(0, "#FFFFFF", 0), (.5, "#FFFFFF", 1), (1, "#FFFFFF", 0)], 0, 0, 1, 0)
        mask, bw = svg.uid("hm"), size * 2.4
        k = keyframes(svg, [(0, "transform:translateX(0)", None), (t + .2, "transform:translateX(0)", "drift"),
                            (t + 1.6, f"transform:translateX({fmt(w + bw * 2)}px)", None), (loop, f"transform:translateX({fmt(w + bw * 2)}px)", None)], loop)
        svg.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="{fmt(x - 10)}" y="{fmt(y - size * 1.2)}" width="{fmt(w + 60)}" height="{fmt(size * 1.7)}">'
                        f'<rect class="{k}" x="{fmt(x - bw)}" y="{fmt(y - size * 1.2)}" width="{fmt(bw)}" height="{fmt(size * 1.7)}" fill="url(#{band})"/></mask>')
        svg.add(f'<g class="smil" mask="url(#{mask})">')
        svg.text(x, y, label, role="display", weight=500, size=size, fill=c("iceBlue"), ls=-.5)
        svg.add("</g>")
    svg.timescale = keep


class Stone:
    """Front-lit blocks with a polished top, as in the finished stone of the cover."""

    def __init__(self, svg: Svg):
        self.svg = svg
        self.front = svg.linear([(0, c("steel"), None), (.5, c("darkSlate"), None), (1, c("deepNavy"), None)], 0, 0, .15, 1)
        self.top = svg.linear([(0, c("deepViolet"), None), (.5, c("electricBlue"), None), (1, c("iceBlue"), None)], 0, 0, 1, 0)
        self.side = svg.linear([(0, c("deepViolet"), None), (1, c("deepNavy"), None)], 0, 0, 0, 1)
        self.grain = svg.grain_pattern(seed=5, size=43, n=46)

    def block(self, x, y, w, h, label, size, *, cls="", glint="", depth=11):
        """x, y, w, h describe the front face; the polished top and side recede up and to the right."""
        d = depth
        s = self.svg
        s.add(f'<g class="{cls}">' if cls else "<g>")
        s.add(f'<polygon points="{pts([(x, y), (x + d, y - d * .7), (x + w + d, y - d * .7), (x + w, y)])}" fill="url(#{self.top})"/>'
              f'<polygon points="{pts([(x + w, y), (x + w + d, y - d * .7), (x + w + d, y + h - d * .7), (x + w, y + h)])}" fill="url(#{self.side})"/>'
              f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#{self.front})"/>'
              f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#{self.grain})" opacity=".22"/>'
              f'<path d="M{fmt(x)} {fmt(y + h)}V{fmt(y)}H{fmt(x + w)}V{fmt(y + h)}" fill="none" stroke="{c("iceBlue")}" stroke-opacity=".5" stroke-width="1.2"/>')
        if glint:
            s.add(f'<rect class="smil {glint}" opacity="0" x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{c("iceBlue")}"/>')
        ty = y + h / 2 + size * .36
        s.text(x + w / 2, ty - 1.6, label, role="body", weight=500, size=size, fill="#000000", anchor="middle", opacity=.55)
        s.text(x + w / 2, ty, label, role="body", weight=500, size=size, fill=c("platinum"), anchor="middle")
        s.add("</g>")


class Puff:
    """A breath of dust when something lands; every use shares one keyframe set."""

    def __init__(self, svg: Svg, loop: float, r: float = 26):
        self.svg, self.loop, self.r = svg, loop, r
        self.fill = svg.radial([(0, c("silver"), .6), (.45, c("silver"), .25), (1, c("silver"), 0)])
        off = "opacity:0;transform:translate(0,0) scale(.3)"
        self.cls = [keyframes(svg, [(0, off, None), (.001, "opacity:.9;transform:translate(0,0) scale(.35)", "out"), (.4, f"opacity:.6;transform:translate({dx * .6}px,-4px) scale(1)", "linear"),
                                    (1.1, f"opacity:0;transform:translate({dx}px,-13px) scale(1.7)", None), (loop, off, None)], loop) for dx in (-26, 26)]

    def at(self, t: float, x: float, y: float, w: float = 0) -> None:
        if not self.svg.animated:
            return
        for cls, px in zip(self.cls, (x - w / 2, x + w / 2)):
            self.svg.add(f'<g class="smil" transform="translate({fmt(px)} {fmt(y)})"><ellipse class="{cls}" style="animation-delay:{fmt(t - self.loop)}s" opacity="0" rx="{fmt(self.r)}" ry="{fmt(self.r * .5)}" fill="url(#{self.fill})"/></g>')
