"""Minimal, dependency-free SVG builder for GitHub-safe, self-contained assets.

Guarantees by construction: no scripts, no event handlers, no external references,
fonts embedded as subset WOFF2 data URIs, palette colours only (validated later).
"""
from __future__ import annotations

import base64
import random
from collections import defaultdict
from xml.sax.saxutils import escape

from . import fonts
from .tokens import c

COMPACT_CSS = ".oc{display:none}@media (max-width:600px){.nc{display:none}.oc{display:inline}}"
# Reduced motion: CSS animations stop on their resting state (attributes hold the final frame),
# SMIL layers (.smil) are hidden and their static twins (.rm) are shown.
MOTION_CSS = (".rm{display:none}@media (prefers-reduced-motion: reduce){*{animation:none!important}"
              ".smil{display:none!important}.rm{display:inline!important}}")


def fmt(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pts(points) -> str:
    return " ".join(f"{fmt(x)},{fmt(y)}" for x, y in points)


def attr(**kw) -> str:
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        out.append(f'{k.rstrip("_").replace("_", "-")}="{escape(str(v), {chr(34): "&quot;"})}"')
    return " ".join(out)


class Svg:
    def __init__(self, width: int, height: int, title: str, desc: str = "", animated: bool = False):
        self.w, self.h = width, height
        self.animated = animated
        self.timescale = 1.0  # multiplies every time in lib.anim helpers (design seconds -> real seconds)
        self.fixed_chars: str | None = None  # data-driven assets pin their glyph set
        self.title, self.desc = title, desc
        self.defs: list[str] = []
        self.css: list[str] = [COMPACT_CSS] + ([MOTION_CSS] if animated else [])
        self.body: list[str] = []
        self.font_chars: dict[tuple[str, int], set[str]] = defaultdict(set)
        self._n = 0

    # -- primitives ---------------------------------------------------------
    def uid(self, prefix: str) -> str:
        self._n += 1
        return f"{prefix}{self._n}"

    def add(self, markup: str) -> None:
        self.body.append(markup)

    def el(self, tag: str, **kw) -> None:
        self.body.append(f"<{tag} {attr(**kw)}/>")

    def text(self, x, y, s, *, role="body", weight=400, size=20, fill=None, anchor=None,
             ls=None, cls=None, opacity=None, raw=False) -> None:
        fill = fill or c("silver")
        self.font_chars[(role, weight)].update(s)
        family = f"me-{role}-{weight}, {fonts.FAMILIES[role]!r}, " + (
            "ui-monospace, monospace" if role == "mono" else "system-ui, sans-serif")
        content = s if raw else escape(s)
        self.body.append(
            f'<text {attr(x=fmt(x), y=fmt(y), font_family=family.replace(chr(39), ""), font_weight=weight, font_size=size, fill=fill, text_anchor=anchor, letter_spacing=ls, class_=cls, opacity=opacity)}>{content}</text>')

    def spans(self, x, y, parts, *, role="body", weight=400, size=20, anchor=None, ls=None, cls=None) -> None:
        """Single text line made of differently coloured runs: parts = [(text, fill), ...]."""
        inner = "".join(f'<tspan fill="{fill}">{escape(s)}</tspan>' for s, fill in parts)
        self.text(x, y, "".join(s for s, _ in parts), role=role, weight=weight, size=size,
                  anchor=anchor, ls=ls, cls=cls)
        last = self.body[-1]
        self.body[-1] = last[: last.index(">") + 1] + inner + "</text>"

    def plate(self, rx: int = 22, fill: str | None = None, stroke: str | None = None) -> None:
        self.el("rect", x=0.75, y=0.75, width=self.w - 1.5, height=self.h - 1.5, rx=rx,
                fill=fill or c("midnight"), stroke=stroke or c("edge"), stroke_width=1.5)

    # -- reusable defs --------------------------------------------------------
    def grain(self, opacity: float = 0.5, freq: float = 0.85, seed: int = 7) -> str:
        fid = self.uid("grain")
        self.defs.append(
            f'<filter id="{fid}" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" seed="{seed}"/>'
            f'<feColorMatrix values="0 0 0 0 .64  0 0 0 0 .69  0 0 0 0 .77  0 0 0 {opacity} 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
        return fid

    def grain_pattern(self, *, seed: int = 5, size: int = 16, n: int = 24, color: str | None = None) -> str:
        """Cheap stone grain as a tiled pattern (no filter), safe on morphing or fading layers."""
        rnd = random.Random(seed)
        pid = self.uid("gp")
        color = color or c("silver")
        dots = "".join(f'<rect x="{rnd.uniform(0, size):.1f}" y="{rnd.uniform(0, size):.1f}" width="1.1" height="1.1" opacity="{rnd.uniform(.2, .7):.2f}"/>'
                       for _ in range(n))
        self.defs.append(f'<pattern id="{pid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse"><g fill="{color}">{dots}</g></pattern>')
        return pid

    def glow(self, std: float = 8) -> str:
        fid = self.uid("glow")
        self.defs.append(
            f'<filter id="{fid}" x="-400%" y="-400%" width="900%" height="900%"><feGaussianBlur stdDeviation="{std}" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
        return fid

    def linear(self, stops, x1=0, y1=0, x2=0, y2=1, units=None) -> str:
        gid = self.uid("lg")
        s = "".join(f'<stop offset="{o}" stop-color="{col}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>"
                    for o, col, op in stops)
        self.defs.append(f'<linearGradient {attr(id=gid, x1=x1, y1=y1, x2=x2, y2=y2, gradientUnits=units)}>{s}</linearGradient>')
        return gid

    def radial(self, stops, cx=0.5, cy=0.5, r=0.5, units=None) -> str:
        gid = self.uid("rg")
        s = "".join(f'<stop offset="{o}" stop-color="{col}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>"
                    for o, col, op in stops)
        self.defs.append(f'<radialGradient {attr(id=gid, cx=cx, cy=cy, r=r, gradientUnits=units)}>{s}</radialGradient>')
        return gid

    # -- output -----------------------------------------------------------------
    def _font_css(self) -> str:
        rules = []
        for (role, weight), chars in sorted(self.font_chars.items()):
            if self.fixed_chars is not None:
                missing = set(chars) - set(self.fixed_chars)
                if missing:
                    raise ValueError(f"glyphs outside the pinned charset: {''.join(sorted(missing))!r}")
                chars = set(self.fixed_chars)
            data = base64.b64encode(fonts.subset_woff2(role, weight, "".join(chars))).decode()
            rules.append(f"@font-face{{font-family:me-{role}-{weight};src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{weight}}}")
        return "".join(rules)

    def render(self) -> str:
        style = self._font_css() + "".join(self.css)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>\n'
            f"<style>{style}</style>\n<defs>{''.join(self.defs)}</defs>\n" + "\n".join(self.body) + "\n</svg>\n")

    def save(self, path) -> int:
        data = self.render()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8", newline="\n")
        return len(data.encode())
