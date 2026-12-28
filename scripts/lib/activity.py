"""GitHub Activity plate, built from the public contribution calendar.

Every day is a block of stone whose height is its number of contributions. Motion: a light crosses the year and
lifts each busy week in passing; heights and colours never change, so the data reads the same at every frame.
Built by scripts/generate_activity.py (daily workflow, see docs/AUTOMATION.md)."""
from __future__ import annotations

import datetime
import re
import string

from .anim import keyframes
from .plate import Puff, heading
from .svgkit import Svg, fmt
from .tokens import c

DUR = 7.0
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# Fixed glyph set: the subset (and therefore the output bytes) never depends on the data, and CI never
# needs the network (the subsets are pinned in assets/branding/fonts).
CHARSET = string.ascii_letters + string.digits + " .,·–-+*’:/()"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class CalendarError(ValueError):
    pass


def validate(calendar: dict) -> None:
    """Reject malformed API data before it reaches the drawing code."""
    weeks = calendar.get("weeks") if isinstance(calendar, dict) else None
    if not isinstance(weeks, list) or not weeks:
        raise CalendarError("calendar has no weeks")
    for w in weeks:
        days = w.get("contributionDays") if isinstance(w, dict) else None
        if not isinstance(days, list) or not days:
            raise CalendarError("week without days")
        for d in days:
            if not isinstance(d, dict) or not DATE.match(str(d.get("date", ""))):
                raise CalendarError(f"bad date {d!r:.60}")
            try:
                datetime.date.fromisoformat(d["date"])
            except ValueError:
                raise CalendarError(f"impossible date {d['date']!r}") from None
            n = d.get("contributionCount")
            if not isinstance(n, int) or isinstance(n, bool) or n < 0 or n > 100000:
                raise CalendarError(f"bad count {n!r}")
            if d.get("contributionLevel") not in LEVEL:
                raise CalendarError(f"bad level {d.get('contributionLevel')!r:.40}")


def _weekday(date: str) -> int:
    return (datetime.date.fromisoformat(date).weekday() + 1) % 7  # Sunday = 0


