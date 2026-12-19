# Catwalk65 - Stage 3h1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3H1 - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
This disk isolates the memory change. All eight baskets are present.
Check wall jumps, climbing, long falls and the top HUD row. Collect all
three items in street 1 for 0350, sleep in street 2 and retry after
losing a life. Press X to return to BASIC and try RUN again.

[Hardware checklist](../../docs/stage3h1.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the PRG and D81, install Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root run
`python3 tools/build.py`. Compare the files in `build` with SHA256SUMS.
CPU tests also require py65.

Physical MEGA65 confirmation is pending for Stage 3h1.
