"""WOFF2 subsets for the three brand families (SIL OFL 1.1).

Lookup order for a (role, weight, charset) subset:
1. assets/branding/fonts/  — pinned, committed subsets (used by data-driven assets such as the activity
   plate, whose charset is fixed so CI never needs the network and output stays deterministic);
2. .cache/fonts/           — local build cache;
3. Google Fonts CSS2 API (`text=` subsetting) — local builds only.
Set ME_FONTS_OFFLINE=1 to forbid step 3 (CI): a missing subset then fails loudly.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import re
import tempfile
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / ".cache" / "fonts"
PINNED = ROOT / "assets" / "branding" / "fonts"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0 Safari/537.36"

FAMILIES = {
    "display": "Space Grotesk",
    "body": "Inter",
    "mono": "JetBrains Mono",
}


class FontUnavailable(RuntimeError):
    pass


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
        return resp.read()


def _valid(data: bytes) -> bool:
    return len(data) > 64 and data[:4] == b"wOF2"


def _atomic_write(path: pathlib.Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".part")
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def subset_name(role: str, weight: int, chars: str) -> str:
    chars = "".join(sorted(set(chars) | {" "}))
    key = hashlib.sha1(f"{FAMILIES[role]}|{weight}|{chars}".encode()).hexdigest()[:16]
    return f"{role}-{weight}-{key}.woff2"


def subset_woff2(role: str, weight: int, chars: str) -> bytes:
    family = FAMILIES[role]
    chars = "".join(sorted(set(chars) | {" "}))
    name = subset_name(role, weight, chars)
    for base in (PINNED, CACHE):
        f = base / name
        if f.exists():
            data = f.read_bytes()
            if _valid(data):
                return data
    if os.environ.get("ME_FONTS_OFFLINE") == "1":
        raise FontUnavailable(f"subset {name} for {family} {weight} is not pinned and network fetching is disabled")
    query = urllib.parse.urlencode({"family": f"{family}:wght@{weight}", "text": chars})
    css = _get(f"https://fonts.googleapis.com/css2?{query}").decode()
    match = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)
    if not match:
        raise FontUnavailable(f"no font URL returned for {family} {weight}")
    data = _get(match.group(1))
    if not _valid(data):
        raise FontUnavailable(f"unexpected font payload for {family} {weight}")
    _atomic_write(CACHE / name, data)
    return data


def pin(role: str, weight: int, chars: str) -> pathlib.Path:
    """Copy a subset into the committed directory (used for data-driven assets)."""
    data = subset_woff2(role, weight, chars)
    dest = PINNED / subset_name(role, weight, chars)
    _atomic_write(dest, data)
    return dest
