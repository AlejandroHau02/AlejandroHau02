"""Motion helpers: CSS keyframes and SMIL with the brand easing curves.

Conventions (see docs/MOTION_DESIGN.md):
- An element's *attributes* always hold its final, resting state. Animations only describe the
  journey; `prefers-reduced-motion` (or the static build) therefore shows the finished composition.
- Every helper is a no-op when the document is built static (svg.animated is False).
"""
from __future__ import annotations

import math

from .svgkit import Svg, fmt

EASE = {
    "chisel": "cubic-bezier(.7,0,.2,1)",
    "settle": "cubic-bezier(.2,.8,.2,1)",
    "drift": "cubic-bezier(.45,0,.55,1)",
    "out": "cubic-bezier(.16,1,.3,1)",
    "in": "cubic-bezier(.55,0,.9,.4)",
    "linear": "linear",
}
SPLINE = {
    "chisel": ".7 0 .2 1",
    "settle": ".2 .8 .2 1",
    "drift": ".45 0 .55 1",
    "out": ".16 1 .3 1",
    "linear": "0 0 1 1",
}


def keyframes(svg: Svg, stops, dur: float, *, delay: float = 0.0, once: bool = False,
              origin: str | None = None, box: str | None = None) -> str:
    """Register a keyframe animation and return the class to put on the element.

    stops: [(time_s, "css declarations", easing_to_next | None), ...] in seconds within one cycle.
    """
    if not svg.animated:
        return ""
    ts = svg.timescale
    stops = [(t * ts, d, e) for t, d, e in stops]
    dur, delay = dur * ts, delay * ts
    name = svg.uid("k")
    frames = []
    for t, decl, ease in stops:
        pct = min(100.0, max(0.0, t / dur * 100))
        tf = f";animation-timing-function:{EASE[ease]}" if ease else ""
        frames.append(f"{pct:.3f}%{{{decl}{tf}}}")
    svg.css.append(f"@keyframes {name}{{{''.join(frames)}}}")
    extra = (f"transform-origin:{origin};" if origin else "") + (f"transform-box:{box};" if box else "")
    count = "1" if once else "infinite"
    svg.css.append(f".{name}{{animation:{name} {fmt(dur)}s linear {fmt(delay)}s {count} both;{extra}}}")
    return name


def draw(svg: Svg, t0: float, t1: float, dur: float, *, hold_until: float | None = None, fade_out=None,
         ease: str = "settle", once: bool = False, delay: float = 0.0) -> str:
    """Stroke draw-on for elements with pathLength="1" and stroke-dasharray="1 1"."""
    stops = [(0, "stroke-dashoffset:1", None), (t0, "stroke-dashoffset:1", ease), (t1, "stroke-dashoffset:0", None)]
    if fade_out:
        a, b = fade_out
        stops += [(a, "stroke-dashoffset:0;opacity:1", "drift"), (b, "stroke-dashoffset:0;opacity:0", None),
                  (dur, "stroke-dashoffset:1;opacity:0", None)]
    else:
        stops += [(dur, "stroke-dashoffset:0", None)]
    return keyframes(svg, stops, dur, once=once, delay=delay)


def fade(svg: Svg, points, dur: float, *, once: bool = False, delay: float = 0.0, prop: str = "opacity") -> str:
    """points: [(time, value, easing_to_next|None)] for one numeric property."""
    return keyframes(svg, [(t, f"{prop}:{v}", e) for t, v, e in points], dur, once=once, delay=delay)


def smil_points(svg: Svg, frames, times, dur: float, eases, *, once: bool = True, begin: str = "0s") -> str:
    """<animate> of polygon points through frames (lists of (x, y)) at keyTimes in seconds."""
    if not svg.animated:
        return ""
    frames, times, eases = list(frames), [t * svg.timescale for t in times], list(eases)
    dur = dur * svg.timescale
    if times[-1] < dur:  # SMIL requires keyTimes to end at 1 for spline/linear modes: hold the last frame
        frames.append(frames[-1])
        times.append(dur)
        eases.append("linear")
    values = ";".join(" ".join(f"{fmt(x)},{fmt(y)}" for x, y in f) for f in frames)
    kt = ";".join(f"{t / dur:.4f}" for t in times)
    ks = ";".join(SPLINE[e] for e in eases)
    rep = 'fill="freeze"' if once else 'repeatCount="indefinite"'
    return (f'<animate attributeName="points" dur="{fmt(dur)}s" begin="{begin}" {rep} values="{values}" '
            f'keyTimes="{kt}" calcMode="spline" keySplines="{ks}"/>')


def polyline_length(points) -> list[float]:
    acc = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        acc.append(acc[-1] + math.hypot(x2 - x1, y2 - y1))
    return acc


def travel(svg: Svg, points, schedule, dur: float, *, r: float = 5, color: str, halo: bool = True, before=None) -> None:
    """A pulse that moves along a polyline with SMIL animateMotion.

    schedule: [(time_s, vertex_index_or_fraction)] — integers address vertices, floats are path fractions.
    The pulse is visible only between the first and last scheduled times.
    """
    if not svg.animated:
        return
    schedule = [(t * svg.timescale, w) for t, w in schedule]
    dur = dur * svg.timescale
    acc = polyline_length(points)
    total = acc[-1] or 1
    d = "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in points)
    kt, kp = [], []
    for t, where in schedule:
        frac = acc[where] / total if isinstance(where, int) else float(where)
        kt.append(t / dur)
        kp.append(frac)
    t0, t1 = schedule[0][0], schedule[-1][0]
    if kt[0] > 0:
        kt.insert(0, 0.0)
        kp.insert(0, kp[0])
    if kt[-1] < 1:
        kt.append(1.0)
        kp.append(kp[-1])
    vis_t = [0, max(0, t0 - .01), t0 + .15, t1 - .15, t1 + .01, dur]
    vis_v = [0, 0, 1, 1, 0, 0]
    vk = ";".join(f"{min(1, max(0, t / dur)):.4f}" for t in vis_t)
    vv = ";".join(str(v) for v in vis_v)
    motion = (f'<animateMotion dur="{fmt(dur)}s" repeatCount="indefinite" path="{d}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" '
              f'keyPoints="{";".join(f"{p:.4f}" for p in kp)}" calcMode="linear"/>')
    opac = f'<animate attributeName="opacity" dur="{fmt(dur)}s" repeatCount="indefinite" values="{vv}" keyTimes="{vk}"/>'
    glow = f'<circle r="{fmt(r * 2.4)}" fill="{color}" opacity=".2"/>' if halo else ""
    svg.add(f'<g class="smil" opacity="0">{glow}<circle r="{fmt(r)}" fill="{color}"/>{motion}{opac}</g>')
