"""Check README.md composition: asset paths, alt text, <picture> variants, heading order, payload.

Usage: python -I scripts/check_readme.py [README.md] [--online]   Exit 1 on any failure.
--online also checks that the metrics plates are served by raw.githubusercontent.com as SVG.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
# the only external images allowed: plates published daily by the workflow on the `metrics` branch
METRICS_URL = "https://raw.githubusercontent.com/AlejandroHau02/AlejandroHau02/metrics/"
METRICS_FILES = {"activity.svg", "activity-mobile.svg", "activity-static.svg", "activity-mobile-static.svg"}
REQUIRED_MEDIA = [
    "(max-width: 767px) and (prefers-reduced-motion: reduce)",
    "(prefers-reduced-motion: reduce)",
    "(max-width: 767px)",
]


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    path = pathlib.Path(args[0]) if args else ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    refs = (re.findall(r"""(?:src|srcset)=["']([^"']+)["']""", text)  # HTML attributes, either quote
            + re.findall(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)", text))          # Markdown images
    try:  # exact-case existence, as GitHub serves it (the local filesystem may be case-insensitive)
        tracked = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines())
    except (OSError, subprocess.CalledProcessError):
        tracked = None
    for ref in refs:
        if ref.startswith(METRICS_URL):
            if ref[len(METRICS_URL):] not in METRICS_FILES:
                errors.append(f"unknown metrics file {ref}")
            elif "--online" in argv:
                try:
                    with urllib.request.urlopen(urllib.request.Request(ref, method="HEAD"), timeout=20) as r:  # noqa: S310
                        if r.status != 200 or "image/svg+xml" not in r.headers.get("content-type", ""):
                            errors.append(f"metrics file not served as SVG: {ref}")
                except urllib.error.URLError as exc:
                    errors.append(f"metrics file unreachable ({exc}): {ref}")
        elif re.match(r"^[a-z]+:", ref, re.I) or ref.startswith("//"):
            errors.append(f"external reference {ref}")
        elif not (ROOT / ref).is_file() or (tracked is not None and ref not in tracked):
            errors.append(f"missing or untracked file (exact case) {ref}")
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
        total = sum((ROOT / f).stat().st_size for f in set(files) if not f.startswith(METRICS_URL) and (ROOT / f).is_file())
        print(f"payload {name:16s} {len(set(files)):2d} files {total / 1024:7.1f} KB (+ activity plate from metrics)")
    print(f"{len(refs)} references · {len(pictures)} pictures · headings {levels}")
    for e in errors:
        print("FAIL", e)
    print("README OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
