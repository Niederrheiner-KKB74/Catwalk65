# Catwalk65 · Ami – Heimweg

**[Stage 2b stable](releases/stage2b)** · [Download CATWALK65.D81](releases/stage2b/CATWALK65.D81) · [Test checklist](docs/stage2b.md)

MEGA65 PAL with Attic RAM. Mount the whole D81. The PRG needs its four SEQ files.

[Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

Guide Ami through eight streets at sunset. Jump onto striped awnings, collect eight optional fish, avoid puddles and swat rats. Reach the door with the heart at street level in the last section. The 2,560 × 200 map uses 16-bit FCM words and fixed screen transitions. Smooth scrolling is planned for a later stage.

![Eight game screens reconstructed from the Stage 2b disk and renderer](docs/img/stage2b.png)

Use joystick **port 2**. Left/right moves, fire 1 starts, swats or restarts, fire 2 (C64GS POTX) or up jumps. Release before pressing again. Reset to exit.

Mount the disk in drive 8, enter `LOAD "CATWALK",8` and then `RUN`. Stage 2b passed disk read-back, loader and CPU tests. On 2026-12-17 the owner confirmed the [same build](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/94db2877fab035a3501b6e7e5df77cc118bfac41) in Xemu and on a physical MEGA65.

## Build

Install Python 3 with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run the Stage 2b tests from build as described in [the test notes](docs/stage2b.md). No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
