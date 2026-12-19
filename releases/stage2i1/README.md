# Catwalk65 - Stage 2i1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader displays
`2I1` and reads the nine SEQ files on the disk.

Use joystick port 2. **Leave fire 2 released when starting with fire 1.**
Press fire 2 once and hold it through the landing. Ami should jump on
press, stay on the ground when you release and jump again on the next
press. Up also jumps. Fire 1 swats or restarts. X returns to BASIC.

[Hardware checklist and tests](../../docs/stage2i1.md) | [SHA256SUMS](SHA256SUMS)

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with SHA256SUMS. CPU tests require py65.

Physical MEGA65 confirmation is pending.
