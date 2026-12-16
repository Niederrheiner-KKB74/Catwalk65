# Catwalk65 · Ami – Heimweg

**[Stage 2a test disk](releases/stage2a/CATWALK65.D81)** · [Loader tests](docs/stage2a.md) · MEGA65 PAL with Attic RAM. Mount the whole D81. The new PRG needs its four SEQ files.

**[Stage 1b stable](releases/stage1b)** · MEGA65 PAL · [PRG](releases/stage1b/CATWALK.PRG) · [D81](releases/stage1b/CATWALK65.D81)

[Jump animation and validation](docs/stage1b.md) · [Previous release](releases/stage1a)

Guide Ami home through four street screens at sunset. Jump onto striped awnings, collect four optional fish, avoid puddles and swat rats. Reach the door with the heart at street level.

![Four reconstructed game screens](docs/img/Spielbilder.png)

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts, fire 2 (C64GS POTX) or up jumps. Release before pressing again. Reset to exit.

Mount the disk in drive 8, enter `LOAD "CATWALK",8` and then `RUN`. The owner confirmed Stage 1b in XEMU and on a physical MEGA65 on 2026-12-16. The disk was verified by read-back.

## Build

Install Python 3 with Pillow and Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2a tests from build as described in [the test notes](docs/stage2a.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.
