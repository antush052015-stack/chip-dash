#!/usr/bin/env python3
"""Builds both ROMs into dist/."""
import pathlib

from chipdash import level
from chipdash.engine import build

ROOT = pathlib.Path(__file__).parent
JUMP = ([0, 1, 1, 0] + [2] * 16)[:16]  # per column: 1 up, 0 level, 2 down
TARGETS = {1: "chip_dash_chip8.ch8", 2: "chip_dash_superchip.ch8"}


def main():
    data = level.load(ROOT / "levels" / "stereo_madness.txt")
    (ROOT / "dist").mkdir(exist_ok=True)
    for scale, name in TARGETS.items():
        rom = build(data, scale, JUMP)[0]
        if len(rom) > 3584:
            raise SystemExit(f"{name}: {len(rom)} bytes, the limit is 3584")
        (ROOT / "dist" / name).write_bytes(rom)
        print(f"{name}: {len(rom)} bytes")


if __name__ == "__main__":
    main()