def summarize(calendar: dict) -> dict:
    validate(calendar)
    weeks = calendar["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    months: dict[str, int] = {}
    bounds: dict[int, tuple[int, int]] = {}
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
        lv = LEVEL[d["contributionLevel"]]
        lo, hi = bounds.get(lv, (10 ** 9, 0))
        bounds[lv] = (min(lo, d["contributionCount"]), max(hi, d["contributionCount"]))
    first = datetime.date.fromisoformat(days[0]["date"])
    last = datetime.date.fromisoformat(days[-1]["date"])
    return {
        "weeks": weeks, "days": days, "total": sum(d["contributionCount"] for d in days),
        "active_days": sum(1 for d in days if d["contributionCount"]),
        "active_weeks": sum(1 for w in weeks if any(d["contributionCount"] for d in w["contributionDays"])),
        "streak": best, "months": months, "bounds": bounds,
        "span": f"{first.day} {NAMES[first.month - 1]} {first.year} – {last.day} {NAMES[last.month - 1]} {last.year}",
        "partial": {k for k, d in ((first.strftime("%Y-%m"), first), (last.strftime("%Y-%m"), last))
                    if not (d == first and d.day == 1) and not (d == last and (d + datetime.timedelta(days=1)).day == 1)},
    }


def alt_text(sm: dict) -> str:
    peak = max(sm["months"], key=sm["months"].get)
    return (f"{sm['total']:,} contributions from {sm['span']}: {sm['active_days']} active days, {sm['active_weeks']} of "
            f"{len(sm['weeks'])} weeks active, longest streak {sm['streak']} days. Busiest month "
            f"{NAMES[int(peak[5:7]) - 1]} {peak[:4]} with {sm['months'][peak]} contributions.")


def build(calendar: dict, mobile: bool, animated: bool) -> Svg:
    sm = summarize(calendar)
    weeks = sm["weeks"][-26:] if mobile else sm["weeks"]
    W, H = (720, 850) if mobile else (1280, 620)
    svg = Svg(W, H, "GitHub activity", alt_text(sm), animated=animated)
    svg.fixed_chars = CHARSET
    svg.plate()
    heading(svg, 48 if mobile else 56, 88, "GitHub activity", 46 if mobile else 42, DUR)
    # oblique ground plane: weeks run right and down, weekdays run left and down
    (wx, wy), (dx, dy) = ((21.5, 6.2), (-12, 9)) if mobile else ((20, 5.4), (-11, 8.4))
    ox, oy = (140, 282) if mobile else (142, 226)
    tall = 120 if mobile else 128
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1) or 1

    def at(w, d, z=0.0):
        return ox + w * wx + d * dx, oy + w * wy + d * dy - z

    glow = svg.radial([(0, c("electricBlue"), .26), (.6, c("deepViolet"), .08), (1, c("deepViolet"), 0)])
    mid = at(len(weeks) * .62, 3.5)
    svg.add(f'<ellipse cx="{fmt(mid[0])}" cy="{fmt(mid[1])}" rx="{fmt(W * .46)}" ry="{fmt(H * .24)}" fill="url(#{glow})"/>')
    path = lambda *ps: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "Z"  # noqa: E731
    e = .1
    floor, bars, last_month = [], [], None
    for wi, w in enumerate(weeks):
        d0 = w["contributionDays"][0]["date"]
        if d0[:7] != last_month and int(d0[8:]) <= 7:
            x, y = at(wi, 7.9)
            svg.text(x - 8, y + 14, NAMES[int(d0[5:7]) - 1], role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))
            last_month = d0[:7]
        row = []
        for d in w["contributionDays"]:
            k, n, lv = _weekday(d["date"]), d["contributionCount"], LEVEL[d["contributionLevel"]]
            floor.append(path(at(wi + e, k + e), at(wi + 1 - e, k + e), at(wi + 1 - e, k + 1 - e), at(wi + e, k + 1 - e)))
            if n:
                z = 7 + tall * (n / peak) ** .72
                A, B, C_, D = (at(wi + e, k + e, z), at(wi + 1 - e, k + e, z), at(wi + 1 - e, k + 1 - e, z), at(wi + e, k + 1 - e, z))
                b, cc, dd = at(wi + 1 - e, k + e), at(wi + 1 - e, k + 1 - e), at(wi + e, k + 1 - e)
                row.append(f'<path class="r{lv}" d="{path(B, C_, cc, b)}"/><path class="f{lv}" d="{path(D, C_, cc, dd)}"/><path class="t{lv}" d="{path(A, B, C_, D)}"/>')
        bars.append(row)
    svg.add(f'<path d="{"".join(floor)}" fill="{c("deepNavy")}" stroke="{c("steel")}" stroke-width=".7"/>')
    tops = {1: c("steel"), 2: c("deepViolet"), 3: c("electricBlue"), 4: c("iceBlue")}
    fronts = {1: c("darkSlate"), 2: c("steel"), 3: c("deepViolet"), 4: c("electricBlue")}
    sides = {1: c("deepNavy"), 2: c("darkSlate"), 3: c("steel"), 4: c("deepViolet")}
    svg.css.append("".join(f".t{k}{{fill:{tops[k]}}}.f{k}{{fill:{fronts[k]}}}.r{k}{{fill:{sides[k]}}}" for k in tops)
                   + f'.bar path{{stroke:{c("iceBlue")};stroke-opacity:.35;stroke-width:.7;stroke-linejoin:round}}')
    # each busy week is lifted as the light passes and set down again with a little dust
    puff = Puff(svg, DUR, 20)
    svg.add('<g class="bar">')
    lands = []
    for wi, row in enumerate(bars):
        if not row:
            continue
        t = .7 + 3.0 * wi / len(bars)
        rest = "transform:translateY(0)"
        k = keyframes(svg, [(0, rest, None), (t, rest, "out"), (t + .32, "transform:translateY(-22px)", "in"), (t + .6, rest, "out"), (t + .7, "transform:translateY(-3px)", "in"), (t + .8, rest, None), (DUR, rest, None)], DUR)
        svg.add(f'<g class="{k}">{"".join(row)}</g>')
        if len(row) >= 4:
            lands.append((t + .6, *at(wi + .5, 7.1)))
    svg.add("</g>")
    for t, x, y in lands[-16:]:
        puff.at(t, x, y, 10)
    if animated:
        band = svg.linear([(0, c("iceBlue"), 0), (.8, c("iceBlue"), .2), (1, c("iceBlue"), 0)], 0, 0, 1, 0)
        a0, a1, b1, b0 = at(-4, 0, tall * .55), at(0, 0, tall * .55), at(0, 7), at(-4, 7)
        sx, sy = len(weeks) * wx, len(weeks) * wy
        k = keyframes(svg, [(0, "opacity:0;transform:translate(0,0)", None), (.5, "opacity:0;transform:translate(0,0)", None), (.8, f"opacity:1;transform:translate({fmt(sx * .04)}px,{fmt(sy * .04)}px)", "linear"),
                            (3.8, f"opacity:1;transform:translate({fmt(sx)}px,{fmt(sy)}px)", "linear"), (4.1, f"opacity:0;transform:translate({fmt(sx * 1.05)}px,{fmt(sy * 1.05)}px)", None), (DUR, "opacity:0;transform:translate(0,0)", None)], DUR)
        svg.add(f'<g class="smil {k}" opacity="0"><path d="{path(a0, a1, b1, b0)}" fill="url(#{band})"/></g>')

    # totals, on the quiet side of the slope
    stats = [(f"{sm['total']:,}", "contributions"), (f"{sm['streak']}", "day longest streak"), (f"{sm['active_days']}", "active days"),
             (f"{sm['active_weeks']}/{len(sm['weeks'])}", "active weeks")]
    if mobile:
        cols, y0, gx, gy, ns, ls = 48, 610, 320, 98, 52, 26
    else:
        cols, y0, gx, gy, ns, ls = 56, 474, 250, 82, 46, 20
    for i, (num, lab) in enumerate(stats):
        x, y = cols + (i % 2) * gx, y0 + (i // 2) * gy
        t = 1.0 + i * .35
        k = keyframes(svg, [(0, f"fill:{c('platinum')}", None), (t, f"fill:{c('platinum')}", "out"), (t + .25, f"fill:{c('iceBlue')}", "drift"), (t + 1.2, f"fill:{c('platinum')}", None), (DUR, f"fill:{c('platinum')}", None)], DUR)
        svg.text(x, y, num, role="display", weight=500, size=ns, fill=c("platinum"), ls=-1, cls=k or None)
        svg.text(x, y + ls + 8, lab, role="mono", weight=400, size=ls, fill=c("silver"))
    note = "Last 26 weeks shown" if mobile else sm["span"]
    svg.text(W - (48 if mobile else 56), H - 32 if mobile else 84, note, role="mono", weight=400, size=22 if mobile else 19, fill=c("mutedSteel"), anchor="end")
    return svg
