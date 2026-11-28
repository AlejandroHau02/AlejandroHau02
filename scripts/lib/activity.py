"""GitHub Activity plate, built from the public contribution calendar.

Motion: a reading line crosses the year (calendar and monthly bars) with a faint trailing band; each monthly
total brightens as it is read. Cell colours never change, so the data reads the same at every frame.
Built by scripts/generate_activity.py (daily workflow, see docs/AUTOMATION.md)."""
from __future__ import annotations

import datetime
import re
import string

from .anim import keyframes
from .motifs import three_dots
from .svgkit import Svg, fmt
from .tokens import CONTRIB_SCALE, c

DUR = 6.0
SCAN = (0.6, 3.6)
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


def _fill(level: int) -> str:
    col, op = CONTRIB_SCALE[level]
    return f'fill="{col}"' + (f' fill-opacity="{op}"' if op < 1 else "")


def build(calendar: dict, mobile: bool, animated: bool) -> Svg:
    sm = summarize(calendar)
    weeks = sm["weeks"][-26:] if mobile else sm["weeks"]
    W = 720 if mobile else 1280
    cell, g = (20, 5) if mobile else (15, 4)
    grid_w = len(weeks) * (cell + g) - g
    gx = (W - grid_w) / 2
    gy = (330 if mobile else 220) + 40
    H = gy + 7 * (cell + g) + (390 if mobile else 330)
    svg = Svg(W, H, "GitHub activity", alt_text(sm), animated=animated)
    svg.fixed_chars = CHARSET
    svg.plate()
    three_dots(svg, 62, 66, r=2.6, gap=9)
    svg.text(80, 72, (sm["span"].upper() if mobile else "CONTRIBUTIONS · " + sm["span"].upper()), role="mono", weight=500, size=24 if mobile else 20, fill=c("iceBlue"), ls=3)
    num, word = c("platinum"), c("silver")
    w_total = len(sm["weeks"])
    if mobile:
        lines = [[(f"{sm['total']:,}", num), (" contributions", word)], [(f"{sm['active_days']}", num), (" active days", word)],
                 [(f"{sm['active_weeks']}", num), (f" of {w_total} weeks active", word)], [(f"{sm['streak']}", num), ("-day longest streak", word)]]
    else:
        lines = [[(f"{sm['total']:,}", num), (" contributions  ·  ", word), (f"{sm['active_days']}", num), (" active days", word)],
                 [(f"{sm['active_weeks']}", num), (f" of {w_total} weeks active  ·  longest streak ", word), (f"{sm['streak']}", num), (" days", word)]]
    for k, parts in enumerate(lines):
        svg.spans(56, (140 if mobile else 136) + k * (46 if mobile else 48), parts, role="display", weight=500, size=36)

    last_month = None
    cells = []
    for wi, w in enumerate(weeks):
        d0 = w["contributionDays"][0]["date"]
        if d0[:7] != last_month and int(d0[8:]) <= 7:
            svg.text(gx + wi * (cell + g), gy - 14, NAMES[int(d0[5:7]) - 1], role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))
            last_month = d0[:7]
        for d in w["contributionDays"]:
            cells.append(f'<rect x="{fmt(gx + wi * (cell + g))}" y="{fmt(gy + _weekday(d["date"]) * (cell + g))}" width="{cell}" height="{cell}" rx="3" {_fill(LEVEL[d["contributionLevel"]])}/>')
    svg.add("<g>" + "".join(cells) + "</g>")

    ly = gy + 7 * (cell + g) + 22
    lsize = 22 if mobile else 18
    if mobile:
        svg.text(gx, ly + cell - 2, "LAST 26 WEEKS", role="mono", weight=400, size=lsize, fill=c("mutedSteel"))
    step = 96 if mobile else 84
    lx = gx + grid_w - 5 * step + 12
    for k in range(5):
        lo, hi = sm["bounds"].get(k, (0, 0))
        if k == 0:
            lab = "0"
        elif k not in sm["bounds"]:
            lab = "–"  # no day reached this level in the window
        else:
            lab = f"{lo}" if lo == hi else (f"{lo}+" if k == 4 else f"{lo}–{hi}")
        svg.add(f'<rect x="{fmt(lx + k * step)}" y="{ly}" width="{cell}" height="{cell}" rx="3" {_fill(k)}/>')
        svg.text(lx + k * step + cell + 6, ly + cell - 2, lab, role="mono", weight=400, size=lsize, fill=c("mutedSteel"))

    keys = list(sm["months"])[-6:] if mobile else list(sm["months"])
    by = ly + (100 if mobile else 84)
    slot = grid_w / len(keys)
    peak = max(sm["months"][k] for k in keys) or 1
    t0, t1 = SCAN
    for k, key in enumerate(keys):
        v = sm["months"][key]
        hgt = 4 + 96 * v / peak if v else 0  # a month without contributions draws no bar
        x = gx + k * slot + slot * .2
        lvl = 4 if v == peak else 3 if v >= peak * .4 else 2 if v >= peak * .1 else 1
        if v:
            svg.add(f'<rect x="{fmt(x)}" y="{fmt(by + 100 - hgt)}" width="{fmt(slot * .6)}" height="{fmt(hgt)}" {_fill(lvl)}/>')
        t_read = t0 + (t1 - t0) * ((x + slot * .3 - gx) / grid_w)
        kk = keyframes(svg, [(0, f"fill:{c('silver')}", None), (t_read - .1, f"fill:{c('silver')}", "out"), (t_read + .15, f"fill:{c('platinum')}", None),
                             (t_read + .7, f"fill:{c('platinum')}", "drift"), (t_read + 1.4, f"fill:{c('silver')}", None), (DUR, f"fill:{c('silver')}", None)], DUR)
        svg.text(x + slot * .3, by + 100 - hgt - 10, f"{v}", role="mono", weight=500, size=22 if mobile else 20, fill=c("silver"), anchor="middle", cls=kk or None)
        lab = NAMES[int(key[5:7]) - 1] + (f" ’{key[2:4]}" if k in (0, len(keys) - 1) and not mobile else "") + ("*" if key in sm["partial"] else "")
        svg.text(x + slot * .3, by + 132, lab, role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"), anchor="middle")
    svg.text(56, H - 30, "Monthly totals · * partial month" + ("" if mobile else " · public contribution calendar"), role="mono", weight=400, size=22 if mobile else 18, fill=c("mutedSteel"))

    if animated:  # the reading line and its faint wake, over calendar and bars
        band = svg.linear([(0, c("iceBlue"), 0), (1, c("iceBlue"), 0.14)], 0, 0, 1, 0)
        top_y, bot_y = gy - 30, by + 110
        k = keyframes(svg, [(0, "transform:translateX(0px);opacity:0", None), (t0 - .3, "transform:translateX(0px);opacity:0", "out"),
                            (t0, "transform:translateX(0px);opacity:1", "linear"), (t1, f"transform:translateX({fmt(grid_w)}px);opacity:1", "out"),
                            (t1 + .4, f"transform:translateX({fmt(grid_w)}px);opacity:0", None), (DUR, f"transform:translateX({fmt(grid_w)}px);opacity:0", None)], DUR)
        svg.add(f'<g class="smil {k}" opacity="0"><rect x="{fmt(gx - 70)}" y="{fmt(top_y)}" width="70" height="{fmt(bot_y - top_y)}" fill="url(#{band})"/>'
                f'<line x1="{fmt(gx)}" y1="{fmt(top_y)}" x2="{fmt(gx)}" y2="{fmt(bot_y)}" stroke="{c("iceBlue")}" stroke-width="1.4" stroke-opacity=".8"/></g>')
    return svg
