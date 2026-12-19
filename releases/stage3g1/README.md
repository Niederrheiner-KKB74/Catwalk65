# Catwalk65 - Stage 3g1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader shows
`CATWALK65 3G1 - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Look for the basket with a teal cushion between the first trellis and
the puddle. The left rim is now clear of the old moon badge.

Stand in the middle and hold straight down for 0.8 seconds. When Ami
curls up, a gold crescent appears beside the street number in the HUD.
Release the stick to wake her. Lose a life in the puddle and press
fire 1 at `WEITER MIT FEUER`. Ami should return to the same basket
with three hearts. Press X at any time to return to BASIC.

[Comparison and hardware checklist](../../docs/stage3g1.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, use Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root
run `python3 tools/build.py`. Compare the files in `build` with
SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending for Stage 3g1.
