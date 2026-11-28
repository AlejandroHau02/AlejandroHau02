"""Design tokens loaded from assets/branding/palette.json (single source of truth)."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PALETTE_PATH = ROOT / "assets" / "branding" / "palette.json"

_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))

COLOR: dict[str, str] = _data["color"]
ROLE: dict[str, str] = {k: COLOR[v] for k, v in _data["role"].items()}
CONTRIB_SCALE: list[tuple[str, float]] = [(COLOR[n], float(op)) for n, op in _data["contributionScale"]]
GITHUB_CANVAS: dict[str, str] = _data["githubCanvas"]
MOTION = _data["motion"]
GEOMETRY = _data["geometry"]
TYPE = _data["type"]


def c(name: str) -> str:
    """Return a palette colour by token name (raises KeyError on unknown tokens)."""
    return COLOR[name]
