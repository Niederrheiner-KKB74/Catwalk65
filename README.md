# Catwalk65 · Ami – Heimweg

**[Stage 1b test build](releases/stage1b)** � [Jump poses and test notes](docs/stage1b.md) � XEMU and hardware checks pending.

**Stage 1a stable** · MEGA65 PAL · [PRG](releases/stage1a/CATWALK.PRG) · [D81](releases/stage1a/CATWALK65.D81)

Guide Ami home through four street screens at sunset. Jump onto striped awnings, collect four optional fish, avoid puddles and swat rats. Reach the door with the heart at street level.

![Four reconstructed game screens](docs/img/Spielbilder.png)

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts, fire 2 (C64GS POTX) or up jumps. Release before pressing again. Reset to exit.

Mount the disk, enter `LOAD "CATWALK",8` and then `RUN`. The owner confirmed the original Ami v0.1 PRG on real MEGA65 hardware and XEMU. The renamed binary is byte-identical. The disk was verified by read-back.

## Build

Install Python 3 with Pillow and Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

