# CHIP DASH

A CHIP-8 and SUPER-CHIP port of a Geometry Dash demake for the Atari 2600. Level: Stereo Madness, with cube and ship parts, portals and three coins.

## Play
Download a ROM from [Releases](../../releases).

| File | For |
|---|---|
| `chip_dash_chip8.ch8` | CHIP-8 (64×32), e.g. Arduino interpreters |
| `chip_dash_superchip.ch8` | SUPER-CHIP (128×64) |

| CHIP-8 key | Usual keyboard key | Action |
|---|---|---|
| 5 | W | start, jump, fly, menu |
| 6 | E | restart after finishing |

Set the emulator to about 1000 instructions per frame or more, with display wait off. The game paces itself with the delay timer.

## Build
Python 3.8 or newer, no dependencies:

    python3 build.py          # writes both ROMs to dist/
    python3 tests/smoke.py    # checks that they build and fit

## Layout
- `chipdash/engine.py` – game code and assembler helpers
- `chipdash/level.py` – map loader
- `chipdash/cube.py`, `chipdash/font.py` – graphics
- `levels/stereo_madness.txt` – editable map

After editing the map, play it through: the build does not check that a level can be beaten.

## Release
Push a tag such as `v1.0.0`; the workflow builds both ROMs and attaches them to a new release.

## Credits
Port by Anton and Claude. Original game by soties24 and Claude.
