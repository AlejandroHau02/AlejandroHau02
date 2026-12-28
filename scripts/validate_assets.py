"""Validate SVG assets against the profile's safety, brand, motion and budget contract.

Safety (checked on the *parsed* document, so entities and case tricks do not hide anything):
- well-formed XML; no DOCTYPE / ENTITY declarations, processing instructions or comments
- every element is in the SVG namespace and on an allowlist (no script, foreignObject, image, use, set, ...)
- no on* attributes; href only to local fragments; <animate> may only target points/opacity
- in <style>: no backslash escapes, no @import, url() only to #fragments or data:font/woff2
Brand:
- colour-bearing properties (attributes and CSS) use palette hex, none, transparent or url(#id);
  #FFFFFF only inside <mask>/<defs>, #000000 (shadow) anywhere
Motion contract:
- animated files carry the reduced-motion block; SMIL elements live under an ancestor with class "smil"
- SMIL keyTimes start at 0, end at 1, never decrease and match values / keyPoints / keySplines counts
- static files (assets/static, *-static.svg) contain no @keyframes and no SMIL
Budget: activity ≤ 120 KB (it grows with the number of active days), everything else ≤ 90 KB.

Usage: python -I scripts/validate_assets.py [paths...]   (default: assets/**/*.svg). Exit 1 on any failure.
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
SVG = "{http://www.w3.org/2000/svg}"
PALETTE = {v.upper() for v in COLOR.values()}
ALLOWED_TAGS = {"svg", "title", "desc", "style", "defs", "g", "rect", "circle", "ellipse", "line", "polyline", "polygon",
                "path", "text", "tspan", "linearGradient", "radialGradient", "stop", "pattern", "mask", "clipPath", "marker",
                "filter", "feTurbulence", "feColorMatrix", "feComposite", "feGaussianBlur", "feMerge", "feMergeNode",
                "animate", "animateMotion", "mpath"}
SMIL_TAGS = {"animate", "animateMotion"}
ANIMATABLE = {"points", "opacity"}
COLOR_PROPS = {"fill", "stroke", "stop-color", "flood-color", "lighting-color", "color"}
BUDGET = {"activity": 120 * 1024}
DEFAULT_BUDGET = 90 * 1024
HEX = re.compile(r"^#[0-9a-f]{6}$", re.I)
CSS_DECL = re.compile(r"(?<![\w-])(fill|stroke|stop-color|flood-color|lighting-color|color)\s*:\s*([^;}]+)", re.I)
CSS_URL = re.compile(r"url\(\s*([^)]*)\)", re.I)
MOTION_MARK = "prefers-reduced-motion"


def _color_ok(value: str, *, white_ok: bool) -> str | None:
    v = value.strip()
    if v.lower() in ("none", "transparent", "currentcolor") or v.lower().startswith("url(#"):
        return None
    if HEX.match(v):
        u = v.upper()
        if u in PALETTE or u == "#000000" or (u == "#FFFFFF" and white_ok):
            return None
        return f"colour {v} outside the palette" + ("" if u != "#FFFFFF" else " (white allowed only in masks/defs)")
    return f"colour value {v!r} is not a palette hex"


def _keytimes(el, tag) -> list[str]:
    errs = []
    kt = el.attrib.get("keyTimes")
    if kt is None:
        return errs
    try:
        times = [float(x) for x in kt.split(";")]
    except ValueError:
        return ["keyTimes not numeric"]
    if abs(times[0]) > 1e-6 or abs(times[-1] - 1) > 1e-6:
        errs.append(f"<{tag}> keyTimes must start at 0 and end at 1")
    if any(b < a for a, b in zip(times, times[1:])):
        errs.append(f"<{tag}> keyTimes decrease")
    for attr in ("values", "keyPoints"):
        if attr in el.attrib and len(el.attrib[attr].split(";")) != len(times):
            errs.append(f"<{tag}> {attr} count != keyTimes count")
    if el.attrib.get("calcMode") == "spline":
        ks = el.attrib.get("keySplines", "")
        if len([x for x in ks.split(";") if x.strip()]) != len(times) - 1:
            errs.append(f"<{tag}> keySplines count != keyTimes - 1")
    return errs


def check(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        return ["DOCTYPE/ENTITY declarations are not allowed"]
    # the parser drops processing instructions and comments, so check the raw text
    if "<?" in re.sub(r"^\s*<\?xml\s[^>]*\?>", "", text):  # only the XML declaration itself is allowed
        errors.append("processing instructions are not allowed (e.g. xml-stylesheet)")
    if "<!--" in text:
        errors.append("comments are not allowed")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"invalid XML: {exc}"]
    if root.tag != f"{SVG}svg" or "viewBox" not in root.attrib:
        errors.append("root must be <svg> with a viewBox")
    if root.find(f"{SVG}title") is None or root.find(f"{SVG}desc") is None:
        errors.append("missing <title> or <desc>")
    static = path.parent.name == "static" or path.stem.endswith("-static")

    parents: dict = {}
    for p in root.iter():
        for ch in p:
            parents[ch] = p

    def ancestors(el):
        while el in parents:
            el = parents[el]
            yield el

    styles = []
    smil_count = 0
    for el in root.iter():
        if not isinstance(el.tag, str) or not el.tag.startswith(SVG):
            errors.append(f"element outside the SVG namespace: {el.tag}")
            continue
        tag = el.tag[len(SVG):]
        if tag not in ALLOWED_TAGS:
            errors.append(f"element <{tag}> is not allowed")
            continue
        in_mask = any(a.tag in (f"{SVG}mask", f"{SVG}defs") for a in ancestors(el))
        for k, v in el.attrib.items():
            name = k.split("}")[-1]
            if name.lower().startswith("on"):
                errors.append(f"event attribute {name}")
            if name == "href" and not v.startswith("#"):
                errors.append(f"external href {v[:40]}")
            if "javascript:" in v.lower().replace(" ", ""):
                errors.append("javascript: URL")
            if name in COLOR_PROPS and tag not in SMIL_TAGS:  # SMIL fill="freeze" is timing, not colour
                e = _color_ok(v, white_ok=in_mask)
                if e:
                    errors.append(f"<{tag} {name}>: {e}")
            for ref in CSS_URL.findall(v):
                if not ref.strip("'\" ").startswith("#"):
                    errors.append(f"external url() in attribute {name}")
            if name == "style":
                styles.append(v)
        if tag == "style":
            styles.append("".join(el.itertext()))
        if tag in SMIL_TAGS:
            smil_count += 1
            if tag == "animate" and el.attrib.get("attributeName") not in ANIMATABLE:
                errors.append(f"<animate> may not target {el.attrib.get('attributeName')!r}")
            if not any("smil" in (a.attrib.get("class") or "").split() for a in ancestors(el)):
                errors.append(f"<{tag}> outside a .smil layer (reduced motion would not hide it)")
            errors += _keytimes(el, tag)
    css = "\n".join(styles)
    if "\\" in css:
        errors.append("backslash escapes are not allowed in CSS")
    if "@import" in css.lower():
        errors.append("@import is not allowed")
    for ref in CSS_URL.findall(css):
        r = ref.strip("'\" ")
        if not (r.startswith("#") or r.lower().startswith("data:font/woff2;base64,")):
            errors.append(f"external url() in CSS {r[:40]}")
    for prop, value in CSS_DECL.findall(css):
        e = _color_ok(value, white_ok=False)
        if e:
            errors.append(f"CSS {prop}: {e}")
    has_keyframes = "@keyframes" in css
    if static and (has_keyframes or smil_count):
        errors.append("static asset contains animation")
    if not static and (has_keyframes or smil_count) and MOTION_MARK not in css:
        errors.append("animated asset lacks the reduced-motion block")
    budget = BUDGET.get(path.stem.replace("-mobile", "").replace("-static", ""), DEFAULT_BUDGET)
    if len(raw) > budget:
        errors.append(f"size {len(raw) / 1024:.1f} KB exceeds {budget / 1024:.0f} KB")
    return errors


def main(argv: list[str]) -> int:
    paths = [pathlib.Path(p).resolve() for p in argv] or sorted((ROOT / "assets").rglob("*.svg"))
    failed = 0
    for p in paths:
        errs = check(p)
        try:
            rel = p.relative_to(ROOT)
        except ValueError:
            rel = p
        if errs:
            failed += 1
            for e in sorted(set(errs)):
                print(f"FAIL {rel}: {e}")
        else:
            print(f"ok   {rel} ({p.stat().st_size / 1024:.1f} KB)")
    print(f"\n{len(paths) - failed}/{len(paths)} files pass")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
