# Catwalk65 · Ami – Heimweg

**[Stage 2g stable](releases/stage2g)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage2g/CATWALK65.D81) | [Test results](docs/stage2g.md)

Guide Ami home through eight connected streets at sunset. Find eight
optional fish, avoid puddles and swat rats. The camera follows Ami
up to the rooftops and back down. Each section has an extra striped
awning high above the street. To win, reach the heart door at pavement
height in section 8.

![Ami climbs the awnings, jumps off the roof and turns back in the next street](docs/img/stage2g.gif)

## Play

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and then `RUN`. The PRG requires all four SEQ files.

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts,
fire 2 (C64GS POTX) or up jumps. Release before pressing again. Press **X** to return to BASIC. Enter `RUN` to play again.

In the first street, jump right onto the low awning, then to the one
with the fish. Jump from its right end onto the roof awning. Jump
straight up to see the stars or jump right again for a long fall.

## Stage 2g

Ami can turn and take a few steps without moving the whole street.
On longer runs the camera leaves more space in front of her. A jump
from the pavement keeps the view steady. The camera follows her up
the awnings and looks down on a long fall. The HUD stays fixed.

Ami, patrols and level objects now share world coordinates. All eight
streets, the 84 poses and the 80 px/s pace from [Stage 2f2](docs/stage2f2.md)
are unchanged. The build, disk, CPU and all 17 Xemu checks passed.

On 2026-12-18 the owner confirmed [build 603008c](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2g-stable)
in Xemu and on a physical MEGA65. The camera and the second joystick
button for jumping both worked as intended.

[Stage 2f2 stable](releases/stage2f2) · [Stage 2f stable](releases/stage2f) · [Stage 2e stable](releases/stage2e) · [Stage 2d stable](releases/stage2d) · [Stage 2c stable](releases/stage2c) · [Stage 2b stable](releases/stage2b) · [Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

## Build

Install Python 3.10 or later with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2g tests from build as described in [the test notes](docs/stage2g.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
