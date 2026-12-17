# Catwalk65 · Ami – Heimweg

**[Stage 2c stable](releases/stage2c)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage2c/CATWALK65.D81) | [Hardware checklist](docs/stage2c.md)

Guide Ami home through eight connected streets at sunset. Jump onto striped
awnings, collect eight optional fish, avoid puddles and swat rats. The camera
now follows Ami in both directions along the 2,560-pixel street. You can turn
back for a missed fish. Reach the door with the heart at pavement height
in section 8 to win.

![Ami crosses into the second section and turns back, rendered by the CPU test](docs/img/stage2c.gif)

## Play

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and then `RUN`. The PRG requires all four SEQ files.

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts,
fire 2 (C64GS POTX) or up jumps. Release before pressing again. Reset to exit.

Stage 2c passed the build, disk, loader and gameplay tests.
On 2026-12-17 the owner confirmed [build 67e3cdf](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/67e3cdf3d9132fb656f1c4a3a6c6f1208545ae1d)
in Xemu and on a physical MEGA65.

[Stage 2b stable](releases/stage2b) · [Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

## Build

Install Python 3 with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2c tests from build as described in [the test notes](docs/stage2c.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
