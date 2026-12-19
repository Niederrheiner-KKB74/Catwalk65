# Catwalk65 - Stage 2i3 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader displays
`2I3` and reads the nine SEQ files on the disk.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Fire 2 or up jumps. Fire 1 swats or restarts. X returns to BASIC.

Watch the first row of the HUD as the camera moves up and down.
Climb the awnings in street 3, stop on a ledge, then drop back down.
Check that the tops of the letters stay visible and the bottom of
the playfield stays intact.

[Hardware checklist and tests](../../docs/stage2i3.md) | [SHA256SUMS](SHA256SUMS)

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with SHA256SUMS. CPU tests require py65.

Physical MEGA65 confirmation is pending.
