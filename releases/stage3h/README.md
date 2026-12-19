# Catwalk65 - Stage 3h test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3H - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
The gold star marks the score. In the first street, jump right with
fire 2 to the biscuit, then the fish and the ball of yarn. The four
digits should change from 0000 to 0050, 0150 and 0350.

Each item counts once. A biscuit still awards 50 points at full health.
A lost life leaves your points intact. The final score remains visible
at the heart door and after the ninth life. Fire 1 starts a fresh game
from either ending. Press X to return to BASIC.

[Hardware checklist and replay](../../docs/stage3h.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the PRG and D81, install Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root run
`python3 tools/build.py`. Compare the files in `build` with SHA256SUMS.
CPU tests also require py65.

Physical MEGA65 confirmation is pending for Stage 3h.
