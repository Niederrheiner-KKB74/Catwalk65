# Catwalk65 - Stage 3g test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3G - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Walk right to the basket between the first trellis and the puddle.
Stand in the middle and hold straight down for 0.8 seconds. Ami curls
up. A gold crescent appears beside the street number. Release the stick
to wake her. Sleeping leaves hearts and lives unchanged.

Wait in the puddle until the last heart goes. Press fire 1 at
`WEITER MIT FEUER`. Ami should return to the basket with three hearts.
The game remembers a separate basket in each street. A street without
an active basket still restarts at its entrance. X returns to BASIC
at any time, including during a nap.

[Hardware checklist and replay](../../docs/stage3g.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, use Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root
run `python3 tools/build.py`. Compare the files in `build` with
SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
