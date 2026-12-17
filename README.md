# Catwalk65 · Ami – Heimweg

**[Stage 2f1 test build](releases/stage2f1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage2f1/CATWALK65.D81) | [Hardware checklist](docs/stage2f1.md) | [Stage 2f stable](releases/stage2f)

Guide Ami home through eight connected streets at sunset. Find eight
optional fish, avoid puddles and swat rats. The camera follows Ami
up to the rooftops and back down. Each section has an extra striped
awning high above the street. To win, reach the heart door at pavement
height in section 8.

![Ami climbs to the roof, jumps down and turns back in the CPU test](docs/img/stage2f1.gif)

## Play

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and then `RUN`. The PRG requires all four SEQ files.

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts,
fire 2 (C64GS POTX) or up jumps. Release before pressing again. Press **X** to return to BASIC. Enter `RUN` to play again.

In the first street, jump right onto the low awning, then to the one
with the fish. Jump from its right end onto the roof awning. Jump
straight up to see the stars or jump right again for a long fall.

## Stage 2f1

Ami has rounder blue eyes with raised outer corners. Compare the title
poses from the approved disk (left) and the test build (right).

![Ami in Stage 2f and Stage 2f1 at ten times game size](docs/img/ami-2f1.png)

Eight running poses track Ami's steps. She tucks her paws on a vertical
jump, stretches out on a moving jump and braces for a long drop. She
crouches on landing and straightens up. The [slow-motion preview](docs/img/ami-motion-2f1.gif)
shows all four movements side by side.

The disk, loader, CPU and 16 Xemu checks passed. Physical MEGA65
confirmation is pending. The latest hardware-confirmed version is
[Stage 2f](docs/stage2f.md), tested in Xemu and on a physical MEGA65
on 2026-12-17 at [97b9f82](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2f-stable).

[Stage 2e stable](releases/stage2e) · [Stage 2d stable](releases/stage2d) · [Stage 2c stable](releases/stage2c) · [Stage 2b stable](releases/stage2b) · [Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

## Build

Install Python 3.10 or later with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2f1 tests from build as described in [the test notes](docs/stage2f1.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
