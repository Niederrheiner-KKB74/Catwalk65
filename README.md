# Catwalk65 · Ami – Heimweg

**[Stage 2h1 stable](releases/stage2h1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage2h1/CATWALK65.D81) | [Test results](docs/stage2h1.md) | [Stage 2h stable](releases/stage2h)

Guide Ami home through eight connected streets at sunset. Collect up
to eight fish, jump across puddles and swat rats. Follow the pavement
or climb the awnings to the rooftops. The heart door at street level
in section 8 is the goal.

![Ami climbs the first roof and heads back under a fixed sunset as the distant town moves more slowly than the houses](docs/img/stage2h1.gif)

## Stage 2h1

Watch the star above the rooftops as Ami runs and jumps. The sky,
stars and setting sun stay fixed. The distant town moves half as far
as the houses in both directions. The camera, movement and collisions
use the confirmed Stage 2h rules. On 2026-12-19 the owner confirmed
[build af25e7a](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2h1-stable)
on a physical MEGA65. All 19 Xemu tests passed.

## Play

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and then `RUN`. The PRG requires all six SEQ files, including the new backdrop file L1BACK.

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts,
fire 2 (C64GS POTX) or up jumps. Release before pressing again. Press **X** to return to BASIC. Enter `RUN` to play again.

In the first street, jump right onto the low awning, then to the one
with the fish. Jump from its right end onto the roof awning. Jump
straight up to see the stars or jump right again for a long fall.

## Stage 2h stable

In streets 1, 3, 5 and 7, one rat patrols an iron balcony. Ami can
pass safely underneath it or jump up and swat. The green bins in
streets 3 and 6 block the pavement. Jump towards a bin and release
the direction above it to stand on its lid.

The [collision map](docs/design.md) gives Ami solid obstacles and
one-way ledges while keeping the speed, camera and all 84 poses from
[Stage 2g](docs/stage2g.md). On 2026-12-18 the owner confirmed
[build 4c03436](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2h-stable)
in Xemu and on a physical MEGA65. Landings and encounters with rats
worked as intended.

[Stage 2g stable](releases/stage2g) · [Stage 2f2 stable](releases/stage2f2) · [Stage 2f stable](releases/stage2f) · [Stage 2e stable](releases/stage2e) · [Stage 2d stable](releases/stage2d) · [Stage 2c stable](releases/stage2c) · [Stage 2b stable](releases/stage2b) · [Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

## Build

Install Python 3.10 or later with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2h1 tests from build as described in [the test notes](docs/stage2h1.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
