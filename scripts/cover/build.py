"""Build the animated cover (3D render + title) as WebP. Slow: about 10-15 minutes per version on two cores.

Usage:  python scripts/cover/build.py [desktop|mobile]
Needs:  gcc, Pillow, Playwright with Chromium, and network access for the fonts. Not used by CI.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

import planes
import title

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[1] / "assets" / "cover"
#            width height  cx   cy   unit fps  file
VERSIONS = {"desktop": (1280, 520, 985, 272, 78, 25, "cover"), "mobile": (720, 960, 360, 318, 84, 20, "cover-mobile")}
STILL = 7.2  # seconds: the finished stone, measured


def main(which: str) -> None:
    w, h, cx, cy, unit, fps, name = VERSIONS[which]
    n = round(title.LOOP * fps)
    work = pathlib.Path(tempfile.mkdtemp(prefix="cover-"))
    (work / "f").mkdir()
    planes.write(work / "planes.h")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", f"-I{work}", "-o", work / "render", HERE / "render.c", "-lm"], check=True)
    cores = os.cpu_count() or 1
    jobs = [subprocess.Popen([work / "render", *map(str, (w, h, cx, cy, unit, fps, k, n, cores))], cwd=work) for k in range(cores)]
    title.frames(which == "mobile", fps, work / "t")
    if any(j.wait() for j in jobs):
        raise SystemExit("render failed")
    frames = []
    for i in range(n):
        base = Image.open(work / "f" / f"{i:04d}.ppm").convert("RGBA")
        frames.append(Image.alpha_composite(base, Image.open(work / "t" / f"{i:04d}.png").convert("RGBA")).convert("RGB"))
    OUT.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUT / f"{name}.webp", save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, quality=62, method=4, kmin=4, kmax=7)
    frames[round(STILL * fps)].save(OUT / f"{name}-static.webp", quality=88, method=6)
    print(f"{name}: {(OUT / f'{name}.webp').stat().st_size / 1e6:.1f} MB; working files in {work}")


if __name__ == "__main__":
    for v in sys.argv[1:] or VERSIONS:
        main(v)
