# Catwalk65 — Stage 3a test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for
`CATWALK65 3A - ATTIC OK` and `DMA AND CHECKSUMS OK`. The program
requires all nine packed files from this disk.

Use joystick port 2. Start with fire 1 and leave fire 2 released
on the title screen. Jump right onto the first red awning. From its
left end, jump left towards the paw prints. Release the jump button
and keep pressing left. When Ami slides, press fire 2 again and
centre the stick. The rebound takes her to the green canopy.
Up also jumps. Fire 1 swats or restarts. X returns to BASIC.

[Hardware checklist](../../docs/stage3a.md) · [SHA256SUMS](SHA256SUMS)

To reproduce, use Python 3.10 or later with Pillow, Java and
KickAssembler 65CE02 5.25. Set `KICKASS_JAR` or put the pinned jar
in `tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with SHA256SUMS. CPU tests also
require py65.

Physical MEGA65 confirmation is pending.
