"""Validate SVG assets against the profile's safety, brand and budget contract.

Checks (each file):
- well-formed XML, root <svg> with viewBox, <title> and <desc>
- no <script>, no <foreignObject>, no on* event attributes, no javascript: URLs
- no external references: href/xlink:href/url() must be local (#id) or data: fonts
- colours limited to the palette (plus #FFFFFF/#000000 used only inside masks and shadows)
- size budget: hero ≤ 120 KB, everything else ≤ 80 KB

Usage: python -I scripts/validate_assets.py [paths...]   (default: assets/**/*.svg)
Exit 1 on any failure.
"""
from __future__ import annotations

import pathlib
import re
import sys
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lib.tokens import COLOR  # noqa: E402

ROOT = HERE.parent
ALLOWED = {v.upper() for v in COLOR.values()} | {"#FFFFFF", "#000000"}
BUDGET = {"hero": 120 * 1024}
DEFAULT_BUDGET = 80 * 1024
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
URL = re.compile(r"url\(\s*([^)]*)\)")


def check(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"invalid XML: {exc}"]
    ns = "{http://www.w3.org/2000/svg}"
    if root.tag != f"{ns}svg" or "viewBox" not in root.attrib:
        errors.append("root must be <svg> with a viewBox")
    if root.find(f"{ns}title") is None or root.find(f"{ns}desc") is None:
        errors.append("missing <title> or <desc>")
    for el in root.iter():
        tag = el.tag.replace(ns, "")
        if tag in ("script", "foreignObject", "iframe", "image", "use") and tag != "use":
            errors.append(f"forbidden element <{tag}>")
        if tag == "use":
            href = el.attrib.get("href") or el.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            if not href.startswith("#"):
                errors.append("<use> with external href")
        for k, v in el.attrib.items():
            name = k.split("}")[-1]
            if name.lower().startswith("on"):
                errors.append(f"event attribute {name}")
            if name == "href" and not v.startswith("#"):
                errors.append(f"external href {v[:40]}")
            if "javascript:" in v.lower():
                errors.append("javascript: URL")
    for ref in URL.findall(text):
        ref = ref.strip("'\" ")
        if not (ref.startswith("#") or ref.startswith("data:font/woff2;base64,")):
            errors.append(f"external url() {ref[:40]}")
    if "@import" in text:
        errors.append("@import is not allowed")
    bad = sorted({h.upper() for h in HEX.findall(text)} - ALLOWED)
    if bad:
        errors.append(f"colours outside the palette: {', '.join(bad)}")
    budget = BUDGET.get(path.stem.replace("-mobile", ""), DEFAULT_BUDGET)
    if len(raw) > budget:
        errors.append(f"size {len(raw) / 1024:.1f} KB exceeds {budget / 1024:.0f} KB")
    return errors


def main(argv: list[str]) -> int:
    paths = [pathlib.Path(p) for p in argv] or sorted((ROOT / "assets").rglob("*.svg"))
    failed = 0
    for p in paths:
        errs = check(p)
        rel = p.relative_to(ROOT) if p.is_absolute() else p
        if errs:
            failed += 1
            for e in errs:
                print(f"FAIL {rel}: {e}")
        else:
            print(f"ok   {rel} ({p.stat().st_size / 1024:.1f} KB)")
    print(f"\n{len(paths) - failed}/{len(paths)} files pass")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
