# Catwalk65 - Stage 2g test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and then `RUN`. Use the complete
disk with L1GFX, L1MAP, ACTORS and AMIRRB.

Use joystick port 2. Left/right moves. Fire 1 starts, swats or restarts.
Up or fire 2 jumps. Press **X** and release to return to BASIC. Enter
`RUN` to play again with the same disk mounted.

Run right and briefly turn back. The camera should stay still on a
short turn and follow a longer one. Climb to the roof and jump down.
See the [preview and hardware checklist](../../docs/stage2g.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
The CPU tests also require py65.

Build, disk read-back, CPU and 17 Xemu checks passed. Physical MEGA65
confirmation is pending.
