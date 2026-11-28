"""Check README.md composition: asset paths, alt text, <picture> variants, heading order, payload.

Usage: python -I scripts/check_readme.py [README.md]   Exit 1 on any failure.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQUIRED_MEDIA = [
    "(max-width: 600px) and (prefers-reduced-motion: reduce)",
    "(prefers-reduced-motion: reduce)",
    "(max-width: 600px)",
]


def main(argv: list[str]) -> int:
    path = pathlib.Path(argv[0]) if argv else ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    refs = re.findall(r'(?:src|srcset)="([^"]+)"', text)
    for ref in refs:
        if re.match(r"^[a-z]+:", ref, re.I) or ref.startswith("//"):
            errors.append(f"external reference {ref}")
        elif not (ROOT / ref).is_file():
            errors.append(f"missing file {ref}")
    for img in re.findall(r"<img\b[^>]*>", text):
        if 'alt="' not in img:
            errors.append(f"<img> without alt: {img[:60]}")
        if re.search(r'\sheight="', img):
            errors.append("<img> sets height (GitHub turns it into max-height)")
    pictures = re.findall(r"<picture>(.*?)</picture>", text, re.S)
    for pic in pictures:
        media = re.findall(r'<source media="([^"]+)"', pic)
        missing = [m for m in REQUIRED_MEDIA if m not in media]
        if missing:
            errors.append(f"<picture> missing sources {missing}: {pic.strip()[:70]}")
        if media != [m for m in REQUIRED_MEDIA if m in media]:
            errors.append("<picture> sources out of order (most specific first)")
    levels = [len(h) for h in re.findall(r"^(#{1,6})\s", text, re.M)]
    for a, b in zip(levels, levels[1:]):
        if b > a + 1:
            errors.append(f"heading level jumps from h{a} to h{b}")
    # payload per scenario: what a visitor actually downloads
    scenarios = {"desktop": [], "mobile": [], "desktop reduced": [], "mobile reduced": []}
    for pic in pictures:
        src = dict(re.findall(r'<source media="([^"]+)" srcset="([^"]+)"', pic))
        img = re.search(r'<img [^>]*src="([^"]+)"', pic).group(1)
        scenarios["desktop"].append(img)
        scenarios["mobile"].append(src.get(REQUIRED_MEDIA[2], img))
        scenarios["desktop reduced"].append(src.get(REQUIRED_MEDIA[1], img))
        scenarios["mobile reduced"].append(src.get(REQUIRED_MEDIA[0], img))
    for name, files in scenarios.items():
        total = sum((ROOT / f).stat().st_size for f in set(files) if (ROOT / f).is_file())
        print(f"payload {name:16s} {len(set(files)):2d} files {total / 1024:7.1f} KB")
    print(f"{len(refs)} references · {len(pictures)} pictures · headings {levels}")
    for e in errors:
        print("FAIL", e)
    print("README OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
