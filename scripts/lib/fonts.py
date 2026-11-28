"""WOFF2 subsets for the three brand families (SIL OFL 1.1).

Subsets contain only the glyphs an SVG actually uses (typically 2-6 KB). They are fetched
at build time from the Google Fonts CSS2 API (`text=` parameter) and cached under
.cache/fonts so rebuilds are offline and deterministic. Runs locally only, never in CI.
"""
from __future__ import annotations

import hashlib
import pathlib
import re
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / ".cache" / "fonts"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0 Safari/537.36"

FAMILIES = {
    "display": "Space Grotesk",
    "body": "Inter",
    "mono": "JetBrains Mono",
}


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
        return resp.read()


def subset_woff2(role: str, weight: int, chars: str) -> bytes:
    family = FAMILIES[role]
    chars = "".join(sorted(set(chars) | {" "}))
    key = hashlib.sha1(f"{family}|{weight}|{chars}".encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / f"{role}-{weight}-{key}.woff2"
    if cached.exists():
        return cached.read_bytes()
    query = urllib.parse.urlencode({"family": f"{family}:wght@{weight}", "text": chars})
    css = _get(f"https://fonts.googleapis.com/css2?{query}").decode()
    match = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)
    if not match:
        raise RuntimeError(f"no font URL returned for {family} {weight}")
    data = _get(match.group(1))
    if data[:4] != b"wOF2":
        raise RuntimeError(f"unexpected font payload for {family} {weight}")
    cached.write_bytes(data)
    return data
