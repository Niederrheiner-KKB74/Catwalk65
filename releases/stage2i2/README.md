# Catwalk65 - Stage 2i2 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader displays
`2I2` and reads the nine SEQ files on the disk.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Fire 2 or up jumps. Fire 1 swats or restarts. X returns to BASIC.

Climb the awnings above the café in street 3. Watch the top pixel
row over the gaps between the hearts, fish counter and street number
when jumping left on the upper ledges.

[Hardware checklist and tests](../../docs/stage2i2.md) | [SHA256SUMS](SHA256SUMS)

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with SHA256SUMS. CPU tests require py65.

Physical MEGA65 confirmation is pending.
