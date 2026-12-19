# Catwalk65 - Stage 3i test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3I - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
This first balance trial keeps the baskets in streets 1, 3, 5 and 7.
Hold down in a basket for 0.8 seconds to save. A crescent appears by
the street number. Losing a life returns Ami to this street's saved
basket or to its entrance. She keeps all items and points.

Check the pavement by BLUMEN in street 2 and the basket in street 3.
Try climbing for the yarn near the end. Points stay at 50 per biscuit,
100 per fish and 200 per ball of yarn. Press X to return to BASIC.

[Hardware checklist](../../docs/stage3i.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the PRG and D81, install Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root run
`python3 tools/build.py`. Compare the files in `build` with SHA256SUMS.
CPU tests also require py65.

Physical MEGA65 confirmation is pending for Stage 3i.
