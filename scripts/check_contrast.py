"""WCAG 2.x contrast table for the palette roles that carry text or meaning.

Usage: python -I scripts/check_contrast.py [--markdown]
Exit code 1 if any required pair falls below its threshold.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib.tokens import COLOR, GITHUB_CANVAS  # noqa: E402


def luminance(hex_color: str) -> float:
    rgb = [int(hex_color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# (foreground, background, minimum, usage)
CHECKS = [
    ("platinum", "midnight", 4.5, "display and headings"),
    ("silver", "midnight", 4.5, "body text on plates"),
    ("mutedSteel", "midnight", 4.5, "annotations and labels"),
    ("iceBlue", "midnight", 4.5, "mono eyebrows, dimension labels"),
    ("electricBlue", "midnight", 3.0, "accent strokes and bars"),
    ("digitalViolet", "midnight", 4.5, "motto separators, dots"),
    ("deepViolet", "midnight", 3.0, "graphic accents only (never text)"),
    ("platinum", "deepNavy", 4.5, "node and block labels"),
    ("mutedSteel", "deepNavy", 4.5, "node sublabels"),
    ("platinum", "darkSlate", 4.5, "stack block labels"),
    ("mutedSteel", "darkSlate", 3.0, "large text only on slate"),
    ("edge", "@light", 3.0, "plate outline on GitHub light"),
    ("edge", "@dark", 3.0, "plate outline on GitHub dark"),
    ("edge", "@darkDimmed", 2.0, "plate outline on GitHub dark dimmed (plate fill still separates)"),
    ("midnight", "@light", 3.0, "plate silhouette on GitHub light"),
]


def resolve(name: str) -> str:
    return GITHUB_CANVAS[name[1:]] if name.startswith("@") else COLOR[name]


def main() -> int:
    md = "--markdown" in sys.argv
    failed = 0
    if md:
        print("| Foreground | Background | Ratio | Min | Use |\n|---|---|---|---|---|")
    for fg, bg, minimum, use in CHECKS:
        r = ratio(resolve(fg), resolve(bg))
        ok = r >= minimum
        failed += not ok
        bg_label = f"GitHub {bg[1:]}" if bg.startswith("@") else bg
        if md:
            print(f"| `{fg}` | `{bg_label}` | {r:.2f}:1 | {minimum}:1 {'pass' if ok else 'FAIL'} | {use} |")
        else:
            print(f"{'OK ' if ok else 'LOW'} {fg:>13} on {bg_label:<18} {r:5.2f}:1 (min {minimum}) {use}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
