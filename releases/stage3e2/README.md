# Catwalk65 - Stage 3e2 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3E2 - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Look for the gold fish resting on the second awning. Jump right with
fire 2 to collect the biscuit, the fish and the yarn. The first ball
now sits a little farther right, beside the lamp. Check that the ball
and its loose thread touch the awning. Press X to return to BASIC.

[Hardware checklist and comparison](../../docs/stage3e2.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, use Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root
run `python3 tools/build.py`. Compare the files in `build` with
SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
