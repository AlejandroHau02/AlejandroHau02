"""Build every profile asset in two flavours: animated (assets/animations) and static (assets/static).

Usage:
  python -I scripts/build_assets.py [--calendar snapshot.json]

The static flavour is the resting frame of each animation; README <picture> elements serve it to visitors
who prefer reduced motion. Builds are deterministic: running twice produces identical files.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from components import blueprint, flow, focus, hero, philosophy, signature, stack  # noqa: E402
from lib import activity  # noqa: E402

ROOT = HERE.parent
OUT = {True: ROOT / "assets" / "animations", False: ROOT / "assets" / "static"}
METRICS = ROOT / "assets" / "metrics"

COMPONENTS = {
    "hero": hero.build,
    "focus": focus.build,
    "blueprint": blueprint.build,
    "flow": flow.build,
    "stack": stack.build,
    "philosophy": philosophy.build,
    "signature": signature.build,
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--calendar", help="GraphQL response with data.user.contributionsCollection.contributionCalendar")
    args = ap.parse_args()
    pending = []  # render everything first; write only if every asset rendered
    for animated in (True, False):
        out = OUT[animated]
        for name, fn in COMPONENTS.items():
            for mobile in (False, True):
                fname = f"{name}{'-mobile' if mobile else ''}.svg"
                pending.append((out / fname, animated, fn(mobile, animated)))
        for mobile in (False, True):
            fname = f"divider{'-mobile' if mobile else ''}.svg"
            pending.append((out / fname, animated, signature.divider(mobile, animated)))
        if args.calendar:
            cal = json.loads(pathlib.Path(args.calendar).read_text(encoding="utf-8"))
            cal = cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            for mobile in (False, True):
                fname = f"activity{'-mobile' if mobile else ''}{'' if animated else '-static'}.svg"
                pending.append((METRICS / fname, animated, activity.build(cal, mobile, animated)))
    rendered = [(path, animated, svg.render()) for path, animated, svg in pending]
    for path, animated, data in rendered:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8", newline="\n")
        print(f"{'anim  ' if animated else 'static'} {path.name:26s} {len(data.encode()) / 1024:6.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
