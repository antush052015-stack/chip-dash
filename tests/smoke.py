#!/usr/bin/env python3
import pathlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root / "build.py")], check=True)
for name in ("chip_dash_chip8.ch8", "chip_dash_superchip.ch8"):
    size = (root / "dist" / name).stat().st_size
    assert 0 < size <= 3584, (name, size)
print("ok")
