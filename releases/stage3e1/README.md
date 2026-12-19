# Catwalk65 - Stage 3e1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3E1 - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Look at the paw biscuit in the bakery window and the gold fish against
the sign. Jump right with fire 2 to collect them. Watch the sky around
the yarn as the camera moves. Check that the shop and sky remain intact
after collection. Press X to return to BASIC.

[Hardware checklist and comparison](../../docs/stage3e1.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, use Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root
run `python3 tools/build.py`. Compare the files in `build` with
SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
