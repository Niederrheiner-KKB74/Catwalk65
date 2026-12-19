# Catwalk65 – Stage 3c test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for
`CATWALK65 3C - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the
complete disk. The PRG requires all eleven matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Hold down to crouch or diagonally down to sneak. A fresh straight
down press over a trellis still descends. In street 3, sneak under
the flower stand after the puddle. Let go underneath, then steer
out. Fire 1 swats, fire 2 jumps when clear and X returns to BASIC.

[Hardware checklist and replay](../../docs/stage3c.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, install Python 3.10 or later with
Pillow, Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to
the jar's absolute path or place it in `tools/bin`. From the
repository root run `python3 tools/build.py`. Compare the files
in `build` with SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
