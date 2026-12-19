# Catwalk65 - Stage 2j test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 2J - ATTIC OK` and then `DMA AND CHECKSUMS OK`. Keep this PRG and all nine
packed SEQs together. The files on older disks are uncompressed.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Fire 2 or up jumps. Fire 1 swats or restarts. X returns to BASIC.

The disk contains one level. Its files occupy 324 data blocks including
the program. Check the first climb, the balcony rats, the HUD and a long
fall before returning to BASIC.

[Hardware checklist and results](../../docs/stage2j.md) | [SHA256SUMS](SHA256SUMS)

To reproduce, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
The build packs and verifies the files automatically. Compare both
outputs in `build` with SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
