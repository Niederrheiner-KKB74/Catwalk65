# Catwalk65 - Stage 3e test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3E - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Head right and jump up the three awnings with fire 2. Pick up the
paw biscuit, the fish and the blue yarn. Listen for three different
pitches and check for 1/8 next to each symbol. Look one ledge higher
for the yarn on the next street. All pickups are optional. Press X
to return to BASIC.

[Hardware checklist and replay](../../docs/stage3e.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, install Python 3.10 or later with
Pillow, Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to
the jar's absolute path or place it in `tools/bin`. From the
repository root run `python3 tools/build.py`. Compare the files
in `build` with SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
